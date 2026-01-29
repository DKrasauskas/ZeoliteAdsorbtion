import torch
import torch
import torch.nn as nn
from torchvision.models.video import r3d_18
from torch.utils.data import Dataset, Subset
from torch.utils.data import DataLoader
import h5py
from dataset import *
from utils import *

#85 - 15 split
LoadPretrained = True
val_size = 800
seed = 3
learningRate = 1e-5
criterion = nn.MSELoss()
g = torch.Generator()
g.manual_seed(seed)


#cuda conf
device = torch.device("cuda" if torch.cuda.is_available() else "cpu")

#load voxels
dataset = VoxelDataset("dataset_o3.h5", transform=RandomFlip3D())
num_samples = len(dataset)
indices = torch.randperm(num_samples, generator=g).tolist()

model = ResNetClassifier(input_channels=1)
if LoadPretrained:
    model.load_state_dict(torch.load("model_best.pth"))
model.to(device)
optimizer = torch.optim.Adam(model.parameters(), lr=learningRate)

#split
val_indices = indices[:val_size]
train_indices = indices[val_size:]
train_dataset = Subset(dataset, train_indices)
val_dataset = Subset(dataset, val_indices)


train = DataLoader(
    train_dataset,
    batch_size=128,
    shuffle=True,
    num_workers=1,
    pin_memory=True
)

val = DataLoader(
    val_dataset,
    batch_size=1,  # typically small for validation
    shuffle=False,
    num_workers=0,
    pin_memory=True
)



print(validate(model, val, device=device))
draw_output(model, val, device)






