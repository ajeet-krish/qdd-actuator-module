import json, math, os, sys

OUT = os.path.join(os.path.dirname(__file__))


def fmt(x):
    return float(f"{x:.9f}")


def add(cmds, cmd, **params):
    cmds.append({"command": cmd, "params": params})


def ring_extrude(
    cmds,
    sketch_name,
    z0,
    z1,
    od,
    inner_d,
    op,
    body_name=None,
    target=None,
    name=None,
    cx=0.0,
    cy=0.0,
):
    add(cmds, "sketch.create", plane="XY", offset=f"{fmt(z0)} mm", name=sketch_name)
    add(
        cmds,
        "sketch.circle.center",
        center=[fmt(cx), fmt(cy)],
        radius=f"{fmt(od / 2)} mm",
    )
    add(
        cmds,
        "sketch.circle.center",
        center=[fmt(cx), fmt(cy)],
        radius=f"{fmt(inner_d / 2)} mm",
    )
    add(cmds, "sketch.finish")
    p = {"distance": f"{fmt(z1 - z0)} mm", "operation": op, "name": name}
    if body_name is not None:
        p["body_name"] = body_name
    if target is not None:
        p["targets"] = [target]
    add(cmds, "solid.extrude", **p)


def revolve_profile(cmds, sketch_name, pts_rz, body_name, feature_name):
    add(cmds, "sketch.create", plane="XZ", name=sketch_name)
    add(cmds, "sketch.line", points=[[fmt(r), fmt(-z)] for r, z in pts_rz], closed=True)
    add(cmds, "sketch.finish")
    add(
        cmds,
        "solid.revolve",
        axis="Z",
        angle="360 deg",
        operation="new",
        body_name=body_name,
        name=feature_name,
    )


def external_space_profile(m=1.25, z=18, rp=11.25, ra=12.5, rf=9.6875):
    phi = math.radians(20.0)
    invp = math.tan(phi) - phi
    rb = rp * math.cos(phi)
    tp = 2.0 * math.pi / z
    s = math.pi * m / 2.0 - 0.075
    hp = s / (2.0 * rp)
    thb = hp + invp

    def half(r):
        if r <= rb + 1e-12:
            return thb
        ar = math.acos(max(-1.0, min(1.0, rb / r)))
        return hp + invp - (math.tan(ar) - ar)

    def gap(r):
        return tp / 2.0 - half(r)

    def p(r, a):
        return [r * math.cos(a), r * math.sin(a)]

    pts = []

    def loc_add(pt):
        if pts:
            q = pts[-1]
            if math.hypot(pt[0] - q[0], pt[1] - q[1]) < 1e-9:
                return
        pts.append(pt)

    g_rf = gap(rf)
    g_tip = gap(ra)
    for i in range(9):
        a = -g_rf + (2.0 * g_rf) * i / 8.0
        loc_add(p(rf, a))
    rs = [rf, rb]
    for i in range(1, 17):
        rs.append(rb + (ra - rb) * i / 16.0)
    for r in rs:
        loc_add(p(r, +gap(r)))
    rcut = ra + 0.8
    loc_add(p(rcut, +g_tip))
    for i in range(9):
        a = g_tip + (-2.0 * g_tip) * i / 8.0
        loc_add(p(rcut, a))
    loc_add(p(ra, -g_tip))
    for r in reversed(rs):
        loc_add(p(r, -gap(r)))
    if math.hypot(pts[0][0] - pts[-1][0], pts[0][1] - pts[-1][1]) < 1e-8:
        pts.pop()
    return pts


