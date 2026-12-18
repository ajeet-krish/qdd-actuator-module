import gmsh, sys, json, os
repo = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
for name, path in [("v1", "exports/qdd_v1_baseline/qdd_v1_baseline_assembly.step"), ("v2", "exports/qdd_v2_high_cooling_light/qdd_v2_high_cooling_light_assembly.step")]:
    gmsh.initialize()
    gmsh.option.setNumber("General.Verbosity", 0)
    gmsh.model.occ.importShapes(os.path.join(repo, path))
    gmsh.model.occ.synchronize()
    vols = gmsh.model.getEntities(3)
    print(name, len(vols))
    for d,t in vols:
        mass = gmsh.model.occ.getMass(d,t)
        xmin,ymin,zmin,xmax,ymax,zmax = gmsh.model.getBoundingBox(d,t)
        print(f"{t:2d} vol={mass:12.3f} bbox=[{xmin:.2f},{xmax:.2f}] [{ymin:.2f},{ymax:.2f}] [{zmin:.2f},{zmax:.2f}]")
    gmsh.finalize()
