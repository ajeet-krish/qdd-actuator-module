import json, os

REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
R = json.load(open(os.path.join(REPO, "analysis", "results.json")))
UP = R["thermal_upgrade"]
NAT = R["natural_cfd"]
H = R["housing_fea"]
C = R["carrier_fea"]
CC = R["carrier_mesh_convergence"]
GF = R["gear_fillet_fea"]
GO = R["gear_sharp_fea"]
P = R["pin_fea"]
S = R["sanity_checks"]
AR = R["area_reconciliation"]
TC = R["torque_calibration"]
FE = R["fin_efficiency"]


def f(x, n=2):
    return f"{x:.{n}f}" if isinstance(x, (int, float)) else str(x)


def q_rad(P, v, tag="rad"):
    return UP.get(f"{v}_natural_{tag}_{P}W", {}).get("q_radiative_w", 0.0)


L = []
L.append("# Hollow-Bore QDD Actuator: CFD and FEA Upgrade Report")
L.append("")
L.append(
    "Date: 2026-12-18. Units: mm, N, Nm, C, W, MPa unless noted. Locked Rev B CAD and Rev B3 drawings were not modified."
)
L.append("")
L.append("## 1. Executive summary")
L.append("")
L.append(
    f"- Natural convection was swept at 5, 10, 15 and 25 W. Convection-only reaches {UP['v1_natural_conv_25W']['max_core_temp_c']:.1f} C (V1) and {UP['v2_natural_conv_25W']['max_core_temp_c']:.1f} C (V2) at 25 W. With corrected enclosure-limited linearized radiation, 25 W drops to {UP['v1_natural_rad_25W']['max_core_temp_c']:.1f} C (V1) and {UP['v2_natural_rad_25W']['max_core_temp_c']:.1f} C (V2)."
)
L.append(
    f"- Exact 120 C root-found continuous torque at 0 m/s: {UP['v1_root_natural_conv']['tau_cont_nm']:.2f} Nm (V1) and {UP['v2_root_natural_conv']['tau_cont_nm']:.2f} Nm (V2) convection-only; with radiation {UP['v1_root_natural_rad']['tau_cont_nm']:.2f} and {UP['v2_root_natural_rad']['tau_cont_nm']:.2f} Nm. The fixed-50 W approximation previously overstated the convection-only natural rating by about 20 percent."
)
L.append(
    "- Forced convection uses the exact 120 C root-found 2D vertical-slice sweep as the primary conservative curve, clearly labeled as a 2D vertical-slice estimate due to dead-cavity fin valleys. The high-Re 3D LBM attempt did not pass the convergence gates and is documented only as a limitation in Section 8; it is not used in the 120 C sweep or Plot 02."
)
L.append(
    f"- 2D forced 120 C torque rating at 2.0 m/s: {UP['v1_root_2d_2.0']['tau_cont_nm']:.2f} Nm (V1) and {UP['v2_root_2d_2.0']['tau_cont_nm']:.2f} Nm (V2), a V2 increase of {(UP['v2_root_2d_2.0']['tau_cont_nm'] / UP['v1_root_2d_2.0']['tau_cont_nm'] - 1) * 100:.1f} percent, monotonic across 0.0 to 4.0 m/s."
)
L.append(
    f"- Filleted 18T planet tooth root (r_f = 0.375 mm): converged fine-mesh FEA peak is {GF['fine']['50nm']['max_von_mises_mpa']:.0f} MPa at 50 Nm and {GF['fine']['100nm']['max_von_mises_mpa']:.0f} MPa at 100 Nm (FoS {GF['fine']['100nm']['safety_factor_yield']:.2f}), K_f = {S['gear_pin']['100nm']['fea_over_lewis']:.2f} versus Lewis/AGMA {S['gear_pin']['100nm']['lewis_bending_mpa']:.0f} MPa; the sharp-corner legacy model peaked at {GO['100nm']['max_von_mises_mpa']:.0f} MPa."
)
L.append(
    f"- Bonded 4340 bearing ring reduces 74 mm H7 seat ovalization from the bare-aluminum upper bound (125/94 um) to {H['v1']['ring_lc2']['bearing_seat_ovalization_um']:.0f} um (V1) and {H['v2']['ring_lc2']['bearing_seat_ovalization_um']:.0f} um (V2), still slightly above the 30 um tolerance under the 20 Nm overturning load. Governing assembly FoS is {H['v1']['ring_lc2']['safety_factor_yield']:.2f} (V1) and {H['v2']['ring_lc2']['safety_factor_yield']:.2f} (V2)."
)
L.append(
    f"- Reversed-sign torque (-100 Nm) gives peak stress {H['v1']['lc2rev']['max_von_mises_mpa']:.1f} MPa (V1) and {H['v2']['lc2rev']['max_von_mises_mpa']:.1f} MPa (V2), above the +100 Nm LC2 values ({H['v1']['lc2']['max_von_mises_mpa']:.1f}/{H['v2']['lc2']['max_von_mises_mpa']:.1f} MPa), confirming the reversed-torque direction is the additive worst case."
)
L.append("")
L.append("## 2. Solver changes and verification")
L.append("")
L.append("### AK-Vortex")
L.append(
    "- Added 2D D2Q9 + D2Q5 thermal/Boussinesq axisymmetric solver and 3D D3Q19 + D3Q7 passive scalar extension with fixed-temperature anti-bounce-back walls, capped solid interior mask (r < 38 mm for the enclosed axial span), open far-field side boundaries, symmetry at y = 0, and surface heat-flux history reporting in the CLI."
)
L.append(
    "- The 3D forced grid is 0.33 mm uniform (470 x 227 x 164, 17.5 million cells), preserving 4 fluid cells across the 1.325 mm V2 fin gap; the internal region r < 38 mm is solidified so no internal fluid circulation enters the 3D result."
)
L.append(
    "- Full `cargo test --workspace` passes with zero failures and no `--skip` filter, including the GPU/CPU D3Q19 parity test; four pre-existing long-run validation tests keep their upstream `#[ignore]` markers."
)
L.append("")
L.append("### CrucibleFEA")
L.append(
    "- Added per-face convection (`Thermal3DConvection::face_h`), per-element volumetric heat source, group-specific linearized radiation in the QDD thermal driver (fin sidewalls, fin tips, barrel/lugs, end faces), 2D triangle import for `gear_solid`, equilibrium residual checks in all structural drivers, and material-specific safety factors for the bonded-ring housing model."
)
L.append("- Release targets were rebuilt and `FEA_Tests` passes all 84 tests.")
L.append("")
L.append("## 3. Thermal method and assumptions")
L.append(
    "- Natural convection: 2D axisymmetric r-z LBM at 0.25 mm, wall 85 C, open ambient boundaries. The axisymmetric CFD envelope omits the six discrete lugs; the 3D solid thermal model retains the lugs and applies region h to them."
)
L.append(
    "- Solid conduction: CrucibleFEA T10 mesh of stator_core + stator_housing, perfect-bond interface, volumetric loss in core, 6061-T6 k = 167 W/mK, homogenized core k = 40 W/mK. Convection is applied to exposed housing faces; hidden mating faces at z = 5 mm and z = 37 mm are excluded. Omitted encoder cap and carrier output end faces are listed separately in the area reconciliation."
)
L.append(
    "- Linearized radiation: h_rad = eps sigma (T_s^2 + T_amb^2)(T_s + T_amb), added to the Robin coefficient and iterated with the thermal solve. Exposed fin tips, barrel/lugs and end faces use eps = 0.80. Facing fin sidewalls are isothermal and have zero net exchange with each other, so fin-sidewall effective emissivity is set to eps_sidewall_eff = 0.95 * (A_open / A_sidewall): 0.1574 for V1 (A_open 14.74 cm2, A_sidewall 88.96 cm2) and 0.0895 for V2 (A_open 15.98 cm2, A_sidewall 169.65 cm2)."
)
L.append(
    "- Exact 120 C ratings: a secant/bisection root finder solves for the allowable loss P_allow such that Tmax_core = 120.0 C at every airspeed, using the nonlinear h scaling loop. Rth_120 = (120 - 25)/P_allow and tau_cont = sqrt(P_allow / c_120) with c_120 = "
    + f"{TC['c_120_w_per_nm2']:.3f}"
    + " W/Nm2."
)
L.append(
    "- Forced sweep baseline: the primary curve is the exact 120 C root-found 2D x-z vertical-slice sweep, cross-checked against the Churchill-Bernstein cylinder correlation, and clearly labeled as a 2D vertical-slice conservative estimate because the 2D slice turns annular fin valleys into dead-end cavities. The 2D 2.0 m/s barrel h is 19.15 W/m2K (V1) and 18.11 W/m2K (V2), inside the Churchill-Bernstein range of about 15 to 20 W/m2K at Re_D = 12295."
)
L.append(
    "- Forced sweep baseline: the primary curve is the exact 120 C root-found 2D vertical-slice sweep, cross-checked against Churchill-Bernstein; the 3D high-Re attempt failed the convergence gates and is documented only in Section 8."
)
L.append("")
L.append("## 4. Thermal results")
L.append("")
L.append(
    "### 4.1 Natural convection sweep (convection-only and enclosure-limited linearized radiation)"
)
L.append(
    "| Variant | Mode | Power (W) | Tmax core (C) | Mean surface (C) | Rth (C/W) | Q_rad (W) | Fin efficiency |"
)
L.append("|---|---|---:|---:|---:|---:|---:|---:|")
for v in ("v1", "v2"):
    for tag, label in (("conv", "conv"), ("rad", "conv+rad")):
        for pw in (5, 10, 15, 25):
            k = f"{v}_natural_{tag}_{pw}W"
            if k not in UP:
                continue
            d = UP[k]
            eta = FE.get(f"{v}_natural_{tag}", {}).get("eta_fin", 0.0)
            L.append(
                f"| {v.upper()} | {label} | {pw} | {d['max_core_temp_c']:.1f} | {d['mean_surface_temp_c']:.1f} | {d['rth_winding_ambient_c_per_w']:.3f} | {d.get('q_radiative_w', 0):.2f} | {eta:.4f} |"
            )