def internal_space_profile(m=1.25, z=54, rp=33.75, rt=32.5, rr=35.3125):
    phi = math.radians(20.0)
    invp = math.tan(phi) - phi
    rb = rp * math.cos(phi)
    tp = 2.0 * math.pi / z
    s = math.pi * m / 2.0 - 0.075
    e = math.pi * m - s
    hs_p = e / (2.0 * rp)
    r_in = rt - 0.5

    def hs(r):
        ar = math.acos(max(-1.0, min(1.0, rb / r)))
        return hs_p + invp - (math.tan(ar) - ar)

    def p(r, a):
        return [r * math.cos(a), r * math.sin(a)]

    pts = []

    def loc_add(pt):
        if pts:
            q = pts[-1]
            if math.hypot(pt[0] - q[0], pt[1] - q[1]) < 1e-9:
                return
        pts.append(pt)

    h_tip = hs(rt)
    h_root = hs(rr)
    for i in range(7):
        a = -h_tip + (2.0 * h_tip) * i / 6.0
        loc_add(p(r_in, a))
    loc_add(p(rt, +h_tip))
    rs = [rt] + [rt + (rr - rt) * i / 16.0 for i in range(1, 17)]
    for r in rs:
        loc_add(p(r, +hs(r)))
    for i in range(7):
        a = h_root + (-2.0 * h_root) * i / 6.0
        loc_add(p(rr, a))
    for r in reversed(rs[:-1]):
        loc_add(p(r, -hs(r)))
    loc_add(p(rt, -h_tip))
    loc_add(p(r_in, -h_tip))
    if math.hypot(pts[0][0] - pts[-1][0], pts[0][1] - pts[-1][1]) < 1e-8:
        pts.pop()
    return pts


def rot(pts, ang):
    c, s = math.cos(ang), math.sin(ang)
    return [[fmt(x * c - y * s), fmt(x * s + y * c)] for x, y in pts]


def trans(pts, dx, dy):
    return [[fmt(x + dx), fmt(y + dy)] for x, y in pts]


def pocket_profile_points():
    deg = math.pi / 180.0
    alpha = 18.0 * deg
    gam = 60.0 * deg
    R0, R1, r = 12.0, 21.0, 2.5
    rho_in = R0 + r
    rho_out = R1 - r
    d_out = math.asin(r / rho_out)
    d_in = math.asin(r / rho_in)
    th_out = alpha - d_out
    th_in = alpha - d_in
    s_out = math.sqrt(rho_out * rho_out - r * r)
    s_in = math.sqrt(rho_in * rho_in - r * r)

    def pol(rho, a):
        return [rho * math.cos(a), rho * math.sin(a)]

    def rot_g(p):
        c, s = math.cos(gam), math.sin(gam)
        return [p[0] * c - p[1] * s, p[0] * s + p[1] * c]

    pts = []

    def loc_add(p):
        rp = rot_g(p)
        if pts:
            q = pts[-1]
            if math.hypot(rp[0] - q[0], rp[1] - q[1]) < 1e-7:
                return
        pts.append(rp)

    def arc_r(radius, a0, a1, n=12):
        for i in range(n + 1):
            loc_add(pol(radius, a0 + (a1 - a0) * i / n))

    def arc_c(c, a0, a1, n=8):
        for i in range(n + 1):
            a = a0 + (a1 - a0) * i / n
            loc_add([c[0] + r * math.cos(a), c[1] + r * math.sin(a)])

    arc_r(R1, -th_out, th_out, 12)
    c_op = pol(rho_out, th_out)
    arc_c(c_op, th_out, alpha + math.pi / 2.0, 6)
    loc_add(pol(s_out, alpha))
    loc_add(pol(s_in, alpha))
    c_ip = pol(rho_in, th_in)
    arc_c(c_ip, alpha + math.pi / 2.0, th_in + math.pi, 6)
    for i in range(13):
        a = th_in + (-2.0 * th_in) * i / 12.0
        loc_add(pol(R0, a))
    c_in = pol(rho_in, -th_in)
    arc_c(c_in, math.pi - th_in, 2.0 * math.pi - alpha - math.pi / 2.0, 6)
    loc_add(pol(s_in, -alpha))
    loc_add(pol(s_out, -alpha))
    c_on = pol(rho_out, -th_out)
    arc_c(c_on, 2.0 * math.pi - alpha - math.pi / 2.0, 2.0 * math.pi - th_out, 6)
    if math.hypot(pts[0][0] - pts[-1][0], pts[0][1] - pts[-1][1]) < 1e-7:
        pts.pop()
    return [[fmt(x), fmt(y)] for x, y in pts]


