import gmsh, os, math, json, sys

REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
MESH_DIR = os.path.join(REPO, "analysis", "meshes")
os.makedirs(MESH_DIR, exist_ok=True)
STEP = {
    "v1": os.path.join(REPO, "exports/qdd_v1_baseline/qdd_v1_baseline_assembly.step"),
    "v2": os.path.join(REPO, "exports/qdd_v2_high_cooling_light/qdd_v2_high_cooling_light_assembly.step"),
}
# volume mm^3 from audit
VOL = {
    "stator_housing": {"v1": 61625.65531318442, "v2": 65579.72920455213},
    "stator_core": {"v1": 30773.267961386322, "v2": 30773.26796138631},
    "carrier_output": {"v1": 29019.433386069977, "v2": 27834.590536340846},
    "planet_pin": {"v1": 628.3185307179588, "v2": 628.3185307179588},
    "encoder_cap": {"v1": 24544.320924700973, "v2": 24544.320924700973},
    "bearing_retainer_ring": {"v1": 6810.910041129598, "v2": 6810.910041129598},
}

def init_import(step_path):
    gmsh.initialize()
    gmsh.option.setNumber("General.Verbosity", 1)
    gmsh.option.setNumber("General.NumThreads", 8)
    gmsh.option.setString("Geometry.OCCTargetUnit", "M")
    gmsh.model.occ.importShapes(step_path)
    gmsh.model.occ.synchronize()
    return gmsh.model.getEntities(3)

def find_volume(vols, target_mm3):
    target = target_mm3 * 1e-9
    best = min(vols, key=lambda e: abs(gmsh.model.occ.getMass(e[0], e[1]) - target))
    return best[1]

def set_mesh(sz_min, sz_max, curv=12):
    gmsh.option.setNumber("Mesh.MeshSizeMin", sz_min)
    gmsh.option.setNumber("Mesh.MeshSizeMax", sz_max)
    gmsh.option.setNumber("Mesh.MeshSizeFromCurvature", curv)
    gmsh.option.setNumber("Mesh.MeshSizeExtendFromBoundary", 1)
    gmsh.option.setNumber("Mesh.ElementOrder", 2)
    gmsh.option.setNumber("Mesh.SecondOrderIncomplete", 1)
    gmsh.option.setNumber("Mesh.HighOrderOptimize", 0)
    gmsh.option.setNumber("Mesh.Optimize", 1)
    gmsh.option.setNumber("Mesh.MshFileVersion", 4.1)
    gmsh.option.setNumber("Mesh.Binary", 0)

