import gmsh, math, os, sys, json
import numpy as np
REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
MESH_DIR = os.path.join(REPO, "analysis", "meshes")
os.makedirs(MESH_DIR, exist_ok=True)
m_mod, z = 1.25, 18
rp = m_mod*z/2.0
ra = rp + m_mod
rf = rp - 1.25*m_mod
rb = rp*math.cos(math.radians(20.0))
phi = math.radians(20.0)
invp = math.tan(phi) - phi
tp = 2*math.pi/z
s = math.pi*m_mod/2.0 - 0.075
hp = s/(2*rp)
thb = hp + invp
def half(r):
    if r <= rb + 1e-12: return thb
    ar = math.acos(max(-1.0, min(1.0, rb/r)))
    return hp + invp - (math.tan(ar) - ar)

def build_fillet(r_f=0.30*m_mod):
    # left flank (negative angle) dense points in mm
    rs = np.linspace(rf, ra, 1200)
    ang = -np.vectorize(half)(rs)
    flank = np.column_stack([rs*np.cos(ang), rs*np.sin(ang)])
    rc = rf + r_f
    best = None
    for deg in np.linspace(math.degrees(-0.25), math.degrees(-0.05), 800):
        a = math.radians(deg)
        c = np.array([rc*math.cos(a), rc*math.sin(a)])
        d = np.min(np.linalg.norm(flank - c, axis=1))
        err = abs(d - r_f)
        if best is None or err < best[0]:
            best = (err, a, c, d)
    # refine around best angle
    a0 = best[1]
    for deg in np.linspace(math.degrees(a0)-0.1, math.degrees(a0)+0.1, 800):
        a = math.radians(deg)
        c = np.array([rc*math.cos(a), rc*math.sin(a)])
        d = np.min(np.linalg.norm(flank - c, axis=1))
        err = abs(d - r_f)
        if err < best[0]:
            best = (err, a, c, d)
    err, a_c, center, dmin = best
    idx = int(np.argmin(np.linalg.norm(flank - center, axis=1)))
    tang = flank[idx]
    r_t = float(rs[idx])
    return {'err': float(err), 'angle_center': float(a_c), 'center': center, 'tangent': tang,
            'r_tangent': r_t, 'r_f': r_f, 'root_tangent_angle': float(a_c)}

