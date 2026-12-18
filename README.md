# Hollow-Bore QDD Actuator Module

A compact hollow-bore quasi-direct-drive (QDD) actuator module modeled as a locked 15-body solid in SolidCraft. The module combines a 4:1 single-stage planetary gearset, a continuous central wire pass-through, an integrated cross-roller output bearing, and a finned stator housing designed for high cooling airflow. This project covers the CAD build, variant DFM changes, mass and clearance verification, 3D screenshots, and a three-sheet ASME Y14.5 engineering drawing package.

<p align="center">
  <img src="https://img.shields.io/badge/SolidCraft-3D_CAD-2F6FEB?style=flat-square" />
  <img src="https://img.shields.io/badge/ASME_Y14.5-2018-1F883D?style=flat-square" />
  <img src="https://img.shields.io/badge/ISO_2768-mK_General_Tolerances-8250DF?style=flat-square" />
  <img src="https://img.shields.io/badge/STEP-AP214_Export-EA580C?style=flat-square" />
</p>

---

## Demo

<p align="center">
  <img src="screenshots/qdd_v2_high_cooling_light/qdd_v2_high_cooling_light_quarter_section_iso.png" alt="Rev B high cooling light QDD actuator module quarter section isometric view" width="100%"/>
</p>

<p align="center"><em>Rev B high cooling light quarter section: finned stator housing, planetary gearset, cross-roller output bearing, and hollow rotor shaft</em></p>

<table>
  <tr>
    <td width="50%" align="center">
      <img src="screenshots/qdd_v2_high_cooling_light/qdd_v2_high_cooling_light_front_iso.png" alt="Rev B front isometric view" width="100%"/>
      <br/>
      <em>Front Isometric View</em>
    </td>
    <td width="50%" align="center">
      <img src="screenshots/qdd_v2_high_cooling_light/qdd_v2_high_cooling_light_rear_iso.png" alt="Rev B rear isometric view" width="100%"/>
      <br/>
      <em>Rear Isometric View</em>
    </td>
  </tr>
</table>

<p align="center">
  <img src="screenshots/qdd_v2_high_cooling_light/qdd_v2_high_cooling_light_section_xz.png" alt="Rev B XZ section view showing internal stack" width="100%"/>
  <br/>
  <em>XZ Section: axial stack, planetary mesh, hollow bore, and rear bearing seats</em>
</p>

---

## Project Summary

The QDD actuator is a single-stage planetary actuator with a 4:1 reduction (18T sun gear, three 18T planet gears, 54T ring gear, module 1.25 mm). The rotor shaft is hollow with a continuous Ø14.0 mm central bore so wiring can pass through the module and downstream joint. The output carrier rides on a cross-roller bearing and transfers torque through a flange with six M5 mounting holes on a Ø50.0 mm bolt circle.

The stator housing is the structural and thermal backbone of the assembly. It carries the internal 54T ring gear, the stator core, the front support bearing seats, and an integral fin array for forced or natural convection cooling. Six mounting lugs with Ø4.5 mm through holes on a Ø106.0 mm bolt circle position the module in the parent structure. The stator housing is machined from 6061-T6 aluminum and Type II clear anodized; the carrier output is machined from 7075-T6 aluminum and finished with Type III hard black anodize on the wearing surfaces.

Revision B is the Design for Manufacturing (DFM) release applied across both variants. The common DFM changes include the relocated mounting lugs and rear flange ring, the encoder cap clearance layout, the shared cooling-fin zone, and the two plain annular rotor support bearings. Variant 2 (`qdd_v2_high_cooling_light`) is the selected manufacturing release. It uses the taller, thinner, tighter-pitch 5-fin array and deeper carrier lightening pockets while keeping the external envelope and mounting interfaces unchanged. The Rev B geometry in `variants/qdd_v2_high_cooling_light.sc` is locked for the drawing release. The final verified solid has 15 closed watertight bodies and a total model volume of 194207.67 mm^3.

---

## Variant Comparison

