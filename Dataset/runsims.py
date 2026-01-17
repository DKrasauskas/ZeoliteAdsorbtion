import raspalib
import os


thisfile = os.path.realpath(__file__)
directoryplace = os.path.dirname(thisfile)
sims_folder = os.path.join(directoryplace, "simulation_files")
os.chdir(sims_folder)

frmwkfolders = []
for filename in os.listdir(sims_folder):
    if os.path.isdir(filename):
        if filename[-12:] == "_raspabucket":
            frmwkfolders.append(filename)

print(frmwkfolders)
for frmwk in frmwkfolders:
    os.chdir(sims_folder)
    os.chdir(frmwk)
    # print(os.getcwd())
    print("Running sim for " + frmwk[:-12])
    # if frmwk[:-12][:3] != "FER":
    #     continue
    # mc = raspalib.MonteCarlo(inputReader=raspalib.InputReader())
    # mc.run()