if __name__ == "__main__":
    preset = sys.argv[1] if len(sys.argv) > 1 else 'medium'
    sizes = {
        'coarse': (0.00014, 0.00026),
        'medium': (0.000075, 0.00015),
        'fine':   (0.000045, 0.000095),
    }
    smin, smax = sizes[preset]
    fil = build_fillet(0.30*m_mod)
    print('fillet', {k: (v if not isinstance(v, np.ndarray) else v.tolist()) for k,v in fil.items()}, flush=True)
    r_f = fil['r_f']
    center_L = fil['center']
    r_t = fil['r_tangent']
    a_cL = fil['angle_center']   # root tangency angle (relative to tooth center)
    def rot(pt, ang):
        c, s = math.cos(ang), math.sin(ang)
        return (pt[0]*c - pt[1]*s, pt[0]*s + pt[1]*c)
    # mirror for right fillet: reflect y -> -y for left flank/fillet
    center_R = np.array([center_L[0], -center_L[1]])
    tang_L = np.array([fil['tangent'][0], fil['tangent'][1]])
    tang_R = np.array([tang_L[0], -tang_L[1]])
    a_cR = -a_cL
    def arc_points(c, p0, p1, n=8):
        a0 = math.atan2(p0[1]-c[1], p0[0]-c[0])
        a1 = math.atan2(p1[1]-c[1], p1[0]-c[0])
        da = a1 - a0
        while da > math.pi: da -= 2*math.pi
        while da < -math.pi: da += 2*math.pi
        pts = []
        for i in range(1, n+1):
            a = a0 + da * i / n
            pts.append((c[0] + r_f*math.cos(a), c[1] + r_f*math.sin(a)))
        return pts
    centers = [-tp, 0.0, tp]
    ang_start, ang_end = -1.5*tp, 1.5*tp
    r_inner = 8.0
    pts = []
    def add(pt):
        if not pts or math.hypot(pt[0]-pts[-1][0], pt[1]-pts[-1][1]) > 1e-7:
            pts.append(pt)
    # root arc from sector start to first tooth left fillet root tangent
    a_first_left = centers[0] + a_cL
    n_arc = 10
    for i in range(n_arc+1):
        a = ang_start + (a_first_left - ang_start)*i/n_arc
        add((rf*math.cos(a), rf*math.sin(a)))
    for ci, c in enumerate(centers):
        # left fillet arc: root tangent point -> flank tangent point
        root_pt = (rf*math.cos(c+a_cL), rf*math.sin(c+a_cL))
        root_pt_L = (rf*math.cos(a_cL), rf*math.sin(a_cL))
        cL = np.array([center_L[0]*math.cos(c)-center_L[1]*math.sin(c), center_L[0]*math.sin(c)+center_L[1]*math.cos(c)])
        # rotate tangents
        tL = np.array(rot(tang_L, c))
        rpL = np.array(rot(root_pt_L, c))
        for p in arc_points(cL, rpL, tL, 10):
            add(p)
        # left flank from r_t to ra
        nr = 18
        for i in range(nr+1):
            r = r_t + (ra-r_t)*i/nr
            a = c - half(r)
            add((r*math.cos(a), r*math.sin(a)))
        # tip arc
        a_lo, a_hi = c - half(ra), c + half(ra)
        for i in range(1, 5):
            a = a_lo + (a_hi-a_lo)*i/4.0
            add((ra*math.cos(a), ra*math.sin(a)))
        # right flank from ra down to r_t
        for i in range(nr+1):
            r = ra - (ra-r_t)*i/nr
            a = c + half(r)
            add((r*math.cos(a), r*math.sin(a)))
        # right fillet arc: flank tangent -> root tangent
        cR = np.array([center_R[0]*math.cos(c)-center_R[1]*math.sin(c), center_R[0]*math.sin(c)+center_R[1]*math.cos(c)])
        tR = np.array(rot(tang_R, c))
        rpR = np.array(rot((rf*math.cos(a_cR), rf*math.sin(a_cR)), c))
        for p in arc_points(cR, tR, rpR, 10):
            add(p)
        # root arc to next tooth or sector end
        a0 = c + a_cR
        if ci < len(centers)-1:
            a1 = centers[ci+1] + a_cL
        else:
            a1 = ang_end
        nloc = max(2, int(abs(a1-a0)/math.radians(1.0)))
        for i in range(1, nloc+1):
            a = a0 + (a1-a0)*i/nloc
            add((rf*math.cos(a), rf*math.sin(a)))
    # inner boundary
    for i in range(1, 13):
        a = ang_end + (ang_start-ang_end)*i/12.0
        add((r_inner*math.cos(a), r_inner*math.sin(a)))
    # scale to meters
    pts_m = [(x*1e-3, y*1e-3) for (x,y) in pts]
    out = os.path.join(MESH_DIR, f'gear_fillet_{preset}.msh')
    gmsh.initialize()
    gmsh.option.setNumber("General.Verbosity", 1)
    gmsh.option.setNumber("General.NumThreads", 8)
    gmsh.model.add("gear_fillet")
    tags = [gmsh.model.geo.addPoint(x, y, 0.0, 0.0) for (x,y) in pts_m]
    n = len(tags)
    lines = [gmsh.model.geo.addLine(tags[i], tags[(i+1)%n]) for i in range(n)]
    loop = gmsh.model.geo.addCurveLoop(lines)
    surf = gmsh.model.geo.addPlaneSurface([loop])
    gmsh.model.geo.synchronize()
    gmsh.model.addPhysicalGroup(2, [surf], 1, name="gear_solid")
    gmsh.option.setNumber("Mesh.MeshSizeMin", smin)
    gmsh.option.setNumber("Mesh.MeshSizeMax", smax)
    gmsh.option.setNumber("Mesh.MeshSizeFromCurvature", 10)
    gmsh.option.setNumber("Mesh.ElementOrder", 1)
    gmsh.option.setNumber("Mesh.MshFileVersion", 4.1)
    gmsh.option.setNumber("Mesh.Binary", 0)
    gmsh.option.setNumber("Mesh.Algorithm", 6)
    gmsh.model.mesh.generate(2)
    gmsh.write(out)
    n_nodes = len(gmsh.model.mesh.getNodes()[0])
    et, etags, conns = gmsh.model.mesh.getElements(2)
    ntris = sum(len(c)//3 for typ, c in zip(et, conns) if typ == 2)
    gmsh.finalize()
    meta = {'preset': preset, 'mesh': out, 'nodes': int(n_nodes), 'tris': int(ntris),
            'smin_m': smin, 'smax_m': smax, 'r_fillet_mm': 0.30*m_mod,
            'fillet_center_angle_deg': math.degrees(a_cL), 'fillet_tangent_radius_mm': r_t,
            'fillet_fit_error_mm': fil['err']}
    json.dump(meta, open(os.path.join(MESH_DIR, f'gear_fillet_{preset}.json'), 'w'), indent=2)
    print('wrote', out, 'nodes', n_nodes, 'tris', ntris, 'fit_err_mm', fil['err'], flush=True)
