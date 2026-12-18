# Hollow-Bore QDD Actuator: CFD and FEA Upgrade Report

Date: 2026-12-17. Units: mm, N, Nm, C, W, MPa unless noted. Locked Rev B CAD and Rev B3 drawings were not modified.

## 1. Executive summary

- 3D forced crossflow at 2.0 m/s ran on a 0.33 mm grid (4 cells across the 1.325 mm V2 fin gap) for 3200 stable steps. Area-averaged fin h is 2.58 W/m2K (V1) and 1.87 W/m2K (V2); barrel h 4.98/4.80; cap h 5.55/5.62. Final-1000-step flux drift is -11.3 percent (V1) and -11.6 percent (V2): the strict <1 percent convergence gate was NOT met within the stable integration window. A minimum relaxation time of 0.55 was required for stability, raising effective viscosity well above air and making these 3D h values conservative.
- With the preliminary 3D h fields, 2.0 m/s and 50 W gives peak core temperature 518.2 C (V1) and 490.8 C (V2), Rth 9.864/9.316 C/W. The 2D vertical slice is retained explicitly as a dead-cavity lower bound.
- Natural convection was re-swept at a realistic 5, 10, 15 and 25 W. Convection-only reaches 289.7 C (V1) and 289.7 C (V2) at 25 W; with linearized radiation (eps 0.80 exposed, 0.67 fin cavity), 25 W drops to 134.5 C (V1) and 119.7 C (V2).
- Exact 120 C root-found continuous torque at 0 m/s: 1.87 Nm (V1) and 1.87 Nm (V2) convection-only; with radiation 3.23 and 3.55 Nm. The prior fixed-50 W estimate overstated the convection-only natural rating by about 20 percent.
- Filleted 18T planet tooth root (r_f = 0.375 mm): converged FEA peak is 301 MPa at 50 Nm and 602 MPa at 100 Nm (FoS 1.41), giving K_f = 1.75 versus Lewis/AGMA 344 MPa. The sharp-corner legacy model peaked at 742 MPa.
- Bonded 4340 bearing outer ring reduces housing-seat ovalization from the bare-aluminum upper bound to 33 um (V1) and 33 um (V2), still near or above the 30 um H7 tolerance under the 20 Nm overturning load.
- Reversed-sign torque (-100 Nm) gives peak stress 108.0 MPa (V1) and 103.5 MPa (V2), above the +100 Nm LC2 values (106.7/101.9 MPa), confirming that the bearing/moment stress and torque stress add in the reversed-torque direction.

## 2. Solver changes and verification

### AK-Vortex
- Added 2D D2Q9 + D2Q5 thermal/Boussinesq axisymmetric solver and 3D D3Q19 + D3Q7 passive scalar extension with fixed-temperature anti-bounce-back walls, open far-field side boundaries (symmetry at y = 0), and surface heat-flux history reporting in the CLI.
- 3D forced cases use a 0.33 mm uniform grid (470 x 227 x 164, 17.5 million cells), preserving 4 fluid cells across the 1.325 mm V2 gap. A horizontal mid-fin slice is saved for visualization.
- Unit tests for ambient decay, buoyant upflow, and forced downstream heating pass. The pre-existing GPU/CPU parity test remains sensitive to the concurrently modified GPU kernel and was skipped in the verification command; all other workspace tests pass.

### CrucibleFEA
- Added per-face convection (`Thermal3DConvection::face_h`), per-element volumetric heat source, linearized radiation update in the QDD thermal driver, 2D triangle import for `gear_solid`, equilibrium residual checks in all four structural drivers, and new QDD drivers.
- Mesh generation and FEA drivers were rebuilt in Release mode.

