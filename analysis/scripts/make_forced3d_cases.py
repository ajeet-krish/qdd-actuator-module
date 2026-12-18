import json, os, math
REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
OUT = os.path.join(REPO,'analysis','cfd','cases')
MESH = os.path.join(REPO,'analysis','meshes')
os.makedirs(OUT, exist_ok=True)
def make(variant, speed=2.0, dx=0.00033):
    x_min, x_max = -0.070, 0.085
    ly_t = 0.075
    z_min, z_max = -0.004, 0.050
    nx = int(round((x_max-x_min)/dx)); ny = int(round(ly_t/dx)); nz = int(round((z_max-z_min)/dx))
    lx = nx*dx; ly = ny*dx; lz = nz*dx
    ox = -x_min; oy = 0.0; oz = -z_min
    files = [f'{variant}_housing.stl', f'{variant}_encoder_cap.stl', f'{variant}_carrier_output.stl', f'{variant}_retainer.stl']
    geom = [{'id': f'geo3d-{i}', 'name': fn, 'visible': True,
             'kind': {'MeshFile': {'path': os.path.join(MESH, fn), 'format': 'Stl', 'scale': 1.0, 'offset': [ox, oy, oz]}}}
            for i, fn in enumerate(files)]
    nu = 1.849e-5/1.184; L = 0.096
    case = {
        'id': f'qdd_{variant}_forced3d_{speed:.1f}ms_{int(round(dx*1e6))}um',
        'name': f'QDD {variant.upper()} 3D forced crossflow {speed:.1f} m/s',
        'dimension': 'D3', 'backend': 'GpuLbm',
        'grid': {'nx': nx, 'ny': ny, 'nz': nz, 'lx': lx, 'ly': ly, 'lz': lz},
        'fluid': {'reynolds': speed*L/nu, 'mach': 0.05, 'gamma': 1.4, 't_ref': 298.15, 'u_inflow': 0.06},
        'geometry': geom,
        'boundaries': [],
        'wall_treatment': 'FreeSlip',
        'inlet_profile': 'Uniform',
        'ref_length': L,
        'internal_flow': False,
        'initial_rest': False,
        'min_tau': 0.55,
        'thermal': {
            'ambient_temp': 298.15, 'wall_temp': 358.15, 'beta': 1.0/298.15,
            'gravity': [0.0, 0.0, -9.81], 'prandtl': 0.71, 'delta_t_ref': 60.0,
            'u_phys': speed, 'axisymmetric': False, 'open_boundaries': False,
            'inlet_temp': 298.15, 'wall_bc': 'fixed', 'flow_open_sides': True, 'cap_solid_radius_m': 0.038
        }
    }
    p = os.path.join(OUT, f'forced3d_{variant}_2.0.json')
    json.dump(case, open(p,'w'), indent=2)
    return p, nx, ny, nz, nx*ny*nz
if __name__ == '__main__':
    for v in ('v1','v2'):
        print(make(v))
