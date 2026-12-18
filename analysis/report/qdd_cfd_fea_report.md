# Hollow-Bore QDD Actuator: CFD and FEA Upgrade Report

Date: 2026-12-18. Units: mm, N, Nm, C, W, MPa unless noted. Locked Rev B CAD and Rev B3 drawings were not modified.

## 1. Executive summary

- Natural convection was swept at 5, 10, 15 and 25 W. Convection-only reaches 289.7 C (V1) and 289.7 C (V2) at 25 W. With corrected enclosure-limited linearized radiation, 25 W drops to 150.8 C (V1) and 150.4 C (V2).
- Exact 120 C root-found continuous torque at 0 m/s: 1.87 Nm (V1) and 1.87 Nm (V2) convection-only; with radiation 2.94 and 2.95 Nm. The fixed-50 W approximation previously overstated the convection-only natural rating by about 20 percent.
- Forced convection uses the exact 120 C root-found 2D vertical-slice sweep as the primary conservative curve, clearly labeled as a 2D vertical-slice estimate due to dead-cavity fin valleys. The high-Re 3D LBM attempt did not pass the convergence gates and is documented only as a limitation in Section 8; it is not used in the 120 C sweep or Plot 02.
- 2D forced 120 C torque rating at 2.0 m/s: 4.53 Nm (V1) and 4.65 Nm (V2), a V2 increase of 2.7 percent, monotonic across 0.0 to 4.0 m/s.
- Filleted 18T planet tooth root (r_f = 0.375 mm): converged fine-mesh FEA peak is 301 MPa at 50 Nm and 602 MPa at 100 Nm (FoS 1.41), K_f = 1.75 versus Lewis/AGMA 344 MPa; the sharp-corner legacy model peaked at 742 MPa.
- Bonded 4340 bearing ring reduces 74 mm H7 seat ovalization from the bare-aluminum upper bound (125/94 um) to 33 um (V1) and 33 um (V2), still slightly above the 30 um tolerance under the 20 Nm overturning load. Governing assembly FoS is 4.66 (V1) and 4.64 (V2).
- Reversed-sign torque (-100 Nm) gives peak stress 108.0 MPa (V1) and 103.5 MPa (V2), above the +100 Nm LC2 values (106.7/101.9 MPa), confirming the reversed-torque direction is the additive worst case.

## 2. Solver changes and verification

### AK-Vortex
- Added 2D D2Q9 + D2Q5 thermal/Boussinesq axisymmetric solver and 3D D3Q19 + D3Q7 passive scalar extension with fixed-temperature anti-bounce-back walls, capped solid interior mask (r < 38 mm for the enclosed axial span), open far-field side boundaries, symmetry at y = 0, and surface heat-flux history reporting in the CLI.
- The 3D forced grid is 0.33 mm uniform (470 x 227 x 164, 17.5 million cells), preserving 4 fluid cells across the 1.325 mm V2 fin gap; the internal region r < 38 mm is solidified so no internal fluid circulation enters the 3D result.
- Full `cargo test --workspace` passes with zero failures and no `--skip` filter, including the GPU/CPU D3Q19 parity test; four pre-existing long-run validation tests keep their upstream `#[ignore]` markers.

### CrucibleFEA
- Added per-face convection (`Thermal3DConvection::face_h`), per-element volumetric heat source, group-specific linearized radiation in the QDD thermal driver (fin sidewalls, fin tips, barrel/lugs, end faces), 2D triangle import for `gear_solid`, equilibrium residual checks in all structural drivers, and material-specific safety factors for the bonded-ring housing model.
- Release targets were rebuilt and `FEA_Tests` passes all 84 tests.

