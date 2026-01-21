import pandas as pd
import numpy as np
file = "LR_data.csv"

read = pd.read_csv(file)

filtered = read[read["pressure_Pa"]==1e15]


y = []
X = []
for _, row in filtered.iterrows():
    y.append(row["adsorption_mol_kg"])
    one_dataset = [row["ASA_m2_g"], row["density_g_cm3"], row["void_fraction"], row["accessible_volume_fraction"], row["largest_included_sphere_A"], row["largest_free_sphere_A"], row["largest_included_on_path_A"], row["dominant_pore_size_A"], row["pore_size_std_dev_A"]]
    X.append(one_dataset)

X = np.array(X)
y = np.array(y)
y = np.log(y+1)
print(y)
print(X)
# print(len(y))
# print(np.shape(X))
np.save("X.npy", X)
np.save("y.npy", y)

