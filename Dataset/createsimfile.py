import os
import subprocess
import re
import json

# Run zeo++ and create .block file
def blockpockets(probe_radius, cssr_file, keepfile=False):
    global networkloc
    # Accessible Surface Area (m2 per gram)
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
def writefile(input_data, output, keepfile=False):

    with open(output, "w") as f:
        json.dump(input_data, f, indent=2)

# Loop through everything
def main():
    thisfile = os.path.realpath(__file__)
    directoryplace = os.path.join(os.path.dirname(thisfile))
    os.chdir(directoryplace)

    cssr_folder = "cssr_files"
    output_folder = "outputtemp_files"
    global networkloc 
    networkloc = "zeo++/zeo++-0.3/network"
    os.makedirs(output_folder, exist_ok=True)
    framework = "MOR"
    probe_radius = "1.9"
    cssr_file = os.path.join(cssr_folder, framework + ".cssr")
    output =  os.path.join(output_folder, "simulation.json." + framework) 

    numunitcells = [2,2,2]
    exttemp = 300
    extpress = 1e5
    chargemethod = "None"
    compdensitygrid = True
    sampledensitygrid = 10
    writedensitygridper = 50000
    densitygridsize = [128,128,128]

    component = "methane"
    fuga = 1.0
    rosenweight = 1.0
    transprob = 0.5
    reinprob = 0.5
    swapprob = 1.0
    widomprob = 1.0
    createnummol = 0
    blocks = blockpockets("1.9", cssr_file)

    input_data = {
        "SimulationType": "MonteCarlo",
        "NumberOfCycles": 50000,
        "NumberOfInitializationCycles": 5000,
        "PrintEvery": 1000,

        "Systems": [
            {
                "Type": "Framework",
                "Name": framework,                     # e.g. "MFI_SI"
                "NumberOfUnitCells": numunitcells,  # e.g. [2, 2, 2]
                "ExternalTemperature": exttemp, # e.g. 300.0
                "ExternalPressure": extpress,       # e.g. 1e5
                "ChargeMethod": chargemethod,               # e.g. "None"
                "ComputeDensityGrid": compdensitygrid,  # True / False
                "SampleDensityGridEvery": sampledensitygrid,
                "WriteDensityGridEvery": writedensitygridper,
                "DensityGridSize": densitygridsize         # e.g. [128,128,128]
            }
        ],

        "Components": [
            {
                "Name": component,                     # e.g. "methane"
                "FugacityCoefficient": fuga,
                "IdealGasRosenbluthWeight": rosenweight,
                "TranslationProbability": transprob,
                "ReinsertionProbability": reinprob,
                "SwapProbability": swapprob,
                "WidomProbability": widomprob,
                "CreateNumberofMolecules": createnummol
            }
        ]
    }
    if blocks is not None:
        input_data["Components"][0]["BlockingPockets"] = blocks

    writefile(input_data, output)


if __name__ == "__main__":
    main()