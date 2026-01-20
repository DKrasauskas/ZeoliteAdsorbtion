import csv
import math
from collections import defaultdict
from itertools import islice
import numpy as np
import matplotlib.pyplot as plt

filename = "adsorption_results.csv"
max_rows = 7000

EXCLUDE_P = 1e11
REL_TOL = 1e-6

def is_excluded_pressure(p: float) -> bool:
    return abs(p - EXCLUDE_P) / EXCLUDE_P < REL_TOL

data = defaultdict(list)

with open(filename, newline="") as f:
    reader = csv.reader(f)
    _ = next(reader, None) 
    for row in islice(reader, max_rows):
        if not row or len(row) < 3:
            continue
        try:
            framework = row[0].strip()
            pressure = float(row[1])
            loading = float(row[-2]) 
            error = float(row[-1])   
        except ValueError:
            continue

        if is_excluded_pressure(pressure):
            continue

        data[framework].append((pressure, loading, error))


def rel_diff(curr, prev):
    denom = abs(curr)
    if denom == 0:
        return float("inf") if curr != prev else 0.0
    return abs(curr - prev) / denom


# Collect convergence metrics across all frameworks
step_points = defaultdict(list)  # step_points[pressure_high] = [rel_diffs...]

for fw, vals in data.items():
    if len(vals) < 2:
        continue
    vals.sort(key=lambda x: x[0])

    for i in range(1, len(vals)):
        p_prev, L_prev, _ = vals[i - 1]
        p_curr, L_curr, _ = vals[i]
        rd = rel_diff(L_curr, L_prev)

        if math.isfinite(rd):
            step_points[p_curr].append(rd)

# Sort steps by pressure
pressures_sorted = sorted(step_points.keys())

# Prepare plot values
x = []
y = []
for p in pressures_sorted:
    for rd in step_points[p]:
        x.append(p)
        y.append(rd)

# Compute medians per pressure step
med_x = []
med_y = []
for p in pressures_sorted:
    diffs = sorted(step_points[p])
    if not diffs:
        continue
    med_x.append(p)
    med_y.append(diffs[len(diffs)//2])

# ---- One combined plot: convergence ----
plt.figure()
plt.scatter(x, y, s=10, alpha=0.25, label="Frameworks")
plt.plot(med_x, med_y, linewidth=2, label="Median")

plt.xscale("log")
plt.yscale("log")
plt.xlabel("Pressure (higher pressure of each step)")
plt.ylabel("Relative diff |ΔL| / |L|")
plt.title("Convergence of max loading across all frameworks")
plt.legend()
plt.tight_layout()
plt.savefig("joint_convergence_reldiff.png", dpi=250)
plt.show()


# ---- One combined plot: nmax behaviour vs pressure ----
nmax_by_pressure = defaultdict(list)

for framework, values in data.items():
    for pressure, loading, error in values:
        if math.isfinite(loading):
            nmax_by_pressure[pressure].append(loading)

pressures_sorted = sorted(nmax_by_pressure.keys())

x = []
y = []
for p in pressures_sorted:
    for L in nmax_by_pressure[p]:
        x.append(p)
        y.append(L)

med_x = []
med_y = []
for p in pressures_sorted:
    vals = sorted(nmax_by_pressure[p])
    if not vals:
        continue
    med_x.append(p)
    med_y.append(vals[len(vals)//2])

plt.figure(figsize=(7,5))
plt.scatter(x, y, s=12, alpha=0.25, label="Frameworks")
plt.plot(med_x, med_y, color="black", linewidth=2, label="Median")

plt.xscale("log")
plt.yscale("log")
plt.xlabel("Pressure")
plt.ylabel(r"$n_{\max}$ (mol/kg)")
plt.title(r"Behavior of $n_{\max}$ across all frameworks")
plt.legend()
plt.tight_layout()
plt.savefig("joint_nmax_vs_pressure.png", dpi=250)
plt.show()