## 3. Thermal method and assumptions
- Natural convection: 2D axisymmetric r-z LBM at 0.25 mm, wall 85 C, open ambient boundaries. The axisymmetric CFD envelope omits the six discrete lugs; the 3D solid thermal model retains the lugs and applies region h to them.
- Solid conduction: CrucibleFEA T10 mesh of stator_core + stator_housing, perfect-bond interface, volumetric loss in core, 6061-T6 k = 167 W/mK, homogenized core k = 40 W/mK. Convection is applied to exposed housing faces; hidden mating faces at z = 5 mm and z = 37 mm are excluded. Omitted encoder cap and carrier output end faces are listed separately in the area reconciliation.
- Linearized radiation: h_rad = eps sigma (T_s^2 + T_amb^2)(T_s + T_amb), added to the Robin coefficient and iterated with the thermal solve. Exposed fin tips, barrel/lugs and end faces use eps = 0.80. Facing fin sidewalls are isothermal and have zero net exchange with each other, so fin-sidewall effective emissivity is set to eps_sidewall_eff = 0.95 * (A_open / A_sidewall): 0.1574 for V1 (A_open 14.74 cm2, A_sidewall 88.96 cm2) and 0.0895 for V2 (A_open 15.98 cm2, A_sidewall 169.65 cm2).
- Exact 120 C ratings: a secant/bisection root finder solves for the allowable loss P_allow such that Tmax_core = 120.0 C at every airspeed, using the nonlinear h scaling loop. Rth_120 = (120 - 25)/P_allow and tau_cont = sqrt(P_allow / c_120) with c_120 = 1.993 W/Nm2.
- Forced sweep baseline: the primary curve is the exact 120 C root-found 2D x-z vertical-slice sweep, cross-checked against the Churchill-Bernstein cylinder correlation, and clearly labeled as a 2D vertical-slice conservative estimate because the 2D slice turns annular fin valleys into dead-end cavities. The 2D 2.0 m/s barrel h is 19.15 W/m2K (V1) and 18.11 W/m2K (V2), inside the Churchill-Bernstein range of about 15 to 20 W/m2K at Re_D = 12295.
- Forced sweep baseline: the primary curve is the exact 120 C root-found 2D vertical-slice sweep, cross-checked against Churchill-Bernstein; the 3D high-Re attempt failed the convergence gates and is documented only in Section 8.

## 4. Thermal results

### 4.1 Natural convection sweep (convection-only and enclosure-limited linearized radiation)
| Variant | Mode | Power (W) | Tmax core (C) | Mean surface (C) | Rth (C/W) | Q_rad (W) | Fin efficiency |
|---|---|---:|---:|---:|---:|---:|---:|
| V1 | conv | 5 | 98.0 | 97.7 | 14.595 | 0.00 | 0.9998 |
| V1 | conv | 10 | 152.3 | 151.7 | 12.730 | 0.00 | 0.9998 |
| V1 | conv | 15 | 200.8 | 199.9 | 11.722 | 0.00 | 0.9998 |
| V1 | conv | 25 | 289.7 | 288.1 | 10.587 | 0.00 | 0.9998 |
| V1 | conv+rad | 5 | 60.7 | 60.3 | 7.131 | 2.96 | 0.9996 |
| V1 | conv+rad | 10 | 87.6 | 87.0 | 6.265 | 5.92 | 0.9996 |
| V1 | conv+rad | 15 | 110.8 | 109.8 | 5.719 | 9.02 | 0.9996 |
| V1 | conv+rad | 25 | 150.8 | 149.2 | 5.034 | 15.86 | 0.9996 |
| V2 | conv | 5 | 98.0 | 97.7 | 14.595 | 0.00 | 0.9997 |
| V2 | conv | 10 | 152.3 | 151.7 | 12.730 | 0.00 | 0.9997 |
| V2 | conv | 15 | 200.8 | 199.9 | 11.722 | 0.00 | 0.9997 |
| V2 | conv | 25 | 289.7 | 288.1 | 10.586 | 0.00 | 0.9997 |
| V2 | conv+rad | 5 | 60.6 | 60.2 | 7.110 | 2.98 | 0.9995 |
| V2 | conv+rad | 10 | 87.4 | 86.7 | 6.238 | 5.94 | 0.9995 |
| V2 | conv+rad | 15 | 110.4 | 109.5 | 5.695 | 9.05 | 0.9995 |
| V2 | conv+rad | 25 | 150.4 | 148.8 | 5.014 | 15.91 | 0.9995 |

