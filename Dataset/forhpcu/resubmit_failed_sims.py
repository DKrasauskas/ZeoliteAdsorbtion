import os
import re
import subprocess

def main():
    thisfile = os.path.realpath(__file__)
    directoryplace = os.path.dirname(thisfile)
    sims_folder = os.path.join(directoryplace, "simulation_files")
    bad_nodes_file = os.path.join(directoryplace, "bad_nodes.txt")
    
    if not os.path.exists(sims_folder):
        print(f"Error: {sims_folder} does not exist!")
        return
    
    # Confirmation prompt
    print("="*60)
    print("WARNING: This script should only be run when there are")
    print("NO pending jobs in the queue!")
    print("="*60)
    response = input("\nAre you sure there are no pending jobs? (yes/no): ")
    if response.lower() not in ['yes', 'y']:
        print("Aborted.")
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
    
    print(f"\nChecking {len(sim_folders)} simulation folders...\n")
    
    jobs_to_resubmit = []
    bad_nodes = set()
    
    # Load existing bad nodes
    if os.path.exists(bad_nodes_file):
        with open(bad_nodes_file, 'r') as f:
            for line in f:
                line = line.strip()
                if line and not line.startswith('#'):
                    bad_nodes.add(line)
    
    # Check each folder
    for folder in sim_folders:
        os.chdir(sims_folder)
        folder_path = os.path.join(sims_folder, folder)
        
        # Extract job name (remove _raspabucket suffix)
        job_name = folder.replace("_raspabucket", "")
        
        out_file = os.path.join(folder_path, f"{job_name}.out")
        err_file = os.path.join(folder_path, f"{job_name}.err")
        
        avx_failure = False
        cancelled = False
        failed_node = None
        
        # Check .out file for AVX failure
        if os.path.exists(out_file):
            try:
                with open(out_file, 'r') as f:
                    content = f.read()
                
                if "No suitable AVX instruction set found" in content:
                    avx_failure = True
                    
                    # Extract node name
                    node_match = re.search(r'on this node\s+(\S+)', content)
                    if not node_match:
                        node_match = re.search(r'node\s+(\S+)', content)
                    
                    if node_match:
                        failed_node = node_match.group(1).rstrip(',.')
                        bad_nodes.add(failed_node)
                        
            except Exception as e:
                pass
        
        # Check .err file for cancellation
        if os.path.exists(err_file):
            try:
                with open(err_file, 'r') as f:
                    content = f.read()
                
                # Look for cancellation message
                if "CANCELLED AT" in content or "JOB" in content and "CANCELLED" in content:
                    cancelled = True
                    
                    # Try to extract node from cancellation message
                    cancel_match = re.search(r'JOB\s+\d+\s+ON\s+(\S+)\s+CANCELLED', content)
                    if cancel_match:
                        failed_node = cancel_match.group(1)
                        # Don't automatically add cancelled nodes to bad_nodes
                        # unless they also had AVX failures
                        
            except Exception as e:
                pass
        
        # Add to resubmit list if AVX failure or cancelled
        if avx_failure or cancelled:
            reason = []
            if avx_failure:
                reason.append(f"AVX failure on {failed_node}" if failed_node else "AVX failure")
            if cancelled:
                reason.append("cancelled")
            
            jobs_to_resubmit.append(folder)
            print(f"✗ {job_name}: {', '.join(reason)}")
    
    if not jobs_to_resubmit:
        print("No failed or cancelled jobs found!")
        return
    
    print(f"\n{'='*60}")
    print(f"Found {len(jobs_to_resubmit)} jobs to resubmit")
    if bad_nodes:
        print(f"Bad nodes to exclude: {', '.join(sorted(bad_nodes))}")
    print(f"{'='*60}\n")
    
    # Update bad_nodes.txt
    with open(bad_nodes_file, 'w') as f:
        f.write("# Nodes without suitable AVX instruction set\n")
        f.write("# One node per line\n\n")
        for node in sorted(bad_nodes):
            f.write(f"{node}\n")
    
    print(f"Updated {bad_nodes_file} with {len(bad_nodes)} bad nodes")
    
    # Create exclude string
    exclude_string = ','.join(sorted(bad_nodes)) if bad_nodes else "c171"
    
    # Update all submit.sh files in jobs to resubmit
    print(f"\nUpdating submit.sh files with exclude list: {exclude_string}\n")
    
    updated_count = 0
    for folder in jobs_to_resubmit:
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
    
    print(f"Updated {updated_count} submit.sh files")
    
    # Resubmit all jobs
    print(f"\nResubmitting {len(jobs_to_resubmit)} jobs...\n")
    
    submitted = 0
    failed_submit = 0
    
    for folder in sorted(jobs_to_resubmit):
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
            job_name = folder.replace("_raspabucket", "")
            print(f"✓ {job_name}: Job {job_id}")
            submitted += 1
            
        except subprocess.CalledProcessError as e:
            print(f"✗ {folder}: Failed to resubmit")
            print(f"  Error: {e.stderr}")
            failed_submit += 1
        except Exception as e:
            print(f"✗ {folder}: Unexpected error - {e}")
            failed_submit += 1
    
    print(f"\n{'='*60}")
    print(f"Resubmission Summary:")
    print(f"  Jobs resubmitted: {submitted}")
    print(f"  Failed: {failed_submit}")
    print(f"  Excluded nodes: {exclude_string}")
    print(f"\nUse 'squeue -u $USER' to monitor your jobs")
    print(f"{'='*60}")

if __name__ == "__main__":
    main()