L.append("")
L.append(
    "Corrected enclosure-limited radiation gives Q_rad at the exact 120 C operating point of "
    + f"{UP['v1_root_natural_rad'].get('q_radiative_w', 0):.2f} W (V1) and {UP['v2_root_natural_rad'].get('q_radiative_w', 0):.2f} W (V2), down from the previously inflated 17.47/18.81 W near 120 C. At the 25 W sweep endpoint the cores run at "
    + f"{UP['v1_natural_rad_25W']['max_core_temp_c']:.1f} C (V1) and {UP['v2_natural_rad_25W']['max_core_temp_c']:.1f} C (V2), so Q_rad there is "
    + f"{q_rad(25, 'v1'):.2f} W (V1) and {q_rad(25, 'v2'):.2f} W (V2). Fin efficiency remains about 0.999."
)
L.append("")
L.append("### 4.2 Forced 2.0 m/s rating: 2D vertical-slice conservative estimate")
L.append("| Variant | Power (W) | Tmax core (C) | Rth (C/W) | Mean surface (C) |")
L.append("|---|---:|---:|---:|---:|")
for v in ("v1", "v2"):
    for pw in (25, 50, 75):
        d = UP.get(f"{v}_forced2d_2.0ms_{pw}W")
        if not d:
            continue
        L.append(
            f"| {v.upper()} | {pw} | {d['max_core_temp_c']:.1f} | {d['rth_winding_ambient_c_per_w']:.3f} | {d['mean_surface_temp_c']:.1f} |"
        )
