# QDD Actuator Module Variant Summary

Last updated: 2026-12-16
Revision: B

## Variant Parameters

| Parameter | Variant 1: qdd_v1_baseline | Variant 2: qdd_v2_high_cooling_light |
|-----------|------------------------------|--------------------------------------|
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

## DFM Changes in Revision B

- Mounting lugs moved to Ø106.0 mm BCD and Ø118.0 mm tip envelope so the six M4 through-holes sit 5.0 mm radially outboard of the Ø96.0 mm cooling-fin tips.
- Rear flange ring added to stator_housing, Ø88.0 mm OD from Z=5.0 to 8.0 mm. Rear M2.5 blind holes moved to Ø82.0 mm BCD and reduced to 3.0 mm depth, keeping a 1.75 mm minimum wall for the full hole depth.
- Encoder cap increased to Ø88.0 mm OD with Ø2.8 mm clearance holes on Ø82.0 mm BCD, leaving a 1.6 mm outer wall.
- Both variants use cooling-fin zone Z=8.7 to 21.0 mm so the first fin R0.6 root fillet retains a 0.1 mm barrel land above the flange step.
- Two plain annular rotor support bearings added, ID18.0 / OD28.0 x 4.0 mm wide.
  - rotor_bearing_rear at Z=2.0 to 6.0, seated in the encoder cap bearing boss with Ø28.0 seat and Ø32.0 boss OD. Encoder PCB pocket ID is effectively Ø32.0.
  - rotor_bearing_front at Z=29.5 to 33.5, seated in a Ø28.0 x 4.0 mm deep counterbore in the rear of carrier_output.
  - Rotor rear journal runs Z=2.2 to 6.5, rotor web runs Z=6.5 to 9.5, front pilot journal runs Z=28.5 to 33.3. Axial running clearance is 0.5 mm at the rear web and 0.2 mm at the front counterbore floor.

## Verification Summary

| Check | Variant 1 | Variant 2 |
|-------|-----------|-----------|
| Named component groups | 11 | 11 |
| Solid body count | 15 | 15 |
| All bodies closed and watertight | Pass | Pass |
| Interference scan overlaps | 0 | 0 |
| Unchecked clearance pairs | 0 | 0 |
| Continuous hollow bore | Pass, Ø14.0 mm | Pass, Ø14.0 mm |
| Coaxial bolt patterns | Pass | Pass |
| Gear mesh minimum flank clearance | about 0.070 mm per side | about 0.070 mm per side |
| Fin-to-lug axial clearance | 0.4 mm | 0.4 mm |
| Rotor rear axial clearance | 0.5 mm | 0.5 mm |
| Rotor front axial clearance | 0.2 mm | 0.2 mm |
| Overall bounding box X x Y x Z (mm) | 103.799 x 118.000 x 42.000 | 103.799 x 118.000 x 42.000 |

Bore verification by body:
- encoder_cap bore Ø14: Z=0 to 2
- rotor_bearing_rear bore Ø18: Z=2 to 6
- rotor_sun_shaft bore Ø14: Z=2.2 to 33.3
- rotor_bearing_front bore Ø18: Z=29.5 to 33.5
- carrier_output bore Ø14: Z=33.5 to 42

The central clear passage remains at least Ø14 throughout all intervening seats and cavities.

## Surface Area Results

Areas are measured from the final filleted CAD solid.

| Surface area metric | Variant 1 (cm^2) | Variant 2 (cm^2) |
|---------------------|------------------|------------------|
| Fin-array wetted area | 120.479 | 201.131 |
| Total external air-wetted housing area | 211.364 | 292.016 |

Fin-array wetted area includes fin tips, both side faces of every fin, exposed barrel between fins, and the R0.6 fin root fillets in the fin zone. Total external area includes all air-wetted stator_housing exterior surfaces including the rear flange ring and lugs, and excludes bores, holes, and mating faces.

## Volumes and Estimated Mass

