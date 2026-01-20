import os
import re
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
    
    print(f"Checking {len(sim_folders)} simulation folders for AVX failures...\n")
    
    failed_jobs = []
    bad_nodes = set()
    already_fixed = []
    
    # Check each folder for AVX failures
    for folder in sim_folders:
        os.chdir(sims_folder)
        folder_path = os.path.join(sims_folder, folder)
        
        # Look for .out files
        out_files = [f for f in os.listdir(folder_path) if f.endswith('.out')]
        
        for out_file in out_files:
            out_path = os.path.join(folder_path, out_file)
            
            try:
                with open(out_path, 'r') as f:
                    content = f.read()
                
                # Check for AVX failure message
                if "No suitable AVX instruction set found" in content:
                    # Extract node name (format: SLURMD_NODENAME or similar)
                    node_match = re.search(r'node\s+(\S+)', content)
                    if not node_match:
                        # Try alternative pattern
                        node_match = re.search(r'on this node\s+(\S+)', content)
                    
                    if node_match:
                        node_name = node_match.group(1).rstrip(',.')
                        
                        # Check if this node is already in the exclude list for this folder
                        submit_script = os.path.join(folder_path, "submit.sh")
                        current_folder_excludes = []
                        
                        if os.path.exists(submit_script):
                            with open(submit_script, 'r') as sf:
                                for line in sf:
                                    if '#SBATCH --exclude=' in line:
                                        exclude_match = re.search(r'#SBATCH --exclude=(.+)', line)
                                        if exclude_match:
                                            current_folder_excludes = [n.strip() for n in exclude_match.group(1).split(',')]
                                        break
                        
                        # Failsafe: if node is already excluded, skip this job (it's been fixed and is running)
                        if node_name in current_folder_excludes:
                            already_fixed.append(folder)
                            print(f"⊘ {folder}: AVX failure on {node_name} (already excluded - likely running)")
                        else:
                            failed_jobs.append(folder)
                            bad_nodes.add(node_name)
                            print(f"✗ {folder}: AVX failure on node {node_name}")
                    else:
                        failed_jobs.append(folder)
                        print(f"✗ {folder}: AVX failure (node not identified)")
                    
                    break  # Only need to find one failure per folder
                    
            except Exception as e:
                continue
    
    if not failed_jobs:
        if already_fixed:
            print(f"\n{'='*60}")
            print(f"No new AVX failures to fix!")
            print(f"Found {len(already_fixed)} jobs already fixed (currently running/completed)")
            print(f"{'='*60}")
        else:
            print("No AVX failures found!")
        return
    
    print(f"\n{'='*60}")
    print(f"Found {len(failed_jobs)} failed jobs to fix")
    if already_fixed:
        print(f"Found {len(already_fixed)} jobs already fixed (skipped)")
    print(f"Bad nodes identified: {', '.join(sorted(bad_nodes))}")
    print(f"{'='*60}\n")
    
    # Save bad nodes to file
    bad_nodes_file = os.path.join(directoryplace, "bad_nodes.txt")
    
    # Read existing bad nodes if file exists
    all_bad_nodes = set()
    if os.path.exists(bad_nodes_file):
        with open(bad_nodes_file, 'r') as f:
            for line in f:
                line = line.strip()
                if line and not line.startswith('#'):
                    all_bad_nodes.add(line)
    
    # Add newly discovered bad nodes
    all_bad_nodes.update(bad_nodes)
    
    # Write all bad nodes back to file
    with open(bad_nodes_file, 'w') as f:
        f.write("# Nodes without suitable AVX instruction set\n")
        f.write("# One node per line\n\n")
        for node in sorted(all_bad_nodes):
            f.write(f"{node}\n")
    
    print(f"Saved {len(all_bad_nodes)} total bad nodes to {bad_nodes_file}")
    
    # Read current excludes from an existing submit.sh file
    current_excludes = []
    sample_folder = failed_jobs[0] if failed_jobs else (sim_folders[0] if sim_folders else None)
    
    if sample_folder:
        sample_submit = os.path.join(sims_folder, sample_folder, "submit.sh")
        if os.path.exists(sample_submit):
            with open(sample_submit, 'r') as f:
                for line in f:
                    if '#SBATCH --exclude=' in line:
                        exclude_match = re.search(r'#SBATCH --exclude=(.+)', line)
                        if exclude_match:
                            current_excludes = [n.strip() for n in exclude_match.group(1).split(',')]
                        break
    
    # Merge with all bad nodes
    all_excludes = set(current_excludes)
    all_excludes.update(all_bad_nodes)
    exclude_string = ','.join(sorted(all_excludes))
    
    print(f"Updating submit.sh files with exclude list: {exclude_string}\n")
    
    updated_count = 0
    for folder in failed_jobs:
        os.chdir(sims_folder)
        folder_path = os.path.join(sims_folder, folder)
        submit_script = os.path.join(folder_path, "submit.sh")
        
        if not os.path.exists(submit_script):
            print(f"  Warning: {folder} has no submit.sh")
            continue
        
        # Read the submit script
        with open(submit_script, 'r') as f:
            script_content = f.read()
        
        # Update the exclude line
        updated_content = re.sub(
            r'#SBATCH --exclude=.*',
            f'#SBATCH --exclude={exclude_string}',
            script_content
        )
        
        # Write back
        with open(submit_script, 'w') as f:
            f.write(updated_content)
        
        updated_count += 1
    
    print(f"Updated {updated_count} submit.sh files\n")
    
    # Resubmit failed jobs
    print("Resubmitting failed jobs...\n")
    
    submitted = 0
    failed = 0
    
    for folder in sorted(failed_jobs):
        os.chdir(sims_folder)
        folder_path = os.path.join(sims_folder, folder)
        submit_script = os.path.join(folder_path, "submit.sh")
        
        if not os.path.exists(submit_script):
            continue
        
        os.chdir(folder_path)
        
        try:
            result = subprocess.run(
                ["sbatch", "submit.sh"],
                capture_output=True,
                text=True,
                check=True
            )
            
            job_id = result.stdout.strip().split()[-1]
            print(f"✓ {folder}: Job {job_id}")
            submitted += 1
            
        except subprocess.CalledProcessError as e:
            print(f"✗ {folder}: Failed to resubmit")
            print(f"  Error: {e.stderr}")
            failed += 1
        except Exception as e:
            print(f"✗ {folder}: Unexpected error - {e}")
            failed += 1
    
    print(f"\n{'='*60}")
    print(f"Resubmission Summary:")
    print(f"  Jobs resubmitted: {submitted}")
    print(f"  Failed: {failed}")
    print(f"  Excluded nodes: {exclude_string}")
    print(f"\nUse 'squeue -u $USER' to monitor your jobs")
    print(f"{'='*60}")

if __name__ == "__main__":
    main()