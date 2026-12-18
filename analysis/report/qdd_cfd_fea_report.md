# Hollow-Bore QDD Actuator: CFD and FEA Report

Date: 2026-12-17. Units: mm, N, Nm, C, W, MPa unless noted.

## 1. Executive summary

- AK-Vortex was extended with a passive temperature scalar, Boussinesq buoyancy and a 2D axisymmetric cylindrical formulation, and validated with unit tests for ambient decay, buoyant upflow and forced downstream heating.
- A partitioned conjugate heat transfer loop couples AK-Vortex surface heat transfer to CrucibleFEA 3D solid conduction in `stator_core` and `stator_housing` (perfect bond, convection only, no radiation). Energy balance error in the solid thermal solves is below 1e-6 percent.
- Natural convection shows thermal boundary-layer choking in the tighter V2 fin gap: CFD fin heat transfer coefficient drops from 3.02 W/m2K (V1, 1.700 mm gap) to 1.93 W/m2K (V2, 1.325 mm gap), a ratio of 0.64. The Elenbaas compact channel correlation predicts 0.67 for the same gap ratio, and the optimal spacing is 11.1 mm, far above both gaps.
- At 2.0 m/s forced crossflow, V2 lowers winding-to-ambient Rth from 1.949 to 1.870 C/W, raising the continuous torque rating at the 120 C limit from 4.95 to 5.05 Nm (+2.1 percent). At 4.0 m/s the gain is +6.2 percent; in natural convection V2 is 0.27 percent lower because the extra fin area is offset by gap choking.
- V2 at 2.0 m/s and 50 W loss reaches 118.5 C peak core temperature, just below the 120 C limit; V1 reaches 122.4 C. Natural convection alone exceeds 120 C even at 25 W for both variants.
- 7075-T6 carrier_output survives LC2 (100 Nm shock + 20 Nm + 500 N): peak von Mises 68.6 MPa (V2, FoS 7.3) versus 64.5 MPa (V1, FoS 7.8); pocket-web stress rises from 39.9 to 48.2 MPa. Torque-only stiffness is 1.896 (V1) and 1.872 MNm/rad (V2), a 1.3 percent reduction for a 3.32 g lighter carrier.
- Housing 6061-T6 peak stress is 107.1 MPa (V1) and 85.9 MPa (V2) with yield FoS above 2.5; however the 74 mm H7 bearing-seat diametral ovalization reaches 128 um (V1) and 98 um (V2), exceeding the 30 um H7 tolerance under the 20 Nm overturning load.
- 4340 planet tooth root peak stress is 371 MPa at 50 Nm and 742 MPa at 100 Nm (FoS 1.15 against 850 MPa yield). Lewis/AGMA gives 344 MPa at 100 Nm; the FEA peak is 2.16x Lewis at the sharp submodel root corner. Planet pin FEA peak is 177 MPa (FoS 4.8) and matches analytical cantilever bending within about 7 percent.

## 2. Solver changes

### AK-Vortex
- Added `crates/vortex-lbm/src/thermal.rs` and shaders `d2q9_bouss.wgsl` and `d3q7_thermal.wgsl`.
- 2D mode: D2Q9 momentum with Boussinesq body force and D2Q5 passive scalar, with cylindrical source terms for axisymmetric r-z natural convection, fixed-temperature walls via anti-bounce-back, adiabatic walls, open ambient boundaries and symmetry at r=0.
- 3D mode: D3Q19 regularized LBM with optional D3Q7 passive scalar reading the velocity field, fixed-temperature solid walls via anti-bounce-back, inlet/outlet conditions and adiabatic side walls.
- New CLI command `vortex thermal <case.json>` for 2D thermal runs and thermal output (`theta_3d.bin`) for 3D runs.
- Tests: `thermal_uniform_theta_stays_uniform_with_adiabatic_walls`, `buoyancy_creates_upward_flow_over_hot_floor`, `forced_flow_heats_downstream_of_hot_wall` pass.

### CrucibleFEA
- `thermal_3d.hpp`: optional per-face convection coefficient (`Thermal3DConvection::face_h`) and optional per-element volumetric heat source vector.
- `gmsh_io`: 2D triangle import for physical surface group `gear_solid`.
- New drivers: `main_qdd_thermal.cpp`, `main_qdd_housing.cpp`, `main_qdd_carrier.cpp`, `main_qdd_gear_slice.cpp`, `main_qdd_pin.cpp`, with shared helpers in `qdd_fea_common.hpp`.

