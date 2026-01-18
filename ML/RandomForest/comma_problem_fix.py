import pandas as pd
from pathlib import Path

in_path  = Path(r"C:\Users\konti\Desktop\CSE\minor project\ml\data.csv")
out_path = in_path.with_name("data_comma.csv")

df = pd.read_csv(in_path, sep=";", encoding="utf-8-sig")
df.to_csv(out_path, index=False)  # pandas writes comma-separated by default

print("Wrote:", out_path)
print("First line:", out_path.open("r", encoding="utf-8-sig").readline())

