import json, math, os, argparse
REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
OUT = os.path.join(REPO, "analysis", "cfd", "cases")
MESH = os.path.join(REPO, "analysis", "meshes")
os.makedirs(OUT, exist_ok=True)

def make_forced_case(variant, speed, dx=0.0006, steps=2000, wall_c=85.0, ambient_c=25.0):
    lx = 0.189
    ly = 0.12     # half-width symmetry plane at y=0
    lz = 0.10
    nx = int(round(lx/dx)); ny = int(round(ly/dx)); nz = int(round(lz/dx))
    lx = nx*dx; ly = ny*dx; lz = nz*dx
    ox = 0.025 + 0.052
    oz = 0.050 - 0.021
    files = [f"{variant}_housing.stl", f"{variant}_encoder_cap.stl", f"{variant}_carrier_output.stl", f"{variant}_retainer.stl"]
    geom = []
    for i, fn in enumerate(files):
        geom.append({
            "id": f"geo-{variant}-{i}",
            "name": fn,
            "visible": True,
            "kind": {"MeshFile": {"path": os.path.join(MESH, fn), "format": "Stl", "scale": 1.0, "offset": [ox, 0.0, oz]}},
        })
    nu = 1.849e-5 / 1.184
    L = 0.096
    re = speed * L / nu
    delta_t = wall_c - ambient_c
    u_lat = 0.08
    case = {
        "id": f"qdd_{variant}_forced_{speed:.1f}ms_{int(round(dx*1e6))}um",
        "name": f"QDD {variant.upper()} forced crossflow {speed:.1f} m/s, wall {wall_c:.0f} C",
        "dimension": "D3",
        "backend": "GpuLbm",
        "grid": {"nx": nx, "ny": ny, "nz": nz, "lx": lx, "ly": ly, "lz": lz},
        "fluid": {"reynolds": re, "mach": 0.05, "gamma": 1.4, "t_ref": ambient_c + 273.15, "u_inflow": u_lat},
        "geometry": geom,
        "boundaries": [],
        "wall_treatment": "FreeSlip",
        "inlet_profile": "Uniform",
        "ref_length": L,
        "internal_flow": False,
        "initial_rest": False,
        "thermal": {
            "ambient_temp": ambient_c + 273.15,
            "wall_temp": wall_c + 273.15,
            "beta": 1.0 / (ambient_c + 273.15),
            "gravity": [0.0, 0.0, -9.81],
            "prandtl": 0.71,
            "delta_t_ref": delta_t,
            "u_phys": speed,
            "axisymmetric": False,
            "open_boundaries": False,
            "inlet_temp": ambient_c + 273.15,
            "wall_bc": "fixed",
        },
    }
    path = os.path.join(OUT, f"forced_{variant}_{speed:.1f}.json")
    with open(path, "w") as f:
        json.dump(case, f, indent=2)
    return path, nx, ny, nz, re

if __name__ == "__main__":
    for v in ("v1","v2"):
        for s in (1.5, 2.0, 3.0):
            print(make_forced_case(v, s))
