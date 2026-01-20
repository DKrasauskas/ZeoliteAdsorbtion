import os
import re
import csv

def read_sa_file(sa_file):
    """Read surface area file and extract ASA, and density"""
    with open(sa_file, "r") as f:
        text = f.read()
    
    match = re.search(r"(?<!N)ASA_m\^2/g:\s*([0-9.]+)", text)
    asa = float(match.group(1)) if match else None
    
    match = re.search(r"Density:\s*([0-9.]+)", text)
    density = float(match.group(1)) if match else None
    
    return (asa, density)

def read_vol_file(vol_file):
    """Read void fraction file"""
    with open(vol_file, "r") as f:
        text = f.read()
    
    match = re.search(r"(?<!N)AV_Volume_fraction:\s*([0-9.]+)", text)
    vf = float(match.group(1)) if match else None
    
    return vf

def read_volpo_file(volpo_file):
    """Read accessible volume file"""
    with open(volpo_file, "r") as f:
        text = f.read()
    
    match = re.search(r"POAV_Volume_fraction:\s*([0-9.]+)", text)
    av = float(match.group(1)) if match else None
    
    return av

def read_res_file(res_file):
    """Read diameter file"""
    with open(res_file, "r") as f:
        text = f.read()
    
    # Split by whitespace and get the last 3 numbers (the diameter values)
    numbers = text.strip().split()
    
    # Last 3 values are: largest_included, largest_free, largest_included_on_path
    try:
        di = float(numbers[-3]) if len(numbers) >= 3 else None
        df = float(numbers[-2]) if len(numbers) >= 2 else None
        diondf = float(numbers[-1]) if len(numbers) >= 1 else None
    except (ValueError, IndexError):
        di, df, diondf = None, None, None
    
    return (di, df, diondf)

def read_psd_file(psd_file):
    """Read pore size distribution file"""
    size = []
    freq = []
    
    with open(psd_file, "r") as f:
        for line in f:
            if line[0].isdigit():
                l = line.strip().split()
                size.append(float(l[0]))
                freq.append(int(l[1]))
    
    if not freq:
        return (None, None)
    
    maxfreq = max(freq)
    maxfreqi = freq.index(maxfreq)
    dps = size[maxfreqi]
    
    # Pore size standard deviation
    n = sum(freq)
    if n == 0:
        return (dps, None)
    
    s = sum(val * freq[i] for i, val in enumerate(size))
    avg = s / n
    
    ses = sum(freq[i] * (val - avg)**2 for i, val in enumerate(size))
    pssd = (ses / (n - 1))**0.5 if n > 1 else 0
    
    return (dps, pssd)

def main():
    thisfile = os.path.realpath(__file__)
    directoryplace = os.path.join(os.path.dirname(thisfile))
    os.chdir(directoryplace)

    cssr_folder = "cssr_files"
    desc_folder = "desc_files"
    desc_csv = "framework_descriptors.csv"
    
    header = [
        'framework',
        'ASA_m2_g',
        'density_g_cm3',
        'void_fraction',
        'accessible_volume_fraction',
        'largest_included_sphere_A',
        'largest_free_sphere_A',
        'largest_included_on_path_A',
        'dominant_pore_size_A',
        'pore_size_std_dev_A'
    ]

    results = []
    
    # Get all frameworks
    cssr_files = [f for f in os.listdir(cssr_folder) if f.lower().endswith(".cssr")]
    frameworks = [f.replace(".cssr", "") for f in cssr_files]
    
    print(f"Reading descriptor files for {len(frameworks)} frameworks...")
    
    missing_files = []
    skipped_failed = 0
    
    for framework in frameworks:
        # First check if framework passed filtering by reading .res file
        res_file = os.path.join(desc_folder, f"{framework}.res")
        if not os.path.exists(res_file):
            missing_files.append(f"{framework}.res")
            continue
        
        # Read largest free sphere to check filtering
        try:
            di, df, diondf = read_res_file(res_file)
            if df is None or df <= 3.8:
                # Framework failed filtering, skip it
                skipped_failed += 1
                continue
        except Exception as e:
            print(f"  Error reading {framework}.res: {e}")
            continue
        
        print(f"Processing {framework}")
        row = {'framework': framework}
        
        try:
            # Read surface area and density
            sa_file = os.path.join(desc_folder, f"{framework}.sa")
            if os.path.exists(sa_file):
                asa, density = read_sa_file(sa_file)
                row['ASA_m2_g'] = asa
                row['density_g_cm3'] = density
            else:
                missing_files.append(f"{framework}.sa")
                row['ASA_m2_g'] = None
                row['density_g_cm3'] = None
            
            # Read void fraction
            vol_file = os.path.join(desc_folder, f"{framework}.vol")
            if os.path.exists(vol_file):
                row['void_fraction'] = read_vol_file(vol_file)
            else:
                missing_files.append(f"{framework}.vol")
                row['void_fraction'] = None
            
            # Read accessible volume
            volpo_file = os.path.join(desc_folder, f"{framework}.volpo")
            if os.path.exists(volpo_file):
                row['accessible_volume_fraction'] = read_volpo_file(volpo_file)
            else:
                missing_files.append(f"{framework}.volpo")
                row['accessible_volume_fraction'] = None
            
            # Diameters already read from .res file
            row['largest_included_sphere_A'] = di
            row['largest_free_sphere_A'] = df
            row['largest_included_on_path_A'] = diondf
            
            # Read pore size distribution
            psd_file = os.path.join(desc_folder, f"{framework}.psd_histo")
            if os.path.exists(psd_file):
                dps, pssd = read_psd_file(psd_file)
                row['dominant_pore_size_A'] = dps
                row['pore_size_std_dev_A'] = pssd
            else:
                missing_files.append(f"{framework}.psd_histo")
                row['dominant_pore_size_A'] = None
                row['pore_size_std_dev_A'] = None
            
            results.append(row)
            
        except Exception as e:
            print(f"  Error processing {framework}: {e}")
            continue
    
    # Write CSV
    with open(desc_csv, "w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=header)
        writer.writeheader()
        writer.writerows(results)
    
    print(f"\n{'='*60}")
    print(f"Created {desc_csv} with {len(results)} frameworks")
    print(f"Skipped {skipped_failed} frameworks that failed filtering (LFS ≤ 3.8 Å)")
    if missing_files:
        print(f"Warning: {len(missing_files)} descriptor files were missing")
        print(f"Check descriptor_scripts/ for failed jobs")
    print(f"{'='*60}")

if __name__ == "__main__":
    main()