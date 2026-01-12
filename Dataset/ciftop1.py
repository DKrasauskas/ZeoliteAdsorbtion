from pymatgen.core import Structure
from pymatgen.io.cif import CifParser, CifWriter
import numpy as np
import os

cif_folder = "cif_files"
p1_folder = "p1_files"

abspath = os.path.abspath(__file__)
dname = os.path.dirname(abspath)
os.chdir(dname)
os.makedirs(p1_folder, exist_ok=True)

def cif2p1(cif_file, p1_file):
    parser = CifParser(cif_file)
    structure = parser.parse_structures(primitive=False)
    structure = structure[0]

    print(f"  Loaded: {len(structure)} atoms")

    # Convert to P1 explicit/redundant (remove all symmetry) 
    # This creates a "P 1" structure with all atoms explicitly listed
    structure_p1 = Structure(
        lattice=structure.lattice,
        species=[site.specie for site in structure.sites],
        coords=[site.frac_coords for site in structure.sites],
        coords_are_cartesian=False
    )

    # Also write a P1 CIF for comparison/backup
    # This CIF will have the same atom count as the p1
    # We need to merge sites that are too close (< 0.01 Angstrom) to avoid occupancy issues
    # Remove any duplicate sites that might cause occupancy > 1
    structure_cleaned = structure_p1.copy()
    structure_cleaned.merge_sites(mode="delete", tol=0.01)

    writer = CifWriter(structure_cleaned, symprec=None)
    writer.write_file(p1_file)
    print(f"  Also created: {os.path.basename(p1_file)} ({len(structure_cleaned)} atoms)")

for filename in os.listdir(cif_folder):
    if filename.lower().endswith(".cif"):
        cif_file = os.path.join(cif_folder, filename)
        p1_file = os.path.join(p1_folder, filename.replace(".cif", "_p1.cif"))

        print(f"Converting {filename} → {os.path.basename(p1_file)}")
        try:
            cif2p1(cif_file, p1_file)
            print(f"  ✓ Success")
        except Exception as e:
            print(f"  ✗ Failed: {e}")
