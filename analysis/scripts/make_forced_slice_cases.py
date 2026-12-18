import json, math, os
REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
OUT = os.path.join(REPO, "analysis", "cfd", "cases")
os.makedirs(OUT, exist_ok=True)
FIN = {"v1": dict(h=4.0, n=4, t=1.8), "v2": dict(h=6.0, n=5, t=1.4)}

def right_profile(variant):
    p = FIN[variant]; fr = 42.0 + p["h"]; t = p["t"]; n = p["n"]
    z0, z1 = 8.7, 21.0
    pitch = (z1 - z0 - n*t)/(n-1.0) + t
    pts = [(44.0, 0.0), (44.0, 5.0), (44.0, 8.0), (42.0, 8.0)]
    for k in range(n):
        za = z0 + k*pitch; zb = za + t
        pts += [(42.0, za), (fr, za), (fr, zb), (42.0, zb)]
    pts += [(42.0, 37.0), (42.0, 40.0), (31.0, 40.0), (31.0, 42.0)]
    return pts

def full_polygon(variant):
    rp = right_profile(variant)
    lp = [(-r, z) for (r, z) in reversed(rp)]
    pts = rp + lp
    out = []
    for q in pts:
        if not out or abs(q[0]-out[-1][0]) > 1e-9 or abs(q[1]-out[-1][1]) > 1e-9:
            out.append(q)
    return out

def make_forced_slice_case(variant, speed, dx=0.00015, wall_c=85.0, ambient_c=25.0):
    lx = 0.14; ly = 0.11
    nx = int(round(lx/dx)); ny = int(round(ly/dx))
    lx = nx*dx; ly = ny*dx
    y_min = -0.03
    poly = [{"x": x*1e-3 + 0.5*lx, "y": z*1e-3 - y_min} for (x, z) in full_polygon(variant)]
    nu = 1.849e-5/1.184
    L = 0.096
    re = speed*L/nu
    delta_t = wall_c - ambient_c
    case = {
        "id": f"qdd_{variant}_forced_slice_{speed:.1f}ms_{int(round(dx*1e6))}um",
        "name": f"QDD {variant.upper()} forced crossflow 2D fin-section slice {speed:.1f} m/s",
        "dimension": "D2",
        "backend": "GpuLbm",
        "grid": {"nx": nx, "ny": ny, "nz": 1, "lx": lx, "ly": ly, "lz": 0.0},
        "fluid": {"reynolds": re, "mach": 0.05, "gamma": 1.4, "t_ref": ambient_c+273.15, "u_inflow": 0.06},
        "geometry": [{"id": "geo-section", "name": "QDD vertical center-plane section", "visible": True,
                      "kind": {"Polygon": {"points": poly}}}],
        "boundaries": [],
        "wall_treatment": "FreeSlip",
        "inlet_profile": "Uniform",
        "ref_length": L,
        "internal_flow": False,
        "initial_rest": False,
        "thermal": {
            "ambient_temp": ambient_c+273.15,
            "wall_temp": wall_c+273.15,
            "beta": 1.0/(ambient_c+273.15),
            "gravity": [0.0, 0.0, -9.81],
            "prandtl": 0.71,
            "delta_t_ref": delta_t,
            "u_phys": speed,
            "axisymmetric": False,
            "open_boundaries": False,
            "inlet_temp": ambient_c+273.15,
            "wall_bc": "fixed",
        },
    }
    path = os.path.join(OUT, f"forced_slice_{variant}_{speed:.1f}.json")
    with open(path, "w") as f: json.dump(case, f, indent=2)
    return path, nx, ny

if __name__ == "__main__":
    for v in ("v1","v2"):
        for s in [0.5,1.0,1.5,2.0,2.5,3.0,3.5,4.0]:
            print(make_forced_slice_case(v, s))