def build_variant(tag, fin_height, fin_count, fin_thickness, carrier_pocket_depth):
    cmds = []

    # ---------- parameters ----------
    params = [
        ("hollow_bore_d", "14 mm"),
        ("barrel_od", "84 mm"),
        ("fin_height", f"{fin_height} mm"),
        ("fin_count", f"{fin_count}", "unitless"),
        ("fin_thickness", f"{fin_thickness} mm"),
        ("mount_bcd", "106 mm"),
        ("mount_lug_od", "118 mm"),
        ("mount_bolt_d", "4.5 mm"),
        ("stator_od", "76 mm"),
        ("stator_id", "54 mm"),
        ("rotor_od", "52.4 mm"),
        ("gear_module", "1.25 mm"),
        ("z_sun", "18", "unitless"),
        ("z_planet", "18", "unitless"),
        ("z_ring", "54", "unitless"),
        ("gear_face_w", "7 mm"),
        ("planet_pin_d", "8 mm"),
        ("bearing_od", "74 mm"),
        ("bearing_id", "58 mm"),
        ("bearing_w", "7 mm"),
        ("output_bcd", "50 mm"),
        ("output_bolt_d", "4.2 mm"),
        ("carrier_pocket_depth", f"{carrier_pocket_depth} mm"),
        ("gear_pitch_d_sun", "gear_module * z_sun"),
        ("gear_tip_d_sun", "gear_pitch_d_sun + 2 * gear_module"),
        ("gear_root_d_sun", "gear_pitch_d_sun - 2.5 * gear_module"),
        ("planet_pitch_d", "gear_module * z_planet"),
        ("planet_tip_d", "planet_pitch_d + 2 * gear_module"),
        ("planet_root_d", "planet_pitch_d - 2.5 * gear_module"),
        ("ring_pitch_d", "gear_module * z_ring"),
        ("ring_tip_d", "ring_pitch_d - 2 * gear_module"),
        ("ring_root_d", "ring_pitch_d + 2.5 * gear_module"),
        ("planet_orbit_r", "gear_module * (z_sun + z_planet) / 2"),
        ("planet_count", "3", "unitless"),
        ("gear_backlash", "0.15 mm"),
        ("gear_tooth_thin", "gear_backlash / 2"),
        ("barrel_z0", "5 mm"),
        ("barrel_z1", "37 mm"),
        ("fin_zone_z0", "8.7 mm"),
        ("fin_zone_z1", "21 mm"),
        ("fin_od", "barrel_od + 2 * fin_height"),
        ("fin_gap", f"{(21.0 - 8.7 - fin_count * fin_thickness) / (fin_count - 1)} mm"),
        (
            "fin_pitch",
            f"{fin_thickness + (21.0 - 8.7 - fin_count * fin_thickness) / (fin_count - 1)} mm",
        ),
        ("lug_z0", "22 mm"),
        ("lug_z1", "32 mm"),
        ("lug_width", "12 mm"),
        ("lug_tip_r", "6 mm"),
        ("stator_z0", "6 mm"),
        ("stator_z1", "20 mm"),
        ("rotor_web_z0", "6.5 mm"),
        ("rotor_web_z1", "9.5 mm"),
        ("rotor_sleeve_z0", "9.5 mm"),
        ("rotor_sleeve_z1", "20 mm"),
        ("rear_journal_z0", "2.2 mm"),
        ("rear_journal_z1", "6.5 mm"),
        ("front_journal_z0", "28.5 mm"),
        ("front_journal_z1", "33.3 mm"),
        ("rotor_bearing_id", "18 mm"),
        ("rotor_bearing_od", "28 mm"),
        ("rotor_bearing_w", "4 mm"),
        ("rear_bearing_z0", "2 mm"),
        ("rear_bearing_z1", "6 mm"),
        ("front_bearing_z0", "29.5 mm"),
        ("front_bearing_z1", "33.5 mm"),
        ("carrier_bearing_cbore_d", "28 mm"),
        ("carrier_bearing_cbore_depth", "4 mm"),
        ("rear_flange_od", "88 mm"),
        ("rear_flange_z0", "5 mm"),
        ("rear_flange_z1", "8 mm"),
        ("rear_bolt_bcd", "82 mm"),
        ("rear_bolt_d", "2.5 mm"),
        ("rear_bolt_depth", "3 mm"),
        ("encoder_cap_od", "88 mm"),
        ("encoder_cap_boss_od", "32 mm"),
        ("encoder_cap_seat_d", "28 mm"),
        ("rotor_sleeve_id", "44 mm"),
        ("shaft_od", "18 mm"),
        ("stator_slot_w", "2 mm"),
        ("stator_slot_depth", "2 mm"),
        ("stator_slot_count", "12", "unitless"),
        ("ring_zone_z0", "21 mm"),
        ("ring_zone_z1", "29 mm"),
        ("relief_z1", "30 mm"),
        ("bearing_z0", "30 mm"),
        ("bearing_z1", "37 mm"),
        ("relief_id", "71 mm"),
        ("front_bolt_bcd", "79 mm"),
        ("front_bolt_d", "3 mm"),
        ("front_bolt_depth", "6 mm"),
        ("retainer_z0", "37 mm"),
        ("retainer_z1", "40 mm"),
        ("retainer_id", "64 mm"),
        ("cap_z0", "0 mm"),
        ("cap_z1", "5 mm"),
        ("cap_pocket_z0", "2.5 mm"),
        ("cap_pocket_id", "32 mm"),
        ("cap_pocket_od", "54 mm"),
        ("cap_bolt_d", "2.8 mm"),
        ("output_flange_z0", "37 mm"),
        ("output_flange_z1", "42 mm"),
        ("output_flange_od", "62 mm"),
        ("output_bolt_depth", "7 mm"),
        ("carrier_hub_z0", "29.5 mm"),
        ("carrier_hub_z1", "37 mm"),
        ("fin_root_r", "0.6 mm"),
        ("lug_root_r", "1.5 mm"),
        ("pocket_corner_r", "2.5 mm"),
        ("outer_chamfer", "0.6 mm"),
    ]
    for item in params:
        if len(item) == 3:
            add(cmds, "parameters.add", name=item[0], expression=item[1], unit=item[2])
        else:
            add(cmds, "parameters.add", name=item[0], expression=item[1])

    # ---------- Batch 1 base bodies ----------
    # stator_housing base with rear flange ring and stepped bores
    revolve_profile(
        cmds,
        "HousingProfile",
        [
            (44, 5),
            (44, 8),
            (42, 8),
            (42, 37),
            (37, 37),
            (37, 30),
            (35.5, 30),
            (35.5, 29),
            (32.5, 29),
            (32.5, 21),
            (38, 21),
            (38, 5),
        ],
        "stator_housing",
        "HousingBase",
    )

    # stator core
    ring_extrude(
        cmds,
        "StatorCoreSketch",
        6,
        20,
        76,
        54,
        "new",
        body_name="stator_core",
        name="StatorCore",
    )

    # rotor_sun_shaft sections
    ring_extrude(
        cmds,
        "RotorRearJournalSketch",
        2.2,
        6.5,
        18,
        14,
        "new",
        body_name="rotor_sun_shaft",
        name="RotorRearJournal",
    )
    ring_extrude(
        cmds,
        "RotorWebSketch",
        6.5,
        9.5,
        52.4,
        14,
        "join",
        target="rotor_sun_shaft",
        name="RotorWeb",
    )
    ring_extrude(
        cmds,
        "RotorSleeveSketch",
        9.5,
        20.0,
        52.4,
        44.0,
        "join",
        target="rotor_sun_shaft",
        name="RotorSleeve",
    )
    ring_extrude(
        cmds,
        "RotorShaftSketch",
        9.5,
        21.5,
        18.0,
        14.0,
        "join",
        target="rotor_sun_shaft",
        name="RotorShaft",
    )
    ring_extrude(
        cmds,
        "SunBlankSketch",
        21.5,
        28.5,
        25.0,
        14.0,
        "join",
        target="rotor_sun_shaft",
        name="SunBlank",
    )
    ring_extrude(
        cmds,
        "RotorFrontJournalSketch",
        28.5,
        33.3,
        18.0,
        14.0,
        "join",
        target="rotor_sun_shaft",
        name="RotorFrontJournal",
    )

    # planets and pins
    centers = [(22.5, 0.0), (-11.25, 19.48557158514987), (-11.25, -19.48557158514987)]
    for i, (cx, cy) in enumerate(centers, 1):
        ring_extrude(
            cmds,
            f"Planet{i}BlankSketch",
            21.5,
            28.5,
            25.0,
            8.0,
            "new",
            body_name=f"planet_{i}",
            name=f"Planet{i}Blank",
            cx=cx,
            cy=cy,
        )
    for i, (cx, cy) in enumerate(centers, 1):
        add(
            cmds,
            "solid.cylinder",
            radius="4 mm",
            height="12.5 mm",
            base=[fmt(cx), fmt(cy), "21.5 mm"],
            axis="Z",
            operation="new",
            body_name=f"planet_pin_{i}",
            name=f"PlanetPin{i}",
        )

    # carrier base
    revolve_profile(
        cmds,
        "CarrierProfile",
        [(7, 29.5), (29, 29.5), (29, 37), (31, 37), (31, 42), (7, 42)],
        "carrier_output",
        "CarrierBase",
    )

    # output bearing, retainer, encoder cap
    ring_extrude(
        cmds,
        "BearingSketch",
        30,
        37,
        74,
        58,
        "new",
        body_name="output_bearing",
        name="BearingEnvelope",
    )
    ring_extrude(
        cmds,
        "RetainerSketch",
        37,
        40,
        84,
        64,
        "new",
        body_name="bearing_retainer_ring",
        name="RetainerRingBase",
    )
    revolve_profile(
        cmds,
        "EncoderCapProfile",
        [
            (7, 0),
            (44, 0),
            (44, 5),
            (27, 5),
            (27, 2.5),
            (16, 2.5),
            (16, 6),
            (14, 6),
            (14, 2),
            (7, 2),
        ],
        "encoder_cap",
        "EncoderCapBase",
    )

    # rotor bearings
    ring_extrude(
        cmds,
        "RotorBearingRearSketch",
        2.0,
        6.0,
        28.0,
        18.0,
        "new",
        body_name="rotor_bearing_rear",
        name="RotorBearingRear",
    )
    ring_extrude(
        cmds,
        "RotorBearingFrontSketch",
        29.5,
        33.5,
        28.0,
        18.0,
        "new",
        body_name="rotor_bearing_front",
        name="RotorBearingFront",
    )

    # rotor web holes
    add(
        cmds,
        "solid.cylinder",
        radius="3.75 mm",
        height="4 mm",
        base=[15.5, 0, "6.0 mm"],
        axis="Z",
        operation="cut",
        targets=["rotor_sun_shaft"],
        name="RotorWebHole",
    )
    add(
        cmds,
        "solid.pattern.circular",
        features=["RotorWebHole"],
        axis="Z",
        count=6,
        name="RotorWebHoles",
    )

    # stator core slots
    add(cmds, "sketch.create", plane="XY", offset="6 mm", name="StatorSlotSketch")
    add(cmds, "sketch.line", points=[[26, -1], [29, -1], [29, 1], [26, 1]], closed=True)
    add(cmds, "sketch.finish")
    add(
        cmds,
        "solid.extrude",
        distance="14 mm",
        operation="cut",
        targets=["stator_core"],
        name="StatorSlot",
    )
    add(
        cmds,
        "solid.pattern.circular",
        features=["StatorSlot"],
        axis="Z",
        count=12,
        name="StatorSlots",
    )

    # fins
    fin_od = 84.0 + 2.0 * fin_height
    gap = (21.0 - 8.7 - fin_count * fin_thickness) / (fin_count - 1.0)
    pitch = fin_thickness + gap
    add(cmds, "sketch.create", plane="XY", offset="8.7 mm", name="FinSketch")
    add(cmds, "sketch.circle.center", center=[0, 0], radius=f"{fmt(fin_od / 2)} mm")
    add(cmds, "sketch.circle.center", center=[0, 0], radius="41.9 mm")
    add(cmds, "sketch.finish")
    add(
        cmds,
        "solid.extrude",
        distance=f"{fin_thickness} mm",
        operation="new",
        body_name="Fin",
        name="FinBase",
    )
    add(
        cmds,
        "solid.pattern.rectangular",
        bodies=["Fin"],
        dir1=[0, 0, 1],
        count1=fin_count,
        spacing1=f"{pitch:.9f} mm",
        name="FinPattern",
    )
    fin_tools = ["Fin"] + [f"Fin ({i})" for i in range(2, fin_count + 1)]
    add(
        cmds,
        "solid.combine",
        target="stator_housing",
        tools=fin_tools,
        operation="join",
        name="FinsJoin",
    )

    # lugs
    a = math.pi / 6.0
    c, s = math.cos(a), math.sin(a)

    def lrot(x, y):
        return [fmt(x * c - y * s), fmt(x * s + y * c)]

    lug_pts = [lrot(40, -6), lrot(53, -6)]
    for i in range(1, 25):
        th = (-90.0 + 180.0 * i / 24.0) * math.pi / 180.0
        lug_pts.append(lrot(53 + 6 * math.cos(th), 6 * math.sin(th)))
    lug_pts.append(lrot(40, 6))
    add(cmds, "sketch.create", plane="XY", offset="22 mm", name="LugSketch")
    add(cmds, "sketch.line", points=lug_pts, closed=True)
    add(cmds, "sketch.finish")
    add(
        cmds,
        "solid.extrude",
        distance="10 mm",
        operation="new",
        body_name="Lug",
        name="LugBase",
    )
    add(
        cmds,
        "solid.cylinder",
        radius="2.25 mm",
        height="12 mm",
        base=[fmt(53 * c), fmt(53 * s), "21 mm"],
        axis="Z",
        operation="cut",
        targets=["Lug"],
        name="LugHole",
    )
    add(
        cmds,
        "solid.pattern.circular",
        bodies=["Lug"],
        axis="Z",
        count=6,
        name="LugPattern",
    )
    add(
        cmds,
        "solid.combine",
        target="stator_housing",
        tools=["Lug", "Lug (2)", "Lug (3)", "Lug (4)", "Lug (5)", "Lug (6)"],
        operation="join",
        name="LugsJoin",
    )

    # housing bolt holes
    add(
        cmds,
        "solid.cylinder",
        radius="1.5 mm",
        height="6 mm",
        base=[39.5, 0, "31 mm"],
        axis="Z",
        operation="cut",
        targets=["stator_housing"],
        name="FrontBoltHole",
    )
    add(
        cmds,
        "solid.pattern.circular",
        features=["FrontBoltHole"],
        axis="Z",
        count=6,
        name="FrontBoltHoles",
    )
    add(
        cmds,
        "solid.cylinder",
        radius="1.25 mm",
        height="3 mm",
        base=[41, 0, "5 mm"],
        axis="Z",
        operation="cut",
        targets=["stator_housing"],
        name="RearBoltHole",
    )
    add(
        cmds,
        "solid.pattern.circular",
        features=["RearBoltHole"],
        axis="Z",
        count=6,
        name="RearBoltHoles",
    )

    # carrier features
    add(
        cmds,
        "solid.cylinder",
        radius="4 mm",
        height="4.5 mm",
        base=[22.5, 0, "29.5 mm"],
        axis="Z",
        operation="cut",
        targets=["carrier_output"],
        name="CarrierPinBore",
    )
    add(
        cmds,
        "solid.pattern.circular",
        features=["CarrierPinBore"],
        axis="Z",
        count=3,
        name="CarrierPinBores",
    )
    c30, s30 = math.cos(math.pi / 6.0), math.sin(math.pi / 6.0)
    add(
        cmds,
        "solid.cylinder",
        radius="2.1 mm",
        height="7 mm",
        base=[fmt(25 * c30), fmt(25 * s30), "35 mm"],
        axis="Z",
        operation="cut",
        targets=["carrier_output"],
        name="OutputBoltHole",
    )
    add(
        cmds,
        "solid.pattern.circular",
        features=["OutputBoltHole"],
        axis="Z",
        count=6,
        name="OutputBoltHoles",
    )
    # pocket profile
    add(cmds, "sketch.create", plane="XY", offset="42 mm", name="CarrierPocketSketch")
    add(cmds, "sketch.line", points=pocket_profile_points(), closed=True)
    add(cmds, "sketch.finish")
    add(
        cmds,
        "solid.extrude",
        distance=f"{carrier_pocket_depth} mm",
        direction="negative",
        operation="cut",
        targets=["carrier_output"],
        name="CarrierPocket",
    )
    add(
        cmds,
        "solid.pattern.circular",
        features=["CarrierPocket"],
        axis="Z",
        count=3,
        name="CarrierPockets",
    )
    # front rotor bearing counterbore
    add(
        cmds,
        "solid.cylinder",
        radius="14 mm",
        height="4 mm",
        base=[0, 0, "29.5 mm"],
        axis="Z",
        operation="cut",
        targets=["carrier_output"],
        name="CarrierRotorBearingCounterbore",
    )

    # retainer holes
    add(
        cmds,
        "solid.cylinder",
        radius="1.7 mm",
        height="3 mm",
        base=[39.5, 0, "37 mm"],
        axis="Z",
        operation="cut",
        targets=["bearing_retainer_ring"],
        name="RetainerHole",
    )
    add(
        cmds,
        "solid.pattern.circular",
        features=["RetainerHole"],
        axis="Z",
        count=6,
        name="RetainerHoles",
    )

    # encoder cap holes
    add(
        cmds,
        "solid.cylinder",
        radius="1.4 mm",
        height="5 mm",
        base=[41, 0, "0 mm"],
        axis="Z",
        operation="cut",
        targets=["encoder_cap"],
        name="EncoderCapHole",
    )
    add(
        cmds,
        "solid.pattern.circular",
        features=["EncoderCapHole"],
        axis="Z",
        count=6,
        name="EncoderCapHoles",
    )

    # output bearing groove and chamfers
    add(cmds, "sketch.create", plane="XY", offset="37 mm", name="BearingGrooveSketch")
    add(cmds, "sketch.circle.center", center=[0, 0], radius="33.25 mm")
    add(cmds, "sketch.circle.center", center=[0, 0], radius="32.75 mm")
    add(cmds, "sketch.finish")
    add(
        cmds,
        "solid.extrude",
        distance="0.5 mm",
        direction="negative",
        operation="cut",
        targets=["output_bearing"],
        name="BearingSealGroove",
    )
    add(
        cmds,
        "solid.chamfer",
        edges=[[29, 0, 30], [37, 0, 30], [29, 0, 37], [37, 0, 37]],
        distance="0.8 mm",
        body="output_bearing",
        name="BearingRaceChamfers",
    )

    # gear teeth
    ext = external_space_profile()
    inter = internal_space_profile()
    sun_ang = math.radians(10.0)
    ring_ang = math.radians(360.0 / 54.0 / 2.0)
    add(cmds, "sketch.create", plane="XY", offset="21.5 mm", name="SunSpaceSketch")
    add(cmds, "sketch.line", points=rot(ext, sun_ang), closed=True)
    add(cmds, "sketch.finish")
    add(
        cmds,
        "solid.extrude",
        distance="7 mm",
        operation="cut",
        targets=["rotor_sun_shaft"],
        name="SunToothSpace",
    )
    add(
        cmds,
        "solid.pattern.circular",
        features=["SunToothSpace"],
        axis="Z",
        count=18,
        name="SunTeeth",
    )
    for i, (cx, cy) in enumerate(centers, 1):
        add(
            cmds,
            "sketch.create",
            plane="XY",
            offset="21.5 mm",
            name=f"Planet{i}SpaceSketch",
        )
        add(cmds, "sketch.line", points=trans(ext, cx, cy), closed=True)
        add(cmds, "sketch.finish")
        add(
            cmds,
            "solid.extrude",
            distance="7 mm",
            operation="cut",
            targets=[f"planet_{i}"],
            name=f"Planet{i}ToothSpace",
        )
        add(
            cmds,
            "solid.pattern.circular",
            features=[f"Planet{i}ToothSpace"],
            axis={"origin": [fmt(cx), fmt(cy), 0], "dir": [0, 0, 1]},
            count=18,
            name=f"Planet{i}Teeth",
        )
    add(cmds, "sketch.create", plane="XY", offset="21 mm", name="RingSpaceSketch")
    add(cmds, "sketch.line", points=rot(inter, ring_ang), closed=True)
    add(cmds, "sketch.finish")
    add(
        cmds,
        "solid.extrude",
        distance="8 mm",
        operation="cut",
        targets=["stator_housing"],
        name="RingToothSpace",
    )
    add(
        cmds,
        "solid.pattern.circular",
        features=["RingToothSpace"],
        axis="Z",
        count=54,
        name="RingTeeth",
    )

    # fillets and chamfers
    fin_edges = []
    for k in range(fin_count):
        z0 = 8.7 + k * pitch
        z1 = z0 + fin_thickness
        fin_edges.append([42, 0, fmt(z0)])
        fin_edges.append([42, 0, fmt(z1)])
    add(
        cmds,
        "solid.fillet",
        edges=fin_edges,
        radius="0.6 mm",
        body="stator_housing",
        name="FinRootFillets",
    )
    r0 = math.sqrt(42 * 42 - 6 * 6)
    lug_edges = []
    for deg in [30, 90, 150, 210, 270, 330]:
        ang = math.radians(deg)
        cc, ss = math.cos(ang), math.sin(ang)
        for y in [-6, 6]:
            x = r0 * cc - y * ss
            yy = r0 * ss + y * cc
            lug_edges.append([fmt(x), fmt(yy), 27])
    add(
        cmds,
        "solid.fillet",
        edges=lug_edges,
        radius="1.5 mm",
        body="stator_housing",
        name="LugVerticalRootFillets",
    )
    add(
        cmds,
        "solid.chamfer",
        edges=[[44, 0, 5], [44, 0, 8], [42, 0, 37]],
        distance="0.6 mm",
        body="stator_housing",
        name="HousingOuterChamfers",
    )
    add(
        cmds,
        "solid.chamfer",
        edges=[[31, 0, 42], [31, 0, 37]],
        distance="0.6 mm",
        body="carrier_output",
        name="CarrierFlangeChamfers",
    )

    return cmds


if __name__ == "__main__":
    v1 = build_variant("v1", 4.0, 4, 1.8, 3.0)
    v2 = build_variant("v2", 6.0, 5, 1.4, 7.5)
    with open(os.path.join(OUT, "revB_v1.json"), "w") as f:
        json.dump({"commands": v1}, f)
    with open(os.path.join(OUT, "revB_v2.json"), "w") as f:
        json.dump({"commands": v2}, f)
    print("v1 commands", len(v1), "v2 commands", len(v2))