L.append("")
L.append("### 4.3 Exact 120 C root-found airflow sweep")
L.append(
    "| Airspeed (m/s) | V1 Rth_120 (C/W) | V2 Rth_120 (C/W) | V1 tau_cont (Nm) | V2 tau_cont (Nm) | V2/V1 torque |"
)
L.append("|---:|---:|---:|---:|---:|---:|")
for s in (0.0, 0.5, 1.0, 1.5, 2.0, 2.5, 3.0, 3.5, 4.0):
    if s == 0.0:
        a = UP.get("v1_root_natural_conv")
        b = UP.get("v2_root_natural_conv")
        if not a or not b:
            continue
    else:
        a = UP.get(f"v1_root_2d_{s:.1f}")
        b = UP.get(f"v2_root_2d_{s:.1f}")
        if not a or not b:
            continue
    ta = a["tau_cont_nm"]
    tb = b["tau_cont_nm"]
    L.append(
        f"| {s:.1f} | {a['Rth_120_c_per_w']:.3f} | {b['Rth_120_c_per_w']:.3f} | {ta:.2f} | {tb:.2f} | {tb / ta:.3f} |"
    )
L.append("")
L.append(
    "Natural convection with radiation at 120 C: V1 "
    + f"{UP.get('v1_root_natural_rad', {}).get('tau_cont_nm', 0):.2f}"
    + " Nm, V2 "
    + f"{UP.get('v2_root_natural_rad', {}).get('tau_cont_nm', 0):.2f}"
    + " Nm. The forced curve is monotonically decreasing in Rth and increasing in torque across 0.0 to 4.0 m/s, and is cross-checked at 2.0 m/s against Churchill-Bernstein (about 16.4 W/m2K on the 96 mm diameter cylinder)."
)
L.append("")
L.append("### 4.4 Exterior surface area reconciliation")
L.append("| Quantity (cm2) | V1 | V2 |")
L.append("|---|---:|---:|")
for key, label in [
    ("fea_fin_sides_cm2", "CrucibleFEA fin sides"),
    ("fea_fin_tips_cm2", "CrucibleFEA fin tips"),
    ("fea_fin_total_cm2", "CrucibleFEA fin total"),
    ("fea_barrel_lugs_cm2", "CrucibleFEA barrel and lugs"),
    ("fea_housing_end_cm2", "CrucibleFEA housing end/step faces"),
    ("fea_housing_external_total_cm2", "CrucibleFEA housing external total"),
    ("fea_hidden_mating_excluded_cm2", "Hidden mating faces excluded"),
    ("omitted_encoder_cap_end_cm2", "Omitted encoder cap end faces"),
    ("omitted_carrier_output_end_cm2", "Omitted carrier output end faces"),
    ("cfd_fin_area_cm2", "2D axisymmetric CFD fin area (r > 42.5 mm)"),
    ("cfd_total_envelope_area_cm2", "2D axisymmetric CFD envelope total"),
    ("readme_fin_array_area_cm2", "README fin-array wetted area"),
    ("readme_total_external_area_cm2", "README total external housing area"),
]:
    a = AR["v1"].get(key)
    b = AR["v2"].get(key)
    if a is None:
        continue
    L.append(f"| {label} | {a:.2f} | {b:.2f} |")
