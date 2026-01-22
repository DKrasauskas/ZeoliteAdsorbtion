import os
import re
import json
import copy
import shutil
import math

def read_blockpockets(framework):
    """Read block pockets from pre-generated .block file"""
    block_folder = "block_files"
    blockfile = os.path.join(block_folder, f"{framework}.block")
    
    if not os.path.exists(blockfile):
        print(f"  Warning: Block file not found for {framework}")
        return None
    
    with open(blockfile, "r") as f:
        if int(f.readline().strip()) == 0:
            return None
        else:
            blocks = []
            for line in f:
                l = line.strip().split()
                blocks.append([float(val) for val in l])
    
    return blocks

def writefile(input_data, output):
    """Write JSON file"""
    with open(output, "w") as f:
        json.dump(input_data, f, indent=2)

def write_submit_script(output_folder, framework, pressure):
    """Write SLURM submit script for this simulation"""
    submit_script = os.path.join(output_folder, "submit.sh")
    
    with open(submit_script, "w") as f:
        f.write(f"""#!/bin/bash
 
#SBATCH --job-name="{framework}_{pressure}"
#SBATCH --partition=serial
#SBATCH --exclude=c171
#SBATCH --ntasks=1
#SBATCH --cpus-per-task=1
#SBATCH --mem-per-cpu=2G
#SBATCH --time=5-00:00:00
#SBATCH --output={framework}_{pressure}.out
#SBATCH --error={framework}_{pressure}.err
 
START_TIME=$(date +%s)

# Check hardware capabilities manually to select appropriate executable
if lscpu | grep -q "avx512"; then
    echo "AVX512 is available"
    EXECUTABLE="raspa3"
# else check avx2
elif lscpu | grep -q "avx2"; then
    echo "AVX2 is available"
    EXECUTABLE="raspa3"
else
    echo "No suitable AVX instruction set found on this node $SLURMD_NODENAME, exiting."
    exit 1
fi
 
$EXECUTABLE simulation.json
 
END_TIME=$(date +%s)
ELAPSED_TIME=$((END_TIME - START_TIME))
ELAPSED_MINUTES=$(echo "scale=2; $ELAPSED_TIME / 60" | bc)
 
echo "Job ended at $(date)"
echo "Elapsed time: $ELAPSED_MINUTES minutes"
""")
    
    os.chmod(submit_script, 0o755)

input_data_template = {
    "SimulationType": "MonteCarlo",
    "NumberOfCycles": 50000,
    "NumberOfInitializationCycles": 5000,
    "PrintEvery": 1000,

    "Systems": [
        {
            "Type": "Framework",
            "Name": "NameOfFramework",
            "NumberOfUnitCells": [2, 2, 2],
            "ExternalTemperature": 300.0,
            "ExternalPressure": 1e11,
            "ChargeMethod": "None"
        }
    ],

    "Components": [
        {
            "Name": "methane",
            "FugacityCoefficient": 1.0,
            "IdealGasRosenbluthWeight": 1.0,
            "TranslationProbability": 0.5,
            "ReinsertionProbability": 0.5,
            "SwapProbability": 1.0,
            "WidomProbability": 1.0,
            "CreateNumberofMolecules": 0
        }
    ]
}

force_field_template = {
    "PseudoAtoms" :
    [
        {
            "name" : "O",
            "framework" : True,
            "print_to_output" : True,
            "element" : "O",
            "print_as" : "O",
            "mass" : 15.9994,
            "charge" : -1.025,
            "source" : "P. Bai, M. Tsapatsis, J. I. Siepmann, J. Phys. Chem. C 2013, 117, 24375-24387"
        },
        {
            "name" : "Si",
            "framework" : True,
            "print_to_output" : True,
            "element" : "Si",
            "print_as" : "Si",
            "mass" : 28.0855,
            "charge" :  2.05,
            "source" : "P. Bai, M. Tsapatsis, J. I. Siepmann, J. Phys. Chem. C 2013, 117, 24375-24387"
        },
        {
            "name" : "CH4",
            "framework" : False,
            "print_to_output" : True,
            "element" : "C",
            "print_as" : "C",
            "mass" : 16.04246,
            "charge" :  0.0,
            "source" : "M. G. Martin et al., J. Chem. Phys. 2001, 114, 7174-7181"
        }
    ],
    "SelfInteractions" : 
    [
        {
            "name" : "O",
            "type" : "lennard-jones",    
            "parameters" : [53.0, 3.30],
            "source" : "P. Bai, M. Tsapatsis, J. I. Siepmann, J. Phys. Chem. C 2013, 117, 24375-24387"
        },
        {
            "name" : "Si",
            "type" : "lennard-jones",    
            "parameters" : [22.0, 2.30],
            "source" : "P. Bai, M. Tsapatsis, J. I. Siepmann, J. Phys. Chem. C 2013, 117, 24375-24387"
        },
        {
            "name" : "CH4",
            "type" : "lennard-jones",    
            "parameters" : [158.5, 3.72],
            "source" : "M. G. Martin et al., J. Chem. Phys. 2001, 114, 7174-7181."
        }
    ],
    "MixingRule" : "Lorentz-Berthelot",
    "TruncationMethod" : "shifted",
    "TailCorrections" : False,
    "UseInterpolationGrids" : ["CH4"],
    "SpacingVDWGrid" : 0.15,
    "SpacingCoulombGrid" : 0.15,
    "NumberOfGridTestPoints" : 100000,
    "InterpolationScheme" : 3
}

