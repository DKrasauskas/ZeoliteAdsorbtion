# ASA_m2_g     density_g_cm3,    void_fraction,   accessible_volume_fraction,
# helium_accessible_volume_fraction,     largest_included_sphere_A,    largest_free_sphere_A,
# largest_included_on_path_A,    dominant_pore_size_A,    pore_size_std_dev_A

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
from scipy.stats import gaussian_kde

file = 'adsorption_results_with_he_uc.csv'
read = pd.read_csv(file)

filtered = read[read["pressure_Pa"] == 1e15]

y_real = []
X_real = []

y_th = []
X_th = []

features = [
    "ASA_m2_g",
    "density_g_cm3",
    "unitcell_volume",             #remove this if ur using csv without uc
    "void_fraction",
    "accessible_volume_fraction",
    "helium_accessible_volume_fraction",
    "largest_included_sphere_A",
    "largest_free_sphere_A",
    "largest_included_on_path_A",
    "dominant_pore_size_A",
    "pore_size_std_dev_A",
]

def is_number(x) -> bool:
    """True if x can be interpreted as a number."""
    try:
        float(str(x).strip())
        return True
    except ValueError:
        return False

for _, row in filtered.iterrows():
    first = row.iloc[0]  # first column value

    one_dataset = [row[c] for c in features]

    if is_number(first):
        y_th.append(row["adsorption_mol_kg"])
        X_th.append(one_dataset)
    else:
        y_real.append(row["adsorption_mol_kg"])
        X_real.append(one_dataset)

X_real = np.array(X_real, dtype=float)
y_real = np.array(y_real, dtype=float)
X_th = np.array(X_th, dtype=float)
y_th = np.array(y_th, dtype=float)



# ---- Y modifications ----
overall_max = np.max([y_real.max() if y_real.size else 0, y_th.max() if y_th.size else 0])
y_real_normalized = y_real / overall_max
y_th_normalized = y_th / overall_max


y_all = np.concatenate((y_real,y_th))
print(np.max(y_all))
y_all_norm = np.concatenate((y_real_normalized,y_th_normalized))
y_star = np.log1p(y_all)
y_star_norm = y_star/np.max(y_star)

# print(y_all)
#---------------------Data split-------------------

#------------- X modifications ----------------
X_all = np.concatenate((X_real, X_th))
# print(X_all)
X_norm = X_all / np.max(X_all, axis=0)

X_1 = X_norm[:, 0]; X_1log= np.log1p(X_1)
X_2 = X_norm[:, 1]; X_2log= np.log1p(X_2)
X_3 = X_norm[:, 2]; X_3log= np.log1p(X_3)
X_4 = X_norm[:, 3]; X_4log= np.log1p(X_4)
X_5 = X_norm[:, 4]; X_5log= np.log1p(X_5)
X_6 = X_norm[:, 5]; X_6log= np.log1p(X_6)
X_7 = X_norm[:, 6]; X_7log= np.log1p(X_7)
X_8 = X_norm[:, 7]; X_8log= np.log1p(X_8)
X_9 = X_norm[:, 8]; X_9log= np.log1p(X_9)
X_10 = X_norm[:, 9]; X_10log= np.log1p(X_10)
#Skewed descriptors: X_1, X_6, X_7, X_8, X_10

X_log = X_all.copy()
X_log[:, 0] = X_1log
X_log[:, 5] = X_6log
X_log[:, 6] = X_7log
X_log[:, 7] = X_8log
X_log[:, 9] = X_10log

# print(X_all[0,:])
# print(X_1log[0])
# print(X_log[0,:])

# ---------------- Split into high/low adsorption subsets ----------------
# threshold = 0.2 * np.max(y_all)
threshold = 10.0

# masks
mask_high = y_all >= threshold
mask_low  = y_all < threshold

# split y
y_high = y_all[mask_high]
y_low  = y_all[mask_low]

y_low_normalized = y_low/np.max(y_low)
y_high_normalized = y_high/np.max(y_high)

y_low_log = np.log1p(y_low)
y_high_log = np.log1p(y_high)

# split X (use the X matrix you want to pair with y: X_all or X_log)
# If you want raw descriptors:
# X_high = X_all[mask_high]
# X_low  = X_all[mask_low]

# If you want the log-modified descriptor matrix instead, use these instead:
X_high = X_log[mask_high]
X_low  = X_log[mask_low]

