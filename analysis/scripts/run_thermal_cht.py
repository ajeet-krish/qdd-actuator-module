import json, os, subprocess, sys, tempfile, shutil
REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
FEA = os.path.join(REPO, "..", "..", "Crucible-FEA")
FEA = os.path.abspath(os.path.join(REPO, "..", "..", "Crucible-FEA"))
EXE = os.path.join(FEA, "build", "FEA_QDDThermal")
MESH = os.path.join(REPO, "analysis", "meshes")
RES = os.path.join(REPO, "analysis", "fea", "results")
os.makedirs(RES, exist_ok=True)

def load_h(variant, regime, speed=None):
    if regime == 'natural':
        p = os.path.join(REPO,'analysis','cfd','results',f'natural_{variant}','summary.json')
    else:
        p = os.path.join(REPO,'analysis','cfd','results',f'forced_slice_{variant}_{speed:.1f}','summary.json')
    s = json.load(open(p))
    return {'ambient_temp_k': 298.15, 'fin_h': s['h_fin_w_m2k'], 'barrel_h': s['h_barrel_w_m2k'], 'cap_h': s['h_cap_w_m2k']}

def solve_thermal(variant, power, h, outdir):
    os.makedirs(outdir, exist_ok=True)
    hpath = os.path.join(outdir, 'h_config.json')
    json.dump(h, open(hpath,'w'), indent=2)
    mesh = os.path.join(MESH, f'{variant}_thermal.msh')
    r = subprocess.run([EXE, mesh, outdir, str(power), hpath], capture_output=True, text=True)
    if r.returncode != 0:
        raise RuntimeError(r.stderr + r.stdout)
    return json.load(open(os.path.join(outdir,'thermal_result.json')))

def run_case(variant, regime, power, speed=None, exp=0.25, max_iter=8):
    h0 = load_h(variant, regime, speed)
    h = dict(h0)
    tmp = tempfile.mkdtemp(prefix=f'qdd_th_{variant}_{regime}_')
    final = None
    for it in range(max_iter):
        res = solve_thermal(variant, power, h, tmp)
        Ts = res['mean_surface_temp_c']
        dT = max(Ts - 25.0, 1e-3)
        scale = (dT/60.0)**exp
        h_new = {'ambient_temp_k':298.15,'fin_h':h0['fin_h']*scale,'barrel_h':h0['barrel_h']*scale,'cap_h':h0['cap_h']*scale}
        rel = max(abs(h_new[k]-h[k])/max(h[k],1e-9) for k in ('fin_h','barrel_h','cap_h'))
        res['h_fin_w_m2k'] = h['fin_h']; res['h_barrel_w_m2k']=h['barrel_h']; res['h_cap_w_m2k']=h['cap_h']
        res['h_scale_to_target_dT'] = scale
        final = res
        h = h_new
        if rel < 0.015:
            break
    name = f'{variant}'
    if regime == 'natural':
        outdir = os.path.join(RES, f'thermal_{variant}_natural_{power}W')
    else:
        outdir = os.path.join(RES, f'thermal_{variant}_forced_{speed:.1f}ms_{power}W')
    if os.path.exists(outdir): shutil.rmtree(outdir)
    # final rerun into persistent outdir with converged h so temperature_nodes.bin is there
    final = solve_thermal(variant, power, h, outdir)
    final['h_fin_w_m2k'] = h['fin_h']; final['h_barrel_w_m2k']=h['barrel_h']; final['h_cap_w_m2k']=h['cap_h']
    final['variant']=variant; final['regime']=regime; final['power_target_w']=power; final['speed_ms']=speed
    json.dump(final, open(os.path.join(outdir,'thermal_result.json'),'w'), indent=2)
    shutil.rmtree(tmp, ignore_errors=True)
    print(variant, regime, speed, power, 'Tmax', round(final['max_core_temp_c'],2), 'Rth', round(final['rth_winding_ambient_c_per_w'],3), 'Ts', round(final['mean_surface_temp_c'],2), flush=True)
    return final

if __name__ == '__main__':
    mode = sys.argv[1] if len(sys.argv)>1 else 'natural'
    if mode == 'natural':
        for v in ('v1','v2'):
            for P in (25,50,75):
                run_case(v, 'natural', P, exp=0.25)
    elif mode == 'forced2':
        for v in ('v1','v2'):
            for P in (25,50,75):
                run_case(v, 'forced', P, speed=2.0, exp=0.10)
    elif mode == 'sweep':
        for v in ('v1','v2'):
            for speed in (0.5,1.0,1.5,2.0,2.5,3.0,3.5,4.0):
                run_case(v, 'forced', 50, speed=speed, exp=0.10)