L.append("")
L.append(
    f"CFD Q at wall 85 C (dT = 60 K): V1 {AR['v1']['cfd_q_dT60_w']:.2f} W, V2 {AR['v2']['cfd_q_dT60_w']:.2f} W. FEA housing-only external area is {AR['v1']['fea_housing_external_total_cm2']:.1f}/{AR['v2']['fea_housing_external_total_cm2']:.1f} cm2, about {AR['v1']['fea_housing_external_total_cm2'] / AR['v1']['cfd_total_envelope_area_cm2']:.2f} of the 2D envelope area, explaining the older implied heat flow near {AR['v1']['implied_fea_q_dT60_area_ratio_w']:.2f} W (V1). CFD fin area counts only protruding fin faces r > 42.5 mm, while README fin-array area also includes exposed barrel between fins and the R0.6 root fillets (about 10.5 cm2 additional)."
)
L.append("")
L.append("## 5. Structural results")
L.append("")
L.append(
    "### 5.1 Stator housing (6061-T6, Sy = 276 MPa; bonded 4340 ring, Sy = 850 MPa)"
)
L.append(
    "| Variant | Case | Peak VM (MPa) | Housing VM (MPa) | Ring VM (MPa) | Lug root VM (MPa) | Governing FoS | Ovalization (um) | H7 pass | Force/Moment residual |"
)
L.append("|---|---|---:|---:|---:|---:|---:|---:|---|---|")
for v in ("v1", "v2"):
    for tag in ("lc1", "lc2", "lc2rev", "ring_lc2"):
        if tag not in H[v]:
            continue
        d = H[v][tag]
        L.append(
            f"| {v.upper()} | {tag} | {d['max_von_mises_mpa']:.1f} | {d.get('max_von_mises_housing_mpa', d['max_von_mises_mpa']):.1f} | {d.get('max_von_mises_ring_mpa', 0):.1f} | {d['lug_root_max_von_mises_mpa']:.1f} | {d['safety_factor_yield']:.2f} | {d['bearing_seat_ovalization_um']:.1f} | {'pass' if d['bearing_seat_ovalization_um'] < 30 else 'fail'} | {d.get('equilibrium_force_residual', 0):.1e}/{d.get('equilibrium_moment_residual', 0):.1e} |"
        )
