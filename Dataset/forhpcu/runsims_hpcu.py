import os
import subprocess

def main():
    thisfile = os.path.realpath(__file__)
    directoryplace = os.path.dirname(thisfile)
    sims_folder = os.path.join(directoryplace, "simulation_files")
    
    if not os.path.exists(sims_folder):
        print(f"Error: {sims_folder} does not exist!")
        return
    
    os.chdir(sims_folder)

    # Find all simulation folders
    sim_folders = []
    for filename in os.listdir(sims_folder):
        if os.path.isdir(filename) and filename.endswith("_raspabucket"):
            sim_folders.append(filename)
    
    if not sim_folders:
        print("No simulation folders found!")
        return
    
    print(f"Found {len(sim_folders)} simulation folders")
    print("Submitting jobs to SLURM...\n")
    
    submitted = 0
    skipped = 0
    failed = 0
    
    for folder in sorted(sim_folders):
        os.chdir(sim_folders)
        submit_script = os.path.join(folder, "submit.sh")
        
        if not os.path.exists(submit_script):
            print(f"✗ {folder}: No submit.sh found")
            skipped += 1
            continue

        if os.path.exists(os.path.join(folder, "output")):
            print(f"{folder} output exists, check error files")
            skipped += 1
            continue

        # Change to the folder before submitting
        folder_path = os.path.join(sims_folder, folder)
        os.chdir(folder_path)

        try:
            # Submit the job
            result = subprocess.run(
                ["sbatch", "submit.sh"],
                capture_output=True,
                text=True,
                check=True
            )
            
            # Extract job ID from output (typically "Submitted batch job 12345")
            job_id = result.stdout.strip().split()[-1]
            print(f"✓ {folder}: Job {job_id}")
            submitted += 1
            
        except subprocess.CalledProcessError as e:
            print(f"✗ {folder}: Failed to submit")
            print(f"  Error: {e.stderr}")
            failed += 1
        except Exception as e:
            print(f"✗ {folder}: Unexpected error - {e}")
            failed += 1
    
    print(f"\n{'='*60}")
    print(f"Submission Summary:")
    print(f"  Total folders: {len(sim_folders)}")
    print(f"  Successfully submitted: {submitted}")
    print(f"  Skipped (no submit.sh): {skipped}")
    print(f"  Failed: {failed}")
    print(f"\nUse 'squeue -u $USER' to monitor your jobs")
    print(f"Use 'squeue -u $USER | wc -l' to count running/pending jobs")
    print(f"{'='*60}")

if __name__ == "__main__":
    main()