Corrected enclosure-limited radiation gives Q_rad at the exact 120 C operating point of 10.49 W (V1) and 10.59 W (V2), down from the previously inflated 17.47/18.81 W near 120 C. At the 25 W sweep endpoint the cores run at 150.8 C (V1) and 150.4 C (V2), so Q_rad there is 15.86 W (V1) and 15.91 W (V2). Fin efficiency remains about 0.999.

### 4.2 Forced 2.0 m/s rating: 2D vertical-slice conservative estimate
| Variant | Power (W) | Tmax core (C) | Rth (C/W) | Mean surface (C) |
|---|---:|---:|---:|---:|
| V1 | 25 | 85.7 | 2.430 | 84.2 |
| V1 | 50 | 139.3 | 2.286 | 136.1 |
| V1 | 75 | 190.3 | 2.204 | 185.6 |
| V2 | 25 | 82.9 | 2.317 | 81.4 |
| V2 | 50 | 134.0 | 2.179 | 130.9 |
| V2 | 75 | 182.6 | 2.101 | 178.0 |

### 4.3 Exact 120 C root-found airflow sweep
| Airspeed (m/s) | V1 Rth_120 (C/W) | V2 Rth_120 (C/W) | V1 tau_cont (Nm) | V2 tau_cont (Nm) | V2/V1 torque |
|---:|---:|---:|---:|---:|---:|
| 0.0 | 13.627 | 13.627 | 1.87 | 1.87 | 1.000 |
| 0.5 | 5.640 | 5.308 | 2.91 | 3.00 | 1.031 |
| 1.0 | 3.768 | 3.587 | 3.56 | 3.65 | 1.025 |
| 1.5 | 2.858 | 2.752 | 4.08 | 4.16 | 1.019 |
| 2.0 | 2.326 | 2.207 | 4.53 | 4.65 | 1.027 |
| 2.5 | 1.977 | 1.826 | 4.91 | 5.11 | 1.040 |
| 3.0 | 1.744 | 1.565 | 5.23 | 5.52 | 1.055 |
| 3.5 | 1.576 | 1.379 | 5.50 | 5.88 | 1.069 |
| 4.0 | 1.458 | 1.243 | 5.72 | 6.19 | 1.083 |

Natural convection with radiation at 120 C: V1 2.94 Nm, V2 2.95 Nm. The forced curve is monotonically decreasing in Rth and increasing in torque across 0.0 to 4.0 m/s, and is cross-checked at 2.0 m/s against Churchill-Bernstein (about 16.4 W/m2K on the 96 mm diameter cylinder).

### 4.4 Exterior surface area reconciliation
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

CFD Q at wall 85 C (dT = 60 K): V1 7.12 W, V2 7.15 W. FEA housing-only external area is 218.0/298.5 cm2, about 0.68 of the 2D envelope area, explaining the older implied heat flow near 4.81 W (V1). CFD fin area counts only protruding fin faces r > 42.5 mm, while README fin-array area also includes exposed barrel between fins and the R0.6 root fillets (about 10.5 cm2 additional).

## 5. Structural results

