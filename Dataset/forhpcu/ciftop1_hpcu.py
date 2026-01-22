from pymatgen.core import Structure
from pymatgen.io.cif import CifParser, CifWriter
import os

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

    # Remove any duplicate sites that might cause occupancy > 1
    structure_cleaned = structure_p1.copy()
    structure_cleaned.merge_sites(mode="delete", tol=0.01)

    writer = CifWriter(structure_cleaned, symprec=None)
    writer.write_file(p1_file)
    print(f"  Created: {os.path.basename(p1_file)} ({len(structure_cleaned)} atoms)")

def main():
    abspath = os.path.abspath(__file__)
    dname = os.path.dirname(abspath)
    os.chdir(dname)
    
    cif_folder = "cif_files"
    p1_folder = "p1_files"
    sims_folder = "simulation_files"
    
    os.makedirs(p1_folder, exist_ok=True)
    
    # Get all frameworks from simulation_files
    if not os.path.exists(sims_folder):
        print(f"Error: {sims_folder} not found!")
        return
    
    frameworks = set()
    for foldername in os.listdir(sims_folder):
        if foldername.endswith("_raspabucket"):
            # Extract framework name (e.g., "MFI_1e9_raspabucket" -> "MFI")
            framework = foldername.replace("_raspabucket", "").rsplit("_", 1)[0]
            frameworks.add(framework)
    
    print(f"Found {len(frameworks)} unique frameworks in {sims_folder}")
    print(f"Converting to P1...\n")
    
    success_count = 0
    failed_count = 0
    
    for framework in sorted(frameworks):
        cif_file = os.path.join(cif_folder, f"{framework}.cif")
        p1_file = os.path.join(p1_folder, f"{framework}_p1.cif")
        
        if not os.path.exists(cif_file):
            print(f"✗ {framework}: CIF file not found")
            failed_count += 1
            continue
        
        print(f"Converting {framework}")
        try:
            cif2p1(cif_file, p1_file)
            print(f"  ✓ Success")
            success_count += 1
        except Exception as e:
            print(f"  ✗ Failed: {e}")
            failed_count += 1
    
    print(f"\n{'='*60}")
    print(f"Conversion Summary:")
    print(f"  Successful: {success_count}")
    print(f"  Failed: {failed_count}")
    print(f"{'='*60}")

if __name__ == "__main__":
    main()