# QuantScope

QuantScope is an open source tool that measures how quantization of a neural network affects accuracy and calculates size and data movement. As of now, it only supports nn.Linear layers, and I have yet to test the calculations on real hardware.

## Why

A common interpretation of quantization is that it is an easy solution to AI energy usage: one could lower the accuracy slightly, and in exchange, use fewer bits and less energy. However, this is not always the case. Real hardware costs depend on how much data is being moved between memory and the chip, whether the chip can compute with less precision, and whether a layer is limited by memory or math. QuantScope aims to answer a question that industry often overlooks: does quantization actually reduce energy costs, or does it just look smaller on paper?

## What it does now

- Sweeps bit widths (8, 6, 4, 3, 2) and reports accuracy and packed model size for the whole model
- Quantizes one layer at a time to show which layers are sensitive at which bit widths
- Calculates per-layer MACs and bytes moved (weights, inputs, bias, outputs, scale) at each bit width
- Plots accuracy and model size vs. bit width

Currently supports `nn.Linear` layers with symmetric per-tensor weight quantization.

## Quickstart

```bash
git clone https://github.com/everettwhidden/quantscope.git
cd quantscope
python -m venv .venv && source .venv/bin/activate
pip install -e .
```

Train the example MNIST model and run the analysis (from the repo root):

```bash
python examples/train.py          # saves results/mlp.pt
python examples/check_analyze.py  # prints tables, saves plots to results/
```

Using it on your own model:

```python
from quantscope.analyze import analyze

r = analyze(model, test_loader, bits=[8, 6, 4, 3, 2])
r.summary()        # accuracy, size, MACs, bytes moved
r.plot_accuracy()
r.plot_size()
```

## Results (MNIST MLP)

Model: 784 → 64 → 10 MLP, 50,890 parameters, 96.51% test accuracy at float32.

**Accuracy (%) by bit width**

| Quantized | 8-bit | 6-bit | 4-bit | 3-bit | 2-bit |
|---|---|---|---|---|---|
| All layers | 96.52 | 96.33 | 95.73 | 91.48 | 6.39 |
| fc1 only | 96.53 | 96.48 | 96.16 | 95.55 | 8.85 |
| fc2 only | 96.49 | 96.48 | 96.16 | 93.15 | 33.04 |

**Packed model size**

| float32 | 8-bit | 6-bit | 4-bit | 3-bit | 2-bit |
|---|---|---|---|---|---|
| 203,560 B | 51,120 B | 38,416 B | 25,712 B | 19,360 B | 13,008 B |

**MACs and bytes moved per inference (calculated)**

| Layer | MACs | 8-bit | 6-bit | 4-bit | 3-bit | 2-bit |
|---|---|---|---|---|---|---|
| fc1 | 50,176 | 53,828 | 41,284 | 28,740 | 22,468 | 16,196 |
| fc2 | 640 | 980 | 820 | 660 | 580 | 500 |

![Accuracy vs bit width](docs/accuracy_vs_bits.png)
![Model size vs bit width](docs/size.png)

## Findings

**Weakest layer depends on bit width**

At 3-bit, fc2 performs worse than fc1 (93.15% vs 95.55%). However, at 2-bit, fc1 is outperformed by fc2 (8.85% vs 33.04%)

**Sweet spot**

When bit width drops from 8 to 4, the model has a <1% accuracy drop (96.52% -> 95.73%). Afterwards, from 4-bit through 2-bit, there is a relatively noticeable accuracy drop (95.73% -> 91.48 -> 6.39%)

**Bytes moved**

From 8-bit to 2-bit, fc2's bytes moved only drop ~2x (980 B -> 500 B). This is because fc2's inputs/outputs stay float32 and full size.

**Quantizing MNIST MLP on ESP32 vs NVIDIA H100**

When analyzing layer time, I estimate the ESP32's time per layer remains the same for every number of bits, while the H100 sees a 7x speed up from 32-bit to 4-bit. When analyzing layer energy, I estimate that while the model being quantized to 4-bit weights  cuts energy costs in both chips, the H100 experiences a greater amount saved (ESP32 - 2.4x, H100 - 5.8x) from 32-bit to 4-bit. On the ESP32, 4-bit doesn't cut any time but uses less energy.

On the ESP32, the MACs slow its speed, rather than the bytes from weights being loaded from memory to do the math. In contrast, the H100's slowness stems from its memory speed. Quantization does not affect the speed of the MACs (compute), but the amount of bits and therefore the amount of bytes (memory). 

The ESP32's layer intensity (macs/bytes moved = ~3 to 0.2, same for H100) is greater than its ridge value (~0.13), so quantization does not have an effect on speed. For the H100, its layer intensity is less than its ridge value (10), so quantization improves the model's speed per layer. 

The H100's bigger energy savings are because bytes account for a bigger share of the H100's energy than the ESP32's (97% vs 69% at 32-bit).

## Limitations

- Only weights are quantized; activations stay float32
- Only `nn.Linear` layers are supported so far
- Sizes, MACs, and bytes moved are calculated from formulas, not measured on hardware
- Tested on one small model (MNIST MLP)

## Roadmap

- [ ] Roofline: classify each layer as memory-bound or compute-bound
- [ ] v0 energy estimate from MACs and bytes moved using published energy-per-operation figures (unvalidated)
- [ ] Validate estimates against measurements on an ESP32 + INA219 and a GPU
- [ ] Support conv layers and more models
- [ ] Demo page

## Related work

- [AIMET](https://github.com/quic/aimet) (Qualcomm): per-layer quantization sensitivity and automatic compression
- [ExecuTorch](https://github.com/pytorch/executorch) (PyTorch): deploying quantized models to edge devices

QuantScope focuses on a different question: whether quantization actually reduces energy on a given chip, and why not when it doesn't.