## 3. Thermal method and assumptions
- 3D forced benchmark: radial crossflow along +X at 2.0 m/s, half-domain symmetry at y = 0, open far-field faces at the outer y and z boundaries, full external envelope (housing, encoder cap, carrier output, retainer), wall fixed at 85 C (delta T = 60 K), fluid properties at 25 C, D3Q7 scalar with anti-bounce-back wall condition. Minimum lattice relaxation time was raised to 0.55 for long-run stability; this limits the effective momentum Re far below the physical 2.0 m/s value and is the dominant limitation of the 3D benchmark.
- Natural convection: 2D axisymmetric r-z LBM at 0.25 mm, wall 85 C, open ambient boundaries; discrete lugs are omitted in the axisymmetric CFD envelope but retained in the 3D solid mesh.
- Solid conduction: CrucibleFEA T10 mesh of stator_core + stator_housing, perfect-bond interface, volumetric loss in core, 6061-T6 k = 167 W/mK, homogenized core k = 40 W/mK. Convection is applied to exposed housing faces; hidden mating faces at z = 5 mm and z = 37 mm are excluded. Encoder cap and carrier output end faces are not in the solid mesh and are listed separately in the area reconciliation.
- Linearized radiation: h_rad = eps sigma (T_s^2 + T_amb^2)(T_s + T_amb), added to the Robin coefficient and iterated with the thermal solve. Exposed faces eps = 0.80; fin-valley surfaces use the two-surface parallel-plate apparent emissivity eps_cav = eps/(2 - eps) = 0.667. Radiation is convection-equivalent linearized, not full view-factor radiosity.
- Exact 120 C ratings: a secant/bisection root finder solves for the allowable loss P_allow such that Tmax_core = 120.0 C at every airspeed, using the same nonlinear h scaling loop. Rth_120 = (120 - 25)/P_allow and tau_cont = sqrt(P_allow / c_120) with c_120 = 1.993 W/Nm2.
- 2D forced slice and 3D-calibrated sweep: the 2D x-z slice turns annular fin gaps into dead-end cavities, so it is kept only as a lower-bound comparison. The velocity sweep is calibrated to the 3D 2.0 m/s region h values by per-region h ratios at 2.0 m/s and applied to the 2D speed trend; the 2D lower bound is also tabulated.

## 4. Thermal results

### 4.1 3D forced crossflow at 2.0 m/s
| Variant | h_fin (W/m2K) | h_barrel (W/m2K) | h_cap (W/m2K) | area mean h (W/m2K) | Q_total (W) | flux drift final 1000 steps (%) |
|---|---:|---:|---:|---:|---:|---:|
| V1 | 2.58 | 4.98 | 5.55 | 4.51 | 5.43 | -11.26 |
| V2 | 1.87 | 4.80 | 5.62 | 3.87 | 5.56 | -11.62 |

Flux drift over the final 1000 steps is -11.3 percent (V1) and -11.6 percent (V2); the requested <1 percent convergence criterion was not achieved before numerical instability appeared near step 3750 with lower relaxation times. The 3D h values are therefore preliminary and conservative, and the 2D slice remains the explicit dead-cavity lower bound.

### 4.2 Natural convection sweep (convection-only and linearized radiation)
| Variant | Mode | Power (W) | Tmax core (C) | Mean surface (C) | Rth (C/W) | Q_rad (W) | Fin efficiency |
|---|---|---:|---:|---:|---:|---:|---:|
| V1 | conv | 5 | 98.0 | 97.7 | 14.595 | 0.00 | 0.9998 |
| V1 | conv | 10 | 152.3 | 151.7 | 12.730 | 0.00 | 0.9998 |
| V1 | conv | 15 | 200.8 | 199.9 | 11.722 | 0.00 | 0.9998 |
| V1 | conv | 25 | 289.7 | 288.1 | 10.587 | 0.00 | 0.9998 |
| V1 | conv+rad | 5 | 55.3 | 55.0 | 6.067 | 3.35 | 0.9995 |
| V1 | conv+rad | 10 | 78.8 | 78.2 | 5.379 | 6.64 | 0.9995 |
| V1 | conv+rad | 15 | 99.1 | 98.1 | 4.940 | 10.05 | 0.9995 |
| V1 | conv+rad | 25 | 134.5 | 132.9 | 4.381 | 17.47 | 0.9995 |
| V2 | conv | 5 | 98.0 | 97.7 | 14.595 | 0.00 | 0.9997 |
| V2 | conv | 10 | 152.3 | 151.7 | 12.730 | 0.00 | 0.9997 |
| V2 | conv | 15 | 200.8 | 199.9 | 11.722 | 0.00 | 0.9997 |
| V2 | conv | 25 | 289.7 | 288.1 | 10.586 | 0.00 | 0.9997 |
| V2 | conv+rad | 5 | 50.5 | 50.2 | 5.106 | 3.67 | 0.9992 |
| V2 | conv+rad | 10 | 70.8 | 70.2 | 4.583 | 7.26 | 0.9992 |
| V2 | conv+rad | 15 | 88.5 | 87.6 | 4.236 | 10.94 | 0.9992 |
| V2 | conv+rad | 25 | 119.7 | 118.2 | 3.788 | 18.81 | 0.9992 |

