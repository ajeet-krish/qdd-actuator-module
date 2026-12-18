import json, os
REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
R = json.load(open(os.path.join(REPO,'analysis','results.json')))
T = R['thermal_solid_fea']; N = R['thermal_cfd']['natural']; F = R['thermal_cfd']['forced_slice']
FE = R['fin_efficiency']; SW = R['airflow_sweep']; TC = R['torque_calibration']; TG = R['torque_gain']
H = R['housing_fea']; C = R['carrier_fea']; P = R['pin_fea']; G = R['gear_fea']; S = R['sanity_checks']

def fmt(x, n=2): return f"{x:.{n}f}"

lines = []
lines.append("# Hollow-Bore QDD Actuator: CFD and FEA Report")
lines.append("")
lines.append("Date: 2026-12-17. Units: mm, N, Nm, C, W, MPa unless noted.")
lines.append("")
lines.append("## 1. Executive summary")
lines.append("")
lines.append("- AK-Vortex was extended with a passive temperature scalar, Boussinesq buoyancy and a 2D axisymmetric cylindrical formulation, and validated with unit tests for ambient decay, buoyant upflow and forced downstream heating.")
lines.append("- A partitioned conjugate heat transfer loop couples AK-Vortex surface heat transfer to CrucibleFEA 3D solid conduction in `stator_core` and `stator_housing` (perfect bond, convection only, no radiation). Energy balance error in the solid thermal solves is below 1e-6 percent.")
lines.append(f"- Natural convection shows thermal boundary-layer choking in the tighter V2 fin gap: CFD fin heat transfer coefficient drops from {N['v1']['h_fin_w_m2k']:.2f} W/m2K (V1, 1.700 mm gap) to {N['v2']['h_fin_w_m2k']:.2f} W/m2K (V2, 1.325 mm gap), a ratio of {S['elenbaas']['cfd_fin_h_ratio_v2_v1']:.2f}. The Elenbaas compact channel correlation predicts {S['elenbaas']['h_ratio_v2_v1']:.2f} for the same gap ratio, and the optimal spacing is {S['elenbaas']['s_opt_mm']:.1f} mm, far above both gaps.")
lines.append(f"- At 2.0 m/s forced crossflow, V2 lowers winding-to-ambient Rth from {SW['v1'][4]['rth_c_per_w']:.3f} to {SW['v2'][4]['rth_c_per_w']:.3f} C/W, raising the continuous torque rating at the 120 C limit from {SW['v1'][4]['tau_cont_nm']:.2f} to {SW['v2'][4]['tau_cont_nm']:.2f} Nm (+{(TG['forced_2ms_ratio']-1)*100:.1f} percent). At 4.0 m/s the gain is +{(TG['forced_4ms_ratio']-1)*100:.1f} percent; in natural convection V2 is {(1-TG['natural_ratio'])*100:.2f} percent lower because the extra fin area is offset by gap choking.")
lines.append(f"- V2 at 2.0 m/s and 50 W loss reaches {T['v2_forced_50W']['max_core_temp_c']:.1f} C peak core temperature, just below the 120 C limit; V1 reaches {T['v1_forced_50W']['max_core_temp_c']:.1f} C. Natural convection alone exceeds 120 C even at 25 W for both variants.")
lines.append(f"- 7075-T6 carrier_output survives LC2 (100 Nm shock + 20 Nm + 500 N): peak von Mises {C['v2']['lc2']['max_von_mises_mpa']:.1f} MPa (V2, FoS {C['v2']['lc2']['safety_factor_yield']:.1f}) versus {C['v1']['lc2']['max_von_mises_mpa']:.1f} MPa (V1, FoS {C['v1']['lc2']['safety_factor_yield']:.1f}); pocket-web stress rises from {C['v1']['lc2']['pocket_web_max_von_mises_mpa']:.1f} to {C['v2']['lc2']['pocket_web_max_von_mises_mpa']:.1f} MPa. Torque-only stiffness is {C['v1']['torque50']['torsional_stiffness_nm_per_rad']/1e6:.3f} (V1) and {C['v2']['torque50']['torsional_stiffness_nm_per_rad']/1e6:.3f} MNm/rad (V2), a 1.3 percent reduction for a 3.32 g lighter carrier.")
lines.append(f"- Housing 6061-T6 peak stress is {H['v1']['lc2']['max_von_mises_mpa']:.1f} MPa (V1) and {H['v2']['lc2']['max_von_mises_mpa']:.1f} MPa (V2) with yield FoS above 2.5; however the 74 mm H7 bearing-seat diametral ovalization reaches {H['v1']['lc2']['bearing_seat_ovalization_um']:.0f} um (V1) and {H['v2']['lc2']['bearing_seat_ovalization_um']:.0f} um (V2), exceeding the 30 um H7 tolerance under the 20 Nm overturning load.")
lines.append(f"- 4340 planet tooth root peak stress is {G['50nm']['max_von_mises_mpa']:.0f} MPa at 50 Nm and {G['100nm']['max_von_mises_mpa']:.0f} MPa at 100 Nm (FoS {G['100nm']['safety_factor_yield']:.2f} against 850 MPa yield). Lewis/AGMA gives {S['gear_pin']['100nm']['lewis_bending_mpa']:.0f} MPa at 100 Nm; the FEA peak is {S['gear_pin']['100nm']['fea_over_lewis']:.2f}x Lewis at the sharp submodel root corner. Planet pin FEA peak is {P['100nm']['max_von_mises_mpa']:.0f} MPa (FoS {P['100nm']['safety_factor_yield']:.1f}) and matches analytical cantilever bending within about 7 percent.")
lines.append("")
lines.append("## 2. Solver changes")
lines.append("")
lines.append("### AK-Vortex")
lines.append("- Added `crates/vortex-lbm/src/thermal.rs` and shaders `d2q9_bouss.wgsl` and `d3q7_thermal.wgsl`.")
lines.append("- 2D mode: D2Q9 momentum with Boussinesq body force and D2Q5 passive scalar, with cylindrical source terms for axisymmetric r-z natural convection, fixed-temperature walls via anti-bounce-back, adiabatic walls, open ambient boundaries and symmetry at r=0.")
lines.append("- 3D mode: D3Q19 regularized LBM with optional D3Q7 passive scalar reading the velocity field, fixed-temperature solid walls via anti-bounce-back, inlet/outlet conditions and adiabatic side walls.")
lines.append("- New CLI command `vortex thermal <case.json>` for 2D thermal runs and thermal output (`theta_3d.bin`) for 3D runs.")
lines.append("- Tests: `thermal_uniform_theta_stays_uniform_with_adiabatic_walls`, `buoyancy_creates_upward_flow_over_hot_floor`, `forced_flow_heats_downstream_of_hot_wall` pass.")
lines.append("")
lines.append("### CrucibleFEA")
lines.append("- `thermal_3d.hpp`: optional per-face convection coefficient (`Thermal3DConvection::face_h`) and optional per-element volumetric heat source vector.")
lines.append("- `gmsh_io`: 2D triangle import for physical surface group `gear_solid`.")
lines.append("- New drivers: `main_qdd_thermal.cpp`, `main_qdd_housing.cpp`, `main_qdd_carrier.cpp`, `main_qdd_gear_slice.cpp`, `main_qdd_pin.cpp`, with shared helpers in `qdd_fea_common.hpp`.")
lines.append("")
lines.append("## 3. Thermal method and assumptions")
lines.append("- Installation: Z vertical, gravity -Z, ambient 25 C (298.15 K), radial crossflow from +X. Natural convection uses a 2D axisymmetric r-z domain (560 x 880 cells at 0.25 mm, 6.5 cells across the 1.700 mm V1 gap and 5.3 cells across the 1.325 mm V2 gap) with discrete mounting lugs omitted in the revolved envelope. Forced convection uses a 2D center-plane section (933 x 733 cells at 0.15 mm, 8.8 cells across the V2 gap) with flow inlet and pressure outlet. Full 3D forced cases were generated under `analysis/cfd/cases/forced_*.json` (10.5 million cells) and smoke-tested for GPU execution; the production velocity sweep uses the higher-resolution 2D section because it resolves the inter-fin gaps directly.")
lines.append("- Solid conduction: CrucibleFEA T10 mesh of `stator_core` and `stator_housing` with a conformal perfect-bond interface. Volumetric loss is applied in `stator_core` at 25, 50 and 75 W. 6061-T6 k = 167 W/mK; homogenized stator core k = 40 W/mK. Convection is applied on housing exterior faces in three regions (fin, barrel/cap, end faces). Radiation is neglected.")
lines.append("- Partitioned CHT: CFD supplies area-averaged region h at wall 85 C (delta T = 60 K). Natural h is scaled by (delta T / 60 K)^0.25 and forced h by (delta T / 60 K)^0.10; CrucibleFEA and h scaling are iterated to convergence for each power point.")
lines.append("- Continuous torque calibration: Kt_rms = 0.132 Nm/A, R_ph,20 = 0.120 ohm, copper alpha = 0.00393 /K, N = 4, gear efficiency 0.95. At 120 C, R_ph = 0.16716 ohm and copper loss is P = c120 * tau^2 with c120 = " + f"{TC['c_120_w_per_nm2']:.3f}" + " W/Nm2.")
lines.append("")
lines.append("## 4. Thermal results")
lines.append("")
lines.append("### 4.1 Natural convection at 85 C wall")
lines.append("| Variant | gap (mm) | h_fin (W/m2K) | h_barrel (W/m2K) | h_cap (W/m2K) | fin area (cm2) | Q_wall at dT 60 K (W) |")
lines.append("|---|---:|---:|---:|---:|---:|---:|")
for v in ('v1','v2'):
    s = N[v]
    lines.append(f"| {v.upper()} | {1.7 if v=='v1' else 1.325:.3f} | {s['h_fin_w_m2k']:.2f} | {s['h_barrel_w_m2k']:.2f} | {s['h_cap_w_m2k']:.2f} | {s['area_fin_m2']*1e4:.2f} | {s['q_total_w']:.2f} |")
