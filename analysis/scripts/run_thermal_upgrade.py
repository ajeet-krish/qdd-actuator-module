import json, os, subprocess, sys, tempfile, shutil, math, glob
REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
FEA = os.path.abspath(os.path.join(REPO, "..", "..", "Crucible-FEA"))
EXE = os.path.join(FEA, "build", "FEA_QDDThermal")
MESH = os.path.join(REPO, "analysis", "meshes")
RES = os.path.join(REPO, "analysis", "fea", "results")
CFD = os.path.join(REPO, "analysis", "cfd", "results")
os.makedirs(RES, exist_ok=True)
AMB = 298.15
C120 = 1.99314347199011

def load_cfd_h(variant, regime, speed=None):
    if regime == 'natural':
        p = os.path.join(CFD, f'natural_{variant}', 'summary.json')
    elif regime == 'forced3d':
        p = os.path.join(CFD, f'forced3d_{variant}_{speed:.1f}', 'summary.json')
        if not os.path.exists(p):
            p = os.path.join(CFD, f'forced_slice_{variant}_{speed:.1f}', 'summary.json')
    else:
        p = os.path.join(CFD, f'forced_slice_{variant}_{speed:.1f}', 'summary.json')
    s = json.load(open(p))
    return {'ambient_temp_k': AMB, 'fin_h': s['h_fin_w_m2k'], 'barrel_h': s['h_barrel_w_m2k'], 'cap_h': s['h_cap_w_m2k']}

EPS_CAV = {'v1': 0.1574, 'v2': 0.0895}
def with_rad(h, enabled, variant=None):
    h = dict(h)
    h['radiation_enabled'] = bool(enabled)
    h['emissivity_exposed'] = 0.80
    h['emissivity_cavity'] = EPS_CAV.get(variant, 0.1574) if variant else 0.1574
    return h

def scale_h(h, factor):
    h = dict(h)
    for k in ('fin_h','barrel_h','cap_h'):
        h[k] = h[k] * factor
    return h

def solve_driver(variant, power, h, outdir):
    os.makedirs(outdir, exist_ok=True)
    hp = os.path.join(outdir, 'h_config.json')
    json.dump(h, open(hp,'w'), indent=2)
    mesh = os.path.join(MESH, f'{variant}_thermal.msh')
    r = subprocess.run([EXE, mesh, outdir, str(power), hp], capture_output=True, text=True)
    if r.returncode != 0:
        raise RuntimeError(r.stderr + r.stdout)
    return json.load(open(os.path.join(outdir,'thermal_result.json')))

def solve_power(variant, power, h0, rad, exp, h_guess=None, tmp=None, max_iter=5):
    h = dict(h_guess) if h_guess else with_rad(scale_h(h0, (60.0/60.0)**exp), rad, variant)
    own_tmp = tmp is None
    if own_tmp:
        tmp = tempfile.mkdtemp(prefix=f'qdd_th_{variant}_')
    res = None
    for it in range(max_iter):
        res = solve_driver(variant, power, h, tmp)
        dT = max(res['mean_surface_temp_c'] - 25.0, 1e-3)
        h_new = with_rad(scale_h(h0, (dT/60.0)**exp), rad, variant)
        rel = max(abs(h_new[k]-h[k])/max(h[k],1e-9) for k in ('fin_h','barrel_h','cap_h'))
        h = h_new
        if rel < 0.01:
            break
    res['h_fin_w_m2k'] = h['fin_h']; res['h_barrel_w_m2k'] = h['barrel_h']; res['h_cap_w_m2k'] = h['cap_h']
    if own_tmp:
        shutil.rmtree(tmp, ignore_errors=True)
    return res, h

def run_case(variant, power, h0, rad, exp, outdir, h_guess=None):
    tmp = tempfile.mkdtemp(prefix=f'qdd_th_{variant}_')
    res, h = solve_power(variant, power, h0, rad, exp, h_guess=h_guess, tmp=tmp)
    if os.path.exists(outdir): shutil.rmtree(outdir)
    final = solve_driver(variant, power, h, outdir)
    final['h_fin_w_m2k']=h['fin_h']; final['h_barrel_w_m2k']=h['barrel_h']; final['h_cap_w_m2k']=h['cap_h']
    final['target_power_w']=power; final['variant']=variant
    json.dump(final, open(os.path.join(outdir,'thermal_result.json'),'w'), indent=2)
    shutil.rmtree(tmp, ignore_errors=True)
    return final, h

