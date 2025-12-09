import os
import re

INPUT_DIR = "cif_files"
OUTPUT_DIR = "cif_fixed"

thisfile = os.path.realpath(__file__)
directoryplace = os.path.dirname(thisfile)
os.chdir(directoryplace)

os.makedirs(OUTPUT_DIR, exist_ok=True)

def fix_symmetry_lines(lines):
    """Wrap symmetry operators in quotes and lowercase them for ZEO++."""
    fixed = []
    in_symmetry_loop = False

    for line in lines:
        stripped = line.strip()

        # Start of symmetry loop
        if stripped.startswith("_symmetry_equiv_pos_as_xyz") or \
           stripped.startswith("_space_group_symop_operation_xyz"):
            in_symmetry_loop = True
            fixed.append(line)
            continue

        # Loop_ line
        if stripped.lower() == "loop_":
            fixed.append(line)
            continue

        # We're inside symmetry loop
        if in_symmetry_loop:
            # End of loop when new CIF tag appears
            if stripped.startswith("_") or stripped == "":
                in_symmetry_loop = False
                fixed.append(line)
                continue

            # Detect symmetry operator (skip if already quoted)
            op = stripped.strip("'\"")

            # Lowercase + quote
            op_fixed = f"'{op.lower()}'\n"

            fixed.append(op_fixed)
        else:
            fixed.append(line)

    return fixed


def process_cif(file_path, out_path):
    with open(file_path, "r") as f:
        lines = f.readlines()

    fixed_lines = fix_symmetry_lines(lines)

    with open(out_path, "w") as f:
        f.writelines(fixed_lines)


for fname in os.listdir(INPUT_DIR):
    if fname.lower().endswith(".cif"):
        in_path = os.path.join(INPUT_DIR, fname)
        out_path = os.path.join(OUTPUT_DIR, fname)
        process_cif(in_path, out_path)
        print(f"Fixed: {fname}")

print(f"\nAll fixed CIFs saved in: {OUTPUT_DIR}/\n")
