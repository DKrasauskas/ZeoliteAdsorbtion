import os
import re
import csv

def main():
    thisfile = os.path.realpath(__file__)
    directoryplace = os.path.join(os.path.dirname(thisfile))
    os.chdir(directoryplace)

    networkloc = "zeo++/zeo++-0.3/network"
    cssr_folder = "cssr_files"
    helium_folder = "helium_desc_files"
    scripts_folder = "descriptor_scripts"
    adsorption_csv = "adsorption_results.csv"
    
    # Check if adsorption results file exists
    if not os.path.exists(adsorption_csv):
        print(f"Error: {adsorption_csv} not found!")
        return
    
    # Create output folder for helium probe results
    os.makedirs(helium_folder, exist_ok=True)
    
    helium_probe_radius = "1.3"
    
    # Read frameworks from adsorption_results.csv
    frameworks_in_results = set()
    with open(adsorption_csv, 'r') as f:
        reader = csv.DictReader(f)
        for row in reader:
            # Assuming the CSV has a 'framework' column
            if 'framework' in row:
                frameworks_in_results.add(row['framework'])
    
    print(f"Found {len(frameworks_in_results)} frameworks in {adsorption_csv}")
    
    if not frameworks_in_results:
        print("No frameworks found in adsorption results CSV!")
        return
    
    frameworks = list(frameworks_in_results)
    
    print(f"Generating helium probe accessible volume jobs for {len(frameworks)} frameworks...\n")
    
    # Create individual bash scripts for helium probe accessible volume
    for framework in frameworks:
        cssr_file = os.path.join(cssr_folder, f"{framework}.cssr")
        
        if not os.path.exists(cssr_file):
            print(f"  Warning: {framework}.cssr not found, skipping")
            continue
        
        # Script for accessible volume with helium probe
        volpo_he_script = os.path.join(scripts_folder, f"{framework}_volpo_he.sh")
        with open(volpo_he_script, "w") as f:
            f.write(f"""#!/bin/bash
#SBATCH --job-name="{framework}_volpo_he"
#SBATCH --partition=serial
#SBATCH --exclude=c171
#SBATCH --ntasks=1
#SBATCH --cpus-per-task=1
#SBATCH --mem-per-cpu=1G
#SBATCH --time=0-02:00:00
#SBATCH --output={scripts_folder}/{framework}_volpo_he.out
#SBATCH --error={scripts_folder}/{framework}_volpo_he.err

cd {directoryplace}
{networkloc} -ha -volpo {helium_probe_radius} {helium_probe_radius} 50000 {cssr_file}
mv {cssr_folder}/{framework}.volpo {helium_folder}/
""")
        os.chmod(volpo_he_script, 0o755)
    
    # Create master submission script
    master_script = "submit_helium_descriptors.sh"
    with open(master_script, "w") as f:
        f.write(f"""#!/bin/bash
# Master script to submit helium probe accessible volume jobs

echo "Submitting {len(frameworks)} helium probe accessible volume jobs"
echo "Using probe radius: {helium_probe_radius} Å (helium)"

""")
        for framework in frameworks:
            f.write(f"sbatch {scripts_folder}/{framework}_volpo_he.sh\n")
        
        f.write(f'\necho "All helium probe jobs submitted. Use squeue -u $USER to monitor progress."\n')
        f.write(f'echo "Results will be saved to {helium_folder}/"\n')
    
    os.chmod(master_script, 0o755)
    
    print(f"Created {len(frameworks)} job scripts in {scripts_folder}/")
    print(f"Run './{master_script}' to submit helium probe accessible volume jobs")
    print(f"\nResults will be saved to {helium_folder}/")

if __name__ == "__main__":
    main()