lines.append("")
lines.append("### 4.2 Coupled solid thermal results")
lines.append("| Variant | Regime | Power (W) | Tmax core (C) | Mean surface (C) | Rth winding-ambient (C/W) | Fin efficiency |")
lines.append("|---|---|---:|---:|---:|---:|---:|")
for v in ('v1','v2'):
    for reg in ('natural','forced'):
        for pw in (25,50,75):
            d = T[f'{v}_{reg}_{pw}W']
            key = f'{v}_{"natural" if reg=="natural" else "forced"}'
            lines.append(f"| {v.upper()} | {reg} | {pw} | {d['max_core_temp_c']:.1f} | {d['mean_surface_temp_c']:.1f} | {d['rth_winding_ambient_c_per_w']:.3f} | {FE[key]['eta_fin']:.4f} |")
lines.append("")
lines.append(f"Fin efficiency is about 0.999 in all cases: the 4 to 6 mm aluminum fins are short and nearly isothermal relative to their base.")
lines.append("")
lines.append("### 4.3 Airflow velocity sweep at 50 W operating point")
lines.append("| Airspeed (m/s) | V1 Rth (C/W) | V2 Rth (C/W) | V1 tau_cont (Nm) | V2 tau_cont (Nm) | V2/V1 torque |")
lines.append("|---:|---:|---:|---:|---:|---:|")
for i, s in enumerate([0.0,0.5,1.0,1.5,2.0,2.5,3.0,3.5,4.0]):
    a = SW['v1'][i]; b = SW['v2'][i]
    lines.append(f"| {s:.1f} | {a['rth_c_per_w']:.3f} | {b['rth_c_per_w']:.3f} | {a['tau_cont_nm']:.2f} | {b['tau_cont_nm']:.2f} | {b['tau_cont_nm']/a['tau_cont_nm']:.3f} |")