# print("Threshold:", threshold)
print("High set:", X_high.shape, y_high.shape)
print("Low set: ", X_low.shape, y_low.shape)
# print(y_low[1])
# print(X_low[1,:])


#-------------------Save Data-----------------------
Personalpath = '/home/tinta/ZeoliteAdsorbtion/ML/GB'
# X = np.save(Personalpath + '/X.npy', X_all)
# X_log = np.save(Personalpath + '/X_log.npy', X_log)
# y = np.save(Personalpath + '/y.npy', y_all)
# y_log = np.save(Personalpath + '/y_log.npy', y_star)

X_batch1 = np.save(Personalpath + '/X_batch1_log.npy', X_low)
X_batch2 = np.save(Personalpath + '/X_batch2_log.npy', X_high)

y_batch1 = np.save(Personalpath + '/y_batch1_log.npy', y_low_log)
y_batch2 = np.save(Personalpath + '/y_batch2', y_high)

#----------------------UC descriptor-----------------------
X_log_uc1 = np.save(Personalpath + '/X_batch1_log_uc.npy', X_low)
X_log_uc2 = np.save(Personalpath + '/X_batch2_log_uc.npy', X_high)

X_all_uc = np.save(Personalpath + '/X_log_uc.npy', X_log)

print(np.max(X_high[:,8]))
print(np.max(X_low[:,8]))


#--------------------N_max Transformation------------------


graph = False

if graph:

    # ---- Plot PDF (hist density + KDE) ----
    fig, ax = plt.subplots(figsize=(12, 6))

    bins = 80
    x_grid = np.linspace(0, 1, 500)

    # Histograms as probability density functions
    # if y_real_normalized.size:
    #     ax.hist(
    #         y_real_normalized,
    #         bins=bins,
    #         density=True,
    #         alpha=0.55,
    #         edgecolor="k",
    #         linewidth=0.5,
    #         label="Real",
    #     )
    #     kde_real = gaussian_kde(y_real_normalized)
    #     ax.plot(x_grid, kde_real(x_grid), linewidth=2)

    # if y_th_normalized.size:
    #     ax.hist(
    #         y_th_normalized,
    #         bins=bins,
    #         density=True,
    #         alpha=0.55,
    #         edgecolor="k",
    #         linewidth=0.5,
    #         label="Original",
    #     )
    #     kde_th = gaussian_kde(y_th_normalized)
    #     ax.plot(x_grid, kde_th(x_grid), linewidth=2)

    # if y_all.size:
    #     ax.hist(
    #         y_all,
    #         bins=bins,
    #         density=True,
    #         alpha=0.55,
    #         edgecolor="k",
    #         linewidth=0.5,
    #         label="All",
    #     )
    #     kde_th = gaussian_kde(y_all)
    #     ax.plot(x_grid, kde_th(x_grid), linewidth=2)

    # if y_star.size:
    #     ax.hist(
    #         y_star,
    #         bins=bins,
    #         density=True,
    #         alpha=0.55,
    #         edgecolor="k",
    #         linewidth=0.5,
    #         label="Log Transform",
    #     )
    #     kde_th = gaussian_kde(y_star)
    #     ax.plot(x_grid, kde_th(x_grid), linewidth=2)
    g = y_high_normalized
    if g.size:
        ax.hist(
            g,
            bins=bins,
            density=True,
            alpha=0.55,
            edgecolor="k",
            linewidth=0.5,
            label="Wide pore frameworks",
        )
        kde_real = gaussian_kde(g)
        ax.plot(x_grid, kde_real(x_grid), linewidth=2)
    x = y_high_log
    c = x/np.max(x)
    if c.size:
        ax.hist(
            c,
            bins=bins,
            density=True,
            alpha=0.55,
            edgecolor="k",
            linewidth=0.5,
            label="Wide pore frameworks(log1p)",
        )
        kde_real = gaussian_kde(c)
        ax.plot(x_grid, kde_real(x_grid), linewidth=2)


    ax.set_xlabel(r"$\frac{N_{max}}{\max(N_{max})}\;[-]$")
    ax.set_ylabel("Density/[-]")
    ax.set_xlim(0, 1)
    ax.grid(True, alpha=0.3)
    ax.legend()

    plt.tight_layout()
    plt.savefig('Zeo_batch2.pdf')
    plt.show()