| Body | Material | Density (kg/m^3) | Volume V1 (cm^3) | Volume V2 (cm^3) | Mass V1 (g) | Mass V2 (g) |
|------|----------|-------------------|------------------|------------------|-------------|-------------|
| stator_housing | 6061-T6 Al | 2700 | 61.626 | 65.580 | 166.39 | 177.07 |
| stator_core | composite copper-iron | 7600 | 30.773 | 30.773 | 233.88 | 233.88 |
| rotor_sun_shaft | 4340 steel | 7850 | 15.613 | 15.613 | 122.56 | 122.56 |
| planet_1 | 4340 steel | 7850 | 2.327 | 2.327 | 18.27 | 18.27 |
| planet_2 | 4340 steel | 7850 | 2.327 | 2.327 | 18.27 | 18.27 |
| planet_3 | 4340 steel | 7850 | 2.327 | 2.327 | 18.27 | 18.27 |
| planet_pin_1 | 4340 steel | 7850 | 0.628 | 0.628 | 4.93 | 4.93 |
| planet_pin_2 | 4340 steel | 7850 | 0.628 | 0.628 | 4.93 | 4.93 |
| planet_pin_3 | 4340 steel | 7850 | 0.628 | 0.628 | 4.93 | 4.93 |
| carrier_output | 7075-T6 Al | 2810 | 29.019 | 27.835 | 81.54 | 78.22 |
| output_bearing | 4340 steel | 7850 | 11.294 | 11.294 | 88.66 | 88.66 |
| bearing_retainer_ring | 6061-T6 Al | 2700 | 6.811 | 6.811 | 18.39 | 18.39 |
| encoder_cap | 6061-T6 Al | 2700 | 24.544 | 24.544 | 66.27 | 66.27 |
| rotor_bearing_rear | 4340 steel | 7850 | 1.445 | 1.445 | 11.34 | 11.34 |
| rotor_bearing_front | 4340 steel | 7850 | 1.445 | 1.445 | 11.34 | 11.34 |
| **Total** |  |  | **191.438** | **194.208** | **869.99** | **877.34** |

Estimated total actuator mass: Variant 1 = 0.8700 kg, Variant 2 = 0.8773 kg.

## Drawing BOM Values for Variant 2

| Item | Part Name | Qty | Material | Unit Mass (g) |
|------|-----------|-----|----------|---------------|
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

## Deliverables

- `qdd_actuator_master.sc`
- `qdd_v2_high_cooling_light.sc`
- `qdd_v1_baseline.step`
- `qdd_v2_high_cooling_light.step`
- `qdd_v1_baseline_front_iso.png`
- `qdd_v1_baseline_rear_iso.png`
- `qdd_v1_baseline_quarter_section_iso.png`
- `qdd_v1_baseline_section_xz.png`
- `qdd_v2_high_cooling_light_front_iso.png`
- `qdd_v2_high_cooling_light_rear_iso.png`
- `qdd_v2_high_cooling_light_quarter_section_iso.png`
- `qdd_v2_high_cooling_light_section_xz.png`
- `qdd_v2_drawings_sheet1_assy.pdf`
- `qdd_v2_drawings_sheet2_housing.pdf`
- `qdd_v2_drawings_sheet3_carrier.pdf`
- `qdd_v2_drawing_package.pdf`
- `qdd_v2_drawings_sheet1_assy.png`
- `qdd_v2_drawings_sheet2_housing.png`
- `qdd_v2_drawings_sheet3_carrier.png`

## Drawing Package Notes

- Sheet 1 scale is 1:1; the isometric view is 1:2. Sheet 2 has Section B-B at 1:1 and Detail C at 2:1. Sheet 3 views are 2:1.
- SolidCraft does not support offset or aligned section views and does not support detail views of section views. The approved fallbacks are used: Section A-A is a straight full section along the 30/210 deg lug axis with a separate Section P-P at 1:2 through planet pin 1; Section D-D is a straight full section through pin bore 1; Section E-E is a straight full section through pocket 1; Detail C is an enlarged full section at 2:1.
- SolidCraft automatic balloons and parts lists do not group individual bodies of a multi-body part. The Sheet 1 BOM is a manual borderless table with the exact 11 items. Numbered item balloons on the hidden-line-removed isometric view are not shown because internal bodies are not visible in that view; the isometric view carries a note directing internal items to Section A-A and Section P-P.
- SolidCraft enforces unique datum letters across a multi-sheet drawing, so Sheet 3 uses local datums C and D for the rear bearing shoulder and bearing journal. The Sheet 3 note maps C to the requested A feature and D to the requested B feature.
- All requested GD&T characteristics were supported: flatness, perpendicularity, position with MMC modifier, total runout, and parallelism.

## Notes

- The R2.5 pocket floor fillet remains omitted per the earlier kernel limitation; plan-view R2.5 pocket corner fillets are present in both variants.
- The planet gear and planet pin quantities in the drawing BOM are grouped as three identical parts per item.