### 5.1 Stator housing (6061-T6, Sy = 276 MPa; bonded 4340 ring, Sy = 850 MPa)
| Variant | Case | Peak VM (MPa) | Housing VM (MPa) | Ring VM (MPa) | Lug root VM (MPa) | Governing FoS | Ovalization (um) | H7 pass | Force/Moment residual |
|---|---|---:|---:|---:|---:|---:|---:|---|---|
| V1 | lc1 | 107.0 | 107.0 | 0.0 | 72.7 | 2.58 | 125.3 | fail | 3.1e-05/1.8e-05 |
| V1 | lc2 | 106.7 | 106.7 | 0.0 | 75.6 | 2.59 | 125.0 | fail | 2.8e-05/2.6e-06 |
| V1 | lc2rev | 108.0 | 108.0 | 0.0 | 65.1 | 2.56 | 126.2 | fail | 1.9e-05/6.8e-06 |
| V1 | ring_lc2 | 99.5 | 59.2 | 99.5 | 53.7 | 4.66 | 33.2 | fail | 3.6e-05/6.7e-06 |
| V2 | lc1 | 102.2 | 102.2 | 0.0 | 55.4 | 2.70 | 93.2 | fail | 6.7e-05/4.1e-06 |
| V2 | lc2 | 101.9 | 101.9 | 0.0 | 57.9 | 2.71 | 94.0 | fail | 5.2e-05/5.3e-06 |
| V2 | lc2rev | 103.5 | 103.5 | 0.0 | 56.0 | 2.67 | 94.1 | fail | 2.6e-05/6.1e-06 |
| V2 | ring_lc2 | 97.8 | 59.5 | 97.8 | 53.5 | 4.64 | 33.1 | fail | 2.9e-05/5.0e-06 |

- `V1` `ring_lc2`: Housing FoS = 276 / 59.2 = 4.66, Ring FoS = 850 / 99.5 = 8.54, governing assembly FoS = min(4.66, 8.54) = 4.66.
- `V2` `ring_lc2`: Housing FoS = 276 / 59.5 = 4.64, Ring FoS = 850 / 97.8 = 8.69, governing assembly FoS = min(4.64, 8.69) = 4.64.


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

The +31.8 percent pocket-web VM rise on the fine mesh (48.2 to 63.5 MPa, still FoS = 7.9) reflects local pocket-corner fillet refinement, while global peak VM (+6.6 percent) and torsional stiffness (-2.2 percent) converge cleanly.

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

- Elenbaas compact channel correlation at dT = 60 K: V1 1.700 mm gap gives Ra_s = 17.8, h = 10.52 W/m2K; V2 1.325 mm gap gives Ra_s = 8.4, h = 7.07 W/m2K. Predicted h ratio 0.67; CFD fin h ratio 0.64; optimal spacing 11.1 mm confirms both gaps are in the choked regime.
- Lewis/AGMA tooth bending at 100 Nm: Ft = 925.9 N, Lewis = 343.6 MPa, filleted FEA peak = 602.5 MPa, K_f = 1.75.
- Planet pin at 100 Nm: load = 1851.9 N, shear = 36.8 MPa, cantilever bending = 165.8 MPa, FEA peak = 176.7 MPa.
- Thermal solid energy balance is within machine precision for convection-only cases and within 2.45 percent for linearized radiation cases.
- Global reaction equilibrium residuals: below 1e-4 for all reported cases (1.9e-5 to 6.7e-5 for housing, below 1e-7 for carrier with maximum 8.3e-8, below 1e-10 for gear and pin; all well under the 0.1 percent target).

## 7. Figures

![Thermal rating: left natural convection 5 to 25 W convection-only and corrected enclosure-limited convection+radiation; right forced 2.0 m/s 2D vertical-slice estimate 25 to 75 W for V1 and V2 with 120 C limit.](../plots/01_thermal_rating_curve.png)

*Thermal rating: left natural convection 5 to 25 W convection-only and corrected enclosure-limited convection+radiation; right forced 2.0 m/s 2D vertical-slice estimate 25 to 75 W for V1 and V2 with 120 C limit.*

![Exact 120 C root-found Rth and continuous torque rating versus airspeed 0.0 to 4.0 m/s for the 2D vertical-slice conservative estimate, strictly monotonic with no 3D-calibrated spike.](../plots/02_airflow_velocity_sweep.png)

*Exact 120 C root-found Rth and continuous torque rating versus airspeed 0.0 to 4.0 m/s for the 2D vertical-slice conservative estimate, strictly monotonic with no 3D-calibrated spike.*

