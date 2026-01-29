import torch
import torch
import torch.nn as nn
from torchvision.models.video import r3d_18
from torch.utils.data import Dataset, Subset
from torch.utils.data import DataLoader
import matplotlib.pyplot as plt
def validate(model, dataloader, device):
    model.eval()
    all_preds = []
    all_targets = []
    print(f"{'Output':>10} | {'Target':>10} | {'Error (%)':>10} | {'Error (mol/kg)':>10}")
    err_max1 = 0.0
    err_max2 = 0.0
    with torch.no_grad():
        for voxels, labels in dataloader:
            voxels = voxels.to(device)
            labels = labels.to(device).unsqueeze(1)
            outputs = model(voxels)
            if (labels.item() == 0): continue
            err1 = abs(outputs.item() - labels.item())
            err2 = abs(outputs.item() - labels.item()) / abs(labels.item()) * 100
            if err1 > err_max1:
                err_max1 = err1
            if err2 > err_max2:
                err_max2 = err2
            print(
                f"{outputs.item():10.4f} | {labels.item():10.4f} | {abs(outputs.item() - labels.item()) / abs(labels.item()) * 100:10.2f} | {abs(outputs.item() - labels.item()):10.2f}")
            all_preds.append(outputs.cpu())
            all_targets.append(labels.cpu())
    all_preds = torch.cat(all_preds, dim=0)
    all_targets = torch.cat(all_targets, dim=0)
    mse = torch.mean((all_targets - all_preds) ** 2)
    ss_res = torch.sum((all_targets - all_preds) ** 2)
    ss_tot = torch.sum((all_targets - torch.mean(all_targets)) ** 2)
    r2 = 1 - ss_res / ss_tot
    print(f" Max err {err_max1} | Max err 2 {err_max2} | r2 {r2}, MSE{mse}")
    return r2

def get_output(model, dataloader, device):
    model.eval()
    output_pairs = []
    with torch.no_grad():
        for voxels, labels in dataloader:
            voxels = voxels.to(device)
            labels = labels.to(device).unsqueeze(1)
            outputs = model(voxels)
            output_pairs.append((outputs.item(), labels.item()))
    return output_pairs

def draw_output(model, dataloader, device):
    output_pairs = get_output(model, dataloader, device)
    x, y = zip(*output_pairs)
    plt.scatter(x, y, alpha=0.4, label='Loading')
    plt.xlim(0, 30)
    plt.ylim(0, 30)
    plt.grid(True, linestyle='--', alpha=0.5)
    plt.plot([0, 30], [0, 30], "r--", linewidth=2) #.882
    plt.xlabel("True adsorption (mol/kg)")
    plt.ylabel("Predicted adsorption (mol/kg)")
    plt.title("3DResNet18: True vs Predicted $N_{max}$ in Zeolites")
    plt.legend()
    plt.text(
        0.05, 0.95,  # position in axes coordinates
        f"$R^2 = {0.8967:.3f}$",
        transform=plt.gca().transAxes,
        fontsize=12,
        verticalalignment="top",
        bbox=dict(boxstyle="round", facecolor="white", alpha=0.7)
    )
    plt.grid(True)
    plt.tight_layout()
    plt.show()

def train(model, dataloader, validation,  epochs, optimizer, criterion, device):
    model.train()
    for epoch in range(epochs):
        model.train()
        running_loss = 0.0

        for videos, labels in dataloader:
            videos = videos.to(device)  # (B, C, T, H, W)
            labels = labels.to(device).unsqueeze(1)  # (B, 1)

            optimizer.zero_grad()

            outputs = model(videos)  # (B, 1)
            loss = criterion(outputs, labels)

            loss.backward()
            optimizer.step()

            running_loss += loss.item()
        if epoch % 30 == 0:
            torch.save(model.state_dict(), "model.pth")
        if epoch % 3 == 0:
            valid_loss = validate(model, validation, device)