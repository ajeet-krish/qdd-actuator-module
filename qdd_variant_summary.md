# QDD Actuator Module Variant Summary

Last updated: 2026-12-16

## Variant Parameters

| Parameter | Variant 1: qdd_v1_baseline | Variant 2: qdd_v2_high_cooling_light |
|-----------|------------------------------|--------------------------------------|
| fin_height (mm) | 4.0 | 6.0 |
| fin_count | 4 | 6 |
| fin_thickness (mm) | 1.8 | 1.3 |
| carrier_pocket_depth (mm) | 3.0 | 7.5 |

## Verification Summary

| Check | Variant 1 | Variant 2 |
|-------|-----------|-----------|
| Named component groups | 9 | 9 |
| Solid body count | 13 | 13 |
| All bodies closed and watertight | Pass | Pass |
| Interference scan overlaps | 0 | 0 |
| Unchecked clearance pairs | 0 | 0 |
| Continuous hollow bore | Pass, diameter 14.0 mm | Pass, diameter 14.0 mm |
| Coaxial bolt patterns | Pass | Pass |
| Gear mesh minimum flank clearance | about 0.070 mm per side | about 0.070 mm per side |
| Fin-to-lug axial clearance | 0.9 mm | 0.9 mm |
| Overall bounding box X x Y x Z (mm) | 95.138 x 108.000 x 42.000 | 96.000 x 108.000 x 42.000 |

Notes:
- The continuous bore is verified by cylindrical bore faces from Z=0 to 5 (encoder cap), Z=6 to 28.5 (rotor shaft), and Z=29.5 to 42 (carrier output). The intervening Z=5 to 6 and Z=28.5 to 29.5 intervals are open internal cavities.
- All bearing seats, stator fit, retainer, pins, and gear interfaces are modeled at exact nominal line-to-line dimensions, producing zero volume overlap.
- The Variant 2 parameter change regenerated the fin pattern with six fins. The two new fin instances were then merged into stator_housing and given the same R0.6 fin root fillets before final verification and export.
- The R2.5 pocket floor fillet was omitted after the kernel rejected it on the 3.0 mm baseline pocket with the recorded local limit of 1.296792 mm. The plan-view R2.5 pocket corner fillets are present in both variants.

## Surface Area Results

Areas are measured from the final filleted CAD solid.

| Surface area metric | Variant 1 (cm^2) | Variant 2 (cm^2) |
|---------------------|------------------|------------------|
| Fin-array wetted area | 124.965 | 238.492 |
| Total external air-wetted housing area | 193.111 | 306.638 |

Fin-array wetted area includes fin tips, both side faces of every fin, exposed barrel between fins, and the R0.6 fin root fillets in the fin zone. Total external area includes all air-wetted stator_housing exterior surfaces, including lugs and exposed chamfers, and excludes bores, holes, and mating faces.

## Volumes and Estimated Mass

| Body | Material | Density (kg/m^3) | Volume V1 (cm^3) | Volume V2 (cm^3) | Mass V1 (g) | Mass V2 (g) |
|------|----------|-------------------|------------------|------------------|-------------|-------------|
| stator_housing | 6061-T6 Al | 2700 | 56.397 | 61.750 | 152.27 | 166.72 |
| stator_core | composite copper-iron | 7600 | 30.773 | 30.773 | 233.88 | 233.88 |
| rotor_sun_shaft | 4340 steel | 7850 | 15.067 | 15.067 | 118.27 | 118.27 |
| planet_1 | 4340 steel | 7850 | 2.327 | 2.327 | 18.27 | 18.27 |
| planet_2 | 4340 steel | 7850 | 2.327 | 2.327 | 18.27 | 18.27 |
| planet_3 | 4340 steel | 7850 | 2.327 | 2.327 | 18.27 | 18.27 |
| planet_pin_1 | 4340 steel | 7850 | 0.628 | 0.628 | 4.93 | 4.93 |
| planet_pin_2 | 4340 steel | 7850 | 0.628 | 0.628 | 4.93 | 4.93 |
| planet_pin_3 | 4340 steel | 7850 | 0.628 | 0.628 | 4.93 | 4.93 |
| carrier_output | 7075-T6 Al | 2810 | 30.867 | 29.682 | 86.74 | 83.41 |
| output_bearing | 4340 steel | 7850 | 11.294 | 11.294 | 88.66 | 88.66 |
| bearing_retainer_ring | 6061-T6 Al | 2700 | 6.811 | 6.811 | 18.39 | 18.39 |
| encoder_cap | 6061-T6 Al | 2700 | 21.979 | 21.979 | 59.34 | 59.34 |
| **Total** |  |  | **182.056** | **186.223** | **827.16** | **838.28** |

Estimated total actuator mass: Variant 1 = 0.8272 kg, Variant 2 = 0.8383 kg. Variant 2 is 0.0111 kg heavier despite the lighter carrier because the taller, six-fin housing adds more aluminum mass than the deeper pockets remove.

## Deliverables

- `qdd_actuator_master.sc`
- `qdd_v2_high_cooling_light.sc` (finalized Variant 2 source copy)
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
