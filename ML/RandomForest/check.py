import os
import platform
from pathlib import Path
import pandas as pd

DATA_PATH = "/Users/konti/Desktop/CSE/minor project/ml/data_comma.csv"

p = Path(DATA_PATH)
print("OS:", platform.system())
print("CWD:", os.getcwd())
print("DATA_PATH:", DATA_PATH)
print("Exists:", p.exists())
print("Resolved:", p.resolve())

df = pd.read_csv(DATA_PATH)
print("Loaded shape:", df.shape)