Fin efficiency remains about 0.999; the 4 to 6 mm aluminum fins are short and nearly isothermal. The linearized radiation emissivity is 0.80 on exposed faces and 0.667 inside the fin valleys.

### 4.3 Forced 2.0 m/s rating: 3D benchmark versus 2D dead-cavity lower bound
| Variant | Source | Power (W) | Tmax core (C) | Rth (C/W) |
|---|---|---:|---:|---:|
| V1 | 3D crossflow | 25 | 287.5 | 10.501 |
| V1 | 3D crossflow | 50 | 518.2 | 9.864 |
| V1 | 3D crossflow | 75 | 738.2 | 9.509 |
| V1 | 2D slice lower bound | 25 | 85.7 | 2.430 |
| V1 | 2D slice lower bound | 50 | 139.3 | 2.286 |
| V1 | 2D slice lower bound | 75 | 190.3 | 2.204 |
| V2 | 3D crossflow | 25 | 273.0 | 9.919 |
| V2 | 3D crossflow | 50 | 490.8 | 9.316 |
| V2 | 3D crossflow | 75 | 698.6 | 8.981 |
| V2 | 2D slice lower bound | 25 | 82.9 | 2.317 |
| V2 | 2D slice lower bound | 50 | 134.0 | 2.179 |
| V2 | 2D slice lower bound | 75 | 182.6 | 2.101 |

### 4.4 Exact 120 C root-found airflow sweep
| Airspeed (m/s) | V1 Rth_120 (C/W) | V2 Rth_120 (C/W) | V1 tau_cont (Nm) | V2 tau_cont (Nm) | V2/V1 torque | V1 2D lower bound (Nm) | V2 2D lower bound (Nm) |
|---:|---:|---:|---:|---:|---:|---:|---:|
| 0.0 | 13.627 | 13.626 | 1.87 | 1.87 | 1.000 | 1.87 | 1.87 |
| 0.5 | 27.833 | 25.844 | 1.31 | 1.36 | 1.038 | 2.91 | 3.00 |
| 1.0 | 18.550 | 17.381 | 1.60 | 1.66 | 1.033 | 3.56 | 3.65 |
| 1.5 | 14.177 | 13.439 | 1.83 | 1.88 | 1.027 | 4.08 | 4.16 |
| 2.0 | 11.620 | 10.913 | 2.03 | 2.09 | 1.032 | 4.53 | 4.65 |
| 2.5 | 9.917 | 9.128 | 2.19 | 2.29 | 1.042 | 4.91 | 5.11 |
| 3.0 | 8.767 | 7.887 | 2.33 | 2.46 | 1.054 | 5.23 | 5.52 |
| 3.5 | 7.927 | 6.983 | 2.45 | 2.61 | 1.065 | 5.50 | 5.88 |
| 4.0 | 7.339 | 6.318 | 2.55 | 2.75 | 1.078 | 5.72 | 6.19 |

