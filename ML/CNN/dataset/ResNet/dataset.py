
import torch
import torch.nn as nn
from torchvision.models.video import r3d_18
from torch.utils.data import Dataset, Subset
from torch.utils.data import DataLoader
import h5py


class VoxelDataset(Dataset):
    def __init__(self, h5_path, transform=None):
        self.h5_path = h5_path
        self.transform = transform

        with h5py.File(self.h5_path, "r") as f:
            self.length = f["32Voxels"].shape[0]

    def __len__(self):
        return self.length

    def __getitem__(self, idx):
        with h5py.File(self.h5_path, "r") as f:
            video = f["32Voxels"][idx]  # (C, T, H, W)
            label = f["32VoxelLabels"][idx]

        video = torch.tensor(video, dtype=torch.float32)
        label = torch.tensor(label, dtype=torch.float32)
        if self.transform is not None:
            video = self.transform(video)

        return video, label

class RandomFlip3D:
    def __init__(self, p=0.5):
        self.p = p

    def __call__(self, x):
        # x: (C, T, H, W)
        if torch.rand(1) < self.p:
            x = torch.flip(x, dims=[1])  # flip T
        if torch.rand(1) < self.p:
            x = torch.flip(x, dims=[2])  # flip H
        if torch.rand(1) < self.p:
            x = torch.flip(x, dims=[3])  # flip W
        return x

class ResNetClassifier(nn.Module):
    def __init__(self, input_channels=1):
        super().__init__()

        self.model = r3d_18(pretrained=False)

        self.model.stem[0] = nn.Conv3d(
            input_channels,
            64,
            kernel_size=(3, 7, 7),
            stride=(1, 2, 2),
            padding=(1, 3, 3),
            bias=False,
        )

        self.model.fc = nn.Linear(self.model.fc.in_features, 1)

    def forward(self, x):
        return self.model(x)

class RandomFlip3D:
    def __init__(self, p=0.5):
        self.p = p

    def __call__(self, x):
        # x: (C, T, H, W)
        if torch.rand(1) < self.p:
            x = torch.flip(x, dims=[1])  # flip T
        if torch.rand(1) < self.p:
            x = torch.flip(x, dims=[2])  # flip H
        if torch.rand(1) < self.p:
            x = torch.flip(x, dims=[3])  # flip W
        return x