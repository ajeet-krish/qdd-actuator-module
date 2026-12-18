# Hollow-Bore QDD Actuator Module

A compact, hollow-bore quasi-direct-drive (QDD) actuator module modeled as a locked 15-body solid in SolidCraft. The module combines a 4:1 single-stage planetary gearset, a continuous Ø14.0 mm central wire pass-through, an integrated cross-roller output bearing, and a finned 6061-T6 stator housing for high-cooling airflow. Revision B locks the 3D geometry, Revision B3 is the released three-sheet ASME Y14.5-2018 A3 drawing package, and this README is the project engineering report. It covers the CAD and DFM definition, thermal CFD/CHT, structural FEA, verification evidence, design implications, and standards traceability.

<p align="center">
  <img src="https://img.shields.io/badge/SolidCraft-3D_CAD-2F6FEB?style=flat-square" />
  <img src="https://img.shields.io/badge/ASME_Y14.5-2018-1F883D?style=flat-square" />
  <img src="https://img.shields.io/badge/ISO_2768-mK_General_Tolerances-8250DF?style=flat-square" />
  <img src="https://img.shields.io/badge/STEP-AP214_Export-EA580C?style=flat-square" />
  <img src="https://img.shields.io/badge/CHT_CFD-120C_Rating-18A6B8?style=flat-square" />
  <img src="https://img.shields.io/badge/FEA-Mesh_Converged-6C757D?style=flat-square" />
</p>

**Document status:** Revision B geometry (locked), Rev B3 drawings, analysis pass 2 (corrected enclosure-limited radiation, exact 120 C root-found ratings, filleted gear and bonded ring FEA, equilibrium gates, and plot refresh). **Model credibility status:** solution-verified with analytic, conservation, equilibrium, and mesh-sensitivity checks; not test-validated because no experimental data exist in the project. All thermal and structural performance values in this README are from the second-pass analysis; the first-pass fixed-power estimates are superseded.

| Document control | Value |
|---|---|
| Document | Engineering technical report and project README |
| Geometry | Revision B, locked, 15 closed bodies, V2 total volume 194207.67 mm^3 |
| Drawings | Rev B3, 3-sheet ASME Y14.5-2018 A3 package, Document status FOR MFG |
| Analysis baseline | Thermal: natural 5 to 25 W convection and convection plus radiation, exact 120 C root-found forced sweep 0 to 4 m/s, 2D vertical slice and capped 3D diagnostic. Structural: housing bare/ring/reversed, carrier convergence, filleted gear, pin |
| Validation status | Solution-verified; not test-validated |
| Primary evidence | `analysis/report/qdd_cfd_fea_report.md`, `analysis/results.json`, `audit/verification.json` |
| Revision history | Rev B CAD locked. Rev B3 drawing cleanup. Analysis pass 2: enclosure-limited radiation, root-found 120 C ratings, filleted gear r_f = 0.375 mm, bonded 4340 bearing ring, reversed-torque check, equilibrium gates, plot and report refresh. |

---

## Visual Overview

### CAD Assembly and Section Views

<p align="center">
  <img src="screenshots/qdd_v2_high_cooling_light/qdd_v2_high_cooling_light_quarter_section_iso.png" alt="Rev B high cooling light QDD actuator module quarter section isometric view" width="100%"/>
  <br/>
  <em>Rev B high cooling light quarter section: finned stator housing, 4:1 planetary gearset, cross-roller output bearing, and hollow rotor shaft with continuous Ø14.0 mm bore.</em>
</p>

<table>
  <tr>
    <td width="50%" align="center">
      <img src="screenshots/qdd_v2_high_cooling_light/qdd_v2_high_cooling_light_front_iso.png" alt="Rev B front isometric view" width="100%"/>
      <br/>
      <em>Front isometric view: output flange, six M5 mounting holes on Ø50.0 mm BCD, and Ø58.0 h6 bearing journal.</em>
    </td>
    <td width="50%" align="center">
      <img src="screenshots/qdd_v2_high_cooling_light/qdd_v2_high_cooling_light_rear_iso.png" alt="Rev B rear isometric view" width="100%"/>
      <br/>
      <em>Rear isometric view: encoder cap, six M2.5 rear cap holes on Ø82.0 mm BCD, and cooling-fin tips.</em>
    </td>
  </tr>
</table>

<p align="center">
  <img src="screenshots/qdd_v2_high_cooling_light/qdd_v2_high_cooling_light_section_xz.png" alt="Rev B XZ section view showing internal stack" width="100%"/>
  <br/>
  <em>XZ section: axial stack, planetary mesh, hollow bore, rotor support bearings, and rear bearing seats.</em>
</p>

### Variant Comparison

<table>
  <tr>
    <td width="50%" align="center">
      <img src="screenshots/qdd_v1_baseline/qdd_v1_baseline_quarter_section_iso.png" alt="Variant 1 baseline quarter section" width="100%"/>
      <br/>
      <em>Variant 1 baseline: 4 fins, 1.8 mm thick, 1.700 mm gap, 120.48 cm^2 fin-array wetted area.</em>
    </td>
    <td width="50%" align="center">
      <img src="screenshots/qdd_v2_high_cooling_light/qdd_v2_high_cooling_light_quarter_section_iso.png" alt="Variant 2 high cooling light quarter section" width="100%"/>
      <br/>
      <em>Variant 2 high cooling light: 5 fins, 1.4 mm thick, 1.325 mm gap, 201.13 cm^2 fin-array wetted area, deeper carrier pockets.</em>
    </td>
  </tr>
</table>

### Drawing Package Previews

<table>
  <tr>
    <td width="50%" align="center">
      <img src="drawings/QDD-401-ASSY_revB3.png" alt="Sheet 1 QDD-401-ASSY assembly drawing" width="100%"/>
      <br/>
      <em>Sheet 1, QDD-401-ASSY: front base view, Section A-A, Section P-P, isometric view, and 11-item BOM.</em>
    </td>
    <td width="50%" align="center">
      <img src="drawings/QDD-401-001_revB3.png" alt="Sheet 2 QDD-401-001 stator housing drawing" width="100%"/>
      <br/>
      <em>Sheet 2, QDD-401-001: stator housing, Section B-B, Detail C at 1.5:1, and bore and fin GD&T.</em>
    </td>
  </tr>
</table>

<p align="center">
  <img src="drawings/QDD-401-002_revB3.png" alt="Sheet 3 QDD-401-002 carrier output drawing" width="100%"/>
  <br/>
  <em>Sheet 3, QDD-401-002: carrier output, front and rear views, Section D-D, Section E-E, and pocket and pin-bore GD&T.</em>
</p>

<p align="center"><em>Rev B3 ASME Y14.5-2018 A3 drawing package. Combined vector PDF at <code>drawings/qdd_v2_drawing_package_revB3.pdf</code>.</em></p>

### CFD and FEA Analysis Highlights

<table>
  <tr>
    <td width="50%" align="center">
      <img src="analysis/plots/01_thermal_rating_curve.png" alt="Thermal rating curves for natural convection and forced 2.0 m/s 2D estimate" width="100%"/>
      <br/>
      <em>Thermal rating: natural 5 to 25 W convection-only reaches 289.7 C at 25 W; enclosure-limited radiation lowers 25 W to 150.8 C (V1) and 150.4 C (V2). Exact 120 C torque is 1.87 Nm natural convection-only and 2.94/2.95 Nm with radiation.</em>
    </td>
    <td width="50%" align="center">
      <img src="analysis/plots/02_airflow_velocity_sweep.png" alt="Exact 120 C root-found airflow sweep of Rth and continuous torque" width="100%"/>
      <br/>
      <em>Exact 120 C root-found airflow sweep, 2D vertical-slice conservative estimate: continuous torque rises monotonically from 1.87 Nm at 0 m/s to 4.53/4.65 Nm at 2.0 m/s and 5.72/6.19 Nm at 4.0 m/s.</em>
    </td>
  </tr>
  <tr>
    <td width="50%" align="center">
      <img src="analysis/plots/04_fin_array_temperature_streamlines.png" alt="Fin array temperature contours and streamlines" width="100%"/>
      <br/>
      <em>Fin array thermal field: V2 natural axisymmetric plume and capped-solid 3D mid-fin x-y slice at 2.0 m/s with solid interior r < 38 mm and zero internal fluid circulation.</em>
    </td>
    <td width="50%" align="center">
      <img src="analysis/plots/03_carrier_lightening_trade.png" alt="Carrier stiffness and LC2 stress versus carrier mass" width="100%"/>
      <br/>
      <em>Carrier lightening trade: V2 removes 3.3 g with stiffness 1.872 versus 1.896 MNm/rad, while LC2 peak von Mises rises from 64.5 to 68.6 MPa (FoS 7.79 to 7.33).</em>
    </td>
  </tr>
  <tr>
    <td width="50%" align="center">
      <img src="analysis/plots/05_carrier_pocket_von_mises.png" alt="V2 carrier pocket-web von Mises stress contour at LC2" width="100%"/>
      <br/>
      <em>V2 carrier pocket-web von Mises at LC2, capped 0 to 50 MPa (pin-bore peak 68.6 MPa), rendered on upward-facing exterior triangles with hidden-face culling.</em>
    </td>
    <td width="50%" align="center">
      <img src="analysis/plots/06_gear_tooth_root_stress.png" alt="Filleted planet gear tooth root stress at 100 Nm" width="100%"/>
      <br/>
      <em>Filleted 18T planet tooth sector, r_f = 0.375 mm, at 100 Nm: nodal-averaged contour with root fillet inset; element peak 602.5 MPa, K_f = 1.75, FoS 1.41 against 4340 yield.</em>
    </td>
  </tr>
</table>

---

## Contents

