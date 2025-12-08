from pymatgen.core import Structure
from pymatgen.io.cif import CifParser, CifWriter
import numpy as np
import os

cif_folder = "cif_files"
cssr_folder = "cssr_files"

abspath = os.path.abspath(__file__)
dname = os.path.dirname(abspath)
os.chdir(dname)
os.makedirs(cssr_folder, exist_ok=True)

def cif2cssr(cif_file, cssr_file):
    parser = CifParser(cif_file)
    structure = parser.parse_structures(primitive=False)
    structure = structure[0]

    print(f"  Loaded: {len(structure)} atoms")

    # # Convert to P1 explicit/redundant (remove all symmetry) 
    # # This creates a "P 1" structure with all atoms explicitly listed
    # structure_p1 = Structure(
    #     lattice=structure.lattice,
    #     species=[site.specie for site in structure.sites],
    #     coords=[site.frac_coords for site in structure.sites],
    #     coords_are_cartesian=False
    # )

    a, b, c = structure.lattice.a, structure.lattice.b, structure.lattice.c
    alpha, beta, gamma = structure.lattice.alpha, structure.lattice.beta, structure.lattice.gamma


    cssr_lines = []
    cssr_lines.append(f"{a:.3f} {b:.3f} {c:.3f}")
    cssr_lines.append(f"{alpha:.1f} {beta:.1f} {gamma:.1f}  SPGR =  1 P 1         OPT = 1")
    cssr_lines.append(f"{len(structure)}   0")
    cssr_lines.append(f"0 {structure.formula}       : {structure.composition}")


    # Separate the Oxygen and non-Oxygen atoms
    o_sites = []
    si_sites = []
    other_sites = [] # should be blank

    for site in structure.sites:
        if site.specie.symbol == 'O':
            o_sites.append(site)
        elif site.specie.symbol == "Si":
            si_sites.append(site)
        else:
            other_sites.append(site)

    # Write Oxygen atoms first
    for i, site in enumerate(o_sites, start=1):
        x, y, z = site.frac_coords
        element = site.specie.symbol
        cssr_lines.append(f"{i} {element}  {x:.6f}  {y:.6f}  {z:.6f}  0 0 0 0 0 0 0 0 0.00")

    # Then write Si
    for i, site in enumerate(si_sites, start=len(o_sites) + 1):
        x, y, z = site.frac_coords
        element = site.specie.symbol
        cssr_lines.append(f"{i} {element}  {x:.6f}  {y:.6f}  {z:.6f}  0 0 0 0 0 0 0 0 0.00")
    
    # then other atoms
    for i, site in enumerate(other_sites, start=len(o_sites)+len(si_sites)+1):
        x, y, z = site.frac_coords
        element = site.specie.symbol
        cssr_lines.append(f"{i} {element}  {x:.6f}  {y:.6f}  {z:.6f}  0 0 0 0 0 0 0 0 0.00")

    with open(cssr_file, "w") as f:
        f.write("\n".join(cssr_lines))
        
    # # Also write a P1 CIF for comparison/backup
    # # This CIF will have the same atom count as the CSSR
    # # We need to merge sites that are too close (< 0.01 Angstrom) to avoid occupancy issues
    # # Remove any duplicate sites that might cause occupancy > 1
    # # structure_cleaned = structure_p1.copy()
    # structure_cleaned.merge_sites(mode="delete", tol=0.01)

    # p1_cif_file = cssr_file.replace(".cssr", "_p1.cif")
    # writer = CifWriter(structure_cleaned, symprec=None)
    # writer.write_file(p1_cif_file)
    # print(f"  Also created: {os.path.basename(p1_cif_file)} ({len(structure_cleaned)} atoms)")

for filename in os.listdir(cif_folder):
    if filename.lower().endswith(".cif"):
        cif_file = os.path.join(cif_folder, filename)
        cssr_file = os.path.join(cssr_folder, filename.replace(".cif", ".cssr"))

        print(f"Converting {filename} → {os.path.basename(cssr_file)}")
        try:
            cif2cssr(cif_file, cssr_file)
            print(f"  ✓ Success")
        except Exception as e:
            print(f"  ✗ Failed: {e}")

