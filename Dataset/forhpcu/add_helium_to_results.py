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

def main():
    thisfile = os.path.realpath(__file__)
    directoryplace = os.path.join(os.path.dirname(thisfile))
    os.chdir(directoryplace)

    adsorption_csv = "adsorption_results.csv"
    helium_folder = "helium_desc_files"
    output_csv = "adsorption_results_with_helium.csv"
    
    if not os.path.exists(adsorption_csv):
        print(f"Error: {adsorption_csv} not found!")
        return
    
    if not os.path.exists(helium_folder):
        print(f"Error: {helium_folder} not found!")
        return
    
    print("Reading adsorption results...")
    
    # Read existing results
    rows = []
    with open(adsorption_csv, 'r') as f:
        reader = csv.DictReader(f)
        original_fieldnames = reader.fieldnames
        
        for row in reader:
            rows.append(row)
    
    print(f"Found {len(rows)} frameworks in {adsorption_csv}")
    
    # Add helium_accessible_volume_fraction as new column at the end
    new_fieldnames = list(original_fieldnames)
    new_fieldnames.insert(6, "helium_accessible_volume_fraction")
    # Add helium accessible volume data
    found_count = 0
    missing_count = 0
    
    print(f"\nReading helium accessible volume data from {helium_folder}/...")
    
    for row in rows:
        framework = row['framework']
        helium_volpo_file = os.path.join(helium_folder, f"{framework}.volpo")
        
        if os.path.exists(helium_volpo_file):
            try:
                helium_av = read_volpo_file(helium_volpo_file)
                row['helium_accessible_volume_fraction'] = helium_av
                found_count += 1
            except Exception as e:
                print(f"  Error reading {framework}: {e}")
                row['helium_accessible_volume_fraction'] = None
                missing_count += 1
        else:
            row['helium_accessible_volume_fraction'] = None
            missing_count += 1
    
    # Write updated CSV
    with open(output_csv, 'w', newline='') as f:
        writer = csv.DictWriter(f, fieldnames=new_fieldnames)
        writer.writeheader()
        writer.writerows(rows)
    
    print(f"\n{'='*60}")
    print(f"Created {output_csv}")
    print(f"  Frameworks with helium data: {found_count}")
    print(f"  Frameworks missing helium data: {missing_count}")
    print(f"{'='*60}")

if __name__ == "__main__":
    main()