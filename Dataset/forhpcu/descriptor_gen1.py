import os

def main():
    thisfile = os.path.realpath(__file__)
    directoryplace = os.path.join(os.path.dirname(thisfile))
    os.chdir(directoryplace)

    networkloc = "zeo++/zeo++-0.3/network"
    cssr_folder = "cssr_files"
    desc_folder = "desc_files"
    scripts_folder = "descriptor_scripts"
    
    # Create output folders
    os.makedirs(desc_folder, exist_ok=True)
    os.makedirs(scripts_folder, exist_ok=True)
    
    # Get all cssr files
    cssr_files = [f for f in os.listdir(cssr_folder) if f.lower().endswith(".cssr")]
    
    print(f"Found {len(cssr_files)} CSSR files")
    print("Generating SLURM scripts for diameter calculations (filtering step)...")
    
    # Create individual bash scripts for diameter calculation only
    for filename in cssr_files:
        cssr_file = os.path.join(cssr_folder, filename)
        framework = filename.replace(".cssr", "")
        
        # Script for diameters (for filtering)
        res_script = os.path.join(scripts_folder, f"{framework}_res.sh")
        with open(res_script, "w") as f:
            f.write(f"""#!/bin/bash
#SBATCH --job-name="{framework}_res"
#SBATCH --partition=serial
#SBATCH --exclude=c171
#SBATCH --ntasks=1
#SBATCH --cpus-per-task=1
#SBATCH --mem-per-cpu=1G
#SBATCH --time=0-02:00:00
#SBATCH --output={scripts_folder}/{framework}_res.out
#SBATCH --error={scripts_folder}/{framework}_res.err

cd {directoryplace}
{networkloc} -ha -res {cssr_file}
mv {cssr_folder}/{framework}.res {desc_folder}/
""")
        os.chmod(res_script, 0o755)
    
    # Create master submission script
    master_script = "submit_diameter_calculations.sh"
    with open(master_script, "w") as f:
        f.write(f"""#!/bin/bash
# Master script to submit all diameter calculation jobs (for filtering)

echo "Submitting {len(cssr_files)} diameter calculation jobs"

""")
        for filename in cssr_files:
            framework = filename.replace(".cssr", "")
            f.write(f"sbatch {scripts_folder}/{framework}_res.sh\n")
        
        f.write(f'\necho "All diameter jobs submitted. Use squeue -u $USER to monitor progress."\n')
        f.write(f'echo "After completion, run descriptor_gen_filter.py to filter and generate remaining descriptor jobs"\n')
    
    os.chmod(master_script, 0o755)
    
    print(f"Created {len(cssr_files)} diameter job scripts in {scripts_folder}/")
    print(f"Run './{master_script}' to submit all diameter calculation jobs")
    print(f"\nAfter all jobs complete, run descriptor_gen_filter.py")

if __name__ == "__main__":
    main()