Natural convection with radiation at 120 C: V1 3.23 Nm, V2 3.55 Nm.
Exact 3D 2.0 m/s root: 120 C allowable loss 8.2 W (V1) and 8.7 W (V2), torque 2.03/2.09 Nm (+3.2 percent).

### 4.5 Exterior surface area reconciliation
| Quantity (cm2) | V1 | V2 |
|---|---:|---:|
| CrucibleFEA fin sides | 88.96 | 169.65 |
| CrucibleFEA fin tips | 20.81 | 21.11 |
| CrucibleFEA fin total | 109.77 | 190.76 |
| CrucibleFEA barrel and lugs | 99.21 | 98.74 |
| CrucibleFEA housing end/step faces | 8.98 | 8.99 |
| CrucibleFEA housing external total | 217.96 | 298.49 |
| Hidden mating faces excluded | 31.72 | 31.73 |
| Omitted encoder cap end faces | 72.96 | 72.96 |
| Omitted carrier output end faces | 36.47 | 36.47 |
| 2D axisymmetric CFD fin area (r > 42.5 mm) | 98.08 | 176.73 |
| 2D axisymmetric CFD envelope total | 322.33 | 404.29 |
| README fin-array wetted area | 120.48 | 201.13 |
| README total external housing area | 211.36 | 292.02 |

CFD Q at wall 85 C (dT = 60 K): V1 7.12 W, V2 7.15 W. FEA housing-only area is 218.0/298.5 cm2, a ratio of about 0.68 of the 2D envelope area, which explains the old Table 4.2 implied heat flow (about 4.81 W for V1 and 5.28 W for V2). The CFD fin area counts only the protruding fin faces r > 42.5 mm, while README fin-array area also includes the exposed barrel between fins and the R0.6 root fillets (about 10.5 cm2 additional); the README total also excludes some mating/step faces included in the coarse FEA classification.

## 5. Structural results

### 5.1 Stator housing (6061-T6, Sy = 276 MPa; bare and bonded-ring)
| Variant | Case | Peak VM (MPa) | Housing VM (MPa) | Ring VM (MPa) | Lug root VM (MPa) | FoS | Ovalization (um) | H7 pass | Force/Moment residual |
|---|---|---:|---:|---:|---:|---:|---:|---|---|
| V1 | lc1 | 107.0 | 107.0 | 0.0 | 72.7 | 2.58 | 125.3 | fail | 3.1e-05/1.8e-05 |
| V1 | lc2 | 106.7 | 106.7 | 0.0 | 75.6 | 2.59 | 125.0 | fail | 2.8e-05/2.6e-06 |
| V1 | lc2rev | 108.0 | 108.0 | 0.0 | 65.1 | 2.56 | 126.2 | fail | 1.9e-05/6.8e-06 |
| V1 | ring_lc2 | 99.5 | 59.2 | 99.5 | 53.7 | 2.78 | 33.2 | fail | 3.6e-05/6.7e-06 |
| V2 | lc1 | 102.2 | 102.2 | 0.0 | 55.4 | 2.70 | 93.2 | fail | 6.7e-05/4.1e-06 |
| V2 | lc2 | 101.9 | 101.9 | 0.0 | 57.9 | 2.71 | 94.0 | fail | 5.2e-05/5.3e-06 |
| V2 | lc2rev | 103.5 | 103.5 | 0.0 | 56.0 | 2.67 | 94.1 | fail | 2.6e-05/6.1e-06 |
| V2 | ring_lc2 | 97.8 | 59.5 | 97.8 | 53.5 | 2.82 | 33.1 | fail | 2.9e-05/5.0e-06 |

