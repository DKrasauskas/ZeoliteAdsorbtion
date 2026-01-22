import os
import re
import csv

def read_volpo_file(volpo_file):
    """Read accessible volume file"""
    with open(volpo_file, "r") as f:
        text = f.read()
    
    match = re.search(r"POAV_Volume_fraction:\s*([0-9.]+)", text)
    av = float(match.group(1)) if match else None
    
    return av

def read_unitcell_volume(sa_file):
    """Read unitcell volume from .sa file"""
    with open(sa_file, "r") as f:
        text = f.read()
    
    match = re.search(r"Unitcell_volume:\s*([0-9.]+)", text)
    ucv = float(match.group(1)) if match else None
    
    return ucv

def main():
    thisfile = os.path.realpath(__file__)
    directoryplace = os.path.join(os.path.dirname(thisfile))
    os.chdir(directoryplace)

    adsorption_csv = "adsorption_results.csv"
    helium_folder = "helium_desc_files"
    desc_folder = "desc_files"
    output_csv = "adsorption_results_with_he_uc.csv"
    
    if not os.path.exists(adsorption_csv):
        print(f"Error: {adsorption_csv} not found!")
        return
    
    if not os.path.exists(helium_folder):
        print(f"Error: {helium_folder} not found!")
        return
    
    if not os.path.exists(desc_folder):
        print(f"Error: {desc_folder} not found!")
        return
    
    print("Reading adsorption results...")
    
    # Read existing results
    rows = []
    with open(adsorption_csv, 'r') as f:
        reader = csv.DictReader(f)
        original_fieldnames = list(reader.fieldnames)
        
        for row in reader:
            rows.append(row)
    
    print(f"Found {len(rows)} frameworks in {adsorption_csv}")
    
    # Insert unitcell_volume as 5th column (index 4)
    # Insert helium_accessible_volume_fraction as 8th column (index 7)
    new_fieldnames = (
        original_fieldnames[:4] + 
        ['unitcell_volume'] + 
        original_fieldnames[4:7] + 
        ['helium_accessible_volume_fraction'] + 
        original_fieldnames[7:]
    )
    
    # Add unitcell volume and helium accessible volume data
    ucv_found = 0
    ucv_missing = 0
    helium_found = 0
    helium_missing = 0
    
    print(f"\nReading unitcell volumes from {desc_folder}/...")
    print(f"Reading helium accessible volumes from {helium_folder}/...")
    
    for row in rows:
        framework = row['framework']
        
        # Read unitcell volume from .sa file
        sa_file = os.path.join(desc_folder, f"{framework}.sa")
        if os.path.exists(sa_file):
            try:
                ucv = read_unitcell_volume(sa_file)
                row['unitcell_volume'] = ucv
                ucv_found += 1
            except Exception as e:
                print(f"  Error reading unitcell volume for {framework}: {e}")
                row['unitcell_volume'] = None
                ucv_missing += 1
        else:
            row['unitcell_volume'] = None
            ucv_missing += 1
        
        # Read helium accessible volume
        helium_volpo_file = os.path.join(helium_folder, f"{framework}.volpo")
        if os.path.exists(helium_volpo_file):
            try:
                helium_av = read_volpo_file(helium_volpo_file)
                row['helium_accessible_volume_fraction'] = helium_av
                helium_found += 1
            except Exception as e:
                print(f"  Error reading helium volume for {framework}: {e}")
                row['helium_accessible_volume_fraction'] = None
                helium_missing += 1
        else:
            row['helium_accessible_volume_fraction'] = None
            helium_missing += 1
    
    # Write updated CSV
    with open(output_csv, 'w', newline='') as f:
        writer = csv.DictWriter(f, fieldnames=new_fieldnames)
        writer.writeheader()
        writer.writerows(rows)
    
    print(f"\n{'='*60}")
    print(f"Created {output_csv}")
    print(f"  Unitcell volume data: {ucv_found} found, {ucv_missing} missing")
    print(f"  Helium volume data: {helium_found} found, {helium_missing} missing")
    print(f"{'='*60}")

if __name__ == "__main__":
    main()