## 3. Thermal method and assumptions
- Installation: Z vertical, gravity -Z, ambient 25 C (298.15 K), radial crossflow from +X. Natural convection uses a 2D axisymmetric r-z domain (560 x 880 cells at 0.25 mm, 6.5 cells across the 1.700 mm V1 gap and 5.3 cells across the 1.325 mm V2 gap) with discrete mounting lugs omitted in the revolved envelope. Forced convection uses a 2D center-plane section (933 x 733 cells at 0.15 mm, 8.8 cells across the V2 gap) with flow inlet and pressure outlet. Full 3D forced cases were generated under `analysis/cfd/cases/forced_*.json` (10.5 million cells) and smoke-tested for GPU execution; the production velocity sweep uses the higher-resolution 2D section because it resolves the inter-fin gaps directly.
- Solid conduction: CrucibleFEA T10 mesh of `stator_core` and `stator_housing` with a conformal perfect-bond interface. Volumetric loss is applied in `stator_core` at 25, 50 and 75 W. 6061-T6 k = 167 W/mK; homogenized stator core k = 40 W/mK. Convection is applied on housing exterior faces in three regions (fin, barrel/cap, end faces). Radiation is neglected.
- Partitioned CHT: CFD supplies area-averaged region h at wall 85 C (delta T = 60 K). Natural h is scaled by (delta T / 60 K)^0.25 and forced h by (delta T / 60 K)^0.10; CrucibleFEA and h scaling are iterated to convergence for each power point.
- Continuous torque calibration: Kt_rms = 0.132 Nm/A, R_ph,20 = 0.120 ohm, copper alpha = 0.00393 /K, N = 4, gear efficiency 0.95. At 120 C, R_ph = 0.16716 ohm and copper loss is P = c120 * tau^2 with c120 = 1.993 W/Nm2.

## 4. Thermal results

### 4.1 Natural convection at 85 C wall
| Variant | gap (mm) | h_fin (W/m2K) | h_barrel (W/m2K) | h_cap (W/m2K) | fin area (cm2) | Q_wall at dT 60 K (W) |
|---|---:|---:|---:|---:|---:|---:|
| V1 | 1.700 | 3.02 | 2.85 | 4.52 | 98.08 | 7.12 |
| V2 | 1.325 | 1.93 | 2.51 | 4.37 | 176.73 | 7.15 |

### 4.2 Coupled solid thermal results
| Variant | Regime | Power (W) | Tmax core (C) | Mean surface (C) | Rth winding-ambient (C/W) | Fin efficiency |
|---|---|---:|---:|---:|---:|---:|
| V1 | natural | 25 | 255.3 | 253.8 | 9.213 | 0.9998 |
| V1 | natural | 50 | 426.6 | 423.6 | 8.032 | 0.9998 |
| V1 | natural | 75 | 581.0 | 576.5 | 7.413 | 0.9998 |
| V1 | forced | 25 | 76.8 | 75.3 | 2.070 | 0.9990 |
| V1 | forced | 50 | 122.4 | 119.4 | 1.949 | 0.9990 |
| V1 | forced | 75 | 166.1 | 161.6 | 1.881 | 0.9990 |
| V2 | natural | 25 | 256.6 | 255.1 | 9.262 | 0.9997 |
| V2 | natural | 50 | 428.8 | 425.8 | 8.075 | 0.9997 |
| V2 | natural | 75 | 584.0 | 579.6 | 7.453 | 0.9997 |
| V2 | forced | 25 | 74.7 | 73.2 | 1.986 | 0.9986 |
| V2 | forced | 50 | 118.5 | 115.6 | 1.870 | 0.9986 |
| V2 | forced | 75 | 160.4 | 156.0 | 1.805 | 0.9986 |

Fin efficiency is about 0.999 in all cases: the 4 to 6 mm aluminum fins are short and nearly isothermal relative to their base.

### 4.3 Airflow velocity sweep at 50 W operating point
| Airspeed (m/s) | V1 Rth (C/W) | V2 Rth (C/W) | V1 tau_cont (Nm) | V2 tau_cont (Nm) | V2/V1 torque |
|---:|---:|---:|---:|---:|---:|
| 0.0 | 8.032 | 8.075 | 2.44 | 2.43 | 0.997 |
| 0.5 | 4.300 | 4.099 | 3.33 | 3.41 | 1.024 |
| 1.0 | 2.978 | 2.860 | 4.00 | 4.08 | 1.020 |
| 1.5 | 2.333 | 2.262 | 4.52 | 4.59 | 1.016 |
| 2.0 | 1.949 | 1.870 | 4.95 | 5.05 | 1.021 |
| 2.5 | 1.695 | 1.593 | 5.30 | 5.47 | 1.031 |
| 3.0 | 1.517 | 1.393 | 5.61 | 5.85 | 1.044 |
| 3.5 | 1.386 | 1.250 | 5.86 | 6.17 | 1.053 |
| 4.0 | 1.290 | 1.145 | 6.08 | 6.45 | 1.062 |