| Parameter | Variant 1: qdd_v1_baseline | Variant 2: qdd_v2_high_cooling_light |
|-----------|----------------------------|--------------------------------------|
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
| Total mass (g) | 869.99 | 877.34 |
| Fin-array wetted area (cm^2) | 120.479 | 201.131 |
| Total external air-wetted area (cm^2) | 211.364 | 292.016 |

---

## Component Gallery

<table>
  <tr>
    <td width="50%" align="center">
      <img src="screenshots/qdd_v1_baseline/qdd_v1_baseline_quarter_section_iso.png" alt="Variant 1 baseline quarter section" width="100%"/>
      <br/>
      <em>Variant 1 baseline quarter section</em>
    </td>
    <td width="50%" align="center">
      <img src="screenshots/qdd_v2_high_cooling_light/qdd_v2_high_cooling_light_quarter_section_iso.png" alt="Variant 2 high cooling light quarter section" width="100%"/>
      <br/>
      <em>Variant 2 high cooling light quarter section</em>
    </td>
  </tr>
</table>

<table>
  <tr>
    <td width="50%" align="center">
      <img src="drawings/QDD-401-ASSY_revB3.png" alt="Sheet 1 QDD-401-ASSY assembly drawing" width="100%"/>
      <br/>
      <em>QDD-401-ASSY: assembly, Section A-A, Section P-P, and BOM</em>
    </td>
    <td width="50%" align="center">
      <img src="drawings/QDD-401-001_revB3.png" alt="Sheet 2 QDD-401-001 stator housing drawing" width="100%"/>
      <br/>
      <em>QDD-401-001: stator housing, Section B-B, and Detail C</em>
    </td>
  </tr>
</table>

<p align="center">
  <img src="drawings/QDD-401-002_revB3.png" alt="Sheet 3 QDD-401-002 carrier output drawing" width="100%"/>
  <br/>
  <em>QDD-401-002: carrier output, front and rear views, Section D-D, and Section E-E</em>
</p>

---

## Bill of Materials

Variant 2 unit masses are measured from the final filleted bodies using the assigned material densities. The assembly total is 877.34 g.

| # | Part | Qty | Material | Unit Mass (g) |
|---|------|-----|----------|---------------|
| 1 | stator_housing | 1 | 6061-T6 Aluminum | 177.07 |
| 2 | stator_core | 1 | Composite copper-iron | 233.88 |
| 3 | rotor_sun_shaft | 1 | 4340 Steel | 122.56 |
| 4 | planet gear | 3 | 4340 Steel | 18.27 |
| 5 | planet pin | 3 | 4340 Steel | 4.93 |
| 6 | carrier_output | 1 | 7075-T6 Aluminum | 78.22 |
| 7 | output_bearing | 1 | 4340 Steel | 88.66 |
| 8 | bearing_retainer_ring | 1 | 6061-T6 Aluminum | 18.39 |
| 9 | encoder_cap | 1 | 6061-T6 Aluminum | 66.27 |
| 10 | rotor_bearing_rear | 1 | 4340 Steel | 11.34 |
| 11 | rotor_bearing_front | 1 | 4340 Steel | 11.34 |

---

## Design for Manufacturing

### Revision B DFM Changes

- Mounting lugs moved to Ø106.0 mm BCD with a Ø118.0 mm tip envelope so the six M4 through-holes sit 5.0 mm radially outboard of the Ø96.0 mm cooling-fin tips.
- Rear flange ring added to stator_housing, Ø88.0 mm OD from Z = 5.0 to 8.0 mm. Rear M2.5 blind holes moved to Ø82.0 mm BCD and reduced to 3.0 mm depth, keeping a 1.75 mm minimum wall for the full hole depth.
- Encoder cap increased to Ø88.0 mm OD with Ø2.8 mm clearance holes on Ø82.0 mm BCD, leaving a 1.6 mm outer wall.
- Both variants use the cooling-fin zone Z = 8.7 to 21.0 mm so the first fin R0.6 root fillet retains a 0.1 mm barrel land above the flange step.
- Two plain annular rotor support bearings added, ID 18.0 / OD 28.0 x 4.0 mm wide:
  - rotor_bearing_rear at Z = 2.0 to 6.0, seated in the encoder cap bearing boss with Ø28.0 mm seat and Ø32.0 mm boss OD. Encoder PCB pocket ID is effectively Ø32.0 mm.
  - rotor_bearing_front at Z = 29.5 to 33.5, seated in a Ø28.0 x 4.0 mm deep counterbore in the rear of carrier_output.
  - Rotor rear journal runs Z = 2.2 to 6.5, rotor web runs Z = 6.5 to 9.5, and front pilot journal runs Z = 28.5 to 33.3. Axial running clearance is 0.5 mm at the rear web and 0.2 mm at the front counterbore floor.