def root_allowable(variant, h0, rad, exp, bracket, target_c=120.0, tol_c=0.3, p_guess=None):
    # secant/bisection root finder on P_allow for Tmax_core = target_c
    a, b = bracket
    cache = {}
    h_start = with_rad(scale_h(h0, (95.0/60.0)**exp), rad, variant)
    if p_guess is not None:
        a = max(0.1, 0.82*p_guess); b = max(a*1.15, 1.22*p_guess)
    def ev(P, hg=None):
        key = round(P, 4)
        if key in cache: return cache[key]
        tmp = tempfile.mkdtemp(prefix=f'qdd_root_{variant}_')
        res, h = solve_power(variant, P, h0, rad, exp, h_guess=hg if hg is not None else h_start, tmp=tmp)
        shutil.rmtree(tmp, ignore_errors=True)
        T = res['max_core_temp_c']
        cache[key] = (T, res, h)
        return cache[key]
    Ta, ra, ha = ev(a)
    if Ta >= target_c:
        while Ta >= target_c and a > 0.05:
            a *= 0.5; Ta, ra, ha = ev(a, ha)
    Tb, rb, hb = ev(b, ha)
    while Tb < target_c and b < 500.0:
        b *= 2.0; Tb, rb, hb = ev(b, hb)
    hlast = hb
    for it in range(12):
        # secant step, clamp inside bracket
        if abs(Tb - Ta) > 1e-9:
            P = b + (target_c - Tb) * (b - a) / (Tb - Ta)
        else:
            P = 0.5*(a+b)
        if not (min(a,b) < P < max(a,b)):
            P = 0.5*(a+b)
        T, r, h = ev(P, hlast); hlast = h
        if abs(T - target_c) < tol_c:
            P_allow = P; res = r; break
        if T < target_c:
            a, Ta, ha = P, T, h
        else:
            b, Tb, hb = P, T, h
        P_allow = 0.5*(a+b); res = r
    else:
        P = 0.5*(a+b); T, res, h = ev(P, hlast); P_allow = P
    rth120 = (target_c - 25.0) / P_allow
    tau = math.sqrt(P_allow / C120)
    return {'P_allow_w': P_allow, 'Rth_120_c_per_w': rth120, 'tau_cont_nm': tau,
            'T_check_c': res['max_core_temp_c'], 'mean_surface_c': res['mean_surface_temp_c'],
            'q_radiative_w': res.get('q_radiative_w', 0.0),
            'q_convective_w': res.get('q_convective_w', 0.0),
            'h_fin': res['h_fin_w_m2k'], 'h_barrel': res['h_barrel_w_m2k'], 'h_cap': res['h_cap_w_m2k'], 'evals': len(cache)}

def save_result(outdir, res):
    os.makedirs(outdir, exist_ok=True)
    json.dump(res, open(os.path.join(outdir,'thermal_result.json'),'w'), indent=2)

