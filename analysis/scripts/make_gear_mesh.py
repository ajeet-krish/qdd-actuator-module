import gmsh, math, os
REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
MESH = os.path.join(REPO, "analysis", "meshes", "gear_tooth_sector.msh")
def fmt(x): return float(f"{x:.9f}")
m, z = 1.25, 18
rp = m*z/2.0
ra = rp + m
rf = rp - 1.25*m
rb = rp*math.cos(math.radians(20.0))
phi = math.radians(20.0)
invp = math.tan(phi) - phi
tp = 2*math.pi/z
s = math.pi*m/2.0 - 0.075
hp = s/(2*rp)
thb = hp + invp
def half(r):
    if r <= rb + 1e-12: return thb
    ar = math.acos(max(-1.0, min(1.0, rb/r)))
    return hp + invp - (math.tan(ar) - ar)
centers = [-tp, 0.0, tp]
ang_start, ang_end = -1.5*tp, 1.5*tp
r_inner = 8.0
# Build polygon points CCW: outer profile from -30 deg to +30 deg then inner
pts = []
# root arc start at -30 deg
n_arc = 8
for i in range(n_arc+1):
    a = ang_start + (centers[0] - half(rf) - ang_start) * i/n_arc
    pts.append((rf*math.cos(a), rf*math.sin(a)))
for ci, c in enumerate(centers):
    nr = 14
    # negative-angle flank out from root to tip
    for i in range(nr+1):
        r = rf + (ra-rf)*i/nr
        a = c - half(r)
        pts.append((r*math.cos(a), r*math.sin(a)))
    # tip arc from negative to positive flank
    a_lo, a_hi = c - half(ra), c + half(ra)
    for i in range(1, 4):
        a = a_lo + (a_hi - a_lo)*i/4.0
        pts.append((ra*math.cos(a), ra*math.sin(a)))
    # positive-angle flank back to root
    for i in range(nr+1):
        r = ra - (ra-rf)*i/nr
        a = c + half(r)
        pts.append((r*math.cos(a), r*math.sin(a)))
    # root arc to next tooth or sector end
    a0 = c + half(rf)
    if ci < len(centers)-1:
        a1 = centers[ci+1] - half(rf)
    else:
        a1 = ang_end
    n_arc_local = max(2, int(abs(a1-a0)/math.radians(1.0)))
    for i in range(1, n_arc_local+1):
        a = a0 + (a1-a0)*i/n_arc_local
        pts.append((rf*math.cos(a), rf*math.sin(a)))
# inner boundary
for i in range(1, 13):
    a = ang_end + (ang_start - ang_end) * i/12.0
    pts.append((r_inner*math.cos(a), r_inner*math.sin(a)))
# remove duplicates
clean=[]
for p in pts:
    if not clean or math.hypot(p[0]-clean[-1][0], p[1]-clean[-1][1]) > 1e-7:
        clean.append(p)
pts=[(x*1e-3, y*1e-3) for (x,y) in clean]
print('points', len(pts), flush=True)
gmsh.initialize()
gmsh.option.setNumber("General.Verbosity", 1)
gmsh.model.add("gear_tooth")
tags=[]
for (x,y) in pts:
    tags.append(gmsh.model.geo.addPoint(x, y, 0.0, 0.0))
# use characteristic length via mesh fields instead
lines=[]
n=len(tags)
for i in range(n):
    lines.append(gmsh.model.geo.addLine(tags[i], tags[(i+1)%n]))
loop=gmsh.model.geo.addCurveLoop(lines)
surf=gmsh.model.geo.addPlaneSurface([loop])
gmsh.model.geo.synchronize()
gmsh.model.addPhysicalGroup(2, [surf], 1, name="gear_solid")
# Mesh sizing: fine near tooth (r between 9 and 13), coarser inner
gmsh.option.setNumber("Mesh.MeshSizeMin", 0.00009)
gmsh.option.setNumber("Mesh.MeshSizeMax", 0.00016)
gmsh.option.setNumber("Mesh.MeshSizeFromCurvature", 8)
gmsh.option.setNumber("Mesh.ElementOrder", 1)
gmsh.option.setNumber("Mesh.MshFileVersion", 4.1)
gmsh.option.setNumber("Mesh.Binary", 0)
gmsh.option.setNumber("Mesh.Algorithm", 6)
gmsh.model.mesh.generate(2)
gmsh.write(MESH)
nodes = len(gmsh.model.mesh.getNodes()[0])
print('mesh written', MESH, 'nodes', nodes)
gmsh.finalize()
