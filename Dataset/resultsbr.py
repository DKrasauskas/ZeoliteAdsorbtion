# byakuren

import os
import re
import csv
from pathlib import Path

def extract_adsorption(output_file):
    """Extract adsorption value from RASPA output file."""
    pattern = re.compile(
        r"Abs\. loading average\s+([+-]?\d+\.\d+e[+-]?\d+)\s*\+/-\s*([+-]?\d+\.\d+e[+-]?\d+)\s*\[mol/kg-framework\]"
    )
    
    seen_final = False
    in_loadings = False
    
    with open(output_file, "r") as f:
        for line in f:
            if "Simulation finished!" in line:
                seen_final = True
                in_loadings = False
                continue
            
            if not seen_final:
                continue
            
            if line.strip() == "Loadings":
                in_loadings = True
                continue
            
            if in_loadings:
                m = pattern.search(line)
                if m:
                    value, error = m.groups()
                    return float(value), float(error)
    
    return None, None

def parse_simulation_folder(folder_name):
    """
    Parse folder name to extract framework and pressure.
    Expected format: FRAMEWORK_PRESSURE_raspabucket
    Example: MOR_1e8_raspabucket -> ('MOR', '1e8')
    """
    parts = folder_name.split('_')
    if len(parts) >= 2:
        framework = parts[0]
        pressure = parts[1]
        return framework, pressure
    return None, None

def main():
    # Get paths
    thisfile = os.path.realpath(__file__)
    dataset_dir = os.path.dirname(thisfile)
    os.chdir(dataset_dir)
    
    simulation_dir = "simulation_files_archaic"
    descriptor_csv = "framework_descriptors.csv"
    output_csv = "adsorption_results.csv"
    
    # Load descriptors
    descriptors = {}
    descriptor_headers = []
    
    if os.path.exists(descriptor_csv):
        with open(descriptor_csv, 'r') as f:
            reader = csv.DictReader(f)
            descriptor_headers = reader.fieldnames
            for row in reader:
                framework = row['framework']
                descriptors[framework] = row
        print(f"Loaded descriptors for {len(descriptors)} frameworks")
    else:
        print(f"Warning: {descriptor_csv} not found!")
        print("Run descriptor.py first to generate framework descriptors")
        return
    
    # Scan simulation folders
    results = []
    
    if not os.path.exists(simulation_dir):
        print(f"Error: {simulation_dir} directory not found!")
        return
    
    for folder_name in os.listdir(simulation_dir):
        folder_path = os.path.join(simulation_dir, folder_name)
        
        if not os.path.isdir(folder_path):
            continue
        
        # Parse folder name
        framework, pressure = parse_simulation_folder(folder_name)
        
        if framework is None or pressure is None:
            print(f"Skipping {folder_name} (couldn't parse name)")
            continue
        
        # Look for output file
        output_file = None
        output_folder = os.path.join(folder_path, "output")
        
        if os.path.exists(output_folder):
            for filename in os.listdir(output_folder):
                if filename.startswith("output_") and filename.endswith(".s0.txt"):
                    output_file = os.path.join(output_folder, filename)
                    break
        
        if output_file is None:
            print(f"Skipping {folder_name} (no output file found)")
            continue
        
        # Extract adsorption
        adsorption, error = extract_adsorption(output_file)
        
        if adsorption is None:
            print(f"Skipping {folder_name} (couldn't extract adsorption)")
            continue
        
        # Build result row
        row = {
            'framework': framework,
            'pressure_Pa': pressure
        }
        
        # Add descriptors (with blanks if not found)
        if framework in descriptors:
            for key in descriptor_headers:
                if key != 'framework':  # Don't duplicate framework column
                    row[key] = descriptors[framework].get(key, '')
        else:
            print(f"  Warning: No descriptors for {framework}, using blanks")
            for key in descriptor_headers:
                if key != 'framework':
                    row[key] = ''  # Empty string for missing descriptors
        
        # Add adsorption at the end
        row['adsorption_mol_kg'] = adsorption
        row['adsorption_error_mol_kg'] = error
        
        results.append(row)
        print(f"✓ Processed {framework} at {pressure} Pa: {adsorption:.4f} mol/kg")
    
    # Write results to CSV
    if results:
        # Define column order - adsorption columns at the end
        header = ['framework', 'pressure_Pa']
        
        # Add all descriptor columns
        if descriptor_headers:
            header.extend([h for h in descriptor_headers if h != 'framework'])
        
        # Add adsorption columns at the end
        header.extend(['adsorption_mol_kg', 'adsorption_error_mol_kg'])
        
        with open(output_csv, 'w', newline='') as f:
            writer = csv.DictWriter(f, fieldnames=header, extrasaction='ignore')
            writer.writeheader()
            writer.writerows(results)
        
        print(f"\n{'='*60}")
        print(f"Created {output_csv} with {len(results)} simulation results")
        print(f"{'='*60}")
    else:
        print("\nNo results found!")

if __name__ == "__main__":
    main()
