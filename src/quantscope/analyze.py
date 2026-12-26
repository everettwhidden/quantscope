import matplotlib.pyplot as plt
import torch.nn as nn
from .quantize import quantize_model, model_size_bytes, layer_sensitivity
from .eval import evaluate
from .energy import layer_macs, layer_bytes_moved, layer_intensity, layer_energy, layer_time

class AnalysisResult():
    def __init__(self, baseline, sweep, layers, baseline_bytes, energy, joules, times, chip=None):
        self.baseline = baseline
        self.sweep = sweep
        self.layers = layers
        self.baseline_bytes = baseline_bytes
        self.energy = energy
        self.joules = joules
        self.times = times
        self.chip = chip
        
    def summary(self):
        bits_list = sorted(self.sweep.keys(), reverse=True)

        print("Quantscope analysis")
        base = f"baseline (float32): {self.baseline*100:.2f}%"
        base += f"   {self.baseline_bytes:,} B"
        print(base)
        print()

        # full model at each bit width
        print("Full model")
        print(f"{'bits':>4} {'accuracy':>10} {'size':>10} {'smaller':>8}")
        for b in bits_list:
            acc, size = self.sweep[b]
            line = f"{b:>4} {acc*100:>9.2f}% {size:>8,} B"
            if hasattr(self, "baseline_bytes"):
                line += f" {self.baseline_bytes / size:>7.1f}x"
            print(line)
        print()

        # one layer quantized at a time
        print("Per layer (only that layer quantized)")
        header = f"{'layer':<8}" + "".join(f"{b:>9}" for b in bits_list)
        print(header)
        for name, results in self.layers.items():
            row = f"{name:<8}"
            for b in bits_list:
                acc, _ = results[b]
                row += f"{acc*100:>8.2f}%"
            print(row)

                
        bits_list = sorted(self.sweep.keys(), reverse=True)
        print("\nEnergy inputs (per image, bytes moved per bit width)")
        header = f"{'layer':<8}{'MACs':>10}" + "".join(f"{f'{b}-bit':>10}" for b in bits_list)
        print(header)
        for name, by_bits in self.energy.items():
            macs = by_bits[bits_list[0]][0]  # same at every bit width
            row = f"{name:<8}{macs:>10,}"
            for b in bits_list:
                row += f"{by_bits[b][1]:>10,}"
            print(row)

        # arithmetic intensity (MACs per byte moved)
        print("\nArithmetic intensity (MACs per byte)")
        header = f"{'layer':<8}" + "".join(f"{f'{b}-bit':>10}" for b in bits_list)
        print(header)
        for name, by_bits in self.energy.items():
            row = f"{name:<8}"
            for b in bits_list:
                row += f"{by_bits[b][2]:>10.2f}"
            print(row)

        # memory- vs compute-bound, only if a chip was given
        chip = getattr(self, "chip", None)
        if chip is not None:
            ridge = chip["macs_per_s"] / chip["bytes_per_s"]
            print(f"\nBound on chip (ridge = {ridge:.2f} MACs/byte)")
            print(header)
            for name, by_bits in self.energy.items():
                row = f"{name:<8}"
                for b in bits_list:
                    row += f"{'memory' if by_bits[b][2] < ridge else 'compute':>10}"
                print(row)

        # energy per layer, needs a chip with energy fields
        chip = getattr(self, "chip", None)
        if chip is not None and "pj_per_byte" in chip:
            bits = sorted(next(iter(self.joules.values())).keys(), reverse=True)

            print("\nEnergy per forward pass (nJ)")
            header = f"{'layer':<10}" + "".join(f"{str(b) + '-bit':>12}" for b in bits)
            print(header)
            print("-" * len(header))

            totals = {b: 0.0 for b in bits}
            for name, by_bits in self.energy.items():
                row = f"{name:<10}"
                for b in bits:
                    e_nj = sum(self.joules[name][b]) * 1e9  # joules to nJ
                    totals[b] += e_nj
                    row += f"{e_nj:>12.2f}"
                print(row)

            print("-" * len(header))
            print(f"{'total':<10}" + "".join(f"{totals[b]:>12.2f}" for b in bits))
        
        
        # estimated time per layer, needs a chip
        if self.times is not None:
            bits = sorted(next(iter(self.times.values())).keys(), reverse=True)

            print("\nEstimated time per forward pass (us, best case)")
            header = f"{'layer':<10}" + "".join(f"{str(b) + '-bit':>12}" for b in bits)
            print(header)
            print("-" * len(header))

            totals = {b: 0.0 for b in bits}
            for name, by_bits in self.times.items():
                row = f"{name:<10}"
                for b in bits:
                    t_us = by_bits[b] * 1e6  # seconds to us
                    totals[b] += t_us
                    row += f"{t_us:>12.4f}"
                print(row)

            print("-" * len(header))
            print(f"{'total':<10}" + "".join(f"{totals[b]:>12.4f}" for b in bits))

    def plot_accuracy(self, path="results/accuracy_vs_bits.png"):
        bits = sorted(self.sweep.keys(), reverse=True)
        full_acc = [self.sweep[b][0] * 100 for b in bits]
        fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(10, 4))

        for ax in (ax1, ax2):    
            ax.plot(bits, full_acc, marker="o", label="full model")
            for name, results in self.layers.items():
                y_list = [results[b][0] * 100 for b in bits]
                ax.plot(bits, y_list, marker="o", label=f"{name} only") 
            ax.axhline(self.baseline * 100, linestyle="--", label="float32")
            ax.set_xlabel("bits")
            ax.set_ylabel("accuracy (%)")
            ax.invert_xaxis()

        ax2.set_ylim(90, 100)
        ax1.set_title("full range")
        ax2.set_title("zoomed")
        ax1.legend()
        ax2.legend()
        fig.tight_layout()
        fig.savefig(path)
        plt.close(fig)

    def plot_size(self, path="results/size.png"):
        bits = sorted(self.sweep.keys(), reverse=True)
        sizes_kb = [self.sweep[b][1]/1000 for b in bits]

        fig, ax = plt.subplots(figsize = (6, 4))
        ax.plot(bits, sizes_kb, marker="o", label="full_model")
        ax.axhline(self.baseline_bytes/1000, linestyle="--", label="float32")
        ax.set_xlabel("bits")
        ax.set_ylabel("size (KB)")
        ax.set_title("bits vs bytes")
        ax.legend()
        fig.tight_layout()
        fig.savefig(path)
        plt.close(fig)

    def plot_energy(self, path="results/energy.png"):
        if self.joules is None:
            raise ValueError("plot_energy needs a chip, pass one to analyze()")

        bits = sorted(next(iter(self.joules.values())).keys(), reverse=True)

        # total over all layers at each bit width, joules to nJ
        mac_nj = []
        byte_nj = []
        for b in bits:
            mac_nj.append(sum(by_bits[b][0] for by_bits in self.joules.values()) * 1e9)
            byte_nj.append(sum(by_bits[b][1] for by_bits in self.joules.values()) * 1e9)

        labels = [str(b) for b in bits]  # strings keep the bars evenly spaced
        fig, ax = plt.subplots(figsize=(6, 4))
        ax.bar(labels, mac_nj, label="MACs")
        ax.bar(labels, byte_nj, bottom=mac_nj, label="moving bytes")
        ax.set_xlabel("bits per weight")
        ax.set_ylabel("energy per image (nJ)")
        ax.set_title("estimated energy vs bits (unvalidated)")
        ax.legend()
        fig.tight_layout()
        fig.savefig(path)
        plt.close(fig)



        

def analyze(model, loader, bits, chip=None):
    baseline = evaluate(model, loader)
    sweep = {}  # entire model gets quantized
    energy = {}
    if chip is not None:
        joules = {}
        times = {}
        bits_32 = [32] + bits if 32 not in bits else bits
    else:
        joules = None
        times = None
    for bit in bits:
        q_model = quantize_model(model, bit)
        sweep[bit] = evaluate(q_model, loader), model_size_bytes(q_model, bit)  # acc, bytes
    layers = layer_sensitivity(model, loader, bits)
    baseline_bytes = sum(p.numel() for p in model.parameters()) * 4
    for name, layer in model.named_modules():
        if isinstance(layer, nn.Linear):
            energy[name] = {}
            for bit in bits:
                energy[name][bit] = (layer_macs(layer), layer_bytes_moved(layer, bit), layer_intensity(layer, bit))
            if joules is not None:
                joules[name] = {}
                times[name] = {}
                for bit in bits_32:
                    joules[name][bit] = layer_energy(layer, bit, chip)
                    times[name][bit] = layer_time(layer, bit, chip)

    return AnalysisResult(baseline, sweep, layers, baseline_bytes, energy, joules, times, chip)
    

    
        


