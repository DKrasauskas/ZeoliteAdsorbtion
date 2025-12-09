#!/bin/bash

# cif_file="cif_files/DDR.cif"
cssr_file="cssr_files/MOR.cssr"

# ./zeo++/zeo++-0.3/network -ha -sa 1.2 1.2 2000 $cif_file
# ./zeo++/zeo++-0.3/network -ha -sa 1.2 1.2 2000 $cssr_file

# methane is around 1.9 A in radius
./zeo++/zeo++-0.3/network -ha -block 1.9 2000 $cssr_file