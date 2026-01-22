import pandas as pd
import numpy as np

df = pd.read_csv("adsorption_results_with_helium.csv")
filtered = df[df["pressure_Pa"] == 1e15]

descriptors = [
    "ASA_m2_g",
    "density_g_cm3",
    "void_fraction",
    "accessible_volume_fraction",
    "helium_accessible_volume_fraction",
    "largest_included_sphere_A",
    "largest_free_sphere_A",
    "largest_included_on_path_A",
    "dominant_pore_size_A",
    "pore_size_std_dev_A",
]

target = "adsorption_mol_kg"



'''

density_g_cm3                       -0.571768
void_fraction                        0.567912
largest_included_sphere_A            0.558338
dominant_pore_size_A                 0.555767
largest_included_on_path_A           0.550268
largest_free_sphere_A                0.445017
ASA_m2_g                             0.429016
pore_size_std_dev_A                  0.354902
accessible_volume_fraction           0.323061
helium_accessible_volume_fraction    0.288106


'''

# Make sure everything is numeric and drop bad rows
data = filtered[descriptors + [target]].apply(pd.to_numeric, errors="coerce").dropna()

# Full correlation matrix
corr_matrix = data.corr()   # Pearson by default

# Extract correlation with adsorption only
corr_with_adsorption = corr_matrix[target].drop(target)

# Sort by strength of relationship
corr_sorted = corr_with_adsorption.sort_values(key=abs, ascending=False)

print(corr_sorted)
