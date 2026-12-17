# Hollow-Bore QDD Actuator Module

## Quick Commands

- Generate variant command JSON: `python3 scripts/gen_revB.py`
- Validate verification audit: `python3 -m json.tool audit/verification.json > /dev/null`
- Check merged drawing page count: `gs -q -dNOSAFER -dNODISPLAY -c "(drawings/qdd_v2_drawing_package_revB3.pdf) (r) file runpdfbegin pdfpagecount = quit"`
- Rebuild the merged package: `pdfunite drawings/QDD-401-ASSY_revB3.pdf drawings/QDD-401-001_revB3.pdf drawings/QDD-401-002_revB3.pdf drawings/qdd_v2_drawing_package_revB3.pdf`

## Conventions

- Units are millimeters and degrees. The Z axis is the actuator rotation axis.
- `qdd_actuator_master.sc` is the baseline master and `variants/qdd_v2_high_cooling_light.sc` is the locked Rev B high cooling light variant.
- Rev B geometry is locked for the drawing release: 15 closed bodies, total volume 194207.66982081253 mm^3.
- Keep all 15 body names unchanged: stator_housing, stator_core, rotor_sun_shaft, planet_1 through planet_3, planet_pin_1 through planet_pin_3, carrier_output, output_bearing, bearing_retainer_ring, encoder_cap, rotor_bearing_rear, rotor_bearing_front.
- Section views are straight full sections. Detail C is an enlarged full section at 1.5:1.
- Every datum feature flag and Feature Control Frame must attach directly by leader, extension line, or dimension attachment.
- No em dashes, double hyphens, or dash equivalents in prose. Use commas, colons, or parentheses.
- Keep 300 DPI drawing PNG outputs with the matching PDF sheet in `drawings/`.

## Project Map

| Path | Purpose |
|------|---------|
| `qdd_actuator_master.sc` | Baseline master SolidCraft model |
| `variants/qdd_v2_high_cooling_light.sc` | Locked Rev B high cooling light variant |
| `exports/qdd_v1_baseline/` | Variant 1 assembly STEP export |
| `exports/qdd_v2_high_cooling_light/` | Variant 2 assembly STEP export |
| `screenshots/qdd_v1_baseline/` | Four matched Variant 1 PNG views |
| `screenshots/qdd_v2_high_cooling_light/` | Four matched Rev B PNG views |
| `drawings/` | Standalone Rev B3 sheet PDFs and PNGs plus merged package |
| `drawings/archive/` | Earlier combined drawing outputs retained for history |
| `scripts/` | SolidCraft command batches, variant generator, and cutaway states |
| `docs/variant_comparison.md` | Variant parameters, masses, DFM notes, drawing package notes |
| `audit/verification.json` | Machine-readable geometry, mass, clearance, and drawing checks |

## Status

| Phase | Description | Status |
|-------|-------------|--------|
| 1 | Baseline master actuator geometry | Complete |
| 2 | Rev B high cooling light variant geometry, masses, and clearances | Complete |
| 3 | STEP exports and matched screenshots for V1 and Rev B | Complete |
| 4 | Rev B2 standalone drawings, GD&T fixes, 300 DPI visual checks, merged package | Complete |
| 5 | Repository structure aligned to avionics-liquid-cold-plate layout, README and audit docs | Complete |
| 6 | Rev B3 targeted drawing cleanup, Sheet 2 and Sheet 3 callout and leader fixes, merged package | Complete |

## Deep Docs

- `docs/variant_comparison.md`: variant data, DFM changes, surface area and mass results, drawing notes.
- `README.md`: project overview, gallery, BOM, GD&T summary, structure, and reproduction notes.
- `audit/verification.json`: body volumes, assigned masses, clearance checks, drawing release paths.
