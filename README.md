# Predicting CH₄ Maximum Loading in Pure-Silica Zeolites with Machine Learning

Machine learning prediction of the maximum methane loading (n_max) of pure-silica zeolites, trained on GCMC simulation data generated with RASPA3.

Accurate prediction of the maximum loading in zeolites is important for modeling adsorption isotherms. Estimating it with classical molecular simulations (e.g., GCMC in RASPA) is computationally intensive, and most existing ML studies on zeolites predict loading at specific conditions or other adsorption properties rather than the maximum loading itself.

## Results

| Model | R² | RMSE | MAE |
|---|---|---|---|
| Ridge Linear Regression | 0.717 | 0.183 | 0.115 |
| Random Forest | 0.697 | 0.197 | 0.115 |
| XGBoost | 0.756 | 0.170 | 0.109 |
| **3D ResNet18 CNN** | **0.902** | **0.048** | **0.089** |

The 3D CNN outperforms all descriptor-based models, which suggests that the commonly used structural descriptors are incomplete for describing maximum loading. All test-case predictions took less than a second on an NVIDIA RTX3060 consumer GPU, compared to the  hour / day timescale it usually takes with GCMC in RASPA.

### Parity plots

<table>
  <tr>
    <td align="center"><img width="388" height="388" alt="image" src="https://github.com/user-attachments/assets/5ff2f772-e09a-403d-99c4-94ba8b592459" />
<br><sub>(a) Linear Regression</sub></td>
    <td align="center"><img width="388" height="388" alt="image" src="https://github.com/user-attachments/assets/ac7a5fb7-1e6d-43b9-925d-edf63130b2b2" />
<br><sub>(b) Random Forest</sub></td>
  </tr>
  <tr>
    <td align="center"><img width="388" height="388" alt="image" src="https://github.com/user-attachments/assets/23fb4ade-67d0-437a-bb2d-555cc60ab6e2" />
<br><sub>(c) XGBoost</sub></td>
    <td align="center"><img width="388" height="388" alt="image" src="https://github.com/user-attachments/assets/12ff3ed7-83a9-4f3a-8e49-2556954a0729" />
<br><sub>(d) 3D ResNet</sub></td>
  </tr>
</table>

## Pipeline

1. **Raw data**: CIF files from the IZA database and Deem's Database of Predicted Zeolite Structures (100,069 unique frameworks, ~98.8% theoretical).
2. **Pre-processing** (Zeo++, Pymatgen):
   - Convert CIF files to CSSR format
   - Discard frameworks with a largest free sphere diameter below 3.8 Å (kinetic diameter of methane), leaving ~16,000 structures
   - Compute 11 structural descriptors and identify block pockets
   - Convert CIF files to CIF-P1 (symmetry-expanded unit cell)
3. **Simulation** (RASPA3):
   - 6000 frameworks sampled from the filtered set; 40 failed to generate valid block pockets within 20 minutes, leaving 5960
   - GCMC at 10⁸, 10¹⁰ and 10¹⁵ Pa with the TraPPE-zeolite force field
   - 500,000 Monte Carlo cycles per simulation
4. **Machine learning**:
   - Logarithmic transformation of the target and highly skewed descriptors
   - Ridge regression, Random Forest (scikit-learn, RandomizedSearchCV), XGBoost (Optuna)
   - 3D ResNet18 CNN on voxelized distance grids, with rotations as data augmentation, trained on 4× NVIDIA A100 GPUs

## Data Generation

### Block Pockets

RASPA3 requires explicit block pockets for GCMC simulations. Block pockets are pores that are inaccessible to methane, either because the pore entrance is too small or because the pore is completely blocked off by the framework. Defining them indicates to RASPA3 that Monte Carlo moves involving these pores should be denied. They are identified with Zeo++ and written to `.block` files.

<p align="center">
  <img width="657" height="774" alt="image" src="https://github.com/user-attachments/assets/335d8379-c134-4e29-ba5c-4f83d6179b1e" />
<br>
  <sub>Block pocket representation in iRASPA</sub>
</p>

### Structure Conversion with Pymatgen

Zeo++ occasionally expands structures from CIF files improperly, so Pymatgen was used to read the CIF files, expand them to the unit cell, and write the CSSR files. To validate the conversion, densities of the CIF and CSSR files were computed with Zeo++, and of the CIF file with Pymatgen. The Zeo++ density for the CIF files was occasionally missing or significantly different from that of the CSSR file, but in all cases the CSSR density was within 1% of the Pymatgen density.

In the first extraction of the dataset, some real zeolites (e.g., MTT) showed zero maximum loading. Inspection with iRASPA showed that the CIF file was being interpreted incorrectly in the RASPA simulations. This was corrected by using Pymatgen's CIF writer to create CIF-P1 files, which explicitly list all atoms in the unit cell without further symmetry operations.

<p align="center">
  <img width="657" height="500" alt="image" src="https://github.com/user-attachments/assets/08afde58-c09b-4038-8293-6c25106b115a" />
</p>

### Verification of the Reference Pressure

n_max was computed at 10⁸, 10¹⁰ and 10¹⁵ Pa. The median loading increases monotonically with pressure, reflecting progressive pore filling, but the increase between 10¹⁰ and 10¹⁵ Pa is considerably smaller than between 10⁸ and 10¹⁰ Pa. Convergence was quantified with the relative change in maximum loading between successive pressures, |Δn_max| / n_max. Between 10¹⁰ and 10¹⁵ Pa the median relative change is small and a large fraction of frameworks have values below 10⁻², indicating that n_max has effectively converged. Therefore, 10¹⁵ Pa was selected as the reference pressure for n_max.

<p align="center">
  <img width="506" height="380" alt="image" src="https://github.com/user-attachments/assets/157ab2c8-59d4-4273-8c06-956f6c51447e" />
  <img width="506" height="380" alt="image" src="https://github.com/user-attachments/assets/f77f1654-6668-4230-ab74-d3df383e6de9" />
</p>

### Validation of the Number of Monte Carlo Cycles

With 50,000 cycles, equilibration was incomplete: quantities such as the measured fugacity differed significantly from the imposed settings. With 500,000 cycles (50,000 initialization, 150,000 equilibration, 300,000 production) the measured fugacity matched the imposed fugacity. The runtime per simulation was a few hours at 500,000 cycles, compared to a few minutes at 50,000 cycles, so 500,000 cycles was chosen as a trade-off between accuracy and computational time.

### Target Transformation

The n_max distribution is strongly right-skewed. A logarithmic transformation, n*_max = log₁₀(n_max / n₀ + 1), was applied to the target and to highly skewed descriptors, which makes the distribution more symmetric.

<p align="center">
  <img width="950" height="475" alt="image" src="https://github.com/user-attachments/assets/741253c3-bc76-4ba2-a52d-ddb62ad9b01d" />

  <sub>Original and logarithmically transformed distributions of the maximum loading</sub>
</p>


## Acknowledgements

We want to thank our supervisors:
Prof. Dr. Ir. Thijs J. H. Vlugt, Dr. Shrinjay Sharma, Darshan Raj
for all the help and resources provided.

Computations were performed on the DelftBlue supercomputer (Delft High Performance Computing Center, DHPC) and the HAL9000 supercomputer.
