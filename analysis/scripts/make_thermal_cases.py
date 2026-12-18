import json, math, os, sys
REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
OUT = os.path.join(REPO, "analysis", "cfd", "cases")
os.makedirs(OUT, exist_ok=True)

FIN = {
    "v1": dict(fin_height=4.0, fin_count=4, fin_thickness=1.8),
    "v2": dict(fin_height=6.0, fin_count=5, fin_thickness=1.4),
}

def housing_profile(variant):
    p = FIN[variant]
    fin_r = 42.0 + p["fin_height"]
    t = p["fin_thickness"]
    z0, z1 = 8.7, 21.0
    n = p["fin_count"]
    pitch = (z1 - z0 - n * t) / (n - 1.0) + t
    pts = [(0.0, 0.0), (44.0, 0.0), (44.0, 5.0), (44.0, 8.0), (42.0, 8.0)]
    for k in range(n):
        za = z0 + k * pitch
        zb = za + t
        pts += [(42.0, za), (fin_r, za), (fin_r, zb), (42.0, zb)]
    pts += [(42.0, 37.0), (42.0, 40.0), (31.0, 40.0), (31.0, 42.0), (0.0, 42.0)]
    # remove consecutive duplicates
    out = []
    for q in pts:
        if not out or (abs(q[0]-out[-1][0]) > 1e-9 or abs(q[1]-out[-1][1]) > 1e-9):
            out.append(q)
    return out

def make_natural_case(variant, dx=0.00025, wall_temp_c=85.0, ambient_c=25.0, steps=60000):
    R_MAX = 0.14
    Z_MIN = -0.04
    Z_MAX = 0.18
    nx = int(round(R_MAX / dx))
    ny = int(round((Z_MAX - Z_MIN) / dx))
    poly = housing_profile(variant)
    pts = [{"x": r * 1e-3, "y": z * 1e-3 - Z_MIN} for r, z in poly]
    # air at 25 C
    nu = 1.849e-5 / 1.184
    L = 0.042
    delta_t = wall_temp_c - ambient_c
    beta = 1.0 / (ambient_c + 273.15)
    g = 9.81
    u_char = math.sqrt(g * beta * delta_t * L)
    re = u_char * L / nu
    case = {
        "id": f"qdd_{variant}_natural_{int(round(wall_temp_c))}c_{int(round(dx*1e6))}um",
        "name": f"QDD {variant.upper()} natural convection axisymmetric fin stack, wall {wall_temp_c:.0f} C",
        "dimension": "D2",
        "backend": "GpuLbm",
        "grid": {"nx": nx, "ny": ny, "nz": 1, "lx": R_MAX, "ly": Z_MAX - Z_MIN, "lz": 0.0},
        "fluid": {"reynolds": re, "mach": 0.05, "gamma": 1.4, "t_ref": ambient_c + 273.15, "u_inflow": 0.05},
        "geometry": [{
            "id": "geo-revolved-envelope",
            "name": f"Revolved QDD {variant.upper()} envelope (lugs omitted)",
            "visible": True,
            "kind": {"Polygon": {"points": pts}},
        }],
        "boundaries": [],
        "wall_treatment": "FreeSlip",
        "inlet_profile": "Uniform",
        "ref_length": L,
        "internal_flow": False,
        "initial_rest": True,
        "thermal": {
            "ambient_temp": ambient_c + 273.15,
            "wall_temp": wall_temp_c + 273.15,
            "beta": beta,
            "gravity": [0.0, -g, 0.0],
            "prandtl": 0.71,
            "delta_t_ref": delta_t,
            "u_phys": u_char,
            "axisymmetric": True,
            "open_boundaries": True,
            "inlet_temp": ambient_c + 273.15,
            "wall_bc": "fixed",
        },
    }
    path = os.path.join(OUT, f"natural_{variant}.json")
    with open(path, "w") as f:
        json.dump(case, f, indent=2)
    return path, nx, ny, re, u_char

if __name__ == "__main__":
    for v in ("v1","v2"):
        print(make_natural_case(v))