if __name__ == '__main__':
    mode = sys.argv[1] if len(sys.argv)>1 else 'all'
    out = {}
    out_path = os.path.join(REPO,'analysis','thermal_upgrade_results.json')
    if os.path.exists(out_path):
        out = json.load(open(out_path))
    if mode in ('all','natural'):
        for v in ('v1','v2'):
            h0 = load_cfd_h(v,'natural')
            for rad in (False, True):
                hg = None
                for P in (5,10,15,25):
                    tag = 'rad' if rad else 'conv'
                    d = os.path.join(RES, f'thermal_{v}_natural_{tag}_{P}W')
                    res, hg = run_case(v, P, h0, rad, 0.25, d, h_guess=hg)
                    out[f'{v}_natural_{tag}_{P}W'] = res
                    print('SWEEP', v, tag, P, round(res['max_core_temp_c'],2), round(res['rth_winding_ambient_c_per_w'],3), round(res.get('q_radiative_w',0),2), flush=True)
            # root at 0 m/s
            for rad in (False, True):
                tag = 'rad' if rad else 'conv'
                r = root_allowable(v, h0, rad, 0.25, (2.0, 40.0))
                out[f'{v}_root_natural_{tag}'] = r
                print('ROOT', v, tag, {k:round(r[k],4) for k in ('P_allow_w','Rth_120_c_per_w','tau_cont_nm','T_check_c')}, flush=True)
    if mode in ('all','forced'):
        for v in ('v1','v2'):
            # 2D lower bound curve at 25/50/75 W (at 2.0 m/s)
            h2d = load_cfd_h(v,'forced2d',2.0)
            for P in (25,50,75):
                d = os.path.join(RES, f'thermal_{v}_forced2d_2.0ms_{P}W')
                res, _ = run_case(v, P, h2d, False, 0.10, d)
                out[f'{v}_forced2d_2.0ms_{P}W'] = res
                print('F2D', v, P, round(res['max_core_temp_c'],2), round(res['rth_winding_ambient_c_per_w'],3), flush=True)
            # 3D forced if present
            p3 = os.path.join(CFD, f'forced3d_{v}_2.0', 'summary.json')
            if os.path.exists(p3):
                h3d = load_cfd_h(v,'forced3d',2.0)
                for P in (25,50,75):
                    d = os.path.join(RES, f'thermal_{v}_forced3d_2.0ms_{P}W')
                    res, _ = run_case(v, P, h3d, False, 0.10, d)
                    out[f'{v}_forced3d_2.0ms_{P}W'] = res
                    print('F3D', v, P, round(res['max_core_temp_c'],2), round(res['rth_winding_ambient_c_per_w'],3), flush=True)
                r = root_allowable(v, h3d, False, 0.10, (20.0, 100.0))
                out[f'{v}_root_forced3d_2.0'] = r
                print('ROOT3D', v, {k:round(r[k],4) for k in ('P_allow_w','Rth_120_c_per_w','tau_cont_nm','T_check_c')}, flush=True)
            else:
                print('NO 3D summary for', v, flush=True)
            # exact root sweep from 0.5 to 4.0 using 2D h and calibrated 3D factor if available
            h3d = load_cfd_h(v,'forced3d',2.0) if os.path.exists(p3) else None
            calib = [1.0,1.0,1.0]
            if h3d is not None:
                calib = [h3d['fin_h']/h2d['fin_h'], h3d['barrel_h']/h2d['barrel_h'], h3d['cap_h']/h2d['cap_h']]
            prev2, prev3 = None, None
            for speed in (0.5,1.0,1.5,2.0,2.5,3.0,3.5,4.0):
                hs = load_cfd_h(v,'forced2d',speed)
                r2 = root_allowable(v, hs, False, 0.10, (10.0, 90.0), p_guess=prev2)
                prev2 = r2['P_allow_w']
                out[f'{v}_root_2d_{speed:.1f}'] = r2
                hc = dict(hs); hc['fin_h']*=calib[0]; hc['barrel_h']*=calib[1]; hc['cap_h']*=calib[2]
                r3 = root_allowable(v, hc, False, 0.10, (10.0, 90.0), p_guess=prev3)
                prev3 = r3['P_allow_w']
                out[f'{v}_root_3dcal_{speed:.1f}'] = r3
                print('ROOTSWEEP', v, speed, round(r2['tau_cont_nm'],3), round(r3['tau_cont_nm'],3), flush=True)
    if mode == 'forced2d':
        for v in ('v1','v2'):
            h2d = load_cfd_h(v,'forced2d',2.0)
            for P in (25,50,75):
                d = os.path.join(RES, f'thermal_{v}_forced2d_2.0ms_{P}W')
                res, _ = run_case(v, P, h2d, False, 0.10, d)
                out[f'{v}_forced2d_2.0ms_{P}W'] = res
                print('F2D', v, P, round(res['max_core_temp_c'],2), round(res['rth_winding_ambient_c_per_w'],3), flush=True)
            prev2 = None
            for speed in (0.5,1.0,1.5,2.0,2.5,3.0,3.5,4.0):
                hs = load_cfd_h(v,'forced2d',speed)
                r2 = root_allowable(v, hs, False, 0.10, (10.0,90.0), p_guess=prev2)
                prev2 = r2['P_allow_w']
                out[f'{v}_root_2d_{speed:.1f}'] = r2
                print('ROOT2D', v, speed, round(r2['P_allow_w'],2), round(r2['tau_cont_nm'],3), flush=True)
    if mode == 'forced3d':
        for v in ('v1','v2'):
            p3 = os.path.join(CFD, f'forced3d_{v}_2.0', 'summary.json')
            if not os.path.exists(p3):
                print('NO 3D summary for', v, flush=True); continue
            h3d = load_cfd_h(v,'forced3d',2.0)
            for P in (25,50,75):
                d = os.path.join(RES, f'thermal_{v}_forced3d_2.0ms_{P}W')
                res, _ = run_case(v, P, h3d, False, 0.10, d)
                out[f'{v}_forced3d_2.0ms_{P}W'] = res
                print('F3D', v, P, round(res['max_core_temp_c'],2), round(res['rth_winding_ambient_c_per_w'],3), flush=True)
            r = root_allowable(v, h3d, False, 0.10, (20.0,100.0))
            out[f'{v}_root_forced3d_2.0'] = r
            print('ROOT3D', v, round(r['P_allow_w'],2), round(r['tau_cont_nm'],3), flush=True)
            h2d = load_cfd_h(v,'forced2d',2.0)
            calib = [h3d['fin_h']/h2d['fin_h'], h3d['barrel_h']/h2d['barrel_h'], h3d['cap_h']/h2d['cap_h']]
            prev3 = None
            for speed in (0.5,1.0,1.5,2.0,2.5,3.0,3.5,4.0):
                hs = load_cfd_h(v,'forced2d',speed)
                hc = dict(hs); hc['fin_h']*=calib[0]; hc['barrel_h']*=calib[1]; hc['cap_h']*=calib[2]
                r3 = root_allowable(v, hc, False, 0.10, (10.0,90.0), p_guess=prev3)
                prev3 = r3['P_allow_w']
                out[f'{v}_root_3dcal_{speed:.1f}'] = r3
                print('ROOT3DCAL', v, speed, round(r3['P_allow_w'],2), round(r3['tau_cont_nm'],3), flush=True)
    json.dump(out, open(out_path,'w'), indent=2)
    print('saved', out_path, flush=True)