## 5. Structural FEA results

### 5.1 Stator housing (6061-T6, Sy = 276 MPa), six lug holes fixed
| Variant | Load case | Peak VM (MPa) | Lug root VM (MPa) | FoS yield | Seat ovalization (um) | H7 pass (30 um) |
|---|---|---:|---:|---:|---:|---|
| V1 | LC1 | 107.4 | 75.8 | 2.57 | 127.8 | fail |
| V1 | LC2 | 107.1 | 78.8 | 2.58 | 127.6 | fail |
| V2 | LC1 | 86.2 | 58.5 | 3.20 | 97.6 | fail |
| V2 | LC2 | 85.9 | 61.1 | 3.21 | 98.4 | fail |

### 5.2 Carrier output (7075-T6, Sy = 503 MPa), three pin bores fixed
| Variant | Case | Peak VM (MPa) | Pocket-web VM (MPa) | FoS yield | Torsional stiffness (MNm/rad) | Windup at 50 Nm (arcmin) |
|---|---|---:|---:|---:|---:|---:|
| V1 | torque50 | 9.1 | 7.8 | 55.50 | 1.896 | 0.091 |
| V1 | lc1 | 64.1 | 39.3 | 7.84 | 1.857 | 0.093 |
| V1 | lc2 | 64.5 | 39.9 | 7.79 | 1.876 | 0.183 |
| V2 | torque50 | 11.0 | 7.8 | 45.72 | 1.872 | 0.092 |
| V2 | lc1 | 68.2 | 47.4 | 7.37 | 1.832 | 0.094 |
| V2 | lc2 | 68.6 | 48.2 | 7.33 | 1.852 | 0.186 |

Carrier mass is 81.54 g (V1) and 78.22 g (V2, 3.32 g lighter); total actuator mass is 869.99 g (V1) and 877.34 g (V2, +7.35 g, +0.84 percent) because the housing grows with the 5-fin array.

### 5.3 Planetary gear tooth sector (4340, Sy = 850 MPa, 18T planet, face width 7 mm)
| Torque (Nm) | Ft per planet (N) | Lewis (MPa) | FEA root peak (MPa) | FEA/Lewis | FoS yield |
|---:|---:|---:|---:|---:|---:|
| 50 | 463.0 | 171.8 | 370.9 | 2.16 | 2.29 |
| 100 | 925.9 | 343.6 | 741.8 | 2.16 | 1.15 |

The submodel uses a sharp corner at the generated tooth root; the peak is mesh-sensitive and about 2.16 times the Lewis nominal stress. The nominal root stress is well inside the 4340 yield strength, but the 100 Nm shock case has only 1.15x margin at the sharp corner before a root fillet is added.

### 5.4 Planet pin (4340, dia 8 mm, cantilever in carrier)
| Torque (Nm) | Pin load 2Ft (N) | Shear F/A (MPa) | Analytical bending (MPa) | FEA peak VM (MPa) | FoS yield |
|---:|---:|---:|---:|---:|---:|
| 50 | 925.9 | 18.4 | 82.9 | 88.3 | 9.62 |
| 100 | 1851.9 | 36.8 | 165.8 | 176.7 | 4.81 |

## 6. Analytical sanity checks

- Elenbaas compact channel correlation at dT = 60 K: V1 1.700 mm gap gives Ra_s = 17.8, h = 10.52 W/m2K; V2 1.325 mm gap gives Ra_s = 8.4, h = 7.07 W/m2K. Predicted V2/V1 h ratio 0.67 matches CFD fin ratio 0.64. Optimal spacing s_opt = 11.1 mm confirms both gaps are in the choked, boundary-layer-merging regime.
- Lewis/AGMA tooth bending: at 100 Nm, Ft = 925.9 N (per planet, K_H = 1.25), b = 7 mm, m = 1.25 mm, Y = 0.308, giving 343.6 MPa. FEA peak is 741.8 MPa at the sharp root corner.
- Planet pin shear and bending: F = 2 Ft = 1851.9 N at 100 Nm; tau = F/A = 36.8 MPa; cantilever bending over 4.5 mm lever gives 165.8 MPa, compared with FEA peak 176.7 MPa.
- Thermal energy balance: CrucibleFEA convective heat out equals applied volumetric heat to within machine precision for every thermal run.
- Bearing seat check: both variants exceed the 30 um diametral H7 tolerance under the 20 Nm overturning moment component of LC1 and LC2; the seat would need a wider bearing or a moment-sharing arrangement.

