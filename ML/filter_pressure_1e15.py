import argparse
import pandas as pd

p = argparse.ArgumentParser()
p.add_argument("input_csv")
p.add_argument("output_csv")
p.add_argument("--column", default = "pressure_Pa")
p.add_argument("--target", type = float, default = 1e15)
args = p.parse_args()

df = pd.read_csv(args.input_csv)

if args.column not in df.columns:
    print(f"column {args.column} not found in the dataset. Columns are : {list(df.columns)}")

# make the pressure column numeric for comparison
pressure_num = pd.to_numeric(df[args.column])
out = df.loc[pressure_num == args.target]
out = out.drop(columns=["pressure_Pa", "adsorption_error_mol_kg"])
out.to_csv(args.output_csv, index = False)
















































