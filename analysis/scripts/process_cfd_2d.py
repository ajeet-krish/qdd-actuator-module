import numpy as np, json, struct, os, sys, glob
REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
K_AIR = 0.0261  # W/mK at 25 C

def load_bin(path):
    b = open(path, 'rb').read()
    assert b[:4] == b'T2D1'
    off = 4
    nx, ny = struct.unpack_from('<II', b, off); off += 8
    step = struct.unpack_from('<Q', b, off)[0]; off += 8
    n = nx*ny
    u = np.frombuffer(b, dtype='<f4', count=n, offset=off).reshape(ny, nx); off += 4*n
    v = np.frombuffer(b, dtype='<f4', count=n, offset=off).reshape(ny, nx); off += 4*n
    th = np.frombuffer(b, dtype='<f4', count=n, offset=off).reshape(ny, nx); off += 4*n
    solid = np.frombuffer(b, dtype='u1', count=n, offset=off).reshape(ny, nx)
    return nx, ny, step, u, v, th, solid

def analyze_case(case_path, res_dir):
    case = json.load(open(case_path))
    meta = json.load(open(os.path.join(res_dir, 'meta.json')))
    nx, ny, step, u, v, th, solid = load_bin(os.path.join(res_dir, 'thermal_2d.bin'))
    dx = meta['dx_m']; dt = meta['dt_s']
    Tamb = meta['ambient_temp']; Twall = meta['wall_temp']; dTref = meta['delta_t_ref']
    axisym = meta['axisymmetric']
    is_forced = (not axisym) and (not case['thermal'].get('open_boundaries', False))
    fluid = (solid == 0)
    x = (np.arange(nx) + 0.5) * dx
    y = (np.arange(ny) + 0.5) * dx
    if axisym:
        xphys = x
        zphys = y - 0.04
        x_center_shift = 0.0
    else:
        x_center_shift = 0.5 * nx * dx
        xphys = x - x_center_shift
        zphys = y - 0.03
    X, Z = np.meshgrid(xphys, zphys)
    stats = {r: {'area': 0.0, 'q': 0.0} for r in ('fin', 'barrel', 'cap')}
    qsum = 0.0; asum = 0.0
    for dirx, diry in ((1, 0), (-1, 0), (0, 1), (0, -1)):
        ix0 = max(0, -dirx); ix1 = min(nx, nx - dirx)
        iy0 = max(0, -diry); iy1 = min(ny, ny - diry)
        sf = fluid[iy0:iy1, ix0:ix1]
        ss = solid[iy0+diry:iy1+diry, ix0+dirx:ix1+dirx]
        mask = sf & (ss == 1)
        ys, xs = np.where(mask)
        if len(ys) == 0:
            continue
        ix = xs + ix0; iy = ys + iy0
        thc = th[iy, ix]
        Tcell = Tamb + thc.astype(np.float64) * dTref
        qflux = K_AIR * (Twall - Tcell) / (0.5 * dx)
        if axisym:
            rface = (ix + 0.5 + 0.5 * dirx) * dx
            zface = (iy + 0.5 + 0.5 * diry) * dx - 0.04
            xface = rface
            area = 2.0 * np.pi * rface * dx
        else:
            rface = (ix + 0.5 + 0.5 * dirx) * dx
            zface = (iy + 0.5 + 0.5 * diry) * dx - 0.03
            xface = rface - x_center_shift
            area = np.full_like(rface, dx)
        q = qflux * area
        rr = rface if axisym else np.abs(xface)
        isfin = (rr > 0.0425) & (zface >= 0.0082) & (zface <= 0.0212)
        isbar = (~isfin) & (rr > 0.0417) & (zface >= 0.0080) & (zface <= 0.0370)
        for name, m in (('fin', isfin), ('barrel', isbar), ('cap', ~(isfin | isbar))):
            stats[name]['area'] += float(area[m].sum())
            stats[name]['q'] += float(q[m].sum())
        qsum += float(q.sum()); asum += float(area.sum())
    hreg = {reg: (stats[reg]['q']/(stats[reg]['area']*(Twall-Tamb)) if stats[reg]['area'] > 0 else 0.0) for reg in stats}
    h_total = qsum/(asum*(Twall-Tamb)) if asum > 0 else 0.0
    import re
    mm = re.search(r'(\d+\.\d)ms', case['id'])
    speed = float(mm.group(1)) if mm else 0.0
    variant = case['id'].split('_')[1]
    out = {
        'id': case['id'], 'variant': variant, 'speed_ms': speed,
        'axisymmetric': bool(axisym), 'forced_slice': bool(is_forced),
        'steps': int(step), 'dx_m': dx, 'dt_s': dt,
        'max_speed_ms': float(np.hypot(u, v)[fluid].max()*dx/dt),
        'max_theta': float(th[fluid].max()), 'mean_theta_fluid': float(th[fluid].mean()),
        'h_fin_w_m2k': float(hreg['fin']), 'h_barrel_w_m2k': float(hreg['barrel']),
        'h_cap_w_m2k': float(hreg['cap']), 'h_area_mean_w_m2k': float(h_total),
        'area_fin_m2': float(stats['fin']['area']), 'area_barrel_m2': float(stats['barrel']['area']),
        'area_cap_m2': float(stats['cap']['area']),
        'q_fin_w': float(stats['fin']['q']), 'q_barrel_w': float(stats['barrel']['q']),
        'q_cap_w': float(stats['cap']['q']), 'q_total_w': float(qsum),
        'wall_temp_c': Twall - 273.15, 'ambient_c': Tamb - 273.15,
        'residual': float(meta.get('residual', 0.0)),
    }
    np.savez_compressed(os.path.join(res_dir, 'fields.npz'),
        u=u.astype(np.float32), v=v.astype(np.float32), theta=th.astype(np.float32),
        solid=solid, x=xphys.astype(np.float32), z=zphys.astype(np.float32))
    json.dump(out, open(os.path.join(res_dir, 'summary.json'), 'w'), indent=2)
    return out

if __name__ == '__main__':
    pairs = []
    # natural
    for v in ('v1','v2'):
        cp = os.path.join(REPO,'analysis','cfd','cases',f'natural_{v}.json')
        rd = os.path.join(REPO,'analysis','cfd','results',f'natural_{v}')
        if os.path.exists(os.path.join(rd,'thermal_2d.bin')):
            print(json.dumps(analyze_case(cp, rd)))
    for cp in sorted(glob.glob(os.path.join(REPO,'analysis','cfd','cases','forced_slice_*.json'))):
        name = os.path.basename(cp).replace('.json','')
        rd = os.path.join(REPO,'analysis','cfd','results',name)
        if os.path.exists(os.path.join(rd,'thermal_2d.bin')):
            r = analyze_case(cp, rd)
            print(name, round(r['h_area_mean_w_m2k'],2), round(r['h_fin_w_m2k'],2))