## 7. Figures

![Thermal rating curve: peak stator core temperature vs loss for V1 and V2, natural and 2.0 m/s forced convection, with 120 C limit.](../plots/01_thermal_rating_curve.png)

*Thermal rating curve: peak stator core temperature vs loss for V1 and V2, natural and 2.0 m/s forced convection, with 120 C limit.*

![Airflow velocity sweep: winding-to-ambient Rth and derived continuous torque rating vs ambient airspeed from 0 to 4 m/s.](../plots/02_airflow_velocity_sweep.png)

*Airflow velocity sweep: winding-to-ambient Rth and derived continuous torque rating vs ambient airspeed from 0 to 4 m/s.*

![Carrier lightening trade: torsional stiffness and LC2 peak stress vs carrier mass (V1 81.54 g, V2 78.22 g).](../plots/03_carrier_lightening_trade.png)

*Carrier lightening trade: torsional stiffness and LC2 peak stress vs carrier mass (V1 81.54 g, V2 78.22 g).*

![External temperature contours and streamlines across the 5-fin V2 array: natural convection (axisymmetric r-z) and 2.0 m/s forced crossflow section.](../plots/04_fin_array_temperature_streamlines.png)

*External temperature contours and streamlines across the 5-fin V2 array: natural convection (axisymmetric r-z) and 2.0 m/s forced crossflow section.*

![V2 carrier pocket-web von Mises stress map at LC2.](../plots/05_carrier_pocket_von_mises.png)

*V2 carrier pocket-web von Mises stress map at LC2.*

![18T planet gear tooth sector von Mises stress contour at 100 Nm output with K_H = 1.25.](../plots/06_gear_tooth_root_stress.png)

*18T planet gear tooth sector von Mises stress contour at 100 Nm output with K_H = 1.25.*

## 8. Assumptions and limitations
- AK-Vortex momentum closure is lattice BGK/LES with a clamped minimum relaxation time; forced runs at Re about 9000 to 18000 are under-resolved in the momentum boundary layer and use the 2D 0.15 mm section for fin heat transfer. The full 3D 10.5 million cell cases are prepared but not run to steady state in this pass.
- The natural-convection axisymmetric envelope omits the six discrete mounting lugs; the 3D solid thermal model still includes the lugs and applies region h to their surfaces. Lug heat transfer is therefore approximate.
- The 2D forced section models one vertical center plane; lateral 3D flow around the cylindrical body and wake is not represented in the h values, though the full 3D case setup is provided.
- Bearing, bolt and gear interfaces are idealised as fixed nodes or equivalent tractions; no bolt preload, bearing stiffness or friction is modeled. CrucibleFEA has no 3D contact; the gear submodel is a 2D plane-strain tooth sector with a prescribed flank load rather than a full multi-body contact solve.
- Materials are linear elastic with constant handbook properties; no plasticity, thermal expansion coupling or radiation is included.
- Housing bearing-seat ovalization under the specified 20 Nm overturning moment exceeds the H7 tolerance; this is reported as a design finding, not adjusted out.

## 9. Reproducibility
```
# AK-Vortex
cargo test --workspace
cargo run --release -p vortex-cli -- thermal <case.json> --steps 60000 --gpu --out <dir>
cargo run --release -p vortex-cli -- run <case.json> --steps 5000 --gpu --out <dir>
# CrucibleFEA
cmake -S . -B build -DCMAKE_BUILD_TYPE=Release && cmake --build build --target FEA_QDDThermal FEA_QDDHousing FEA_QDDCarrier FEA_QDDGearSlice FEA_QDDPin
# QDD repo
python3 analysis/scripts/make_thermal_cases.py
python3 analysis/scripts/make_forced_slice_cases.py
python3 analysis/scripts/process_cfd_2d.py
python3 analysis/scripts/run_thermal_cht.py natural
python3 analysis/scripts/run_thermal_cht.py forced2
python3 analysis/scripts/run_thermal_cht.py sweep
python3 analysis/scripts/make_plots_report.py
python3 analysis/scripts/make_report.py
```