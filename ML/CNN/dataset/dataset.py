import numpy as np
import re
import subprocess
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path
from threading import Lock
import pandas as pd
#from voxelization import *
from concurrent.futures import ProcessPoolExecutor, as_completed
import os
result = pd.read_csv("data2.csv")
names = result['framework']

print(names)
correct_files = []
for i in range(len(names)):
    correct_files.append(names[i] + ".cube")

# folder = Path('cssr_files')
# print(correct_files)
# for file in folder.iterdir():
#     if file.is_file() and file.name not in correct_files:
#         file.unlink()  # deletes the file
#         print(f"Deleted: {file.name}")
#     else:
#         print("exists")
# folder_path = "cssr_files"
# all_files = os.listdir(folder_path)
# for index, file in enumerate(all_files):
#     print(index)
#     file_path = os.path.join(folder_path, file)
#     # Check if it is a file (not a folder) and not in the keep list
#     if os.path.isfile(file_path):
#         contained = False
#         for i in range(len(keep_files)):
#             if file == keep_files[i] + ".csr":
#                 print(file)
#                 break
        #os.remove(file_path)
        #print(f"Deleted: {file}")
cssr_dir = Path("cssr_files")
# #
# # Get all .cssr files
files = list(cssr_dir.glob("*.cssr"))
#
#
def run_preproc(file_path):
    result = subprocess.run(
        ["bash", "preproc.sh", str(file_path)],
        stdout=subprocess.DEVNULL,  # Ignore standard output
        stderr=subprocess.DEVNULL  # Ignore error output
    )
    return file_path, result.returncode


num_workers = 17  # number of parallel processes

num_processed = 0
with ProcessPoolExecutor(max_workers=num_workers) as executor:
    # Submit all tasks
    futures = {executor.submit(run_preproc, f): f for f in files}

    for future in as_completed(futures):
        file_path, returncode = future.result()
        num_processed += 1
        print(f"Progress: {num_processed * 100. / len(files):.2f}% - {file_path} done (returncode {returncode})")


cssr_dir = Path("cssr_files")
#
# # Get all .cssr files
# files = list(cssr_dir.glob("*.cube"))
# voxelized_files = []
# print(len(files))
# # for index, i in enumerate(files):
# #     voxelized_files.append(Voxelization(str(i)))
# #     print(index / len(files) * 100)



# print(f"{x}, {y}, {z} end")
# lines = file.read().split(" 1    1\n")
#
#
# sep1 = " "
# sep2 = "\n"
# pattern = f"{sep1}|{sep2}"
#
# arr = np.array(list(filter(None, re.split( pattern, lines[1]))))
# print(np.pow(len(arr), 1./3.))
# arr = np.astype(arr, np.float64)
# print(arr > 0)
# print(np.pow(len(arr), 1./3.))
# #np.astype(arr, np.float32)
#main_class = Voxelization("ATS.cube")