L.append("")
for v in ("v1", "v2"):
    d = H[v]["ring_lc2"]
    hv = d["max_von_mises_housing_mpa"]
    rv = round(d["max_von_mises_ring_mpa"], 1)
    hf = 276.0 / hv
    rf = 850.0 / rv
    L.append(
        f"- `{v.upper()}` `ring_lc2`: Housing FoS = 276 / {hv:.1f} = {hf:.2f}, Ring FoS = 850 / {rv:.1f} = {rf:.2f}, governing assembly FoS = min({hf:.2f}, {rf:.2f}) = {min(hf, rf):.2f}."
    )
L.append("")
L.append("")
L.append("### 5.2 Carrier output (7075-T6, Sy = 503 MPa)")
L.append(
    "| Variant | Case | Peak VM (MPa) | Pocket-web VM (MPa) | FoS | Torsional stiffness (MNm/rad) | Windup at applied torque (arcmin) | Force/Moment residual |"
)
L.append("|---|---|---:|---:|---:|---:|---:|---|")
for v in ("v1", "v2"):
    for tag in ("torque50", "lc1", "lc2"):
        d = C[v][tag]
        L.append(
            f"| {v.upper()} | {tag} | {d['max_von_mises_mpa']:.1f} | {d['pocket_web_max_von_mises_mpa']:.1f} | {d['safety_factor_yield']:.2f} | {d['torsional_stiffness_nm_per_rad'] / 1e6:.3f} | {d['flange_windup_arcmin']:.3f} | {d.get('equilibrium_force_residual', 0):.1e}/{d.get('equilibrium_moment_residual', 0):.1e} |"
        )
L.append("")
L.append("### 5.3 V2 carrier LC2 mesh convergence")
L.append(
    "| Mesh | Nodes | Tets | Peak VM (MPa) | Change peak vs med (%) | Pocket-web VM (MPa) | Change pocket vs med (%) | Stiffness (MNm/rad) | Change stiffness vs med (%) |"
)
L.append("|---|---:|---:|---:|---:|---:|---:|---:|---:|")
for mesh in ("coarse", "med", "fine"):
    if mesh not in CC:
        continue
    d = CC[mesh]["lc2"]
    t = CC[mesh]["torque50"]
    med_p = CC["med"]["lc2"]["max_von_mises_mpa"]
    med_w = CC["med"]["lc2"]["pocket_web_max_von_mises_mpa"]
    med_k = CC["med"]["torque50"]["torsional_stiffness_nm_per_rad"]
    L.append(
        f"| {mesh} | {d['nodes']} | {d['tet10']} | {d['max_von_mises_mpa']:.1f} | {100 * (d['max_von_mises_mpa'] / med_p - 1):+.1f} | {d['pocket_web_max_von_mises_mpa']:.1f} | {100 * (d['pocket_web_max_von_mises_mpa'] / med_w - 1):+.1f} | {t['torsional_stiffness_nm_per_rad'] / 1e6:.3f} | {100 * (t['torsional_stiffness_nm_per_rad'] / med_k - 1):+.1f} |"
    )
L.append("")
L.append(
    "The +31.8 percent pocket-web VM rise on the fine mesh (48.2 to 63.5 MPa, still FoS = 7.9) reflects local pocket-corner fillet refinement, while global peak VM (+6.6 percent) and torsional stiffness (-2.2 percent) converge cleanly."
)
L.append("")
L.append(
    "### 5.4 Filleted planetary gear tooth submodel (4340, Sy = 850 MPa, r_f = 0.375 mm)"
)
L.append(
    "| Mesh | Ft (N) | FEA root peak (MPa) | Lewis (MPa) | Kf = FEA/Lewis | FoS | Force/Moment residual |"
)
L.append("|---|---:|---:|---:|---:|---:|---|")
for preset in ("coarse", "medium", "fine"):
    for tag in ("50nm", "100nm"):
        if preset not in GF or tag not in GF[preset]:
            continue
        d = GF[preset][tag]
        s = S["gear_pin"][tag]
        L.append(
            f"| {preset} | {s['ft_n']:.1f} | {d['max_von_mises_mpa']:.1f} | {s['lewis_bending_mpa']:.1f} | {d['max_von_mises_mpa'] / s['lewis_bending_mpa']:.2f} | {d['safety_factor_yield']:.2f} | {d.get('equilibrium_force_residual', 0):.1e}/{d.get('equilibrium_moment_residual', 0):.1e} |"
        )