### Verification Summary

| Check | Variant 2 Result |
|-------|------------------|
| Named component groups | 11 |
| Solid body count | 15 |
| All bodies closed and watertight | Pass |
| Interference scan overlaps | 0 |
| Unchecked clearance pairs | 0 |
| Continuous hollow bore | Pass, Ø14.0 mm |
| Coaxial bolt patterns | Pass |
| Gear mesh minimum flank clearance | about 0.070 mm per side |
| Fin-to-lug axial clearance | 0.4 mm |
| Rotor rear axial clearance | 0.5 mm |
| Rotor front axial clearance | 0.2 mm |
| Overall bounding box X x Y x Z | 103.799 x 118.000 x 42.000 mm |
| Total model volume | 194207.67 mm^3 |
| Total estimated mass | 877.34 g |

### Material and Process Summary

| Component | Material | Finish | Manufacturing Process |
|-----------|----------|--------|-----------------------|
| stator_housing | 6061-T6 Aluminum | Clear anodize Type II | CNC milling and turning; fins and lug outline machined |
| stator_core | Composite copper-iron | None | Laminated core assembly |
| rotor_sun_shaft | 4340 Steel | Ground journals | Turning, hobbing, heat treat, grinding |
| planet gear | 4340 Steel | Ground bore and faces | Hobbing, heat treat, grinding |
| planet pin | 4340 Steel | Ground OD | Turning, heat treat, centerless grinding |
| carrier_output | 7075-T6 Aluminum | Hard black anodize Type III | CNC milling and turning; pockets milled |
| output_bearing | 4340 Steel | Ground raceways | Hard turning, heat treat, raceway grinding |
| bearing_retainer_ring | 6061-T6 Aluminum | Clear anodize Type II | CNC turning and drilling |
| encoder_cap | 6061-T6 Aluminum | Hard black anodize Type III | CNC turning and milling |
| rotor_bearing_rear | 4340 Steel | Ground raceways | Bearing manufacturing |
| rotor_bearing_front | 4340 Steel | Ground raceways | Bearing manufacturing |

---

## GD&T and Engineering Drawings

The drawing package is three standalone single-sheet ISO A3 drawings with full border, zone grid, and title block, plus a merged review PDF. All three sheets were visually checked at 300 DPI before merging.

| Drawing | Title | Sheet Contents | Sheet Scale |
|---------|-------|----------------|-------------|
| QDD-401-ASSY | Hollow-Bore QDD Actuator Assembly | Front base view, Section A-A, Section P-P, isometric view, manual BOM table, numbered item balloons 1 through 11 | 1:1 |
| QDD-401-001 | Stator Housing | Front view (+Z), Section B-B, Detail C enlarged section, isometric view, manufacturing notes | AS NOTED |
| QDD-401-002 | Carrier Output | Front view (+Z), Rear view (-Z), Section D-D, Section E-E, isometric view, manufacturing notes | 1.5:1 |

### Sheet 1: QDD-401-ASSY