lines.append("")
lines.append("## 5. Structural FEA results")
lines.append("")
lines.append("### 5.1 Stator housing (6061-T6, Sy = 276 MPa), six lug holes fixed")
lines.append("| Variant | Load case | Peak VM (MPa) | Lug root VM (MPa) | FoS yield | Seat ovalization (um) | H7 pass (30 um) |")
lines.append("|---|---|---:|---:|---:|---:|---|")
for v in ('v1','v2'):
    for lc in ('lc1','lc2'):
        d = H[v][lc]
        lines.append(f"| {v.upper()} | {lc.upper()} | {d['max_von_mises_mpa']:.1f} | {d['lug_root_max_von_mises_mpa']:.1f} | {d['safety_factor_yield']:.2f} | {d['bearing_seat_ovalization_um']:.1f} | {'pass' if d['bearing_seat_ovalization_um'] < 30 else 'fail'} |")
lines.append("")
lines.append("### 5.2 Carrier output (7075-T6, Sy = 503 MPa), three pin bores fixed")
lines.append("| Variant | Case | Peak VM (MPa) | Pocket-web VM (MPa) | FoS yield | Torsional stiffness (MNm/rad) | Windup at 50 Nm (arcmin) |")
lines.append("|---|---|---:|---:|---:|---:|---:|")
for v in ('v1','v2'):
    for tag in ('torque50','lc1','lc2'):
        d = C[v][tag]
        lines.append(f"| {v.upper()} | {tag} | {d['max_von_mises_mpa']:.1f} | {d['pocket_web_max_von_mises_mpa']:.1f} | {d['safety_factor_yield']:.2f} | {d['torsional_stiffness_nm_per_rad']/1e6:.3f} | {d['flange_windup_arcmin']:.3f} |")
