import numpy as np
import re
import h5py
import subprocess
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path
from threading import Lock

import pandas as pd

voxel = (45, 45, 45)

class Voxelization:
    def __init__(self, src_path):
        self.src = src_path
        self.file = open(src_path, "r")
        title = self.file.readline()
        title = self.file.readline()
        title = self.file.readline()
        self.x = int(self.file.readline().split(" ")[0])
        self.y = int(self.file.readline().split(" ")[0])
        self.z = int(self.file.readline().split(" ")[0])
        lines = self.file.read().split(" 1    1\n")
        self._getData()
        self.voxel = self.resample_to_100()


    def _getData(self):
        self.lines =  open(self.src, "r").read().split(" 1    1\n")
        sep1 = " "
        sep2 = "\n"
        pattern = f"{sep1}|{sep2}"
        arr = np.array(list(filter(None, re.split(pattern, self.lines[1]))))
        arr = np.astype(arr, np.float64)
        self.unitcell = np.reshape(arr, (self.x, self.y, self.z))



    def resample_to_100(self):
        Nx, Ny, Nz =  self.x, self.y, self.z

        # target coordinates in source index space
        x = np.linspace(0, Nx - 1, voxel[0])
        y = np.linspace(0, Ny - 1, voxel[1])
        z = np.linspace(0, Nz - 1, voxel[2])

        xi, yi, zi = np.meshgrid(x, y, z, indexing='ij')

        x0 = np.floor(xi).astype(int)
        y0 = np.floor(yi).astype(int)
        z0 = np.floor(zi).astype(int)

        x1 = np.clip(x0 + 1, 0, Nx - 1)
        y1 = np.clip(y0 + 1, 0, Ny - 1)
        z1 = np.clip(z0 + 1, 0, Nz - 1)

        dx = xi - x0
        dy = yi - y0
        dz = zi - z0
        grid = self.unitcell
        c000 = grid[x0, y0, z0]
        c100 = grid[x1, y0, z0]
        c010 = grid[x0, y1, z0]
        c110 = grid[x1, y1, z0]
        c001 = grid[x0, y0, z1]
        c101 = grid[x1, y0, z1]
        c011 = grid[x0, y1, z1]
        c111 = grid[x1, y1, z1]

        out = (
                c000 * (1 - dx) * (1 - dy) * (1 - dz) +
                c100 * dx * (1 - dy) * (1 - dz) +
                c010 * (1 - dx) * dy * (1 - dz) +
                c110 * dx * dy * (1 - dz) +
                c001 * (1 - dx) * (1 - dy) * dz +
                c101 * dx * (1 - dy) * dz +
                c011 * (1 - dx) * dy * dz +
                c111 * dx * dy * dz
        )

        return out.astype(np.float64)


def generate_hd5(voxelized_cube):
   f = h5py.File("data.h5", "w")
   f.create_dataset(
            "volumes",
            shape=(1, voxel[0], voxel[1], voxel[2]),
            dtype="float32",
            chunks=(1, voxel[0], voxel[1], voxel[2]),
            compression="gzip"
   )
   f["volumes"][0] = voxelized_cube.voxel

def build_dataset():
    cssr_dir = Path("cssr_files")
    files = list(cssr_dir.glob("*.cube"))
    print(f"Dataset contains {len(files)} files. Processing.")
    #voxels = np.empty(len(files), dtype = Voxelization)

    #create HD5
    f = h5py.File("dataset_o4.h5", "w")
    f.create_dataset(
        "32Voxels",
        shape=(len(files), 1,  voxel[0], voxel[1], voxel[2]),
        dtype="float32",
        chunks=(1, 1,  voxel[0], voxel[1], voxel[2]),
        compression="gzip"
    )
    f.create_dataset(
        "32VoxelLabels",
        shape=(len(files), ),
        dtype="float32",
        chunks=(1, ),
        compression="gzip"
    )
    for i, file in enumerate(files):
        raspa_results = pd.read_csv("data2.csv")
        names = raspa_results['framework']
        voxels = Voxelization(str(file))
        f["32Voxels"][i] = voxels.voxel

        #also find corresponding label
        found = False
        for j, col in enumerate(names):
            if f"cssr_files/{col}.cube"  == str(file):
                if raspa_results['pressure_Pa'][j] != 1.00E+15:
                    continue
                found = True
                f["32VoxelLabels"][i] = raspa_results['adsorption_mol_kg'][j]
                break
        if found == False:
            raise RuntimeError(f"File {file} not found")
        if i % 20 == 0:
            print(f"Progress : {i * 100.0 / len(files)} % ")


build_dataset()