from data import get_data
import torch
from model import MLP
from torch.utils.data import DataLoader
from quantscope.eval import evaluate
from torch import nn

#  randomize starting image 
torch.manual_seed(0)


train_data, test_data = get_data()
test_loader = DataLoader(test_data, batch_size=64, shuffle=True)
train_loader = DataLoader(train_data, batch_size=64, shuffle=True)


# train same image, see if model even works
def overfit_one_batch():
    images, labels = next(iter(train_loader))
    for i in range(20):
        optimizer.zero_grad()
        out = model(images)
        loss = criterion(out, labels)
        print(loss)
        loss = loss.backward()
        optimizer.step()


if __name__ == "__main__":

    train_data, test_data = get_data()
    model = MLP(784, 64, 10)
    image, label = train_data[0]
    out = model(image)
    optimizer = torch.optim.Adam(model.parameters(), lr=0.001)
    criterion = nn.CrossEntropyLoss()


    # check 32 bit baseline 
    def check_baseline():
        model = MLP(784, 64, 10)
        weights = torch.load("results/mlp.pt")
        model.load_state_dict(weights)
        model.eval()
        accruacy = evaluate(model, test_loader)
        return accruacy

    print(check_baseline())