1. [Project Summary](#project-summary)
2. [Product Breakdown](#product-breakdown)
3. [Configuration, Drawings, and Manufacturing](#configuration-drawings-and-manufacturing)
4. [Analysis Requirements and Verification Basis](#analysis-requirements-and-verification-basis)
5. [Thermal CFD and CHT Analysis](#thermal-cfd-and-cht-analysis)
6. [Structural FEA](#structural-fea)
7. [Analysis Verification and Quality Gates](#analysis-verification-and-quality-gates)
8. [Design Implications and Real-World Usage](#design-implications-and-real-world-usage)
9. [Limitations and Risks](#limitations-and-risks)
10. [Standards Traceability](#standards-traceability)
11. [References](#references)
12. [Reproducibility and Project Structure](#reproducibility-and-project-structure)
13. [Documentation](#documentation)
14. [Appendices](#appendices)

---

## Project Summary

The QDD actuator is a single-stage planetary actuator with a 4:1 reduction (18T sun gear, three 18T planet gears, 54T ring gear, module 1.25 mm). The rotor shaft is hollow with a continuous Ø14.0 mm central bore so wiring can pass through the module and downstream joint. The output carrier rides on a cross-roller bearing and transfers torque through a flange with six M5 mounting holes on a Ø50.0 mm bolt circle.

The stator housing is the structural and thermal backbone of the assembly. It carries the internal 54T ring gear, the stator core, the front support bearing seats, and an integral fin array for forced or natural convection cooling. Six mounting lugs with Ø4.5 mm through holes on a Ø106.0 mm bolt circle position the module in the parent structure. The stator housing is machined from 6061-T6 aluminum and Type II clear anodized; the carrier output is machined from 7075-T6 aluminum and finished with Type III hard black anodize on the wearing surfaces.

Revision B is the Design for Manufacturing (DFM) release applied across both variants. The common DFM changes include the relocated mounting lugs and rear flange ring, the encoder cap clearance layout, the shared cooling-fin zone, and the two plain annular rotor support bearings. Variant 2 (`qdd_v2_high_cooling_light`) is the selected manufacturing release. It uses the taller, thinner, tighter-pitch 5-fin array and deeper carrier lightening pockets while keeping the external envelope and mounting interfaces unchanged. The Rev B geometry in `variants/qdd_v2_high_cooling_light.sc` is locked for the drawing release. The final verified solid has 15 closed watertight bodies and a total model volume of 194207.67 mm^3.

### Decision Summary

| Decision item | Result | Design effect |
|---|---|---|
| Manufacturing release variant | V2 high cooling light, 5 fins with 1.325 mm gap, 201.13 cm^2 fin area, 78.22 g carrier | Larger cooling area and 3.3 g lighter carrier; 877.34 g total mass versus 869.99 g for V1 |
| Continuous torque at 120 C | Natural convection 1.87 Nm both; natural plus radiation 2.94/2.95 Nm; forced 2.0 m/s 2D estimate 4.53/4.65 Nm; 4.0 m/s 5.72/6.19 Nm | Forced airflow above about 1 m/s is required for continuous torque above 3 Nm; V2 advantage grows with airflow |
| 3D forced CFD | High-Re 3D LBM did not pass convergence gates; 2D vertical slice retained as conservative primary curve | Ratings are conservative, and 3D h is not used for sizing |
| Enclosure radiation | Fin-sidewall effective emissivity 0.1574 (V1) and 0.0895 (V2); Q_rad at 120 C is 10.49/10.59 W | Radiation reduces 120 C natural torque from 1.87 to 2.94/2.95 Nm; full view-factor radiosity is not solved |
| Bearing seat ovalization | Bare housing 125/94 um; bonded 4340 ring 33.2/33.1 um; requirement 30 um | Bonded ring cuts ovalization by about 73% and raises governing housing FoS to 4.66/4.64, but the 30 um target still needs a design action |
| Reversed torque | -100 Nm gives 108.0/103.5 MPa versus +100 Nm 106.7/101.9 MPa | Size the housing lug and ring-gear load path for the reversed-torque worst case |
| Planet tooth root | r_f = 0.375 mm fillet reduces peak from 742 to 602.5 MPa at 100 Nm; FoS 1.41, K_f = 1.75 | Fillet is required; root stress remains the tightest structural margin in the load set |
| Carrier lightening | V2 pocket depth 7.5 mm saves 3.3 g; stiffness 1.872 versus 1.896 MNm/rad; LC2 peak 68.6 versus 64.5 MPa | Acceptable trade with FoS 7.33; pocket-corner mesh sensitivity needs control |
| Credibility | Solution-verified; not test-validated | Perform thermal, torque, and bearing-seat validation tests before high-volume release |

### Headline Performance Summary

| Metric | V1 baseline | V2 high cooling light |
|---|---:|---:|
| Continuous torque at 120 C, natural convection (Nm) | 1.87 | 1.87 |
| Continuous torque at 120 C, natural convection plus radiation (Nm) | 2.94 | 2.95 |
| Continuous torque at 120 C, 2.0 m/s forced 2D estimate (Nm) | 4.53 | 4.65 |
| Continuous torque at 120 C, 4.0 m/s forced 2D estimate (Nm) | 5.72 | 6.19 |
| Rth_120 at 2.0 m/s (C/W) | 2.326 | 2.207 |
| Peak stator core at 25 W natural convection only (C) | 289.7 | 289.7 |
| Peak stator core at 25 W natural convection plus radiation (C) | 150.8 | 150.4 |
| Fin-array wetted area (cm^2) | 120.48 | 201.13 |
| Housing LC2 peak VM, bare / housing in bonded-ring case (MPa) | 106.7 / 59.2 | 101.9 / 59.5 |
| Planet tooth root peak VM at 100 Nm (MPa) | 602.5 | 602.5 |
| Carrier LC2 peak VM (MPa) | 64.5 | 68.6 |
| Total estimated mass (g) | 869.99 | 877.34 |

The complete thermal and structural result sets, assumptions, and figures are in [`analysis/report/qdd_cfd_fea_report.md`](analysis/report/qdd_cfd_fea_report.md), with machine-readable values in `analysis/results.json`.

---

## Product Breakdown

| Subsystem | Geometry and bodies | Function |
|---|---|---|
| Stator housing | 6061-T6 aluminum, finned OD, 6 mounting lugs on Ø106.0 mm BCD, Ø74.0 H7 bearing seat, Ø76.0 H7 stator bore, 4 or 5 fins in Z = 8.7 to 21.0 mm | Structural backbone, ring-gear carrier, bearing seat, and primary heat rejection surface |
| Stator core | Composite copper-iron annular core, 30.773 cm^3 | Electromagnetic loss source; modeled as volumetric heat input from 5 to 25 W |
| Rotor and sun shaft | 4340 steel, 18T sun gear, continuous Ø14.0 mm hollow bore from Z = 2.2 to 33.3 mm | Torque input and wire pass-through; L2 bearing support |
| Planetary stage | Three 18T planet gears and three Ø8.0 mm planet pins, 4340 steel, 4:1 reduction | Torque multiplication to the output carrier |
| Carrier output | 7075-T6 aluminum, three Ø8.00 H7 pin bores on Ø45.0 mm BCD, six M5 x 7.0 DP holes on Ø50.0 mm BCD, Ø58.0 h6 journal, pockets 3.0/7.5 mm deep | Output torque transfer and cross-roller bearing support |
| Output bearing and retainer | 4340 steel cross-roller bearing envelope, 6061-T6 aluminum retainer ring | Carries output radial, moment, and axial loads; retained to the housing |
| Encoder cap and rotor bearings | 6061-T6 aluminum encoder cap, two 4340 annular bearings ID 18.0 / OD 28.0 x 4.0 mm | Closes the rear cavity, supports the rotor shaft, and positions the encoder interface |

The 15 solid bodies fall into 11 named component groups: stator_housing, stator_core, rotor_sun_shaft, planet_1 through planet_3, planet_pin_1 through planet_pin_3, carrier_output, output_bearing, bearing_retainer_ring, encoder_cap, rotor_bearing_rear, and rotor_bearing_front.

### Key Dimensions

| Parameter | Value |
|---|---|
| Overall envelope X x Y x Z | 103.799 x 118.000 x 42.000 mm |
| Central clear bore | Ø14.0 mm continuous through encoder cap, rotor, and carrier |
| Gearset | 4:1, module 1.25 mm, 18T sun, 3 x 18T planet, 54T ring |
| Mounting lugs | 6 x Ø4.5 mm through holes on Ø106.0 mm BCD, Ø118.0 mm tip envelope |
| Output flange | 6 x M5 x 0.8 x 7.0 DP on Ø50.0 mm BCD |
| Stator bore and bearing seat | Ø76.0 H7 stator bore; Ø74.0 H7 bearing seat |
| Carrier bearing journal | Ø58.0 h6 (-0.000/-0.019) |
| Cooling fin zone | Z = 8.7 to 21.0 mm; V1 4 fins, 1.8 mm thick, 1.700 mm gap; V2 5 fins, 1.4 mm thick, 1.325 mm gap |
| Rear flange and cap bolts | Rear flange Ø88.0 mm OD, Z = 5.0 to 8.0 mm; 6 x M2.5 x 3.0 DP on Ø82.0 mm BCD |
| Revolute interfaces | Rotor rear bearing at Z = 2.0 to 6.0 mm; rotor front bearing at Z = 29.5 to 33.5 mm |
| Total model volume | V1 191438.44 mm^3; V2 194207.67 mm^3 |
| Total estimated mass | V1 869.99 g; V2 877.34 g |

---

## Configuration, Drawings, and Manufacturing

### Variant Configurations

| Parameter or check | Variant 1: qdd_v1_baseline | Variant 2: qdd_v2_high_cooling_light |
|---|---:|---:|
| fin_height (mm) | 4.0 | 6.0 |
| fin_count | 4 | 5 |
| fin_thickness (mm) | 1.8 | 1.4 |
| fin_zone Z range (mm) | 8.7 to 21.0 | 8.7 to 21.0 |
| fin_pitch (mm) | 3.500 | 2.725 |
| fin_gap (mm) | 1.700 | 1.325 |
| carrier_pocket_depth (mm) | 3.0 | 7.5 |
| mount_bcd (mm) | 106.0 | 106.0 |
| mount_lug_od (mm) | 118.0 | 118.0 |
| rear_flange_od (mm) | 88.0 | 88.0 |
| rear_bolt_bcd (mm) | 82.0 | 82.0 |
| rear_bolt_depth (mm) | 3.0 | 3.0 |
| encoder_cap_od (mm) | 88.0 | 88.0 |
| Solid body count | 15 of 15 watertight | 15 of 15 watertight |
| Pairwise interference | 0 overlaps | 0 overlaps |
| Total mass (g) | 869.99 | 877.34 |
| Fin-array wetted area (cm^2) | 120.479 | 201.131 |
| Total external air-wetted area (cm^2) | 211.364 | 292.016 |

Fin-array wetted area includes fin tips, both side faces of every fin, exposed barrel between fins, and the R0.6 fin root fillets in the fin zone. Total external area includes all air-wetted stator_housing exterior surfaces including the rear flange ring and lugs, and excludes bores, holes, and mating faces.

### Bill of Materials

| # | Body or part | Qty | Material | Unit mass V1 (g) | Unit mass V2 (g) | Manufacturing or note |
|---|---|---|---:|---:|---:|---|
| 1 | stator_housing | 1 | 6061-T6 aluminum | 166.39 | 177.07 | CNC milling and turning; integral fins and lugs |
| 2 | stator_core | 1 | Composite copper-iron | 233.88 | 233.88 | Laminated core assembly |
| 3 | rotor_sun_shaft | 1 | 4340 steel | 122.56 | 122.56 | Turning, hobbing, heat treat, journal grinding |
| 4 | planet gear | 3 | 4340 steel | 18.27 | 18.27 | Hobbing, heat treat, bore and face grinding |
| 5 | planet pin | 3 | 4340 steel | 4.93 | 4.93 | Turning, heat treat, centerless grinding |
| 6 | carrier_output | 1 | 7075-T6 aluminum | 81.54 | 78.22 | CNC milling and turning; lightening pockets milled |
| 7 | output_bearing | 1 | 4340 steel | 88.66 | 88.66 | Cross-roller bearing envelope; ground raceways |
| 8 | bearing_retainer_ring | 1 | 6061-T6 aluminum | 18.39 | 18.39 | CNC turning and drilling; Type II anodize |
| 9 | encoder_cap | 1 | 6061-T6 aluminum | 66.27 | 66.27 | CNC turning and milling; Type III anodize |
| 10 | rotor_bearing_rear | 1 | 4340 steel | 11.34 | 11.34 | Plain annular bearing, ID 18 / OD 28 x 4.0 mm |
| 11 | rotor_bearing_front | 1 | 4340 steel | 11.34 | 11.34 | Plain annular bearing, ID 18 / OD 28 x 4.0 mm |
| | **Total** | | | **869.99** | **877.34** | |

Unit masses are computed from the final filleted solid volumes and assigned material densities: 6061-T6 aluminum 2700 kg/m^3, 7075-T6 aluminum 2810 kg/m^3, 4340 steel 7850 kg/m^3, composite copper-iron core 7600 kg/m^3.

### Design, DFM, and Material Summary

| Item | Configuration or requirement |
|---|---|
| Mounting lugs | Moved to Ø106.0 mm BCD with Ø118.0 mm tip envelope so the six Ø4.5 mm through holes sit 5.0 mm radially outboard of the Ø96.0 mm fin tips |
| Rear flange ring | Added to stator_housing, Ø88.0 mm OD from Z = 5.0 to 8.0 mm; rear M2.5 blind holes on Ø82.0 mm BCD, 3.0 mm deep, 1.75 mm minimum wall |
| Encoder cap | Ø88.0 mm OD with Ø2.8 mm clearance holes on Ø82.0 mm BCD, leaving a 1.6 mm outer wall |
| Cooling-fin zone | Both variants use Z = 8.7 to 21.0 mm so the first fin R0.6 root fillet retains a 0.1 mm barrel land above the flange step |
| Rotor support bearings | Two plain annular bearings ID 18.0 / OD 28.0 x 4.0 mm: rear at Z = 2.0 to 6.0 mm in the encoder cap boss, front at Z = 29.5 to 33.5 mm in the carrier counterbore |
| Rotor axial clearances | 0.5 mm at rear web, 0.2 mm at front counterbore floor; continuous Ø14.0 mm bore remains open through all seats |
| Gear mesh and pockets | Gear mesh minimum flank clearance about 0.070 mm per side; carrier pockets 3.0 mm (V1) and 7.5 mm (V2) deep |
| Finishing | Stator housing clear anodize Type II; carrier output hard black anodize Type III on wearing surfaces; gear and pin surfaces ground |
| Housing material | 6061-T6 aluminum, E = 69 GPa, Sy = 276 MPa, k = 167 W/mK; housing is the main structural and thermal body |
| Output carrier material | 7075-T6 aluminum, E = 71.7 GPa, Sy = 503 MPa; deeper V2 pockets reduce mass while retaining stiffness |

### Drawing Package and Release Status

Three standalone single-sheet ISO A3 drawings follow ASME Y14.5-2018 and ISO 2768-mK. Each sheet is saved as a vector PDF and a 300 DPI PNG; the combined package PDF is `drawings/qdd_v2_drawing_package_revB3.pdf`. Detailed sheet callouts, drafting cleanup history, and file verification notes are in Appendix B.

| Sheet | Drawing | Title | Sheet contents | Scale |
|---|---|---|---|---|
| 1/3 | `QDD-401-ASSY` | HOLLOW-BORE QDD ACTUATOR ASSY | Front base view, Section A-A, Section P-P, isometric view, manual 11-item BOM, balloons 1 through 11, assembly notes | 1:1, views as noted |
| 2/3 | `QDD-401-001` | STATOR HOUSING | Front view (+Z), Section B-B, Detail C enlarged full section 1.5:1, isometric view, manufacturing notes | AS NOTED |
| 3/3 | `QDD-401-002` | CARRIER OUTPUT | Front view (+Z), Rear view (-Z), Section D-D, Section E-E, isometric view, manufacturing notes | 1.5:1 |

**General tolerance audit note:** the released Rev B3 drawings cite ISO 2768-mK. Industry standards summaries checked in December 2026 indicate that ISO 2768-1:1989 was withdrawn in November 2026 and replaced by ISO 2768:2026, and ISO 2768-2:1989 was withdrawn in February 2021 and replaced by ISO 22081:2021. These changes were not confirmed on the ISO catalogue website, and the released drawings were not modified. Confirm the applicable edition before the next drawing revision.

### Geometry and Model Quality Checks

| Check | V1 | V2 |
|---|---|---|
| Named component groups | 11 | 11 |
| Solid body count | 15, all closed and watertight | 15, all closed and watertight |
| Interference scan overlaps | 0 of 43 pairs | 0 of 43 pairs |
| Unchecked clearance pairs | 0 | 0 |
| Continuous hollow bore | Pass, Ø14.0 mm | Pass, Ø14.0 mm |
| Coaxial bolt patterns | Pass, concentric to datum axis | Pass, concentric to datum axis |
| Gear mesh flank clearance | About 0.070 mm per side | About 0.070 mm per side |
| Fin-to-lug axial clearance | 0.4 mm | 0.4 mm |
| Rotor rear / front axial clearance | 0.5 / 0.2 mm | 0.5 / 0.2 mm |
| Overall bounding box | 103.799 x 118.000 x 42.000 mm | 103.799 x 118.000 x 42.000 mm |
| Final solid volume | 191438.44 mm^3 | 194207.67 mm^3 |

### Study Data Package

| File | Bodies | Intended use |
|---|---|---|
| `qdd_actuator_master.sc` | 15 | Baseline master model and parametric source |
| `variants/qdd_v2_high_cooling_light.sc` | 15 | Locked Rev B high cooling light manufacturing release |
| `exports/qdd_v1_baseline/qdd_v1_baseline_assembly.step` | 15 | V1 CAD exchange, mass properties, and full assembly review |
| `exports/qdd_v2_high_cooling_light/qdd_v2_high_cooling_light_assembly.step` | 15 | V2 CAD exchange, mass properties, and full assembly review |
| `analysis/meshes/` | Submodels | T10 thermal, housing, carrier, gear, and pin meshes for CrucibleFEA |
| `analysis/cfd/cases/` and `analysis/cfd/results/` | Fluid envelopes | Natural, 2D forced slice, and capped 3D crossflow cases and results |
| `audit/verification.json` | Machine-readable | Body counts, volumes, assigned masses, clearances, and drawing release checks |

All SolidCraft geometry uses Z as the actuator rotation axis, with the output flange facing +Z.

---

## Analysis Requirements and Verification Basis

The project was checked against the following requirements and evidence. Project-defined gates are labeled as project requirements; standards citations identify the reporting and verification framework, not formal certification. The 120 C winding limit, 100 Nm load case, 20 Nm overturning moment, 30 um H7 seat ovalization target, and 5 to 25 W loss range are project inputs; confirm them against the responsible drivetrain and thermal requirements before production release.

| ID | Requirement or acceptance criterion | Verification method | Result | Basis or source |
|---|---|---|---|---|
| R1 | 15 closed watertight bodies, zero interference, continuous Ø14.0 mm bore, all clearances positive | SolidCraft rebuild, metric checker, audit JSON | PASS for both variants | Project geometry requirement; ASME Y14.5-2018 and ASME Y14.100-2017 document control |
| R2 | Three-sheet ASME Y14.5-2018 A3 drawing package, Rev B3, ISO 2768-mK general note | Drawing build, vector PDF merge, sheet checks, 300 DPI visual inspection | PASS; ISO 2768 edition audit note remains open | ASME Y14.5-2018; ASME Y14.24-2020; ASME Y14.34-2013; ISO 2768-mK project note |
| R3 | Solid thermal energy balance within 1 percent for convection cases; radiation residual documented | CrucibleFEA conduction solver with linearized radiation iteration | Convection near machine precision; radiation max 2.45 percent; PASS with radiation residual note | Project thermal gate; ASME V&V 20-2009 conservation check |
| R4 | Exact 120 C root-found continuous torque at every airspeed 0 to 4.0 m/s | Secant/bisection root finder on P_allow, Rth_120 = 95/P_allow, tau_cont = sqrt(P_allow/1.993) | T_check within 0.25 C of 120.0 C across sweep; PASS | Project rating gate; nonlinear h scaling verified by iteration |
| R5 | Realistic natural radiation, enclosure-limited Q_rad near 10 to 11 W at 120 C | Fin-sidewall effective emissivity 0.95 A_open/A_sidewall; exposed eps 0.80 | 10.49 W (V1), 10.59 W (V2); PASS with linearized Robin limitation | Project thermal gate; Incropera radiation exchange |
| R6 | Forced 2.0 m/s barrel h cross-checked against Churchill-Bernstein; sweep monotonic | 2D axisymmetric x-z slice and analytic cylinder correlation | Barrel h 19.15/18.11 W/m2K at Re_D = 12295, inside 15 to 20 range; monotonic 0 to 4 m/s; PASS | Project forced convection gate; Churchill-Bernstein correlation |
| R7 | 3D forced high-Re crossflow: final-1000-step heat-flux drift below 2 percent and monotonic calibrated rating | 0.33 mm half-domain D3Q19 + D3Q7 LBM, 4 cells across 1.325 mm gap, capped solid interior | NOT MET: about 11 percent drift at tau_min = 0.55; TRT at tau = 0.505 diverged at step 250; 3D not used for ratings | Project CFD gate; ASME V&V 20-2009; Path B conservative 2D baseline |
| R8 | FEA global reaction equilibrium below 0.1 percent for every reported case | Applied versus reaction force and moment check in CrucibleFEA | Max 6.7e-5 housing, 8.3e-8 carrier, below 1e-10 gear and pin; PASS | Project FEA gate; ASME V&V 10-2019 equilibrium check |
| R9 | Carrier V2 LC2 three-mesh convergence | Coarse, medium, fine T10 meshes; peak VM, pocket-web VM, torsional stiffness | Peak +6.6 percent, pocket web +31.8 percent, stiffness -2.2 percent on fine mesh; reported with pocket note | Project mesh-sensitivity check; ASME V&V 10-2019 |
| R10 | Filleted gear tooth root three-mesh convergence at 50 and 100 Nm | 2D plane-strain tooth sector, r_f = 0.375 mm, coarse/medium/fine meshes | Fine peak 301.2/602.5 MPa; K_f = 1.75; FoS 1.41 at 100 Nm; PASS with mesh scatter | Project gear gate; Lewis/AGMA sanity check |
| R11 | 74 mm H7 bearing seat ovalization below 30 um under 20 Nm overturning moment | Housing FEA, bare and bonded 4340 ring models | Bare 125/94 um; bonded ring 33.2/33.1 um; FAIL target by about 10 percent, design action open | Project bearing-seat requirement; ASME V&V 10-2019 |
| R12 | Reversed torque direction checked at -100 Nm | Housing FEA with reversed ring-gear torque and same 500 N and 20 Nm loads | Peak 108.0/103.5 MPa exceeds +100 Nm 106.7/101.9 MPa; PASS and worst case identified | Project load-case requirement |
| R13 | Solver and driver regression tests | Automated test suites and analytic correlations | AK-Vortex workspace passes with zero failures (4 upstream ignored long validation tests); CrucibleFEA 84 of 84 tests pass | Software verification; NASA-STD-7009B verification evidence |
| R14 | Validation status stated explicitly | Assessment of available test data | Solution-verified, not test-validated; no experimental dataset exists | ASME V&V 20-2009; ASME V&V 10-2019; NASA-STD-7009B; AIAA G-077-1998 |
| R15 | Plot and report numerical agreement | Six 300 DPI plots regenerated and inspected against results JSON and report | PASS; all six figures match `analysis/results.json` | Project quality gate |

---

## Thermal CFD and CHT Analysis

### Scope and Method

- **Natural convection CFD:** AK-Vortex 2D axisymmetric r-z D2Q9 flow plus D2Q5 thermal/Boussinesq solver at 0.25 mm, wall 85 C, ambient 25 C, open ambient boundaries, for both variants and 5, 10, 15, 25 W core loss. The axisymmetric envelope omits the six discrete lugs; the 3D solid thermal model retains the lugs and applies region h to them.
- **Solid conduction and CHT:** CrucibleFEA T10 mesh of stator_core plus stator_housing, perfect-bond interface, per-element volumetric loss in the core, 6061-T6 k = 167 W/mK, homogenized core k = 40 W/mK. Convection uses region h from the CFD: natural CFD fin/barrel/cap h is 3.02/2.85/4.52 W/m2K (V1) and 1.93/2.51/4.37 W/m2K (V2). The nonlinear h scaling loop iterates h with surface temperature using a 0.25 exponent for natural convection and 0.10 for forced convection.
- **Exposed surface basis:** hidden mating faces at Z = 5 mm and Z = 37 mm are excluded. Omitted encoder cap and carrier output end faces are reported separately in the area reconciliation. The housing-only FEA external area is 217.96/298.49 cm^2 for V1/V2.
- **Linearized radiation:** h_rad = eps sigma (T_s^2 + T_amb^2)(T_s + T_amb), added to the Robin coefficient and iterated with the thermal solve. Exposed fin tips, barrel/lugs, and end faces use eps = 0.80. Facing isothermal fin sidewalls have zero net exchange with each other and radiate only through the outer cylindrical gap openings, so fin-sidewall effective emissivity is 0.95 * (A_open / A_sidewall): 0.1574 for V1 (A_open = pi * 9.2 * 3 * 0.1700 = 14.74 cm^2, A_sidewall 88.96 cm^2) and 0.0895 for V2 (A_open = pi * 9.6 * 4 * 0.1325 = 15.98 cm^2, A_sidewall 169.65 cm^2).
- **120 C rating basis:** motor calibration uses Kt_rms = 0.132 Nm/A, R_ph,20 = 0.120 ohm, copper alpha = 0.00393 /K, N = 4, gear efficiency 0.95, giving c_120 = 3 R120 / (N eta_g Kt)^2 = 1.993 W/Nm^2. A secant/bisection root finder solves for P_allow such that maximum core temperature equals 120.0 C at every airspeed; Rth_120 = (120 - 25) / P_allow and tau_cont = sqrt(P_allow / c_120).
- **Forced sweep baseline:** the primary forced curve is the exact 120 C root-found 2D x-z vertical-slice sweep on a 2D slice that treats annular fin valleys as dead-end cavities, making it a conservative estimate. It is cross-checked at 2.0 m/s against the Churchill-Bernstein cylinder correlation (Re_D = 12295, 96 mm diameter, about 15 to 20 W/m2K). A full 3D high-Re LBM attempt with a capped solid interior (r < 38 mm solidified) did not pass its convergence gate: TRT at tau = 0.505 diverged at step 250, and stable low-order runs required tau_min = 0.55, giving about 11 percent final-1000-step flux drift. The 3D run is diagnostic only and supplies the Plot 04 mid-fin slice.

### Natural Convection and Radiation Results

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

Corrected enclosure-limited radiation gives Q_rad at the exact 120 C operating point of 10.49 W (V1) and 10.59 W (V2), down from the previously inflated 17.47/18.81 W near 120 C. At the 25 W sweep endpoint the cores run at 150.8 C (V1) and 150.4 C (V2), so Q_rad there is 15.86 W (V1) and 15.91 W (V2). Fin efficiency is about 0.999 for both variants and all natural cases.

### Natural 120 C Root Summary

| Variant | Mode | P_allow (W) | Rth_120 (C/W) | Q_rad (W) | tau_cont (Nm) |
|---|---|---:|---:|---:|---:|
| V1 | convection only | 6.971 | 13.627 | 0.00 | 1.87 |
| V1 | convection plus radiation | 17.269 | 5.501 | 10.49 | 2.94 |
| V2 | convection only | 6.971 | 13.627 | 0.00 | 1.87 |
| V2 | convection plus radiation | 17.361 | 5.472 | 10.59 | 2.95 |

### Forced 2.0 m/s Rating: 2D Vertical-Slice Conservative Estimate

| Variant | Power (W) | Tmax core (C) | Rth (C/W) | Mean surface (C) |
|---|---:|---:|---:|---:|
| V1 | 25 | 85.7 | 2.430 | 84.2 |
| V1 | 50 | 139.3 | 2.286 | 136.1 |
| V1 | 75 | 190.3 | 2.204 | 185.6 |
| V2 | 25 | 82.9 | 2.317 | 81.4 |
| V2 | 50 | 134.0 | 2.179 | 130.9 |
| V2 | 75 | 182.6 | 2.101 | 178.0 |

### Exact 120 C Root-Found Airflow Sweep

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

Rth_120 decreases monotonically and continuous torque increases monotonically from 0.0 to 4.0 m/s. The 2D 2.0 m/s barrel h is 19.15 W/m2K (V1) and 18.11 W/m2K (V2), inside the Churchill-Bernstein range of about 15 to 20 W/m2K at Re_D = 12295.

### Exterior Surface Area Reconciliation

| Quantity (cm^2) | V1 | V2 |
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

CFD Q at wall 85 C (delta T = 60 K) is 7.12 W (V1) and 7.15 W (V2). The FEA housing-only external area is 218.0/298.5 cm^2, about 0.68 of the 2D envelope area, explaining the older implied heat flow near 4.81/5.28 W. CFD fin area counts only protruding fin faces r > 42.5 mm, while README fin-array area also includes exposed barrel between fins and the R0.6 root fillets (about 10.5 cm^2 additional).

### Thermal Interpretation and Design Findings

- Forced airflow is the dominant thermal lever. At 120 C winding limit, continuous torque rises from 1.87 Nm in still air to 4.53/4.65 Nm at 2.0 m/s and 5.72/6.19 Nm at 4.0 m/s.
- V2 high cooling light provides a growing forced-convection benefit: +2.7 percent torque at 2.0 m/s and +8.3 percent at 4.0 m/s versus V1. In natural convection with corrected radiation the variants are nearly equal (2.94 versus 2.95 Nm) because the tighter fin gap reduces natural convection h (Elenbaas h ratio 0.67, CFD fin h ratio 0.64 while optimal spacing is 11.1 mm).
- Enclosure-limited radiation is significant in still air: it raises natural 120 C torque from 1.87 to 2.94/2.95 Nm and lowers 25 W peak core temperature from 289.7 C to 150.8/150.4 C.
- The 2D vertical-slice forced curve is intentionally conservative because fin valleys act as dead-end cavities. It agrees with the cylinder correlation on the barrel and should be used for conservative sizing until a physical-Re 3D CFD or test dataset is available.
- Fin efficiency is about 0.999 in all cases; the fins behave nearly isothermally with the housing base, so additional fin height beyond the current 4 to 6 mm provides little benefit unless airflow access and gap geometry are also improved.

### Figures 01, 02, 04

![Thermal rating curves](analysis/plots/01_thermal_rating_curve.png)

*Figure 01. Natural convection 5 to 25 W convection-only and enclosure-limited convection plus radiation; forced 2.0 m/s 2D vertical-slice estimate at 25 to 75 W.*

![Airflow velocity sweep](analysis/plots/02_airflow_velocity_sweep.png)

*Figure 02. Exact 120 C root-found Rth and continuous torque versus airspeed 0.0 to 4.0 m/s; strictly monotonic with no 3D-calibrated spike.*

![Fin array temperature contours and streamlines](analysis/plots/04_fin_array_temperature_streamlines.png)

*Figure 04. V2 natural axisymmetric plume and capped-solid 3D mid-fin x-y slice at 2.0 m/s with solid interior r < 38 mm and zero internal fluid circulation.*

---

## Structural FEA

### Scope and Method

- **Housing model:** CrucibleFEA T10 mesh of stator_housing with 6061-T6 properties (E = 69 GPa, nu = 0.33, Sy = 276 MPa). Six M4 lug holes on Ø106.0 mm BCD are fixed. Ring-gear reaction torque is applied at the internal 54T tooth zone, and a 500 N radial load plus a 20 Nm overturning moment are applied at the Ø74.0 H7 bearing seat.
- **Load cases:** LC1 = 50 Nm ring-gear torque plus 20 Nm overturning moment and 500 N radial load; LC2 = 100 Nm plus 20 Nm and 500 N; LC2 reversed = -100 Nm plus 20 Nm and 500 N. The bonded-ring case adds a 4340 steel outer ring (E = 205 GPa, Sy = 850 MPa) on the Ø74.0 H7 seat, with the radial and moment loads transferred at the Ø58.0 mm ring inner bore.
- **Carrier model:** CrucibleFEA T10 mesh of carrier_output with 7075-T6 properties (E = 71.7 GPa, nu = 0.33, Sy = 503 MPa). Three Ø8.0 mm pin bores on Ø45.0 mm BCD are fixed; torque is applied at the six M5 output holes on Ø50.0 mm BCD; the 500 N radial load and 20 Nm overturning moment are applied at the Ø58.0 h6 journal. Cases are torque-only 50 Nm, LC1, and LC2.
- **Planet gear submodel:** 2D plane-strain tooth sector of one 18T planet tooth with a fitted root fillet r_f = 0.30 * module = 0.375 mm, 4340 steel Sy = 850 MPa, prescribed flank load corresponding to 50 and 100 Nm carrier torque with K_H = 1.25, coarse/medium/fine meshes. Lewis bending is computed with Y = 0.308, b = 7.0 mm, module 1.25 mm.
- **Planet pin submodel:** 4340 steel pin Ø8.0 mm, 2 Ft load at 50 and 100 Nm, cantilever bending check over 4.5 mm, T10 FEA with fixed ends.
- **Materials and idealization:** linear elastic, constant properties, isotropic. No plasticity, contact, bolt preload, or thermal expansion coupling. The 4340 bearing ring is bonded to the housing bore as a linear-elastic annulus; bearing rollers and clearance are not modeled.
- **Equilibrium gate:** every structural driver computes applied versus reaction force and moment residuals; all cases must remain below 0.1 percent. Reaction residuals are stored in each result JSON.

### Stator Housing Results

| Variant | Case | Peak VM assembly (MPa) | Housing VM (MPa) | Ring VM (MPa) | Lug root VM (MPa) | Governing FoS | Ovalization (um) | H7 pass | Force/Moment residual |
|---|---|---:|---:|---:|---:|---:|---:|---|---|
| V1 | LC1 | 107.0 | 107.0 | 0.0 | 72.7 | 2.58 | 125.3 | fail | 3.1e-5 / 1.8e-5 |
| V1 | LC2 | 106.7 | 106.7 | 0.0 | 75.6 | 2.59 | 125.0 | fail | 2.8e-5 / 2.6e-6 |
| V1 | LC2 reversed | 108.0 | 108.0 | 0.0 | 65.1 | 2.56 | 126.2 | fail | 1.9e-5 / 6.8e-6 |
| V1 | Bonded ring LC2 | 99.5 | 59.2 | 99.5 | 53.7 | 4.66 | 33.2 | fail | 3.6e-5 / 6.7e-6 |
| V2 | LC1 | 102.2 | 102.2 | 0.0 | 55.4 | 2.70 | 93.2 | fail | 6.7e-5 / 4.1e-6 |
| V2 | LC2 | 101.9 | 101.9 | 0.0 | 57.9 | 2.71 | 94.0 | fail | 5.2e-5 / 5.3e-6 |
| V2 | LC2 reversed | 103.5 | 103.5 | 0.0 | 56.0 | 2.67 | 94.1 | fail | 2.6e-5 / 6.1e-6 |
| V2 | Bonded ring LC2 | 97.8 | 59.5 | 97.8 | 53.5 | 4.64 | 33.1 | fail | 2.9e-5 / 5.0e-6 |

For the bonded-ring cases, governing assembly FoS is min(276 / Housing_VM, 850 / Ring_VM):

- V1 LC2: housing FoS = 276 / 59.2 = 4.66, ring FoS = 850 / 99.5 = 8.54, governing FoS = 4.66.
- V2 LC2: housing FoS = 276 / 59.5 = 4.64, ring FoS = 850 / 97.8 = 8.69, governing FoS = 4.64.

The bonded ring reduces H7 bore ovalization from 125.0/94.0 um to 33.2/33.1 um, about 73 percent lower, but the 30 um project target is still missed by about 10 percent under the 20 Nm overturning load. Reversed torque gives 108.0/103.5 MPa versus 106.7/101.9 MPa for +100 Nm, confirming the reversed-torque direction is the additive worst case.

### Carrier Output Results

| Variant | Case | Peak VM (MPa) | Pocket-web VM (MPa) | FoS | Torsional stiffness (MNm/rad) | Windup at applied torque (arcmin) | Force/Moment residual |
|---|---|---:|---:|---:|---:|---:|---|
| V1 | torque-only 50 Nm | 9.1 | 7.8 | 55.50 | 1.896 | 0.091 | 8.3e-8 / 1.7e-10 |
| V1 | LC1 | 64.1 | 39.3 | 7.84 | 1.857 | 0.093 | 6.7e-9 / 1.4e-9 |
| V1 | LC2 | 64.5 | 39.9 | 7.79 | 1.876 | 0.183 | 6.1e-9 / 1.0e-9 |
| V2 | torque-only 50 Nm | 11.0 | 7.8 | 45.72 | 1.872 | 0.092 | 4.3e-8 / 9.5e-11 |
| V2 | LC1 | 68.2 | 47.4 | 7.37 | 1.832 | 0.094 | 7.3e-9 / 3.2e-9 |
| V2 | LC2 | 68.6 | 48.2 | 7.33 | 1.852 | 0.186 | 8.1e-9 / 2.5e-9 |

### V2 Carrier LC2 Mesh Convergence

| Mesh | Nodes | Tets | Peak VM (MPa) | Change peak vs med (%) | Pocket-web VM (MPa) | Change pocket vs med (%) | Stiffness (MNm/rad) | Change stiffness vs med (%) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| coarse | 26423 | 14730 | 54.8 | -20.2 | 40.9 | -15.1 | 1.972 | +5.3 |
| med | 52122 | 30945 | 68.6 | +0.0 | 48.2 | +0.0 | 1.872 | +0.0 |
| fine | 136947 | 87379 | 73.2 | +6.6 | 63.5 | +31.8 | 1.830 | -2.2 |

The +31.8 percent pocket-web VM rise on the fine mesh (48.2 to 63.5 MPa, still FoS = 7.9) reflects local pocket-corner fillet refinement, while global peak VM (+6.6 percent) and torsional stiffness (-2.2 percent) converge cleanly.

### Filleted Planet Gear Tooth Results

| Mesh | Ft (N) | FEA root peak (MPa) | Lewis (MPa) | Kf = FEA/Lewis | FoS | Force/Moment residual |
|---|---:|---:|---:|---:|---:|---|
| coarse | 463.0 | 296.3 | 171.8 | 1.72 | 2.87 | 7.3e-12 / 3.6e-12 |
| coarse | 925.9 | 592.5 | 343.6 | 1.72 | 1.43 | 6.3e-12 / 3.7e-12 |
| medium | 463.0 | 314.5 | 171.8 | 1.83 | 2.70 | 5.6e-12 / 3.2e-12 |
| medium | 925.9 | 629.0 | 343.6 | 1.83 | 1.35 | 6.0e-12 / 3.3e-12 |
| fine | 463.0 | 301.2 | 171.8 | 1.75 | 2.82 | 1.1e-11 / 6.0e-12 |
| fine | 925.9 | 602.5 | 343.6 | 1.75 | 1.41 | 1.0e-11 / 5.9e-12 |

The fine-mesh peak is 301.2 MPa at 50 Nm and 602.5 MPa at 100 Nm, with FoS 1.41 against 4340 yield and K_f = 1.75 versus Lewis/AGMA 343.6 MPa. The sharp-corner legacy model peaked at 742 MPa, so the 0.375 mm root fillet reduces peak stress by about 19 percent. The nodal-averaged contour in Figure 06 peaks near 550 MPa while the element peak is 602.5 MPa; both are consistent with the mesh.

### Planet Pin Results

| Torque (Nm) | Pin load 2Ft (N) | Shear F/A (MPa) | Analytical bending (MPa) | FEA peak VM (MPa) | FoS | Force/Moment residual |
|---:|---:|---:|---:|---:|---:|---|
| 50 | 925.9 | 18.4 | 82.9 | 88.3 | 9.62 | 2.9e-11 / 3.2e-11 |
| 100 | 1851.9 | 36.8 | 165.8 | 176.7 | 4.81 | 2.9e-11 / 3.2e-11 |

### Structural Interpretation and Design Findings

- The housing has large margin against 6061-T6 yield in all bare cases (governing FoS 2.56 to 2.71), and the bonded 4340 ring raises the housing FoS to 4.66/4.64 while limiting ring stress to 99.5/97.8 MPa (ring FoS 8.54/8.69).
- Bearing seat ovalization is the controlling housing issue. The bare 74 mm H7 bore opens 125/94 um under the 20 Nm overturning moment; the bonded ring cuts this to 33.2/33.1 um, still slightly above the 30 um target. A thicker or stiffer ring, tighter seat fit, or reduced overturning moment is required for full compliance.
- The reversed -100 Nm torque direction is more severe than the +100 Nm direction and should govern the lug and ring-gear load path.
- The planet gear root is the tightest structural margin in the current load set: FoS 1.41 at 100 Nm after adding the 0.375 mm root fillet. The pin has FoS 4.81 at 100 Nm and is not controlling.
- V2 carrier lightening saves 3.3 g and keeps LC2 FoS at 7.33 with 68.6 MPa peak stress; pocket-web stress has local mesh sensitivity (+31.8 percent on the fine mesh, FoS 7.9), so pocket corner radius and local mesh should be controlled in production verification.

### Figures 03, 05, 06

![Carrier lightening trade](analysis/plots/03_carrier_lightening_trade.png)

*Figure 03. Carrier stiffness and LC2 stress versus carrier mass for V1 and V2.*

![Carrier pocket-web von Mises](analysis/plots/05_carrier_pocket_von_mises.png)

*Figure 05. V2 carrier pocket-web von Mises top-surface contour at LC2, capped 0 to 50 MPa (pin-bore peak 68.6 MPa), upward-facing exterior triangles only.*

![Filleted gear tooth root stress](analysis/plots/06_gear_tooth_root_stress.png)

*Figure 06. Filleted planet tooth sector at 100 Nm with root fillet inset; nodal-averaged contour, element peak 602.5 MPa.*

---

## Analysis Verification and Quality Gates

Maximum thermal solid energy-balance error is near machine precision for convection-only cases and 2.45 percent for linearized-radiation cases. Maximum structural reaction residuals are 6.7e-5 (housing), 8.3e-8 (carrier), and below 1e-10 (gear and pin), all below the 0.1 percent target. The 3D forced LBM flux convergence gate was not met and is carried as an open limitation.

| Gate or check | Target | Measured | Status |
|---|---:|---:|---|
| Geometry: 15 watertight bodies, 0 interference, Ø14.0 mm continuous bore | 15 of 15, 0 overlap | 15 of 15 closed, 0 interference, pass bore check | PASS |
| Rev B3 drawing package and sheet visual check | 3 sheets, 300 DPI | 3 sheets plus combined PDF, visual inspection complete | PASS |
| Thermal energy balance, natural convection | below 1 percent | near machine precision | PASS |
| Thermal energy balance, linearized radiation | reported residual | max 2.45 percent | PASS with limitation |
| 120 C root finder | T_check within 0.3 C of 120.0 C | max deviation about 0.25 C | PASS |
| Enclosure-limited Q_rad at 120 C | about 10 to 11 W | 10.49 W (V1), 10.59 W (V2) | PASS |
| Natural radiation model sanity | fin-sidewall eps = 0.95 A_open/A_sidewall | 0.1574 V1, 0.0895 V2 | PASS |
| Forced 2.0 m/s barrel h vs Churchill-Bernstein | about 15 to 20 W/m2K | 19.15 V1, 18.11 V2 W/m2K | PASS |
| Forced sweep monotonic 0.0 to 4.0 m/s | monotonic Rth down, torque up | strictly monotonic table | PASS |
| 3D high-Re forced flux convergence | final-1000-step drift below 2 percent | about 11 percent; TRT tau = 0.505 diverged at step 250 | NOT MET, limitation |
| Housing equilibrium residual | below 0.1 percent | 1.9e-5 to 6.7e-5 | PASS |
| Carrier equilibrium residual | below 0.1 percent | max 8.3e-8 | PASS |
| Gear and pin equilibrium residual | below 0.1 percent | below 1e-10 | PASS |
| Carrier V2 LC2 mesh convergence | reported | peak +6.6 percent, pocket +31.8 percent, stiffness -2.2 percent | Reported, pocket note |
| Gear root 3-mesh convergence | reported | peak 592.5 / 629.0 / 602.5 MPa at 100 Nm | PASS, mesh scatter reported |
| H7 bearing seat ovalization | below 30 um | 33.2 / 33.1 um with bonded ring | FAIL, design action open |
| Reversed torque worst-case check | checked | -100 Nm gives 108.0 / 103.5 MPa | PASS |
| Solver regression tests | all pass | AK-Vortex workspace zero failures; CrucibleFEA 84 of 84 | PASS |
| Plot and report agreement | numerical agreement | 6 plots regenerated and inspected against results JSON and report | PASS |
| Experimental validation | test correlation | no test data available | Open, not validated |

**Credibility and validation statement (NASA-STD-7009B, ASME V&V 10-2019, ASME V&V 20-2009):** the models are solution-verified with documented conservation, equilibrium, grid-sensitivity, and regression-test evidence. Validation against independent experimental data has not been performed. Formal NASA-STD-7009B capability and results factor ratings, quantitative uncertainty quantification, and risk acceptance are not claimed; the limitations and open items in this README define the current credibility boundary. Backup data are in `analysis/report/qdd_cfd_fea_report.md`, `analysis/results.json`, and `audit/verification.json`.

---

## Design Implications and Real-World Usage

### Variant Selection and Thermal Rating

V2 high cooling light is the selected manufacturing release. Its taller, thinner, tighter-pitch 5-fin array increases fin-array wetted area from 120.48 to 201.13 cm^2 and its deeper carrier pockets reduce carrier mass from 81.54 to 78.22 g, with total assembly mass 877.34 g versus 869.99 g. Forced convection is the main differentiator: V2 delivers 4.65 versus 4.53 Nm at 2.0 m/s (+2.7 percent) and 6.19 versus 5.72 Nm at 4.0 m/s (+8.3 percent). In still air with corrected enclosure radiation the two variants are nearly equal at 2.94 to 2.95 Nm because the narrower V2 gap reduces natural convection h; both remain far below the forced-air rating.

| Cooling condition | V1 tau_cont at 120 C (Nm) | V2 tau_cont at 120 C (Nm) | Use |
|---|---:|---:|---|
| Natural convection only, 0 m/s | 1.87 | 1.87 | Still-air minimum, conservative |
| Natural convection plus enclosure radiation, 0 m/s | 2.94 | 2.95 | Realistic still-air baseline in open surroundings |
| Forced 2.0 m/s, 2D slice estimate | 4.53 | 4.65 | Typical ducted or fan-cooled continuous duty |
| Forced 4.0 m/s, 2D slice estimate | 5.72 | 6.19 | High-airflow continuous duty, upper envelope |

| Parameter | Range or value | Design use |
|---|---|---|
| Hollow bore | Ø14.0 mm continuous through all seats | Wire harness pass-through and downstream joint routing |
| Rated winding limit | 120 C stator core | Continuous torque rating basis |
| Core loss range modeled | 5 to 25 W natural, 25 to 75 W forced | Motor loss envelope and thermal sizing |
| Continuous torque at 120 C | 1.87 to 6.19 Nm depending on airflow and variant | Operating envelope; use 2D values for conservative sizing |
| Fin gap | V1 1.700 mm; V2 1.325 mm | V2 needs clean airflow; filter or duct design must prevent fouling |
| Housing load cases | LC1 50 Nm, LC2 100 Nm, reversed -100 Nm, plus 500 N radial and 20 Nm overturning | Joint, mounting, and bearing-seat design |
| Bearing seat ovalization | Bare 125/94 um; bonded ring 33.2/33.1 um | Requires ring or seat design action to meet 30 um H7 target |
| Gear root margin | 602.5 MPa at 100 Nm, FoS 1.41 | Tightest structural margin; control fillet and root finish |
| Carrier LC2 margin | 64.5/68.6 MPa, FoS 7.79/7.33 | Acceptable with pocket-corner mesh control |
| Total mass and envelope | 869.99/877.34 g; 103.799 x 118.000 x 42.000 mm | Mounting and mass budget |
| Sealing and finish | Anodize Type II housing, Type III carrier wearing surfaces, ground 4340 gears and pins | Corrosion, wear, and bearing interface protection |

### Bearing Seat and Housing Actions

The bonded 4340 ring is the most effective housing improvement in this study: it lowers bore ovalization by about 73 percent, cuts housing VM stress from 106.7/101.9 MPa to 59.2/59.5 MPa, and raises governing assembly FoS from 2.59/2.71 to 4.66/4.64. It does not yet meet the 30 um H7 target under the 20 Nm overturning moment, so the next design action should evaluate a thicker or stiffer ring, a tighter seat fit, or a reduced bearing overturning moment and verify the chosen solution with the same bonded-ring model and a bearing-seat metrology check.

### Gear Root and Carrier Actions

The 0.375 mm root fillet is mandatory: it reduces the peak root stress from 742 MPa sharp corner to 602.5 MPa and gives FoS 1.41 at 100 Nm. Because this is the tightest margin in the load set, production should control the hob or grind root radius, surface finish, and heat treatment, and consider root shot peening or a larger fillet if torque duty exceeds 100 Nm. The V2 carrier lightening trade is acceptable (3.3 g saved, stiffness change -1.3 percent, LC2 FoS 7.33), but the fine-mesh pocket-web rise (+31.8 percent) calls for a controlled pocket corner radius and local mesh in production verification.

### Recommended Next Steps

| Action | Priority | Basis |
|---|---|---|
| Run thermal, torque-hold, and bearing-seat validation tests | High | Models are solution-verified only; no experimental dataset exists |
| Develop a physical-Re 3D forced CFD or higher-fidelity CHT model | High | 3D LBM failed convergence; current forced curve is a conservative 2D vertical slice |
| Raise bearing seat ovalization margin to below 30 um | High | Bonded ring reaches 33.2/33.1 um, about 10 percent over target at 20 Nm |
| Confirm airflow installation and fouling protection for the 1.325 mm V2 fin gap | High | V2 forced benefit depends on open fin valleys; tight gap is sensitive to debris or duct blockage |
| Control gear root fillet radius, finish, and heat treatment; assess root peening | Medium | FoS 1.41 at 100 Nm is the tightest structural margin |
| Refine pocket-corner mesh and radius on V2 carrier | Medium | Pocket-web VM rises 31.8 percent on fine mesh |
| Replace linearized radiation with view-factor radiosity and confirm enclosure emissivity | Medium | Linearized Robin model leaves 2.45 percent energy residual and uses effective sidewall eps |
| Evaluate thermal expansion, bolt preload, and full 15-body assembly load sharing | Medium | Current FEA uses targeted submodels and linear elastic idealization |
| Confirm ISO 2768 edition and update drawing note at next revision if needed | Low | Released Rev B3 drawings cite ISO 2768-mK; later editions exist in standards summaries |

**Real-world usage.** This actuator is intended for compact robotic joints, humanoid or legged robot limbs, aerospace mechanisms, and other space-constrained drives that need a continuous hollow bore for harness routing. The hollow Ø14.0 mm bore and 4:1 planetary stage suit joint modules where motors and wiring must pass through the axis, while the finned 6061-T6 housing carries the ring gear, bearing seat, and primary heat rejection path. Continuous duty above about 2 Nm requires forced airflow, and duty above about 3 Nm requires effective ducting or fan cooling to keep the stator core at or below 120 C. Still-air operation should rely on the radiation-assisted 2.94/2.95 Nm rating only when the housing is openly exposed; enclosed installations should use the conservative 1.87 Nm convection-only value until validated. The design is solution-verified but not test-validated; torque, thermal, bearing-seat, and airflow tests are recommended before production or safety-critical release.

---

## Limitations and Risks

- **No experimental validation:** no torque, thermal, airflow, bearing-seat, or gear fatigue test data exist in the project. ASME V&V 20-2009 and ASME V&V 10-2019 validation is not satisfied; results are solution-verified and unvalidated.
- **3D high-Re forced CFD:** the 0.33 mm half-domain 17.5 million cell case with 4 cells across the 1.325 mm V2 gap was stable only with tau_min = 0.55, which viscous-clamps the effective Reynolds number and gives non-converged heat flux (about 11 percent final-1000-step drift). TRT at tau = 0.505 with LES disabled diverged at step 250. The capped solid interior mask and flow-open-side framework are implemented in AK-Vortex; the 3D diagnostic is not used in the 120 C sweep.
- **2D forced slice conservatism:** the 2D x-z vertical-slice model treats annular fin valleys as dead-end cavities and is therefore conservative. The Churchill-Bernstein check validates the barrel-level h trend but not the true 3D fin-valley flow.
- **Radiation model:** linearized Robin coefficient with exposed eps = 0.80 and fin-sidewall effective emissivity 0.95 * A_open/A_sidewall (0.1574 V1, 0.0895 V2). Full view-factor radiosity is not solved; linearized radiation leaves a 2.45 percent solid energy residual.
- **Natural convection geometry:** the axisymmetric CFD envelope omits the six discrete lugs; the 3D solid thermal model retains the lugs and applies region h to them.
- **FEA idealization:** linear elastic, constant properties, isotropic, no plasticity, no bolt preload, no thermal expansion coupling, and no full 15-body contact. The 4340 bearing outer ring is bonded to the Ø74 H7 bore as a linear-elastic annulus; bearing rollers and clearance are not modeled.
- **Gear and pin submodels:** the gear model is a 2D plane-strain tooth sector with prescribed flank load, not a full multi-body contact solve; the root fillet is a 0.375 mm fitted fillet. The pin is a separate cantilever submodel.
- **Bearing seat ovalization:** bonded-ring ovalization is 33.2/33.1 um, about 10 percent over the 30 um project target at 20 Nm overturning moment.
- **Mesh sensitivity:** the V2 carrier pocket-web VM rises 31.8 percent on the fine mesh while global peak VM and stiffness converge; local pocket-corner stress remains mesh-sensitive. The gear root peak varies from 592.5 to 629.0 MPa across the three meshes.
- **Custom solver extensions:** the thermal CFD, CHT, and structural FEA drivers are project extensions in AK-Vortex and CrucibleFEA. Benchmarks, analytic sanity checks, and regression tests passed (AK-Vortex workspace zero failures with 4 upstream ignored long validation tests; CrucibleFEA 84 of 84), but no independent commercial CFD or FEA cross-check was performed.
- **Project input sources:** confirm the 120 C winding limit, 100 Nm peak load, 20 Nm overturning moment, 30 um bearing-seat target, and 5 to 25 W loss range against the responsible drivetrain and thermal requirements.
- **ISO 2768 drawing note:** released Rev B3 sheets cite ISO 2768-mK; standards summaries indicate the 1989 editions have been superseded. The drawings remain unchanged and the edition should be confirmed before the next drawing revision.
- **No CAD or drawing changes were made in the analysis pass.** Rev B geometry and Rev B3 drawings are unchanged.

---

## Standards Traceability

This table maps the report sections to the standards and guidance used for structure, data control, verification, and credibility. It is a methodological traceability matrix, not a claim of formal certification. Paywalled standards were used through official scope pages; the ISO 2768 edition status is from secondary summaries and should be confirmed before altering drawings.

| Report section | Must state | Primary standards and sources |
|---|---|---|
| Document status, revision, configuration control | Revision, release status, change history, approval state, data package | ASME Y14.100-2017; ASME Y14.35-2025; ISO 10007:2017; MIL-STD-31000B |
| Summary, decision, and conclusions | Best estimate, credibility, fitness for intended use, where to find backup data | ANSI/NISO Z39.18-2005 (R2010); NASA-STD-7009B |
| Scope, intended use, requirements | What is analyzed and excluded; requirement-to-evidence trace | ISO/IEC/IEEE 15288:2023; NASA/SP-2016-6105 Rev 2; ASME V&V 40-2018 |
| Configuration, geometry, tolerances | Geometry revision, bodies, STEP AP214 exports, drawing package, BOM, GD&T, general tolerance edition | MIL-STD-31000B; ASME Y14.5-2018; ASME Y14.24-2020; ASME Y14.34-2013; ASME Y14.41-2026; ISO 10303-242:2022; ISO 2768-mK audit note |
| CAD model quality | Closed solids, single shell, interference, mass properties, bore and clearance checks | Engineering QA; verification concept in NASA-STD-7009B and ISO/IEC/IEEE 15288:2023 |
| Assumptions and idealizations | Explicit assumptions, sensitivities, unmodeled physics | NASA-STD-7009B; ASME V&V 10-2019; ASME V&V 20-2009; AIAA G-077-1998 |
| CFD and CHT method | Equations, solver, discretization, fluid properties, boundary conditions, mesh, convergence | ASME V&V 20-2009 (R2021); AIAA G-077-1998; NASA-STD-7009B; NAFEMS CFD guidance |
| CFD verification and grid sensitivity | Mass and energy balances, iterative convergence, grid sensitivity or GCI | ASME V&V 20-2009; Celik et al. 2008; NASA-STD-7009B |
| CFD validation status | Comparison with data or explicit "not validated" statement | ASME V&V 20-2009; AIAA G-077-1998; NASA-STD-7009B |
| FEA method and materials | Idealization, elements, ties, contacts, loads, material allowables | ASME V&V 10-2019; NASA-STD-6016C; MMPDS; NASA-STD-5001B |
| FEA verification and validation | Mesh convergence, equilibrium, reaction checks, analytic checks, validation gap | ASME V&V 10-2019; NASA-STD-7009B; GSFC-STD-7000B; NAFEMS FEA guidance |
| Factors of safety and margins | Factor, allowable, margin of safety, proof factor and classification | NASA-STD-5001B w/Change 3; NASA-STD-6016C; MMPDS; ANSI/AIAA S-080 (open) |
| Uncertainty and sensitivity | Sources, method, quantitative or qualitative estimate, or explicit "none" | NASA-STD-7009B clauses [M&S 28 to 30, 33, 34]; ASME V&V 20-2009; ASME VVUQ 1-2022 |
| Credibility assessment | Capability and results factors, gaps, risk acceptance | NASA-STD-7009B Appendix E; ASME V&V 40-2018 |
| Limitations, risks, caveats | Unmet criteria, violated assumptions, defects, residual risk | NASA-STD-7009B [M&S 32, 39, 49, 51] |
| Traceability, references, appendices | Requirements matrix, file index, data pedigree, glossary | MIL-STD-31000B; ISO 10007:2017; NASA-STD-7009B [M&S 38]; ASME VVUQ 1-2022 |

**Interpretation of the standards mapping.** ASME V&V 20-2009 defines CFD and heat-transfer verification and validation; ASME V&V 10-2019 applies the same credibility logic to solid mechanics; ASME V&V 40-2018 provides risk-informed credibility logic (developed in the medical-device context and used here as general guidance); NASA-STD-7009B is the controlling NASA models-and-simulations credibility standard and separates capability assessment from results assessment; NASA-STD-5001B provides structural design and test factors and the margin-of-safety definition. The project does not claim formal compliance or certification.

---

## References

**Standards and government guidance**

1. ANSI/NISO Z39.18-2005 (R2010), *Scientific and Technical Reports: Preparation, Presentation, and Preservation*, National Information Standards Organization. https://www.niso.org/publications/z39.18-2005-r2010
2. ISO/IEC/IEEE 15288:2023, *Systems and software engineering: System life cycle processes*, ISO/IEC/IEEE. https://www.iso.org/standard/81702.html
3. ISO 10007:2017, *Quality management: Guidelines for configuration management*, ISO. https://www.iso.org/standard/10007
4. MIL-STD-31000B, *Technical Data Packages*, U.S. Department of Defense, 2018-10-31. https://quicksearch.dla.mil/qsDocDetails.aspx?ident_number=276980
5. ASME Y14.5-2018, *Dimensioning and Tolerancing*, ASME. https://www.asme.org/codes-standards/find-codes-standards/y14-5-dimensioning-tolerancing/2018
6. ASME Y14.100-2017, *Engineering Drawing Practices*, ASME. https://www.asme.org/codes-standards/find-codes-standards/y14-100-engineering-drawing-practices
7. ASME Y14.24-2020, *Types and Applications of Engineering Drawings*, ASME. https://www.asme.org/codes-standards/find-codes-standards/y14-24-types-applications-engineering-drawings
8. ASME Y14.34-2013, *Associated Lists*, ASME. https://www.asme.org/codes-standards/find-codes-standards/y14-34-associated-lists
9. ASME Y14.35-2025, *Revision of Engineering Product Definition Datasets and Associated Documents*, ASME. https://www.asme.org/codes-standards/find-codes-standards/y14-35-revision-engineering-drawings-associated-documents
10. ASME Y14.41-2026, *Digital Product Definition Data Practices*, ASME. https://www.asme.org/codes-standards/find-codes-standards/y14-41-digital-product-definition-data-practices
11. ISO 10303-242:2022, *Industrial automation systems and integration: Product data representation and exchange, Part 242: Managed model-based 3D engineering*, ISO. https://www.iso.org/standard/84667.html
12. ISO 10303-21:2016, *Industrial automation systems and integration: Product data representation and exchange, Part 21: Implementation methods: Clear text encoding of the exchange structure*, ISO. https://www.iso.org/standard/63141.html
13. ASME V&V 20-2009 (R2021), *Standard for Verification and Validation in Computational Fluid Dynamics and Heat Transfer*, ASME. https://www.asme.org/codes-standards/find-codes-standards/standard-for-verification-and-validation-in-computational-fluid-dynamics-and-heat-transfer
14. AIAA G-077-1998 (2002), *Guide for the Verification and Validation of Computational Fluid Dynamics Simulations*, AIAA. https://doi.org/10.2514/4.472855
15. Celik, I.B., Ghia, U., Roache, P.J., Freitas, C.J., Coleman, H., and Raad, P.E., "Procedure for Estimation and Reporting of Uncertainty Due to Discretization in CFD Applications," *ASME Journal of Fluids Engineering*, 130(7):078001, 2008. https://doi.org/10.1115/1.2960953
16. ASME V&V 10-2019 (R2025), *Standard for Verification and Validation in Computational Solid Mechanics*, ASME. https://www.asme.org/codes-standards/find-codes-standards/standard-for-verification-and-validation-in-computational-solid-mechanics
17. ASME V&V 40-2018, *Assessing Credibility of Computational Modeling through Verification and Validation: Application to Medical Devices*, ASME. https://www.asme.org/codes-standards/find-codes-standards/assessing-credibility-of-computational-modeling-through-verification-and-validation-application-to-medical-devices
18. ASME VVUQ 1-2022, *Verification, Validation, and Uncertainty Quantification Terminology in Computational Modeling and Simulation*, ASME. https://www.asme.org/codes-standards/publications-information/verification-validation-uncertainty
19. NASA/SP-2016-6105 Rev 2, *NASA Systems Engineering Handbook*, NASA. https://www.nasa.gov/wp-content/uploads/2018/09/nasa_systems_engineering_handbook_0.pdf
20. NASA-STD-7009B, *Standard for Models and Simulations*, NASA, 2024-03-05. https://standards.nasa.gov/standard/NASA/NASA-STD-7009
21. NASA-HDBK-7009B, *Models and Simulations Handbook*, NASA, 2026-02-03. https://standards.nasa.gov/standard/NASA/NASA-HDBK-7009
22. NASA-STD-5001B w/Change 3, *Structural Design and Test Factors of Safety for Spaceflight Hardware*, NASA, revalidated 2022-10-24. https://standards.nasa.gov/sites/default/files/standards/NASA/B-w/CHANGE-3/3/2022-10-24-NASA-STD-5001B-w-Change-3-Approved.pdf
23. NASA-STD-6016C w/Change 2, *Standard Materials and Processes Requirements for Spacecraft*, NASA. https://standards.nasa.gov/standard/NASA/NASA-STD-6016
24. MMPDS, *Metallic Materials Properties Development and Standardization*, Federal Aviation Administration and participating agencies. https://www.mmpds.org/
25. GSFC-STD-7000B, *General Environmental Verification Standard (GEVS) for GSFC Flight Programs and Projects*, NASA Goddard, 2021-04-28. https://standards.nasa.gov/standard/GSFC/GSFC-STD-7000
26. NAFEMS, *A Designer's Guide to Simulation with Finite Element Analysis*, R0098. https://www.nafems.org/publications/resource_center/r0098/
27. NAFEMS CFD Working Group, *What is System CFD?*, 2020-04-30. https://www.nafems.org/publications/resource_center/wt12/
28. ISO 2768-mK project drawing note; ISO 2768:2026 and ISO 22081:2021 edition transition noted from industry standards summaries and subject to ISO catalogue confirmation. https://www.iso.org/standard/85741.html and https://www.iso.org/standard/7748.html

**Project and technical references**

29. Shigley, J.E., Mischke, C.R., Budynas, R.G., *Shigley's Mechanical Engineering Design*, 11th Edition, McGraw-Hill, 2019 (Lewis gear bending, pin shear and bending).
30. *Machinery's Handbook*, 31st Edition, Industrial Press, 2016 (ISO fits, tolerances, and bearing seat practice).
31. Incropera, F.P. and DeWitt, D.P., *Fundamentals of Heat and Mass Transfer*, Wiley (natural convection, radiation exchange, and linearized radiation).
32. Elenbaas, W., "Heat dissipation of parallel plates by free convection," *Physica*, 9(1):1-28, 1942 (compact fin channel correlation).
33. Churchill, S.W. and Bernstein, M., "A correlating equation for forced convection from gases and liquids to a circular cylinder in crossflow," *ASME Journal of Heat Transfer*, 99(2):300-306, 1977 (forced crossflow cylinder correlation).
34. AGMA 2001-D04, *Fundamental Rating Factors and Calculation Methods for Involute Spur and Helical Gear Teeth*, American Gear Manufacturers Association (gear bending sanity reference).
35. Roark, R.J. and Young, W.C., *Formulas for Stress and Strain*, McGraw-Hill (beam and plate cantilever bounds).
36. SolidCraft documentation for parametric modeling, topology inspection, interference checking, and STEP export.
37. AK-Vortex project documentation and source for 2D/3D LBM thermal, Boussinesq, and passive scalar solvers.
38. CrucibleFEA project documentation and source for T10 conduction, convection, radiation, equilibrium checks, and QDD FEA drivers.
39. Project reports: `analysis/report/qdd_cfd_fea_report.md` (CFD/FEA methods, tables, plots, and limitations); `docs/variant_comparison.md` (full variant comparison, mass breakdown, DFM changes, and drawing notes); `audit/verification.json` (machine-readable geometry audit).

---

## Reproducibility and Project Structure

### Tech Stack

| Tool | Purpose |
|---|---|
| SolidCraft MCP, desktop app, and CLI | Parametric solid modeling, fillets, chamfers, booleans, topology and interference checks, STEP export, matched screenshots, drawing sheets |
| JSON command scripts | Reproducible feature history for master, gear teeth, variants, and quarter-cut screenshots |
| Python and uv | Geometry verification, mass and clearance extraction, analysis case generation, post-processing, plotting, and report generation |
| AK-Vortex | 2D axisymmetric and 3D D3Q19/D3Q7 LBM thermal and Boussinesq CFD; CLI heat-flux history |
| CrucibleFEA | T10 solid conduction and convection/radiation thermal solves, static structural FEA, equilibrium residual checks |
| Gmsh | T10 mesh generation for the thermal, housing, carrier, gear, and pin submodels |
| NumPy and matplotlib | Result aggregation, 300 DPI plots, and report figure generation |
| pdfunite and Ghostscript | Merge and validate the three standalone Rev B3 drawing PDFs |
| PNG 300 DPI | Visual inspection and portfolio screenshots |
| Markdown and JSON | Study documentation, comparison tables, and machine-readable audit summaries |

### Reproducing the Build and Analysis

```bash
# Rebuild the variant command JSON and verify the CAD audit
python3 scripts/gen_revB.py
python3 -m json.tool audit/verification.json > /dev/null

# Drawings: merge the three Rev B3 standalone sheets
pdfunite drawings/QDD-401-ASSY_revB3.pdf drawings/QDD-401-001_revB3.pdf drawings/QDD-401-002_revB3.pdf drawings/qdd_v2_drawing_package_revB3.pdf

# Solver regression tests (run in sibling repositories)
cd /Users/ajeet/Projects/aerodynamics/AK-Vortex && cargo test --workspace
cd /Users/ajeet/Projects/Crucible-FEA && cmake --build build --target FEA_QDDThermal FEA_QDDHousing FEA_QDDCarrier FEA_QDDGearSlice FEA_QDDPin FEA_Tests -j8 && ./build/FEA_Tests

# Thermal CFD/CHT upgrade: natural/radiation roots, forced 2D roots, plots, report
python3 analysis/scripts/run_thermal_upgrade.py natural
python3 analysis/scripts/run_thermal_upgrade.py forced2d
python3 analysis/scripts/make_plots_report.py
python3 analysis/scripts/make_report.py

# Optional 3D capped diagnostic slice for Plot 04 (in AK-Vortex repository)
cargo run --release -p vortex-cli -- run /Users/ajeet/Projects/CAD/qdd-actuator-module/analysis/cfd/cases/forced3d_v2_2.0.json --steps 1000 --gpu --out /Users/ajeet/Projects/CAD/qdd-actuator-module/analysis/cfd/results/forced3d_v2_2.0_capped
python3 analysis/scripts/process_cfd_3d.py
```

Analysis inputs live under `analysis/cfd/cases/`; committed result JSON files live under `analysis/fea/results/`, `analysis/cfd/results/`, `analysis/results.json`, and `analysis/thermal_upgrade_results.json`. Large binary fields, meshes, and solver snapshots are ignored by `analysis/.gitignore`. AK-Vortex workspace tests pass with zero failures; four pre-existing upstream long validation tests retain their `#[ignore]` markers. CrucibleFEA `FEA_Tests` passes 84 of 84.

### Project Structure

```text
qdd-actuator-module/
├── AGENTS.md
├── README.md
├── qdd_actuator_master.sc
├── analysis/
│   ├── cfd/cases/            natural, forced slice, and forced 3D JSON cases
│   ├── cfd/results/          summary JSON, flux histories, and ignored binary fields
│   ├── fea/results/          CrucibleFEA JSON results and ignored VTU and temperature binaries
│   ├── meshes/               STL and MSH geometry for CFD and FEA submodels
│   ├── plots/                01 through 06 analysis figures at 300 DPI
│   ├── report/               qdd_cfd_fea_report.md
│   ├── scripts/              case generation, CFD post-processing, CHT root finder, plotting, report
│   ├── results.json          machine-readable analysis aggregate
│   └── thermal_upgrade_results.json
├── audit/
│   └── verification.json     machine-readable geometry audit
├── docs/
│   └── variant_comparison.md full variant comparison, masses, DFM changes, and drawing notes
├── drawings/
│   ├── QDD-401-ASSY_revB3.pdf
│   ├── QDD-401-ASSY_revB3.png
│   ├── QDD-401-001_revB3.pdf
│   ├── QDD-401-001_revB3.png
│   ├── QDD-401-002_revB3.pdf
│   ├── QDD-401-002_revB3.png
│   ├── qdd_v2_drawing_package_revB3.pdf
│   └── archive/              earlier Rev B and Rev B2 drawing outputs
├── exports/
│   ├── qdd_v1_baseline/qdd_v1_baseline_assembly.step
│   └── qdd_v2_high_cooling_light/qdd_v2_high_cooling_light_assembly.step
├── screenshots/
│   ├── qdd_v1_baseline/      front, rear, quarter section, and XZ section PNGs
│   └── qdd_v2_high_cooling_light/  front, rear, quarter section, and XZ section PNGs
├── scripts/
│   ├── build_master.json     master SolidCraft command timeline
│   ├── build_gear_teeth.json gear tooth-space command batch
│   ├── gen_revB.py           V1 and V2 variant command JSON generator
│   └── screenshots/          quarter-cut section states
└── variants/
    └── qdd_v2_high_cooling_light.sc
```

---

## Documentation

| Document | Contents |
|---|---|
| `analysis/report/qdd_cfd_fea_report.md` | Full thermal CFD/CHT and structural FEA methods, assumptions, results, plots, verification evidence, and limitations |
| `analysis/results.json` | Machine-readable CFD, natural/radiation, root-found torque sweep, structural, convergence, and area reconciliation data |
| `docs/variant_comparison.md` | Full variant parameter table, DFM changes, mass and volume breakdown, surface areas, and drawing package notes |
| `audit/verification.json` | Machine-readable Rev B body counts, volumes, masses, clearances, and drawing release checks |
| `drawings/` | Released Rev B3 3-sheet ASME Y14.5-2018 A3 drawing package with combined PDF and prior revision archive |
| `AGENTS.md` | Quick commands, conventions, project map, and phase status |
| `README.md` | Primary engineering report: visual overview, product breakdown, configuration and manufacturing, CFD/FEA results, design implications, verification, standards traceability, references, and appendices |

---

## Appendices

<details>
<summary>Appendix A: CAD Build, DFM, and Parametric System (detailed)</summary>

### CAD Build Breakdown

The model was built in SolidCraft with named features and driving parameters. `scripts/build_master.json` contains the 169-command master timeline that creates `qdd_actuator_master.sc`, `scripts/build_gear_teeth.json` contains the gear tooth-space batch, and `scripts/gen_revB.py` generates the V1 and V2 variant command JSON from parameterized fin and pocket settings. The Rev B geometry in `variants/qdd_v2_high_cooling_light.sc` is locked; the saved model has 15 closed watertight bodies and total volume 194207.67 mm^3.

| Script or state | Purpose |
|---|---|
| `scripts/build_master.json` | Master timeline for `qdd_actuator_master.sc` (169 commands) |
| `scripts/build_gear_teeth.json` | Gear tooth-space command batch used with the gear geometry |
| `scripts/gen_revB.py` | Generates the V1 and V2 variant command JSON from parameterized fin and pocket settings |
| `scripts/screenshots/quarter_cut_revB.json` | Quarter-cutaway section state for Rev B screenshots |
| `scripts/screenshots/quarter_cut_v1.json` | Quarter-cutaway section state for Variant 1 screenshots |

### Revision B DFM Changes

- Mounting lugs moved to Ø106.0 mm BCD with a Ø118.0 mm tip envelope so the six M4 through holes sit 5.0 mm radially outboard of the Ø96.0 mm cooling-fin tips.
- Rear flange ring added to stator_housing, Ø88.0 mm OD from Z = 5.0 to 8.0 mm. Rear M2.5 blind holes moved to Ø82.0 mm BCD and reduced to 3.0 mm depth, keeping a 1.75 mm minimum wall for the full hole depth.
- Encoder cap increased to Ø88.0 mm OD with Ø2.8 mm clearance holes on Ø82.0 mm BCD, leaving a 1.6 mm outer wall.
- Both variants use the cooling-fin zone Z = 8.7 to 21.0 mm so the first fin R0.6 root fillet retains a 0.1 mm barrel land above the flange step.
- Two plain annular rotor support bearings added, ID 18.0 / OD 28.0 x 4.0 mm wide:
  - rotor_bearing_rear at Z = 2.0 to 6.0, seated in the encoder cap bearing boss with Ø28.0 mm seat and Ø32.0 mm boss OD. Encoder PCB pocket ID is effectively Ø32.0 mm.
  - rotor_bearing_front at Z = 29.5 to 33.5, seated in a Ø28.0 x 4.0 mm deep counterbore in the rear of carrier_output.
  - Rotor rear journal runs Z = 2.2 to 6.5, rotor web runs Z = 6.5 to 9.5, and front pilot journal runs Z = 28.5 to 33.3. Axial running clearance is 0.5 mm at the rear web and 0.2 mm at the front counterbore floor.

### Bore Verification by Body

- encoder_cap bore Ø14: Z = 0 to 2 mm
- rotor_bearing_rear bore Ø18: Z = 2 to 6 mm
- rotor_sun_shaft bore Ø14: Z = 2.2 to 33.3 mm
- rotor_bearing_front bore Ø18: Z = 29.5 to 33.5 mm
- carrier_output bore Ø14: Z = 33.5 to 42 mm

The central clear passage remains at least Ø14 throughout all intervening seats and cavities.

### Notes

- The R2.5 pocket floor fillet remains omitted per the earlier kernel limitation; plan-view R2.5 pocket corner fillets are present in both variants.
- The planet gear and planet pin quantities in the drawing BOM are grouped as three identical parts per item.
- The final verified V2 solid measured 15 closed bodies and total volume 194207.66982081253 mm^3.

</details>

<details>
<summary>Appendix B: Rev B3 Drawing Drafting Cleanup and File Verification (detailed)</summary>

### Drawing Sheet Contents

- Sheet 1 `QDD-401-ASSY`: front base view at 1:1, Section A-A at 0.8:1, Section P-P at 1:2, isometric view at 1:2. Cutting-plane lines A-A and P-P are drawn with directional arrows and letter labels on the front view. Numbered item balloons 1 through 11 are manual leader notes with edge branches and verified non-crossing. The BOM is a manual borderless table with the exact 11 items, UNIT MASS (g) header, and 877.34 g title-block total mass. Output flange callout: 6X M5 X 0.8 - 6H X 7.0 DP ON Ø50.0 BCD. General assembly notes cover ASME Y14.5-2018 interpretation, millimeter units, 4:1 planetary ratio, Ø14.0 mm continuous wire pass-through, and bearing and retainer screw assembly requirements.
- Sheet 2 `QDD-401-001`: Section B-B at 0.85:1 and Detail C enlarged full section at 1.5:1. Datum A is on the Z = 30.0 internal bearing shoulder with Flatness 0.015; Datum B is on Ø74.0 H7 (+0.030/-0.000) BEARING SEAT with Perpendicularity Ø0.015 | A. Position Ø0.025 | A | B sits under Ø76.0 H7 (+0.030/-0.000) STATOR BORE. Total Runout 0.025 | B has a leader to the internal 54T ring gear; True Position Ø0.20 (M) | A | B sits under 6X Ø4.5 THRU, Ø106 BCD. Fin callouts 2.72 FIN PITCH and 1.40 FIN THK are moved outside the lug silhouette. Rear cap hole note: REAR CAP HOLES: 6X M2.5 X 0.45 - 6H X 3.0 DP ON Ø82.0 BCD (LOW-TORQUE THREADLOCKER REQ'D).
- Sheet 3 `QDD-401-002`: standalone drawing at 1.5:1 with local Datum A on the rear bearing shoulder and local Datum B on the Ø58.0 h6 (-0.000/-0.019) BEARING JOURNAL. No C or D datum mapping note. Front View (+Z) and Rear View (-Z) titles; Section D-D and Section E-E cutting-plane lines with arrows and letter labels on the front view. Datum A has Flatness 0.015; Parallelism 0.02 | A is on the front flange face; Datum B has Perpendicularity Ø0.015 | A. Position Ø0.02 | A | B under 3X Ø8.00 H7 ON Ø45.0 BCD; Position Ø0.15 | A | B under 6X M5 X 0.8 - 6H X 7.0 DP ON Ø50.0 BCD.

### Rev B3 Drafting Notes

- Revision B3 updates the Sheet 3 output-hole callout to `6X M5 X 0.8 - 6H X 7.0 DP (Ø4.20 TAP DRILL) ON Ø50.0 BCD`, moves the Flatness leader to the Z = 37.0 rear bearing shoulder, clears the 4.00 CB and 4.50 DP labels from horizontal lines, adds the pin bore H7 limits, and updates the Sheet 2 M3 callout, stacked bearing seat and stator bore text, and 6X M3 leader routing.
- SolidCraft does not support offset or aligned section views and does not support detail views of section views. The approved fallbacks are used: Section A-A is a straight full section along the 30/210 deg lug axis with a separate Section P-P through planet pin 1; Section D-D is a straight full section through pin bore 1; Section E-E is a straight full section through the lightening pocket; Detail C is an enlarged full section at 1.5:1.
- SolidCraft automatic balloons and parts lists do not group individual bodies of a multi-body part. The Sheet 1 BOM is a manual borderless table and the numbered item balloons are manual leader notes. The isometric view carries a note directing internal items to Section A-A and Section P-P.
- Every Feature Control Frame and datum feature flag is attached directly through a leader, extension line, or dimension attachment. No GD&T box is floating.
- All three sheets were visually inspected at 300 DPI before merging into `drawings/qdd_v2_drawing_package_revB3.pdf`.

### Drawing Package Files

| Drawing | Vector PDF | 300 DPI PNG |
|---|---|---|
| Sheet 1, `QDD-401-ASSY` | `drawings/QDD-401-ASSY_revB3.pdf` | `drawings/QDD-401-ASSY_revB3.png` |
| Sheet 2, `QDD-401-001` | `drawings/QDD-401-001_revB3.pdf` | `drawings/QDD-401-001_revB3.png` |
| Sheet 3, `QDD-401-002` | `drawings/QDD-401-002_revB3.pdf` | `drawings/QDD-401-002_revB3.png` |
| Combined package | `drawings/qdd_v2_drawing_package_revB3.pdf` | n/a |

</details>

<details>
<summary>Appendix C: Screenshot Definitions</summary>

### Screenshot Definitions

All screenshots are PNG captures of the SolidCraft model with the same camera definitions per view.

- `screenshots/<variant>/<variant>_front_iso.png`: front isometric view of the external assembly, showing the output flange, six M5 output holes, Ø58.0 h6 bearing journal, and front housing face.
- `screenshots/<variant>/<variant>_rear_iso.png`: rear isometric view showing the encoder cap, rear cap holes on Ø82.0 mm BCD, mounting lugs, and cooling-fin tips.
- `screenshots/<variant>/<variant>_quarter_section_iso.png`: quarter-cutaway section showing the finned stator housing, planetary gearset, cross-roller output bearing, hollow rotor shaft, and rotor support bearings.
- `screenshots/<variant>/<variant>_section_xz.png`: XZ section through the actuator axis showing the axial stack, planetary mesh, hollow bore, and rear bearing seats.

</details>

<details>
<summary>Appendix D: Symbols and Abbreviations</summary>

| Symbol or term | Meaning |
|---|---|
| `QDD` | Quasi-direct-drive actuator |
| `CHT` | Conjugate heat transfer |
| `CFD` | Computational fluid dynamics |
| `FEA` | Finite element analysis |
| `GD&T` | Geometric dimensioning and tolerancing |
| `STEP` | Standard for the exchange of product model data (ISO 10303) |
| `BCD` | Bolt circle diameter |
| `H7` / `h6` | ISO 286 tolerance classes for holes and shafts |
| `Sy` | Yield strength |
| `E` | Young's modulus |
| `FoS` | Factor of safety |
| `h_fin` / `h_barrel` / `h_cap` | Region-averaged convection coefficient on fins, barrel and lugs, and end faces |
| `Rth_120` | Overall thermal resistance at the 120 C winding limit, `(120 - 25) / P_allow` |
| `P_allow` | Allowable stator core loss at 120 C |
| `tau_cont` | Continuous torque rating at 120 C, `sqrt(P_allow / c_120)` |
| `c_120` | Copper loss torque coefficient at 120 C, 1.993 W/Nm^2 |
| `K_f` | Stress concentration ratio, FEA root stress divided by Lewis bending stress |
| `K_H` | Load sharing factor, 1.25 in the gear load case |
| `LC1` / `LC2` | Load case 1 (50 Nm) and load case 2 (100 Nm), each with 20 Nm overturning and 500 N radial load |
| `T10` | 10-node quadratic tetrahedral finite element |
| `SDK` / `AP214` | STEP application protocol used for CAD exchange |

</details>

---
