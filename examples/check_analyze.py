import torch
from torch.utils.data import DataLoader

from data import get_data
from model import MLP
from quantscope.analyze import analyze
from quantscope.chips import CHIPS

model = MLP(784, 64, 10)
model.load_state_dict(torch.load("results/mlp.pt"))

train_data, test_data = get_data()
test_loader = DataLoader(test_data, batch_size=64)

r = analyze(model, test_loader, [8, 6, 4, 3, 2], CHIPS["mcu_example"])
print(r.baseline)   # ~0.9651
print(r.sweep)      # 8-bit ≈ (0.9652, 51120), 4-bit ≈ (0.9573, 25712)
print(r.layers)     # same as before
print("YOOOOOOOOOOOOO")

r.summary()
r.plot_accuracy()
r.plot_size()

r.plot_energy()

r = analyze(model, test_loader, [8, 6, 4, 3, 2], CHIPS["mcu_example"])
r.summary()

print(r.joules)

print(r.joules["fc1"][4])
print(r.joules["fc1"][32])