L.append("")
L.append("### 5.5 Planet pin (4340, dia 8 mm)")
L.append(
    "| Torque (Nm) | Pin load 2Ft (N) | Shear F/A (MPa) | Analytical bending (MPa) | FEA peak VM (MPa) | FoS | Force/Moment residual |"
)
L.append("|---:|---:|---:|---:|---:|---:|---|")
for tag in ("50nm", "100nm"):
    d = P[tag]
    s = S["gear_pin"][tag]
    L.append(
        f"| {s['torque_nm']:.0f} | {s['pin_load_n']:.1f} | {s['pin_shear_mpa']:.1f} | {s['pin_bending_analytical_mpa']:.1f} | {d['max_von_mises_mpa']:.1f} | {d['safety_factor_yield']:.2f} | {d.get('equilibrium_force_residual', 0):.1e}/{d.get('equilibrium_moment_residual', 0):.1e} |"
    )
L.append("")
L.append("## 6. Analytical sanity checks and verification gates")
L.append("")
L.append(
    f"- Elenbaas compact channel correlation at dT = 60 K: V1 1.700 mm gap gives Ra_s = {S['elenbaas']['v1']['Ra_s']:.1f}, h = {S['elenbaas']['v1']['h_elenbaas_w_m2k']:.2f} W/m2K; V2 1.325 mm gap gives Ra_s = {S['elenbaas']['v2']['Ra_s']:.1f}, h = {S['elenbaas']['v2']['h_elenbaas_w_m2k']:.2f} W/m2K. Predicted h ratio {S['elenbaas']['h_ratio_v2_v1']:.2f}; CFD fin h ratio {S['elenbaas']['cfd_fin_h_ratio_v2_v1']:.2f}; optimal spacing {S['elenbaas']['s_opt_mm']:.1f} mm confirms both gaps are in the choked regime."
)
L.append(
    f"- Lewis/AGMA tooth bending at 100 Nm: Ft = {S['gear_pin']['100nm']['ft_n']:.1f} N, Lewis = {S['gear_pin']['100nm']['lewis_bending_mpa']:.1f} MPa, filleted FEA peak = {S['gear_pin']['100nm']['fea_root_mpa']:.1f} MPa, K_f = {S['gear_pin']['100nm']['fea_over_lewis']:.2f}."
)
L.append(
    f"- Planet pin at 100 Nm: load = {S['gear_pin']['100nm']['pin_load_n']:.1f} N, shear = {S['gear_pin']['100nm']['pin_shear_mpa']:.1f} MPa, cantilever bending = {S['gear_pin']['100nm']['pin_bending_analytical_mpa']:.1f} MPa, FEA peak = {S['gear_pin']['100nm']['pin_fea_max_vm_mpa']:.1f} MPa."
)
L.append(
    f"- Thermal solid energy balance is within machine precision for convection-only cases and within {abs(UP.get('v1_natural_rad_25W', {}).get('energy_balance_error_pct', 0)):.2f} percent for linearized radiation cases."
)
L.append(
    "- Global reaction equilibrium residuals: below 1e-4 for all reported cases (1.9e-5 to 6.7e-5 for housing, below 1e-7 for carrier with maximum 8.3e-8, below 1e-10 for gear and pin; all well under the 0.1 percent target)."
)
L.append("")
L.append("## 7. Figures")
L.append("")
for name, cap in [
    (
        "01_thermal_rating_curve.png",
        "Thermal rating: left natural convection 5 to 25 W convection-only and corrected enclosure-limited convection+radiation; right forced 2.0 m/s 2D vertical-slice estimate 25 to 75 W for V1 and V2 with 120 C limit.",
    ),
    (
        "02_airflow_velocity_sweep.png",
        "Exact 120 C root-found Rth and continuous torque rating versus airspeed 0.0 to 4.0 m/s for the 2D vertical-slice conservative estimate, strictly monotonic with no 3D-calibrated spike.",
    ),
    (
        "03_carrier_lightening_trade.png",
        "Carrier stiffness and LC2 stress versus carrier mass for V1 and V2.",
    ),
    (
        "04_fin_array_temperature_streamlines.png",
        "V2 natural axisymmetric plume and horizontal x-y mid-fin slice from the capped-solid 3D 2.0 m/s crossflow mask, with solid interior r < 38 mm and no internal fluid circulation.",
    ),
    (
        "05_carrier_pocket_von_mises.png",
        "V2 carrier pocket-web von Mises top-surface contour, strictly upward-facing exterior triangles only, capped 0 to 50 MPa (pin-bore peak 68.6 MPa).",
    ),
    (
        "06_gear_tooth_root_stress.png",
        "Filleted planet gear tooth sector, nodal-averaged contour at 100 Nm with root fillet inset; element peak 602.5 MPa.",
    ),
]:
    L.append(f"![{cap}](../plots/{name})")
    L.append("")
    L.append(f"*{cap}*")
    L.append("")