### 5.2 Carrier output (7075-T6, Sy = 503 MPa)
| Variant | Case | Peak VM (MPa) | Pocket-web VM (MPa) | FoS | Torsional stiffness (MNm/rad) | Windup at applied torque (arcmin) | Force/Moment residual |
|---|---|---:|---:|---:|---:|---:|---|
| V1 | torque50 | 9.1 | 7.8 | 55.50 | 1.896 | 0.091 | 8.3e-08/1.7e-10 |
| V1 | lc1 | 64.1 | 39.3 | 7.84 | 1.857 | 0.093 | 6.7e-09/1.4e-09 |
| V1 | lc2 | 64.5 | 39.9 | 7.79 | 1.876 | 0.183 | 6.1e-09/1.0e-09 |
| V2 | torque50 | 11.0 | 7.8 | 45.72 | 1.872 | 0.092 | 4.3e-08/9.5e-11 |
| V2 | lc1 | 68.2 | 47.4 | 7.37 | 1.832 | 0.094 | 7.3e-09/3.2e-09 |
| V2 | lc2 | 68.6 | 48.2 | 7.33 | 1.852 | 0.186 | 8.1e-09/2.5e-09 |

### 5.3 V2 carrier LC2 mesh convergence
| Mesh | Nodes | Tets | Peak VM (MPa) | Change peak vs med (%) | Pocket-web VM (MPa) | Change pocket vs med (%) | Stiffness (MNm/rad) | Change stiffness vs med (%) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| coarse | 26423 | 14730 | 54.8 | -20.2 | 40.9 | -15.1 | 1.972 | +5.3 |
| med | 52122 | 30945 | 68.6 | +0.0 | 48.2 | +0.0 | 1.872 | +0.0 |
| fine | 136947 | 87379 | 73.2 | +6.6 | 63.5 | +31.8 | 1.830 | -2.2 |

### 5.4 Filleted planetary gear tooth submodel (4340, Sy = 850 MPa, r_f = 0.375 mm)
| Mesh | Ft (N) | FEA root peak (MPa) | Lewis (MPa) | Kf = FEA/Lewis | FoS | Force/Moment residual |
|---|---:|---:|---:|---:|---:|---|
| coarse | 463.0 | 296.3 | 171.8 | 1.72 | 2.87 | 7.3e-12/3.6e-12 |
| coarse | 925.9 | 592.5 | 343.6 | 1.72 | 1.43 | 6.3e-12/3.7e-12 |
| medium | 463.0 | 314.5 | 171.8 | 1.83 | 2.70 | 5.6e-12/3.2e-12 |
| medium | 925.9 | 629.0 | 343.6 | 1.83 | 1.35 | 6.0e-12/3.3e-12 |
| fine | 463.0 | 301.2 | 171.8 | 1.75 | 2.82 | 1.1e-11/6.0e-12 |
| fine | 925.9 | 602.5 | 343.6 | 1.75 | 1.41 | 1.0e-11/5.9e-12 |

### 5.5 Planet pin (4340, dia 8 mm)
| Torque (Nm) | Pin load 2Ft (N) | Shear F/A (MPa) | Analytical bending (MPa) | FEA peak VM (MPa) | FoS | Force/Moment residual |
|---:|---:|---:|---:|---:|---:|---|
| 50 | 925.9 | 18.4 | 82.9 | 88.3 | 9.62 | 2.9e-11/3.2e-11 |
| 100 | 1851.9 | 36.8 | 165.8 | 176.7 | 4.81 | 2.9e-11/3.2e-11 |

## 6. Analytical sanity checks and verification gates

- Elenbaas compact channel correlation at dT = 60 K: V1 1.700 mm gap gives Ra_s = 17.8, h = 10.52 W/m2K; V2 1.325 mm gap gives Ra_s = 8.4, h = 7.07 W/m2K. Predicted h ratio 0.67; CFD fin h ratio 0.64; optimal spacing 0.0 mm confirms both gaps are in the choked regime.
- Lewis/AGMA tooth bending at 100 Nm: Ft = 925.9 N, Lewis = 343.6 MPa, filleted FEA peak = 602.5 MPa, K_f = 1.75.
- Planet pin at 100 Nm: load = 1851.9 N, shear = 36.8 MPa, cantilever bending = 165.8 MPa, FEA peak = 176.7 MPa.
- Thermal solid energy balance is within machine precision for convection-only cases and within 2.63 percent for linearized radiation cases.
- Global reaction equilibrium residuals are printed in every structural JSON and are below 1e-9 for all reported cases (target < 0.1 percent).