methane_template = {
    "CriticalTemperature" : 190.564,
    "CriticalPressure" : 4599200.0,
    "AcentricFactor" : 0.01142,
    "Type" : "rigid",
    "pseudoAtoms" : 
        [
            ["CH4",[0.0, 0.0, 0.0]]
        ]
}

def build_input_data(framework, unitcells, blocks=None):
    input_data = copy.deepcopy(input_data_template)

    input_data["Systems"][0]["Name"] = framework
    input_data["Systems"][0]["NumberOfUnitCells"] = unitcells
    if blocks is not None:
        input_data["Components"][0]["BlockingPockets"] = blocks
    
    return input_data

def clean_cif_file(cif_file):
    with open(cif_file, "r+") as f:
        text = f.read()
        text = re.sub(r'\bT(\d+)\b', r'Si\1', text)
        f.seek(0)
        f.write(text)
        f.truncate()

def determineunitcells(cif_file: str, min_box_length: float = 24.0):
    with open(cif_file, "r") as f:
        text = f.read()

    def _grab_cell(param: str) -> float:
        m = re.search(rf"^{param}\s+([0-9]*\.?[0-9]+(?:\([0-9]+\))?)\s*$",
                      text, flags=re.MULTILINE)
        if not m:
            raise ValueError(f"Could not find {param} in {cif_file}")
        raw = m.group(1)
        raw = re.sub(r"\([0-9]+\)", "", raw)
        return float(raw)

    a = _grab_cell(r"_cell_length_a")
    b = _grab_cell(r"_cell_length_b")
    c = _grab_cell(r"_cell_length_c")

    na = max(1, math.floor(min_box_length / a) + 1)
    nb = max(1, math.floor(min_box_length / b) + 1)
    nc = max(1, math.floor(min_box_length / c) + 1)

    return [na, nb, nc]

# Filtering is now done in descriptor_gen_filter.py
# All frameworks in desc_files/ have already passed filtering

def main():
    thisfile = os.path.realpath(__file__)
    directoryplace = os.path.join(os.path.dirname(thisfile))
    os.chdir(directoryplace)
    
    cif_folder = "cif_files"
    block_folder = "block_files"
    pressures = ["1e8", "1e9", "1e10"]
    sims_folder = "simulation_files"
    os.makedirs(sims_folder, exist_ok=True)

    # Get all frameworks that have block files (these passed filtering)
    block_files = [f for f in os.listdir(block_folder) if f.lower().endswith(".block")]
    frameworks = [f.replace(".block", "") for f in block_files]
    
    print(f"Processing {len(frameworks)} frameworks that passed filtering...")
    
    created_count = 0

    for framework in frameworks:
        cif_file = os.path.join(cif_folder, framework + ".cif")
        
        if not os.path.exists(cif_file):
            print(f"\n{framework}: Warning - CIF file not found, skipping")
            continue
        
        print(f"\n{framework}:")

        # Read block pockets (generated previously)
        blocks = read_blockpockets(framework)
        
        # Determine unit cells
        unitcells = determineunitcells(cif_file)
        print(f"  Unit cells: {unitcells}")

        for pressure in pressures:
            print(f"  Creating folder for {pressure} Pa...")
            output_folder = framework + "_" + pressure + "_raspabucket"
            output_folder = os.path.join(sims_folder, output_folder)

            os.makedirs(output_folder, exist_ok=True)
            
            output_sim = os.path.join(output_folder, "simulation.json") 
            output_cif = os.path.join(output_folder, framework + ".cif")
            output_atom = os.path.join(output_folder, "methane.json")
            output_forcefield = os.path.join(output_folder, "force_field.json")

            if os.path.isfile(output_sim) and os.path.isfile(output_cif) and \
               os.path.isfile(output_atom) and os.path.isfile(output_forcefield):
                print(f"    Files already exist, skipping...")
                continue

            # Build simulation input
            input_data = build_input_data(framework, unitcells, blocks)
            input_data["Systems"][0]["ExternalPressure"] = int(float(pressure))
            
            force_field = copy.deepcopy(force_field_template)
            atom = copy.deepcopy(methane_template)

            # Copy and clean CIF
            shutil.copy(cif_file, output_cif)
            clean_cif_file(output_cif)
            
            # Write files
            writefile(input_data, output_sim)
            writefile(force_field, output_forcefield)
            writefile(atom, output_atom)
            
            # Write submit script
            write_submit_script(output_folder, framework, pressure)
            
            created_count += 1
            print(f"    ✓ Created simulation files and submit script")
    
    print(f"\n{'='*60}")
    print(f"Summary:")
    print(f"  Frameworks (passed filtering): {len(frameworks)}")
    print(f"  Simulation folders created: {created_count}")
    print(f"\nRun runsim.py to submit all jobs to SLURM")
    print(f"{'='*60}")

if __name__ == "__main__":
    main()