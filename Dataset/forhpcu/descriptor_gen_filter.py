import os
import re

def read_largest_free_sphere(res_file):
    """Read the largest free sphere from .res file"""
    with open(res_file, "r") as f:
        text = f.read()
    
    # Split by whitespace and get the last 3 numbers
    numbers = text.strip().split()
    
    # Second-to-last value is the largest free sphere
    try:
        df = float(numbers[-2]) if len(numbers) >= 2 else None
    except (ValueError, IndexError):
        df = None
    
    return df

def main():
    thisfile = os.path.realpath(__file__)
    directoryplace = os.path.join(os.path.dirname(thisfile))
    os.chdir(directoryplace)

    networkloc = "zeo++/zeo++-0.3/network"
    cssr_folder = "cssr_files"
    desc_folder = "desc_files"
    block_folder = "block_files"
    scripts_folder = "descriptor_scripts"
    
    # Create output folders
    os.makedirs(block_folder, exist_ok=True)
    
    probe_radius = "1.9"
    
    # Get all cssr files
    cssr_files = [f for f in os.listdir(cssr_folder) if f.lower().endswith(".cssr")]
    
    print(f"Found {len(cssr_files)} CSSR files")
    print("Filtering frameworks based on largest free sphere > 3.8 Å...")
    
    passed_frameworks = []
    failed_frameworks = []
    missing_res = []
    
    for filename in cssr_files:
        framework = filename.replace(".cssr", "")
        res_file = os.path.join(desc_folder, f"{framework}.res")
        
        if not os.path.exists(res_file):
            missing_res.append(framework)
            continue
        
        try:
            lfs = read_largest_free_sphere(res_file)
            if lfs is None:
                failed_frameworks.append(framework)
                continue
            
            if lfs > 3.8:
                passed_frameworks.append(framework)
            else:
                failed_frameworks.append(framework)
        except Exception as e:
            print(f"  Error reading {framework}: {e}")
            failed_frameworks.append(framework)
    
    print(f"\nFiltering results:")
    print(f"  Passed (LFS > 3.8 Å): {len(passed_frameworks)}")
    print(f"  Failed (LFS ≤ 3.8 Å): {len(failed_frameworks)}")
    print(f"  Missing .res files: {len(missing_res)}")
    
    # Write failed frameworks to file
    failed_file = "failed_frameworks.txt"
    with open(failed_file, "w") as f:
        f.write("# Frameworks that failed filtering (LFS ≤ 3.8 Å)\n")
        f.write(f"# Total: {len(failed_frameworks)}\n")
        f.write("# Format: framework_name\n\n")
        for fw in sorted(failed_frameworks):
            f.write(f"{fw}\n")
    
    print(f"\nWrote {len(failed_frameworks)} failed frameworks to {failed_file}")
    
    if missing_res:
        print(f"\nWarning: {len(missing_res)} frameworks missing .res files!")
        print("Resubmit these jobs before continuing:")
        for fw in missing_res[:10]:  # Show first 10
            print(f"  sbatch {scripts_folder}/{fw}_res.sh")
        if len(missing_res) > 10:
            print(f"  ... and {len(missing_res)-10} more")
        return
    
    # Prioritize letter-named frameworks, then numeric
    def sort_key(fw):
        # Return (0, fw) for letter-named, (1, fw) for numeric
        return (0, fw) if fw[0].isalpha() else (1, fw)
    
    passed_frameworks_sorted = sorted(passed_frameworks, key=sort_key)
    
    # Take first 6000, archive the rest
    frameworks_to_process = passed_frameworks_sorted[:6000]
    frameworks_to_archive = passed_frameworks_sorted[6000:]
    
    print(f"\nPrioritization (first 6000 frameworks):")
    print(f"  Letter-named frameworks: {sum(1 for fw in frameworks_to_process if fw[0].isalpha())}")
    print(f"  Numeric-named frameworks: {sum(1 for fw in frameworks_to_process if fw[0].isdigit())}")
    
    if frameworks_to_archive:
        archive_file = "archived_frameworks.txt"
        with open(archive_file, "w") as f:
            f.write("# Frameworks that passed filtering but archived (beyond first 6000)\n")
            f.write(f"# Total: {len(frameworks_to_archive)}\n")
            f.write("# Format: framework_name\n\n")
            for fw in frameworks_to_archive:
                f.write(f"{fw}\n")
        
        print(f"\nArchived {len(frameworks_to_archive)} frameworks to {archive_file} (for later processing)")
    
    print(f"\nGenerating descriptor jobs for {len(frameworks_to_process)} frameworks...")
    
    # Create individual bash scripts for remaining descriptors
    for framework in frameworks_to_process:
        cssr_file = os.path.join(cssr_folder, f"{framework}.cssr")
        
        # Script for surface area and density
        sa_script = os.path.join(scripts_folder, f"{framework}_sa.sh")
        with open(sa_script, "w") as f:
            f.write(f"""#!/bin/bash
#SBATCH --job-name="{framework}_sa"
#SBATCH --partition=serial
#SBATCH --exclude=c171
#SBATCH --ntasks=1
#SBATCH --cpus-per-task=1
#SBATCH --mem-per-cpu=1G
#SBATCH --time=0-02:00:00
#SBATCH --output={scripts_folder}/{framework}_sa.out
#SBATCH --error={scripts_folder}/{framework}_sa.err

cd {directoryplace}
{networkloc} -ha -sa {probe_radius} {probe_radius} 2000 {cssr_file}
mv {cssr_folder}/{framework}.sa {desc_folder}/
""")
        os.chmod(sa_script, 0o755)
        
        # Script for void fraction
        vol_script = os.path.join(scripts_folder, f"{framework}_vol.sh")
        with open(vol_script, "w") as f:
            f.write(f"""#!/bin/bash
#SBATCH --job-name="{framework}_vol"
#SBATCH --partition=serial
#SBATCH --exclude=c171
#SBATCH --ntasks=1
#SBATCH --cpus-per-task=1
#SBATCH --mem-per-cpu=1G
#SBATCH --time=0-02:00:00
#SBATCH --output={scripts_folder}/{framework}_vol.out
#SBATCH --error={scripts_folder}/{framework}_vol.err

cd {directoryplace}
{networkloc} -ha -vol 0 0 50000 {cssr_file}
mv {cssr_folder}/{framework}.vol {desc_folder}/
""")
        os.chmod(vol_script, 0o755)
        
        # Script for accessible volume
        volpo_script = os.path.join(scripts_folder, f"{framework}_volpo.sh")
        with open(volpo_script, "w") as f:
            f.write(f"""#!/bin/bash
#SBATCH --job-name="{framework}_volpo"
#SBATCH --partition=serial
#SBATCH --exclude=c171
#SBATCH --ntasks=1
#SBATCH --cpus-per-task=1
#SBATCH --mem-per-cpu=1G
#SBATCH --time=0-02:00:00
#SBATCH --output={scripts_folder}/{framework}_volpo.out
#SBATCH --error={scripts_folder}/{framework}_volpo.err

cd {directoryplace}
{networkloc} -ha -volpo {probe_radius} {probe_radius} 50000 {cssr_file}
mv {cssr_folder}/{framework}.volpo {desc_folder}/
""")
        os.chmod(volpo_script, 0o755)
        
        # Script for pore size distribution
        psd_script = os.path.join(scripts_folder, f"{framework}_psd.sh")
        with open(psd_script, "w") as f:
            f.write(f"""#!/bin/bash
#SBATCH --job-name="{framework}_psd"
#SBATCH --partition=serial
#SBATCH --exclude=c171
#SBATCH --ntasks=1
#SBATCH --cpus-per-task=1
#SBATCH --mem-per-cpu=1G
#SBATCH --time=0-02:00:00
#SBATCH --output={scripts_folder}/{framework}_psd.out
#SBATCH --error={scripts_folder}/{framework}_psd.err

cd {directoryplace}
{networkloc} -ha -psd {probe_radius} {probe_radius} 50000 {cssr_file}
mv {cssr_folder}/{framework}.psd_histo {desc_folder}/
""")
        os.chmod(psd_script, 0o755)
        
        # Script for block pockets
        block_script = os.path.join(scripts_folder, f"{framework}_block.sh")
        with open(block_script, "w") as f:
            f.write(f"""#!/bin/bash
#SBATCH --job-name="{framework}_block"
#SBATCH --partition=serial
#SBATCH --exclude=c171
#SBATCH --ntasks=1
#SBATCH --cpus-per-task=1
#SBATCH --mem-per-cpu=1G
#SBATCH --time=0-02:00:00
#SBATCH --output={scripts_folder}/{framework}_block.out
#SBATCH --error={scripts_folder}/{framework}_block.err

cd {directoryplace}
{networkloc} -ha -block {probe_radius} 2000 {cssr_file}
mv {cssr_folder}/{framework}.block {block_folder}/
""")
        os.chmod(block_script, 0o755)
    
    # Create master submission script
    master_script = "submit_remaining_descriptors.sh"
    with open(master_script, "w") as f:
        f.write(f"""#!/bin/bash
# Master script to submit remaining descriptor jobs for filtered frameworks

echo "Submitting {len(frameworks_to_process)} frameworks x 5 descriptor types = {len(frameworks_to_process)*5} jobs"
echo "(Diameter calculations already complete)"
echo "(Processing first 6000 frameworks, prioritizing letter-named)"

""")
        for framework in frameworks_to_process:
            f.write(f"sbatch {scripts_folder}/{framework}_sa.sh\n")
            f.write(f"sbatch {scripts_folder}/{framework}_vol.sh\n")
            f.write(f"sbatch {scripts_folder}/{framework}_volpo.sh\n")
            f.write(f"sbatch {scripts_folder}/{framework}_psd.sh\n")
            f.write(f"sbatch {scripts_folder}/{framework}_block.sh\n")
        
        f.write(f'\necho "All remaining descriptor jobs submitted. Use squeue -u $USER to monitor progress."\n')
        f.write(f'echo "After completion, run descriptor_br.py to collect results into CSV"\n')
    
    os.chmod(master_script, 0o755)
    
    print(f"\nCreated {len(frameworks_to_process) * 5} job scripts in {scripts_folder}/")
    print(f"Run './{master_script}' to submit remaining descriptor jobs")
    print(f"\nAfter all jobs complete, run descriptor_br.py to collect results")

if __name__ == "__main__":
    main()