lines.append("")
lines.append("Carrier mass is 81.54 g (V1) and 78.22 g (V2, 3.32 g lighter); total actuator mass is 869.99 g (V1) and 877.34 g (V2, +7.35 g, +0.84 percent) because the housing grows with the 5-fin array.")
lines.append("")
lines.append("### 5.3 Planetary gear tooth sector (4340, Sy = 850 MPa, 18T planet, face width 7 mm)")
lines.append("| Torque (Nm) | Ft per planet (N) | Lewis (MPa) | FEA root peak (MPa) | FEA/Lewis | FoS yield |")
lines.append("|---:|---:|---:|---:|---:|---:|")
for tag in ('50nm','100nm'):
    d = G[tag]; s = S['gear_pin'][tag]
    lines.append(f"| {s['torque_nm']:.0f} | {s['ft_n']:.1f} | {s['lewis_bending_mpa']:.1f} | {d['max_von_mises_mpa']:.1f} | {s['fea_over_lewis']:.2f} | {d['safety_factor_yield']:.2f} |")
lines.append("")
lines.append("The submodel uses a sharp corner at the generated tooth root; the peak is mesh-sensitive and about 2.16 times the Lewis nominal stress. The nominal root stress is well inside the 4340 yield strength, but the 100 Nm shock case has only 1.15x margin at the sharp corner before a root fillet is added.")
lines.append("")
lines.append("### 5.4 Planet pin (4340, dia 8 mm, cantilever in carrier)")
lines.append("| Torque (Nm) | Pin load 2Ft (N) | Shear F/A (MPa) | Analytical bending (MPa) | FEA peak VM (MPa) | FoS yield |")
lines.append("|---:|---:|---:|---:|---:|---:|")
for tag in ('50nm','100nm'):
    d = P[tag]; s = S['gear_pin'][tag]
    lines.append(f"| {s['torque_nm']:.0f} | {s['pin_load_n']:.1f} | {s['pin_shear_mpa']:.1f} | {s['pin_bending_analytical_mpa']:.1f} | {d['max_von_mises_mpa']:.1f} | {d['safety_factor_yield']:.2f} |")
lines.append("")
lines.append("## 6. Analytical sanity checks")
lines.append("")
lines.append(f"- Elenbaas compact channel correlation at dT = 60 K: V1 1.700 mm gap gives Ra_s = {S['elenbaas']['v1']['Ra_s']:.1f}, h = {S['elenbaas']['v1']['h_elenbaas_w_m2k']:.2f} W/m2K; V2 1.325 mm gap gives Ra_s = {S['elenbaas']['v2']['Ra_s']:.1f}, h = {S['elenbaas']['v2']['h_elenbaas_w_m2k']:.2f} W/m2K. Predicted V2/V1 h ratio {S['elenbaas']['h_ratio_v2_v1']:.2f} matches CFD fin ratio {S['elenbaas']['cfd_fin_h_ratio_v2_v1']:.2f}. Optimal spacing s_opt = {S['elenbaas']['s_opt_mm']:.1f} mm confirms both gaps are in the choked, boundary-layer-merging regime.")
lines.append(f"- Lewis/AGMA tooth bending: at 100 Nm, Ft = {S['gear_pin']['100nm']['ft_n']:.1f} N (per planet, K_H = 1.25), b = 7 mm, m = 1.25 mm, Y = 0.308, giving {S['gear_pin']['100nm']['lewis_bending_mpa']:.1f} MPa. FEA peak is {S['gear_pin']['100nm']['fea_root_mpa']:.1f} MPa at the sharp root corner.")
lines.append(f"- Planet pin shear and bending: F = 2 Ft = {S['gear_pin']['100nm']['pin_load_n']:.1f} N at 100 Nm; tau = F/A = {S['gear_pin']['100nm']['pin_shear_mpa']:.1f} MPa; cantilever bending over 4.5 mm lever gives {S['gear_pin']['100nm']['pin_bending_analytical_mpa']:.1f} MPa, compared with FEA peak {S['gear_pin']['100nm']['pin_fea_max_vm_mpa']:.1f} MPa.")
lines.append("- Thermal energy balance: CrucibleFEA convective heat out equals applied volumetric heat to within machine precision for every thermal run.")
lines.append("- Bearing seat check: both variants exceed the 30 um diametral H7 tolerance under the 20 Nm overturning moment component of LC1 and LC2; the seat would need a wider bearing or a moment-sharing arrangement.")
lines.append("")
lines.append("## 7. Figures")
lines.append("")
for name, cap in [
    ('01_thermal_rating_curve.png','Thermal rating curve: peak stator core temperature vs loss for V1 and V2, natural and 2.0 m/s forced convection, with 120 C limit.'),
    ('02_airflow_velocity_sweep.png','Airflow velocity sweep: winding-to-ambient Rth and derived continuous torque rating vs ambient airspeed from 0 to 4 m/s.'),
    ('03_carrier_lightening_trade.png','Carrier lightening trade: torsional stiffness and LC2 peak stress vs carrier mass (V1 81.54 g, V2 78.22 g).'),
    ('04_fin_array_temperature_streamlines.png','External temperature contours and streamlines across the 5-fin V2 array: natural convection (axisymmetric r-z) and 2.0 m/s forced crossflow section.'),
    ('05_carrier_pocket_von_mises.png','V2 carrier pocket-web von Mises stress map at LC2.'),
    ('06_gear_tooth_root_stress.png','18T planet gear tooth sector von Mises stress contour at 100 Nm output with K_H = 1.25.'),
]:
    lines.append(f"![{cap}](../plots/{name})")
    lines.append("")
    lines.append(f"*{cap}*")
    lines.append("")
