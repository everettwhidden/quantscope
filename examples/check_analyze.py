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

r = analyze(model, test_loader, [8, 6, 4, 3, 2], CHIPS["esp32"])

r.summary()
r.plot_accuracy()
r.plot_size()

r.plot_energy()



print(r.joules)
print("\n")

r = analyze(model, test_loader, [8, 6, 4, 3, 2], CHIPS["h100"])
print("h100")
r.summary()
r.plot_accuracy()
r.plot_size()

r.plot_energy()



print(r.joules)
print("\n")
