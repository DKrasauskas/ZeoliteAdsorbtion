#!/bin/bash

cd ..

# cif_file="cif_files/DDR.cif"
cssr_file="cssr_files/MFI.cssr"

#for surface area
# ./zeo++/zeo++-0.3/network -ha -sa 1.2 1.2 2000 $cif_file

# methane is around 1.9 A in radius
./zeo++/zeo++-0.3/network -ha -vol 1.3 1.3 2000 $cssr_file