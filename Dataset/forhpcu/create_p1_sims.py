import os
import shutil
import json
import re

def main():
    thisfile = os.path.realpath(__file__)
    directoryplace = os.path.join(os.path.dirname(thisfile))
    os.chdir(directoryplace)
    
    sims_folder = "simulation_files"
    sims_p1_folder = "simulation_files_p1"
    p1_folder = "p1_files"
    
    if not os.path.exists(sims_folder):
        print(f"Error: {sims_folder} not found!")
        return
    
    if not os.path.exists(p1_folder):
        print(f"Error: {p1_folder} not found! Run ciftop1.py first.")
        return
    
    os.makedirs(sims_p1_folder, exist_ok=True)
    
    # Find all 1e15 simulation folders
    folders_1e15 = []
    for foldername in os.listdir(sims_folder):
        if foldername.endswith("_1e15_raspabucket"):
            folders_1e15.append(foldername)
    
    print(f"Found {len(folders_1e15)} folders with 1e15 pressure")
    print(f"Creating P1 versions in {sims_p1_folder}/...\n")
    
    created_count = 0
    failed_count = 0
    
    for folder in sorted(folders_1e15):
        # Extract framework name (e.g., "MFI_1e15_raspabucket" -> "MFI")
        framework = folder.replace("_raspabucket", "").replace("_1e15", "")
        framework_p1 = f"{framework}_p1"
        
        print(f"Processing {framework}...")
        
        # Check if P1 CIF exists
        p1_cif_source = os.path.join(p1_folder, f"{framework}_p1.cif")
        if not os.path.exists(p1_cif_source):
            print(f"  ✗ P1 CIF not found: {framework}_p1.cif")
            failed_count += 1
            continue
        
        # Create new folder name
        new_folder = f"{framework_p1}_1e15_raspabucket"
        new_folder_path = os.path.join(sims_p1_folder, new_folder)
        
        if os.path.exists(new_folder_path):
            print(f"  Folder already exists, skipping...")
            continue
        
        os.makedirs(new_folder_path, exist_ok=True)
        
        # Source folder
        source_folder = os.path.join(sims_folder, folder)
        
        # Copy files from original 1e15 folder
        files_to_copy = ["force_field.json", "methane.json", "submit.sh"]
        
        for filename in files_to_copy:
            source_file = os.path.join(source_folder, filename)
            dest_file = os.path.join(new_folder_path, filename)
            
            if os.path.exists(source_file):
                shutil.copy2(source_file, dest_file)
            else:
                print(f"  Warning: {filename} not found in source folder")
        
        # Copy and modify simulation.json
        sim_json_source = os.path.join(source_folder, "simulation.json")
        sim_json_dest = os.path.join(new_folder_path, "simulation.json")
        
        if os.path.exists(sim_json_source):
            with open(sim_json_source, 'r') as f:
                sim_data = json.load(f)
            
            # Modify framework name to use P1 version
            if "Systems" in sim_data and len(sim_data["Systems"]) > 0:
                sim_data["Systems"][0]["Name"] = framework_p1
            
            with open(sim_json_dest, 'w') as f:
                json.dump(sim_data, f, indent=2)
        else:
            print(f"  Warning: simulation.json not found in source folder")
        
        # Copy P1 CIF file
        p1_cif_dest = os.path.join(new_folder_path, f"{framework_p1}.cif")
        shutil.copy2(p1_cif_source, p1_cif_dest)
        
        # Update submit.sh to use correct job name
        submit_script = os.path.join(new_folder_path, "submit.sh")
        if os.path.exists(submit_script):
            with open(submit_script, 'r') as f:
                script_content = f.read()
            
            # Update job name
            script_content = re.sub(
                r'#SBATCH --job-name="[^"]*"',
                f'#SBATCH --job-name="{framework_p1}_1e15"',
                script_content
            )
            
            # Update output/error file names
            script_content = re.sub(
                r'#SBATCH --output=.*',
                f'#SBATCH --output={framework_p1}_1e15.out',
                script_content
            )
            script_content = re.sub(
                r'#SBATCH --error=.*',
                f'#SBATCH --error={framework_p1}_1e15.err',
                script_content
            )
            
            with open(submit_script, 'w') as f:
                f.write(script_content)
            
            os.chmod(submit_script, 0o755)
        
        created_count += 1
        print(f"  ✓ Created {new_folder}")
    
    print(f"\n{'='*60}")
    print(f"P1 Simulation Creation Summary:")
    print(f"  Successfully created: {created_count}")
    print(f"  Failed: {failed_count}")
    print(f"\nP1 simulation folders in: {sims_p1_folder}/")
    print(f"Use generate_submit_simulations.py or similar to submit")
    print(f"{'='*60}")

if __name__ == "__main__":
    main()