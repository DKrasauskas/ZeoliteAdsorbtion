#!/bin/bash

cif_file="cif_files/DDR.cif"
cssr_file="cssr_files/DDR.cssr"

./zeo++/zeo++-0.3/network -ha -sa 1.2 1.2 2000 $cif_file
./zeo++/zeo++-0.3/network -ha -sa 1.2 1.2 2000 $cssr_file

#./network -ha -block probe_radius num_samples input_structure.cssr 