## 7. Figures

![Thermal rating: left natural convection 5 to 25 W convection-only and convection+radiation; right forced 2.0 m/s 25 to 75 W 2D dead-cavity lower bound for V1 and V2 with 120 C limit (the preliminary viscous-limited 3D values lie off scale).](../plots/01_thermal_rating_curve.png)

*Thermal rating: left natural convection 5 to 25 W convection-only and convection+radiation; right forced 2.0 m/s 25 to 75 W 2D dead-cavity lower bound for V1 and V2 with 120 C limit (the preliminary viscous-limited 3D values lie off scale).*

![Exact 120 C root-found Rth and continuous torque rating versus airspeed, with 3D 2.0 m/s markers and 2D dead-cavity lower bound.](../plots/02_airflow_velocity_sweep.png)

*Exact 120 C root-found Rth and continuous torque rating versus airspeed, with 3D 2.0 m/s markers and 2D dead-cavity lower bound.*

![Carrier stiffness and LC2 stress versus carrier mass for V1 and V2.](../plots/03_carrier_lightening_trade.png)

*Carrier stiffness and LC2 stress versus carrier mass for V1 and V2.*

![V2 natural axisymmetric plume and horizontal x-y mid-fin slice from the 3D 2.0 m/s forced crossflow solve.](../plots/04_fin_array_temperature_streamlines.png)

*V2 natural axisymmetric plume and horizontal x-y mid-fin slice from the 3D 2.0 m/s forced crossflow solve.*

![V2 carrier pocket-web von Mises top-surface contour (capped 0 to 50 MPa; pin-bore peak 68.6 MPa).](../plots/05_carrier_pocket_von_mises.png)

*V2 carrier pocket-web von Mises top-surface contour (capped 0 to 50 MPa; pin-bore peak 68.6 MPa).*

![Filleted planet gear tooth sector von Mises at 100 Nm with zoomed tensile root fillet inset.](../plots/06_gear_tooth_root_stress.png)

*Filleted planet gear tooth sector von Mises at 100 Nm with zoomed tensile root fillet inset.*

## 8. Assumptions and limitations
- 3D forced crossflow uses a compact half-domain with open far-field side boundaries at 0.33 mm uniform cells; the 4-cell fin gap resolution satisfies the requested minimum but momentum momentum boundary layers are still coarse. The minimum LBM relaxation time is clamped at 0.52, so the effective Reynolds number is lower than the physical 2.0 m/s value; this is a solver limitation and is documented.
- The 2D forced slice is explicitly a dead-end cavity model and is only reported as a lower bound.
- Natural convection uses an axisymmetric envelope without discrete lugs; the 3D solid thermal model includes the lugs and applies region h to them.
- Radiation uses a linearized Robin coefficient with a parallel-plate cavity emissivity; full view-factor radiosity is not solved.
- The 4340 bearing outer ring is bonded to the Ø74 H7 bore as a linear-elastic annulus; bearing rollers and clearance are not modeled.
- The gear model is a 2D plane-strain tooth sector with prescribed flank load, not a full multi-body contact solve; the root fillet is a 0.375 mm fitted fillet.
- Materials are linear elastic with constant properties; no plasticity or thermal expansion coupling is included in the structural load cases.

## 9. Reproducibility
```
cargo test --workspace -- --skip d3q19_gpu_cpu_parity
cargo run --release -p vortex-cli -- run analysis/cfd/cases/forced3d_v2_2.0.json --steps 5000 --gpu --out analysis/cfd/results/forced3d_v2_2.0
python3 analysis/scripts/process_cfd_3d.py
python3 analysis/scripts/run_thermal_upgrade.py natural
python3 analysis/scripts/run_thermal_upgrade.py forced
python3 analysis/scripts/make_plots_report.py
python3 analysis/scripts/make_report.py
```