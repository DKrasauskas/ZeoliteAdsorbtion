import os
import subprocess
import re
import json
import copy
import shutil
import math
import csv

# Run zeo++ and create .block file
def blockpockets(probe_radius, cssr_file, keepfile=False):
    global networkloc
    # blockpockets
    subprocess.run([networkloc, "-ha", "-block", probe_radius, "2000", cssr_file], capture_output=True)
    blockfile = os.path.splitext(cssr_file)[0] + ".block"

    with open(blockfile, "r") as f:
        if int(f.readline().strip()) == 0:
            blocks = None
        else:
            blocks = []
            for line in f:
                l = line.strip().split()
                for i, val in enumerate(l):
                    l[i] = float(val)
                blocks.append(l)
    if keepfile:
        pass
    else: 
        os.remove(blockfile)

    return blocks

# write entire sim file with framework name and block pockets
def writefile(input_data, output):

    with open(output, "w") as f:
        json.dump(input_data, f, indent=2)


input_data_template = {
    "SimulationType": "MonteCarlo",
    "NumberOfCycles": 50000,
    "NumberOfInitializationCycles": 5000,
    "PrintEvery": 1000,

    "Systems": [
        {
            "Type": "Framework",
            "Name": "NameOfFramework",                     # e.g. "MFI_SI"
            "NumberOfUnitCells": [2, 2, 2],
            "ExternalTemperature": 300.0,
            "ExternalPressure": 1e11,
            "ChargeMethod": "None",
            "ComputeDensityGrid": True,
            "SampleDensityGridEvery": 10,
            "WriteDensityGridEvery": 50000,
            "DensityGridSize": [128,128,128]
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

def filtering(framework, desc_file = "framework_descriptors.csv"):
    with open(desc_file, "r") as f:
        reader = csv.DictReader(f)
        for row in reader:
            if row["framework"] == framework:
                try:
                    largest_free_sphere = float(row["largest_free_sphere_A"])
                    return largest_free_sphere > 3.8
                except (ValueError, KeyError):
                    print(f"Warning: Could not read largest free sphere for {framework}")
                    return False
    
    print(f"Warning: {framework} not found in {desc_file}")
    return False

# Loop through everything
def main():
    thisfile = os.path.realpath(__file__)
    directoryplace = os.path.join(os.path.dirname(thisfile))
    os.chdir(directoryplace)
    global networkloc 
    networkloc = "zeo++/zeo++-0.3/network"
    cssr_folder = "cssr_files"
    cif_folder = "cif_files"
    pressures = ["1e9", "1e10", "1e11"]
    sims_folder = "simulation_files"
    os.makedirs(sims_folder, exist_ok=True)

    for filename in os.listdir(cssr_folder):
        if not filename.lower().endswith(".cssr"):
            continue

        cssr_file = os.path.join(cssr_folder, filename)
        framework = filename.replace(".cssr", "")
        cif_file = os.path.join(cif_folder, framework + ".cif")
        print("Loading data for", framework)
        # Methane kinetic diamter is 3.8 A
        probe_radius = "1.9"

        if not filtering(framework):
            print("Methane will not fit in any channel")
            continue

        blocked = False
        unitcelled = False

        for pressure in pressures:
            print("Making raspa folder for", framework, pressure, "Pa")
            output_folder = framework + "_" + pressure + "_raspabucket"
            output_folder = os.path.join(sims_folder, output_folder)

            os.makedirs(output_folder, exist_ok=True)
            output_sim =  os.path.join(output_folder, "simulation.json") 
            output_cif = os.path.join(output_folder, framework + ".cif")
            output_atom = os.path.join(output_folder, "methane.json")
            output_forcefield = os.path.join(output_folder, "force_field.json")

            if os.path.isfile(output_sim) and os.path.isfile(output_cif) and os.path.isfile(output_atom) and os.path.isfile(output_forcefield):
                print("Files already exist.")
                continue

            if not blocked:
                blocks = blockpockets(probe_radius, cssr_file)
                blocked = True
            if not unitcelled:
                unitcells = determineunitcells(cif_file)
                unitcelled = True
            input_data = build_input_data(framework, unitcells, blocks)
            
            input_data["Systems"][0]["ExternalPressure"] = int(float(pressure))
            force_field = copy.deepcopy(force_field_template)
            atom = copy.deepcopy(methane_template)

            shutil.copy(cif_file, output_cif)
            clean_cif_file(output_cif)
            writefile(input_data, output_sim)
            writefile(force_field, output_forcefield)
            writefile(atom, output_atom)


if __name__ == "__main__":
    main()