def mesh_single(step_path, vol_mm3, out_msh, vol_name, sz_min, sz_max, curv=12, elem_dim=3):
    vols = init_import(step_path)
    keep = find_volume(vols, vol_mm3)
    remove = [v for v in vols if v[1] != keep]
    if remove:
        gmsh.model.occ.remove(remove, recursive=True)
        gmsh.model.occ.synchronize()
    gmsh.model.addPhysicalGroup(3, [keep], 1, name=vol_name)
    surfs = [s[1] for s in gmsh.model.getEntities(2)]
    if surfs:
        gmsh.model.addPhysicalGroup(2, surfs, 10, name="boundary_faces")
    set_mesh(sz_min, sz_max, curv)
    gmsh.model.mesh.generate(elem_dim)
    gmsh.write(out_msh)
    n_nodes = len(gmsh.model.mesh.getNodes()[0])
    et, etags, conns = gmsh.model.mesh.getElements(3)
    ntet = sum(len(conn)//10 for etp, conn in zip(et, conns) if etp == 11)
    print(os.path.basename(out_msh), "nodes", n_nodes, "tet10", ntet, flush=True)
    gmsh.finalize()

def mesh_thermal(step_path, out_msh, sz_min, sz_max, curv=12):
    vols = init_import(step_path)
    th = find_volume(vols, VOL["stator_housing"]["v1"] if "v1_baseline" in step_path else VOL["stator_housing"]["v2"])
    tc = find_volume(vols, VOL["stator_core"]["v1"])
    remove = [v for v in vols if v[1] not in (th, tc)]
    gmsh.model.occ.remove(remove, recursive=True)
    gmsh.model.occ.synchronize()
    # fragment to create conformal shared interface
    out = gmsh.model.occ.fragment([(3, th)], [(3, tc)])
    gmsh.model.occ.synchronize()
    new_vols = gmsh.model.getEntities(3)
    # identify by volume
    mh, mc = None, None
    for d,t in new_vols:
        m = gmsh.model.occ.getMass(d,t)
        if abs(m * 1e9 - VOL["stator_core"]["v1"]) / VOL["stator_core"]["v1"] < 0.01:
            mc = t
        else:
            mh = t
    if mh is None or mc is None:
        raise RuntimeError(f"fragment identify failed {[(t, gmsh.model.occ.getMass(3,t)) for _,t in new_vols]}")
    gmsh.model.addPhysicalGroup(3, [mh], 1, name="housing")
    gmsh.model.addPhysicalGroup(3, [mc], 2, name="core")
    surfs = [s[1] for s in gmsh.model.getEntities(2)]
    gmsh.model.addPhysicalGroup(2, surfs, 10, name="boundary_faces")
    set_mesh(sz_min, sz_max, curv)
    gmsh.model.mesh.generate(3)
    gmsh.write(out_msh)
    n_nodes = len(gmsh.model.mesh.getNodes()[0])
    et, etags, conns = gmsh.model.mesh.getElements(3)
    ntet = sum(len(conn)//10 for etp, conn in zip(et, conns) if etp == 11)
    print(os.path.basename(out_msh), "nodes", n_nodes, "tet10", ntet, "hv", mh, "cv", mc, flush=True)
    gmsh.finalize()

def export_stl(step_path, names, out_path, curv=20):
    vols = init_import(step_path)
    variant = "v1" if "v1_baseline" in step_path else "v2"
    keep = []
    for name in names:
        keep.append(find_volume(vols, VOL[name][variant]))
    remove = [v for v in vols if v[1] not in keep]
    gmsh.model.occ.remove(remove, recursive=True)
    gmsh.model.occ.synchronize()
    gmsh.option.setNumber("Mesh.MeshSizeFromCurvature", curv)
    gmsh.option.setNumber("Mesh.MeshSizeMin", 0.0004)
    gmsh.option.setNumber("Mesh.MeshSizeMax", 0.004)
    gmsh.model.mesh.generate(2)
    gmsh.write(out_path)
    print("STL", os.path.basename(out_path), flush=True)
    gmsh.finalize()


def mesh_housing_ring(step_path, out_msh, sz_min, sz_max, curv=3):
    vols = init_import(step_path)
    variant = "v1" if "v1_baseline" in step_path else "v2"
    th = find_volume(vols, VOL["stator_housing"][variant])
    tb = find_volume(vols, 11294.088421508382)
    remove = [v for v in vols if v[1] not in (th, tb)]
    gmsh.model.occ.remove(remove, recursive=True)
    gmsh.model.occ.synchronize()
    gmsh.model.occ.fragment([(3, th)], [(3, tb)])
    gmsh.model.occ.synchronize()
    mh, mb = None, None
    for d, t in gmsh.model.getEntities(3):
        m = gmsh.model.occ.getMass(d, t) * 1e9
        if abs(m - 11294.088) / 11294.088 < 0.02:
            mb = t
        else:
            mh = t
    if mh is None or mb is None:
        raise RuntimeError("housing/bearing fragment identify failed")
    gmsh.model.addPhysicalGroup(3, [mh], 1, name="housing")
    gmsh.model.addPhysicalGroup(3, [mb], 2, name="bearing_ring")
    surfs = [s[1] for s in gmsh.model.getEntities(2)]
    gmsh.model.addPhysicalGroup(2, surfs, 10, name="boundary_faces")
    set_mesh(sz_min, sz_max, curv)
    gmsh.model.mesh.generate(3)
    gmsh.write(out_msh)
    n_nodes = len(gmsh.model.mesh.getNodes()[0])
    et, etags, conns = gmsh.model.mesh.getElements(3)
    ntet = sum(len(conn)//10 for etp, conn in zip(et, conns) if etp == 11)
    print(os.path.basename(out_msh), "nodes", n_nodes, "tet10", ntet, "housing", mh, "ring", mb, flush=True)
    gmsh.finalize()

if __name__ == "__main__":
    only = sys.argv[1] if len(sys.argv) > 1 else "all"
    if only in ("all", "stl"):
        for v in ("v1","v2"):
            export_stl(STEP[v], ["stator_housing"], os.path.join(MESH_DIR, f"{v}_housing.stl"))
            export_stl(STEP[v], ["encoder_cap"], os.path.join(MESH_DIR, f"{v}_encoder_cap.stl"))
            export_stl(STEP[v], ["carrier_output"], os.path.join(MESH_DIR, f"{v}_carrier_output.stl"))
            export_stl(STEP[v], ["bearing_retainer_ring"], os.path.join(MESH_DIR, f"{v}_retainer.stl"))
    if only in ("all", "thermal"):
        for v in ("v1","v2"):
            mesh_thermal(STEP[v], os.path.join(MESH_DIR, f"{v}_thermal.msh"), 0.0018, 0.0065, 4)
    if only in ("all", "housing"):
        for v in ("v1","v2"):
            mesh_single(STEP[v], VOL["stator_housing"][v], os.path.join(MESH_DIR, f"{v}_housing.msh"), "stator_housing", 0.0020, 0.0095, 3)
    if only in ("all", "carrier"):
        for v in ("v1","v2"):
            mesh_single(STEP[v], VOL["carrier_output"][v], os.path.join(MESH_DIR, f"{v}_carrier.msh"), "carrier_output", 0.0004, 0.0022, 12)
    if only in ("all", "pin"):
        for v in ("v1","v2"):
            mesh_single(STEP[v], VOL["planet_pin"][v], os.path.join(MESH_DIR, f"{v}_pin.msh"), "planet_pin", 0.0004, 0.0015, 12)
