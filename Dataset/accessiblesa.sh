#!/bin/bash

# cif_file="cif_files/DDR.cif"
cssr_file="cssr_files/LTA.cssr"

# ./zeo++/zeo++-0.3/network -ha -sa 1.2 1.2 2000 $cif_file

# methane is around 1.9 A in radius

# this is helium accessible surface area
./zeo++/zeo++-0.3/network -ha -sa 1.2 1.2 2000 $cssr_file