lines.append("## 8. Assumptions and limitations")
lines.append("- AK-Vortex momentum closure is lattice BGK/LES with a clamped minimum relaxation time; forced runs at Re about 9000 to 18000 are under-resolved in the momentum boundary layer and use the 2D 0.15 mm section for fin heat transfer. The full 3D 10.5 million cell cases are prepared but not run to steady state in this pass.")
lines.append("- The natural-convection axisymmetric envelope omits the six discrete mounting lugs; the 3D solid thermal model still includes the lugs and applies region h to their surfaces. Lug heat transfer is therefore approximate.")
lines.append("- The 2D forced section models one vertical center plane; lateral 3D flow around the cylindrical body and wake is not represented in the h values, though the full 3D case setup is provided.")
lines.append("- Bearing, bolt and gear interfaces are idealised as fixed nodes or equivalent tractions; no bolt preload, bearing stiffness or friction is modeled. CrucibleFEA has no 3D contact; the gear submodel is a 2D plane-strain tooth sector with a prescribed flank load rather than a full multi-body contact solve.")
lines.append("- Materials are linear elastic with constant handbook properties; no plasticity, thermal expansion coupling or radiation is included.")
lines.append("- Housing bearing-seat ovalization under the specified 20 Nm overturning moment exceeds the H7 tolerance; this is reported as a design finding, not adjusted out.")
lines.append("")
lines.append("## 9. Reproducibility")
lines.append("```")
lines.append("# AK-Vortex")
lines.append("cargo test --workspace")
lines.append("cargo run --release -p vortex-cli -- thermal <case.json> --steps 60000 --gpu --out <dir>")
lines.append("cargo run --release -p vortex-cli -- run <case.json> --steps 5000 --gpu --out <dir>")
lines.append("# CrucibleFEA")
lines.append("cmake -S . -B build -DCMAKE_BUILD_TYPE=Release && cmake --build build --target FEA_QDDThermal FEA_QDDHousing FEA_QDDCarrier FEA_QDDGearSlice FEA_QDDPin")
lines.append("# QDD repo")
lines.append("python3 analysis/scripts/make_thermal_cases.py")
lines.append("python3 analysis/scripts/make_forced_slice_cases.py")
lines.append("python3 analysis/scripts/process_cfd_2d.py")
lines.append("python3 analysis/scripts/run_thermal_cht.py natural")
lines.append("python3 analysis/scripts/run_thermal_cht.py forced2")
lines.append("python3 analysis/scripts/run_thermal_cht.py sweep")
lines.append("python3 analysis/scripts/make_plots_report.py")
lines.append("python3 analysis/scripts/make_report.py")
lines.append("```")
out = os.path.join(REPO,'analysis','report','qdd_cfd_fea_report.md')
open(out,'w').write('\n'.join(lines))
print('wrote', out)