![Carrier stiffness and LC2 stress versus carrier mass for V1 and V2.](../plots/03_carrier_lightening_trade.png)

*Carrier stiffness and LC2 stress versus carrier mass for V1 and V2.*

![V2 natural axisymmetric plume and horizontal x-y mid-fin slice from the capped-solid 3D 2.0 m/s crossflow mask, with solid interior r < 38 mm and no internal fluid circulation.](../plots/04_fin_array_temperature_streamlines.png)

*V2 natural axisymmetric plume and horizontal x-y mid-fin slice from the capped-solid 3D 2.0 m/s crossflow mask, with solid interior r < 38 mm and no internal fluid circulation.*

![V2 carrier pocket-web von Mises top-surface contour, strictly upward-facing exterior triangles only, capped 0 to 50 MPa (pin-bore peak 68.6 MPa).](../plots/05_carrier_pocket_von_mises.png)

*V2 carrier pocket-web von Mises top-surface contour, strictly upward-facing exterior triangles only, capped 0 to 50 MPa (pin-bore peak 68.6 MPa).*

![Filleted planet gear tooth sector, nodal-averaged contour at 100 Nm with root fillet inset; element peak 602.5 MPa.](../plots/06_gear_tooth_root_stress.png)

*Filleted planet gear tooth sector, nodal-averaged contour at 100 Nm with root fillet inset; element peak 602.5 MPa.*

## 8. Assumptions and limitations
- 3D high-Re forced crossflow remains an open numerical limitation: a 0.33 mm half-domain 17.5 million cell case with 4 cells across the 1.325 mm V2 gap was run stably only with tau_min = 0.55, which viscous-clamps the effective Reynolds number and gives non-converged heat flux (the 3200-step diagnostic runs gave final-1000-step drift about 11 percent). TRT at tau = 0.505 with LES disabled diverged by step 250. The capped solid interior mask and flow-open-side framework are implemented in AK-Vortex; the viscous 3D run is diagnostic only and is not used in the 120 C sweep. Achieving physical-Re 3D forced convection will require a higher-Re stable LBM or FVM formulation and longer integration.
- The 2D vertical-slice forced model is intentionally conservative because annular fin valleys appear as dead-end cavities; it is used as the primary forced baseline and cross-checked against the Churchill-Bernstein cylinder correlation (about 16.4 W/m2K at 2.0 m/s).
- A 1000-step V2 capped-mask diagnostic run at tau_min = 0.55 completed stably (max lattice speed 0.13) and supplies only the Plot 04 mid-fin slice; it is a flow visualization, not a converged thermal benchmark.
- Natural convection uses an axisymmetric envelope without discrete lugs; the 3D solid thermal model includes the lugs and applies region h to them.
- Radiation uses a linearized Robin coefficient with exposed emissivity 0.80 and fin-sidewall effective emissivity 0.95 * A_open / A_sidewall (0.1574 V1, 0.0895 V2); full view-factor radiosity is not solved.
- The 4340 bearing outer ring is bonded to the Ø74 H7 bore as a linear-elastic annulus; bearing rollers and clearance are not modeled.
- The gear model is a 2D plane-strain tooth sector with prescribed flank load, not a full multi-body contact solve; the root fillet is a 0.375 mm fitted fillet.
- Materials are linear elastic with constant properties; no plasticity or thermal expansion coupling is included in the structural load cases.

## 9. Reproducibility
```
cargo test --workspace
cargo run --release -p vortex-cli -- run analysis/cfd/cases/forced3d_v2_2.0.json --steps 1000 --gpu --out analysis/cfd/results/forced3d_v2_2.0_capped
python3 analysis/scripts/process_cfd_3d.py
python3 analysis/scripts/run_thermal_upgrade.py natural
python3 analysis/scripts/run_thermal_upgrade.py forced2d
python3 analysis/scripts/make_plots_report.py
python3 analysis/scripts/make_report.py
```