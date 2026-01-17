import raspalib
import os


thisfile = os.path.realpath(__file__)
directoryplace = os.path.dirname(thisfile)
os.chdir(directoryplace)

frmwkfolders = []
for filename in os.listdir(directoryplace):
    if os.path.isdir(filename):
        if filename[-12:] == "_raspabucket":
            frmwkfolders.append(filename)

print(frmwkfolders)
for frmwk in frmwkfolders:
    os.chdir(directoryplace)
    os.chdir(frmwk)
    # print(os.getcwd())
    print("Running sim for " + frmwk[:-12])
    # if frmwk[:-12][:3] != "FER":
    #     continue
    mc = raspalib.MonteCarlo(inputReader=raspalib.InputReader())
    mc.run()