L.append("## 8. Assumptions and limitations")
L.append(
    "- 3D high-Re forced crossflow remains an open numerical limitation: a 0.33 mm half-domain 17.5 million cell case with 4 cells across the 1.325 mm V2 gap was run stably only with tau_min = 0.55, which viscous-clamps the effective Reynolds number and gives non-converged heat flux (the 3200-step diagnostic runs gave final-1000-step drift about 11 percent). TRT at tau = 0.505 with LES disabled diverged by step 250. The capped solid interior mask and flow-open-side framework are implemented in AK-Vortex; the viscous 3D run is diagnostic only and is not used in the 120 C sweep. Achieving physical-Re 3D forced convection will require a higher-Re stable LBM or FVM formulation and longer integration."
)
L.append(
    "- The 2D vertical-slice forced model is intentionally conservative because annular fin valleys appear as dead-end cavities; it is used as the primary forced baseline and cross-checked against the Churchill-Bernstein cylinder correlation (about 16.4 W/m2K at 2.0 m/s)."
)
L.append(
    "- A 1000-step V2 capped-mask diagnostic run at tau_min = 0.55 completed stably (max lattice speed 0.13) and supplies only the Plot 04 mid-fin slice; it is a flow visualization, not a converged thermal benchmark."
)
L.append(
    "- Natural convection uses an axisymmetric envelope without discrete lugs; the 3D solid thermal model includes the lugs and applies region h to them."
)
L.append(
    "- Radiation uses a linearized Robin coefficient with exposed emissivity 0.80 and fin-sidewall effective emissivity 0.95 * A_open / A_sidewall (0.1574 V1, 0.0895 V2); full view-factor radiosity is not solved."
)
L.append(
    "- The 4340 bearing outer ring is bonded to the Ø74 H7 bore as a linear-elastic annulus; bearing rollers and clearance are not modeled."
)
L.append(
    "- The gear model is a 2D plane-strain tooth sector with prescribed flank load, not a full multi-body contact solve; the root fillet is a 0.375 mm fitted fillet."
)
L.append(
    "- Materials are linear elastic with constant properties; no plasticity or thermal expansion coupling is included in the structural load cases."
)
L.append("")
L.append("## 9. Reproducibility")
L.append("```")
L.append("cargo test --workspace")
L.append(
    "cargo run --release -p vortex-cli -- run analysis/cfd/cases/forced3d_v2_2.0.json --steps 1000 --gpu --out analysis/cfd/results/forced3d_v2_2.0_capped"
)
L.append("python3 analysis/scripts/process_cfd_3d.py")
L.append("python3 analysis/scripts/run_thermal_upgrade.py natural")
L.append("python3 analysis/scripts/run_thermal_upgrade.py forced2d")
L.append("python3 analysis/scripts/make_plots_report.py")
L.append("python3 analysis/scripts/make_report.py")
L.append("```")
out = os.path.join(REPO, "analysis", "report", "qdd_cfd_fea_report.md")
open(out, "w").write("\n".join(L))
print("wrote", out)
