import os
import subprocess
import re
import csv
from pymatgen.io.cif import CifParser

ZEO = "./zeo++/zeo++-0.3/network"
CIF_FOLDER = "cif_files"
CSSR_FOLDER = "cssr_files"
OUTPUT_CSV = "density_comparison.csv"

thisfile = os.path.realpath(__file__)
directoryplace = os.path.join(os.path.dirname(thisfile), "..")
os.chdir(directoryplace)


def run_zeopp_and_read_sa(file_path):
    """
    Runs ZEO++ on a CIF/CSSR file, reads the generated .sa file,
    extracts density, and deletes the .sa file afterwards.
    """
    subprocess.run([ZEO, "-ha", "-sa", "1.2", "1.2", "2000", file_path],
                   capture_output=True)

    base = os.path.splitext(file_path)[0]
    sa_file = base + ".sa"

    if not os.path.exists(sa_file):
        print(f"Warning: .sa file not found for {file_path}")
        return None

    # read .sa
    with open(sa_file, "r") as f:
        text = f.read()

    # extract density
    match = re.search(r"Density:\s*([0-9.]+)", text)
    density = float(match.group(1)) if match else None

    return density


def pymatgen_density(cif_file):
    parser = CifParser(cif_file)
    structure = parser.parse_structures(primitive=False)[0]
    return structure.density


# ------------------------------
# Main Execution + CSV Output
# ------------------------------
results = []

print("\n=== Density Comparison ===\n")
print(f"{'Framework':20s} {'ZEO-CIF':>12s} {'ZEO-CSSR':>12s} {'Pymatgen':>12s}")

for cif in sorted(os.listdir(CIF_FOLDER)):
    if not cif.endswith(".cif"):
        continue

    name = cif[:-4]  # base name
    cif_path = os.path.join(CIF_FOLDER, cif)
    cssr_path = os.path.join(CSSR_FOLDER, name + ".cssr")

    # Get densities
    zeo_cif_density = run_zeopp_and_read_sa(cif_path)
    zeo_cssr_density = (
        run_zeopp_and_read_sa(cssr_path) if os.path.exists(cssr_path) else None
    )
    py_density = pymatgen_density(cif_path)

    # Print table
    print(f"{name:20s} "
          f"{zeo_cif_density if zeo_cif_density else 'N/A':>12} "
          f"{zeo_cssr_density if zeo_cssr_density else 'N/A':>12} "
          f"{py_density:>12.5f}")

    # Save results for CSV
    results.append({
        "framework": name,
        "zeo_cif_density": zeo_cif_density,
        "zeo_cssr_density": zeo_cssr_density,
        "pymatgen_density": py_density
    })


# ---- Write CSV ----
with open(OUTPUT_CSV, "w", newline="") as f:
    writer = csv.DictWriter(
        f,
        fieldnames=["framework", "zeo_cif_density", "zeo_cssr_density", "pymatgen_density"]
    )
    writer.writeheader()
    writer.writerows(results)

print(f"\nCSV file written to: {OUTPUT_CSV}\n")