- Front base view scale 1:1, isometric view scale 1:2, Section A-A scale 0.8:1, Section P-P scale 1:2.
- Full cutting-plane lines with directional arrows and letter labels on the front base view for Section A-A and Section P-P.
- Manual numbered item balloons 1 through 11 on Section A-A and Section P-P, verified non-crossing.
- Output flange callout: 6X M5 X 0.8 - 6H X 7.0 DP ON Ø50.0 BCD.
- BOM header uses UNIT MASS (g); title block total mass 877.34 g.
- General assembly notes cover ASME Y14.5-2018 interpretation, millimeter units, 4:1 planetary ratio, Ø14.0 mm continuous wire pass-through, and bearing and retainer screw assembly requirements.

### Sheet 2: QDD-401-001 Stator Housing

- Front view separated generously from Section B-B; Detail C enlarged to 1.5:1 and shifted clear of the main section.
- Cutting-plane line B-B with arrows and letter labels on the front view.
- Datum A on the Z = 30.0 internal bearing shoulder with Flatness 0.015.
- Datum B on Ø74.0 H7 (+0.030/-0.000) BEARING SEAT with Perpendicularity Ø0.015 | A.
- Position Ø0.025 | A | B directly under Ø76.0 H7 (+0.030/-0.000) STATOR BORE.
- Total Runout 0.025 | B with leader to the internal 54T ring gear.
- True Position Ø0.20 (M) | A | B under 6X Ø4.5 THRU, Ø106 BCD.
- Fin callouts 2.72 FIN PITCH and 1.40 FIN THK moved outside the lug silhouette; all dimension text cleared from the lug, fin, and bore outlines.
- Rear cap hole note: REAR CAP HOLES: 6X M2.5 X 0.45 - 6H X 3.0 DP ON Ø82.0 BCD (LOW-TORQUE THREADLOCKER REQ'D).

### Sheet 3: QDD-401-002 Carrier Output

- Standalone drawing using local Datum A for the rear bearing shoulder and Datum B for the Ø58.0 h6 (-0.000/-0.019) BEARING JOURNAL. No C or D datum mapping note.
- Front View (+Z) and Rear View (-Z) titles; Section D-D and Section E-E cutting-plane lines with arrows and letter labels on the front view.
- Sheet scale and view scale set to 1.5:1; callouts repositioned clear of geometry and sheet borders.
- Datum A on the rear bearing shoulder with Flatness 0.015; Parallelism 0.02 | A on the front flange face.
- Datum B attached to the Ø58.0 h6 bearing journal dimension with Perpendicularity Ø0.015 | A.
- Position Ø0.02 | A | B under 3X Ø8.00 H7 ON Ø45.0 BCD.
- Position Ø0.15 | A | B under 6X M5 X 0.8 - 6H X 7.0 DP ON Ø50.0 BCD.

### Drawing Package Notes

- Rev B geometry is locked in `variants/qdd_v2_high_cooling_light.sc`; drawing edits do not modify the solid model.
- Section views are straight full sections. The carrier Section E-E is a straight full section through the lightening pocket; Section D-D passes through pin bore 1.
- Numbered item balloons are implemented as manual leader notes with edge branches because the multibody design does not support native automatic item balloons without converting every body to an assembly component.
- Every datum feature and feature control frame is attached directly by leader, extension line, or dimension attachment. No GD&T box is floating.
- Standalone outputs were visually inspected at 300 DPI and merged in sheet order into `drawings/qdd_v2_drawing_package_revB3.pdf`.

---

## Tech Stack

| Tool | Purpose |
|------|---------|
| SolidCraft | Parametric solid modeling, assembly, drawing views, GD&T, PDF and PNG export |
| ASME Y14.5-2018 | Dimensioning and tolerancing standard for drawing callouts |
| ISO 2768-mK | General linear and angular tolerances on part drawings |
| Python | Verification scripts for bodies, clearances, masses, and drawing data checks |
| uv | Python dependency management for analysis scripts |
| pdfunite | Merge the three standalone drawing PDFs into the release package |
| PNG 300 DPI | Visual inspection and portfolio screenshots |

---

## Project Structure

```text
qdd-actuator-module/
├── AGENTS.md
├── README.md
├── qdd_actuator_master.sc
├── audit/
│   └── verification.json
├── docs/
│   └── variant_comparison.md
├── drawings/
│   ├── QDD-401-ASSY_revB3.pdf
│   ├── QDD-401-ASSY_revB3.png
│   ├── QDD-401-001_revB3.pdf
│   ├── QDD-401-001_revB3.png
│   ├── QDD-401-002_revB3.pdf
│   ├── QDD-401-002_revB3.png
│   ├── qdd_v2_drawing_package_revB3.pdf
│   └── archive/
│       ├── revB2/ (Rev B2 standalone sheets and merged package)
│       ├── qdd_v2_drawing_package.pdf
│       └── qdd_v2_drawings_sheet1_assy.pdf and earlier sheet outputs
├── exports/
│   ├── qdd_v1_baseline/
│   │   └── qdd_v1_baseline_assembly.step
│   └── qdd_v2_high_cooling_light/
│       └── qdd_v2_high_cooling_light_assembly.step
├── screenshots/
│   ├── qdd_v1_baseline/
│   │   ├── qdd_v1_baseline_front_iso.png
│   │   ├── qdd_v1_baseline_rear_iso.png
│   │   ├── qdd_v1_baseline_quarter_section_iso.png
│   │   └── qdd_v1_baseline_section_xz.png
│   └── qdd_v2_high_cooling_light/
│       ├── qdd_v2_high_cooling_light_front_iso.png
│       ├── qdd_v2_high_cooling_light_rear_iso.png
│       ├── qdd_v2_high_cooling_light_quarter_section_iso.png
│       └── qdd_v2_high_cooling_light_section_xz.png
├── scripts/
│   ├── build_master.json
│   ├── build_gear_teeth.json
│   ├── gen_revB.py
│   └── screenshots/
│       ├── quarter_cut_revB.json
│       └── quarter_cut_v1.json
└── variants/
    └── qdd_v2_high_cooling_light.sc
```

---

## Reproducing the Variants

The saved SolidCraft command batches and helper generator live under `scripts/`.

| Script | Purpose |
|--------|---------|
| `scripts/build_master.json` | Saved SolidCraft command timeline for `qdd_actuator_master.sc` (169 commands) |
| `scripts/build_gear_teeth.json` | Gear tooth-space command batch used with the gear geometry |
| `scripts/gen_revB.py` | Generates the V1 and V2 variant command JSON from parameterized fin and pocket settings |
| `scripts/screenshots/quarter_cut_revB.json` | Quarter-cutaway section state for Rev B screenshots |
| `scripts/screenshots/quarter_cut_v1.json` | Quarter-cutaway section state for Variant 1 screenshots |

```bash
python3 scripts/gen_revB.py
python3 -m json.tool audit/verification.json > /dev/null
```

The parameter generator writes the variant command JSON next to the script. The interactive designs remain in `qdd_actuator_master.sc` and `variants/qdd_v2_high_cooling_light.sc`.

---

## Documentation

| Document | Contents |
|----------|----------|
| `docs/variant_comparison.md` | Variant parameter table, DFM changes, mass and volume data, drawing package notes |
| `audit/verification.json` | Machine-readable body counts, volumes, assigned masses, clearances, and drawing release checks |
| `AGENTS.md` | Quick commands, conventions, project map, and status |
| `README.md` | Project overview, CAD build summary, product data, screenshots, drawings, and references |

---

## References

1. ASME Y14.5-2018, *Dimensioning and Tolerancing*. American Society of Mechanical Engineers.
2. ISO 2768-1:1989, *General tolerances, Part 1: Tolerances for linear and angular dimensions without individual tolerance indications*.
3. ISO 286-2:2010, *Geometrical product specifications (GPS), ISO code system for tolerances on linear sizes, Tables of standard tolerance classes and limit deviations for holes and shafts*.
4. Shigley, J.E., Mischke, C.R., Budynas, R.G. *Shigley's Mechanical Engineering Design*, 11th Edition. McGraw-Hill, 2019.
5. *Machinery's Handbook*, 31st Edition. Industrial Press, 2016.

---

## CFD and FEA Analysis

| Artifact | Contents |
|----------|----------|
| `analysis/report/qdd_cfd_fea_report.md` | Full upgraded thermal CFD, CHT, structural FEA, verification gates, mesh convergence, sanity checks, and figures |
| `analysis/results.json` | Machine-readable CFD, natural/radiation, root-found torque sweep, structural, convergence, and area reconciliation data |
| `analysis/plots/` | Six 300 DPI figures: split thermal rating, exact 120 C airflow sweep, carrier trade, capped-mask 3D mid-fin slice, cleaned carrier stress contour, filleted gear root stress |
| `analysis/scripts/` | Case generators, 3D CFD post-processing, CHT root-finder, plotting, and report scripts |
| `analysis/cfd/cases/` | Natural, 2D slice, and 3D 0.33 mm (4 cells across the 1.325 mm gap) forced cases with `cap_solid_radius_m` interior cap |
| `analysis/fea/results/` | CrucibleFEA result JSON for bare/ring housing, reversed torque, carrier mesh convergence, filleted gear 3-mesh study, pin, and thermal runs |

Natural convection was re-swept at 5, 10, 15 and 25 W with and without linearized radiation. Exposed surfaces use emissivity 0.80, while facing fin sidewalls use an enclosure-limited effective emissivity of 0.95 * (A_open / A_sidewall) = 0.1574 (V1) and 0.0895 (V2) to avoid overcounting cavity radiation. At 25 W, convection-only reaches 289.7 C for both variants; with corrected radiation it reaches 150.8 C (V1) and 150.4 C (V2). At the exact 120 C operating point, radiative loss is 10.49 W (V1) and 10.59 W (V2), down from the previously inflated 17.47/18.81 W. Exact 120 C root-found continuous torque at 0 m/s is 1.87 Nm convection-only for both variants and 2.94 / 2.95 Nm with radiation.

Forced convection is reported as the exact 120 C root-found 2D vertical-slice sweep, clearly labeled as a conservative 2D estimate because the 2D slice turns annular fin valleys into dead-end cavities, and cross-checked at 2.0 m/s against the Churchill-Bernstein cylinder correlation (barrel h 19.15 / 18.11 W/m2K at Re_D = 12295). The curve is strictly monotonic over 0.0 to 4.0 m/s: continuous torque rises from 1.87 Nm at 0 m/s to 4.53 / 4.65 Nm at 2.0 m/s and 5.72 / 6.19 Nm at 4.0 m/s. The 3D high-Re LBM attempt did not pass its convergence gates (TRT at tau = 0.505 diverged by step 250; stable runs required viscous clamping at tau_min = 0.55 with about 11 percent final-1000-step flux drift) and is documented only as a limitation. The 3D solid interior is capped at r < 38 mm over the actuator axial span so no fluid circulates inside the hollow housing; a 1000-step V2 capped-mask diagnostic run is used only for the Plot 04 mid-fin slice.

Structural upgrades: filleted 18T planet tooth root (r_f = 0.375 mm) converged peak 301 / 602 MPa at 50 / 100 Nm (K_f = 1.75, FoS 1.41), down from 742 MPa sharp corner. Bonded 4340 bearing ring reduces 74 mm H7 bore ovalization from 128 / 94 um to 33.2 / 33.1 um for V1/V2; material-specific governing FoS is min(276 / 59.2, 850 / 99.5) = 4.66 (V1) and min(276 / 59.5, 850 / 97.8) = 4.64 (V2). Reversed -100 Nm torque gives 108.0 / 103.5 MPa, above +100 Nm results (106.7 / 101.9 MPa), confirming the additive worst-case direction. Reaction equilibrium residuals are below 1e-4 for all reported cases (1.9e-5 to 6.7e-5 for housing, maximum 8.3e-8 for carrier, below 1e-10 for gear and pin). V2 carrier mesh convergence coarse/medium/fine: peak VM 54.8 / 68.6 / 73.2 MPa, pocket web 40.9 / 48.2 / 63.5 MPa, torque stiffness 1.972 / 1.872 / 1.830 MNm/rad.
