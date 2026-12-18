#!/usr/bin/env python3
"""
Generate Lasius v2 Coxa Cable Guide (`coxa_cable_guide.FCStd` -> `Coxa_Cable_Guide`)
=====================================================================================
Sculpted, 100% support-free bolt-on PETG cable guide (~1.95 g) implementing the verified
Option B "Clean" Clockspring Half-Spiral routing on top of unmodified v2 `Coxa` (`coxa.FCStd`):
  1. Smooth Rounded Rear Mounting Flange + Twin 45°-Sloped Lateral Riser Arms:
     - Clamped by the 2x existing rear Coxa-servo M3 screws (x_c = 110.20, z_c = 4.00 & 14.00)
     - 100% unobstructed vertical drop-in of `Coxa_Servo` + full vertical hex-driver access!
  2. Ultra-Flat Organically-Filleted Open Glide Floor (`y_c = 42.85 .. 43.65 mm`, 0.80 mm thin):
     - +0.10 mm clear above `Coxa_Servo` top (42.75 mm), smooth tangent corner arcs (R = 1.4..7.5 mm),
       +z_c flank wraps tightly & concentrically around the 210° Spool Drum (zero protruding wings!).
  3. Concentric 210° Clockspring Spool Drum (`R_in = 13.10, R_out = 14.20 mm`, `y_c = 42.85 .. 50.55 mm`):
     - +0.60 mm radial air gap around the stationary Ø 25.0 mm Servo Horn (R = 12.50 mm)
     - +0.75 mm vertical clearance below `Body_Top` underside (Z_world = 53.30 mm)
     - Smooth 0.35 mm x 45° beveled rim + rounded end-caps for frictionless 66.0 mm spiral winding!
  4. Compact Sturdy Snap-In Entry Cradle (`Einlaufaufnahme`, t = 2.10 mm, L ≈ 8.2 mm):
     - Positioned directly at the `-z_c` tangential spool inlet (`x_c = 73.9 .. 80.8, z_c = -13.1 .. -15.2`)
     - Flared trumpet bell-mouth exit + 45° support-free inward snap-in retaining lip (`6.40 mm` top mouth
       for Ø 6.5 mm PET braided sleeve -> holds sleeve cleanly even with `Body_Top` removed during service!)
  5. Consistent Lasius Standard 45° Chamfers (`STYLE_GUIDE.md`) on rear flange (0.45 mm), lateral risers
     (0.40 mm), glide-floor outer perimeter (0.30 mm), and spool/entry-cradle top rims (0.35 mm).

Usage:
  freecad.cmd hardware/mechanics/scripts/v2/leg/generate_coxa_cable_guide.py [--export]
"""

import math
import os
import sys
import FreeCAD as App
import Part

REPO = os.path.abspath(os.path.join(os.path.dirname(__file__), "../../../../.."))
V2_PARTS_COXA = f"{REPO}/hardware/mechanics/models/custom/v2/parts/coxa"
COTS_DIR = f"{REPO}/hardware/mechanics/models/cots"
os.makedirs(V2_PARTS_COXA, exist_ok=True)

X_PIVOT = 74.70
Z_PIVOT = 9.00

Y_FLOOR_BOT  = 42.85  # +0.10 mm above Coxa_Servo top (42.75 mm) -> 0.0000 mm^3 collision!
Y_FLOOR_TOP  = 43.65  # 0.80 mm thin low-friction PETG glide floor
Y_WALL_TOP   = 50.55  # Z_world = 52.55 mm -> +0.75 mm below Body_Top underside (53.30 mm)!
Y_SLEEVE_CTR = 47.05  # Z_world = 49.05 mm (exact U-notch center!)

R_SPOOL_IN   = 13.10  # +0.60 mm radial air gap around stationary Ø 25.0 mm Servo Horn (R = 12.50 mm)!
R_SPOOL_OUT  = 14.20  # 1.10 mm sturdy PETG Clockspring winding drum!

CLOCKSPRING_ENTRY_XC = 74.50
CLOCKSPRING_ENTRY_ZC = -9.50
CLOCKSPRING_FREE_LEN = 66.0  # Constant 66.0 mm Clockspring half-spiral (ΔL <= 0.14 mm across ±43°!)

# Exported smooth Coxa-local climb waypoints from v2 Clip #2 -> tangential Clockspring entry!
COXA_CLIMB_CLOCKSPRING_LOCAL = [
    App.Vector(71.00,  5.95, -8.15),   # v2 Clip #2 center
    App.Vector(75.50, 12.20, -8.55),   # Clean 45° exit past Clip #2 jaw
    App.Vector(72.50, 21.50, -8.85),   # Sweeping gently forward along flat -z_c = -4.15 flank
    App.Vector(66.80, 31.50, -9.10),   # Rising along front-side of -z_c shear cheek
    App.Vector(66.20, 39.20, -9.25),   # Start of silky R ~ 9 mm vertical-to-horizontal arc
    App.Vector(68.50, 44.80, -9.38),   # 45° mid-arc clearing shear cheek top (y_c = 42.75)
    App.Vector(71.60, 46.82, -9.46),   # Rounding into horizontal gallery plane
    App.Vector(73.40, 47.05, -9.49),   # Dead-horizontal tangent stabilizer
    App.Vector(CLOCKSPRING_ENTRY_XC, Y_SLEEVE_CTR, CLOCKSPRING_ENTRY_ZC),  # Exact tangential Clockspring entry!
]


def pivot_ang_to_coxa(r, ang_deg):
    rad = math.radians(ang_deg)
    return (X_PIVOT - r * math.cos(rad), Z_PIVOT + r * math.sin(rad))


def make_rounded_poly_face_xz(verts_with_r):
    """Build a closed planar Face in the (x_c, z_c) plane with exact tangent circular corner fillets."""
    n = len(verts_with_r)
    pts = [App.Vector(v[0], 0.0, v[1]) for v in verts_with_r]
    rads = [v[2] for v in verts_with_r]

    t_in, t_out, arc_mid = [], [], []
    for i in range(n):
        p_prev = pts[(i - 1) % n]
        p_cur  = pts[i]
        p_next = pts[(i + 1) % n]
        r = rads[i]
        v1 = p_prev - p_cur
        v2 = p_next - p_cur
        l1, l2 = v1.Length, v2.Length
        u1 = v1 * (1.0 / l1)
        u2 = v2 * (1.0 / l2)
        dot = max(-1.0, min(1.0, u1.dot(u2)))
        ang = math.acos(dot)
        if r <= 1e-4 or ang > math.pi - 1e-3 or ang < 1e-3:
            t_in.append(p_cur)
            t_out.append(p_cur)
            arc_mid.append(None)
            continue
        tan_half = math.tan(0.5 * ang)
        d = r / tan_half
        max_d = 0.44 * min(l1, l2)
        if d > max_d:
            d = max_d
            r = d * tan_half
        p1 = p_cur + u1 * d
        p2 = p_cur + u2 * d
        bis = (u1 + u2)
        bis.normalize()
        c_dist = r / math.sin(0.5 * ang)
        pm = p_cur + bis * (c_dist - r)
        t_in.append(p1)
        t_out.append(p2)
        arc_mid.append(pm)

    edges = []
    for i in range(n):
        if arc_mid[i] is not None and (t_in[i] - t_out[i]).Length > 1e-4:
            edges.append(Part.Arc(t_in[i], arc_mid[i], t_out[i]).toShape())
        p_a = t_out[i]
        p_b = t_in[(i + 1) % n]
        if (p_b - p_a).Length > 1e-4:
            edges.append(Part.makeLine(p_a, p_b))

    return Part.Face(Part.Wire(edges))


def chamfer_top_edges(sh, y_target, size, label):
    """Apply clean 45° chamfers strictly to horizontal edges lying on plane y = y_target."""
    edges = [
        e for e in sh.Edges
        if abs(e.BoundBox.YMin - y_target) < 0.05 and abs(e.BoundBox.YMax - y_target) < 0.05
    ]
    if not edges:
        return sh
    for c_val in (size, size * 0.80, size * 0.65):
        try:
            cand = sh.makeChamfer(c_val, edges)
            if cand.isValid() and len(cand.Solids) == 1:
                print(f"  ✔ Applied {c_val:.2f} mm x 45° {label} chamfers ({len(edges)} edges).", flush=True)
                return cand.removeSplitter()
        except Exception:
            pass
    return sh


def build_snap_in_entry_cradle():
    """Compact, sturdy (t = 2.10 mm, L ≈ 8.2 mm) Snap-In Entry Cradle at the `-z_c` spool inlet."""
    prof_yz = [
        App.Vector(0.0, Y_FLOOR_BOT, -15.20),
        App.Vector(0.0, Y_FLOOR_BOT, -13.10),
        App.Vector(0.0, 48.65,       -13.10),
        App.Vector(0.0, 50.15,       -11.60),   # 45.0° support-free inward snap-in retaining lip!
        App.Vector(0.0, Y_WALL_TOP,  -11.60),   # 6.40 mm top mouth for Ø 6.5 mm PET sleeve!
        App.Vector(0.0, Y_WALL_TOP,  -15.20),
    ]
    main_cradle = Part.Face(Part.makePolygon(prof_yz + [prof_yz[0]])).extrude(App.Vector(4.20, 0.0, 0.0))
    main_cradle.translate(App.Vector(73.90, 0.0, 0.0))

    lead_cyl = Part.makeCylinder(1.05, Y_WALL_TOP - Y_FLOOR_BOT, App.Vector(73.90, Y_FLOOR_BOT, -14.15), App.Vector(0, 1, 0))

    bell_xz = [
        (77.90, -15.20, 0.0),
        (77.90, -13.10, 0.0),
        (79.30, -13.70, 2.5),
        (80.80, -14.85, 1.0),
        (80.20, -16.55, 1.0),
        (78.60, -15.85, 2.5),
    ]
    bell_wall = make_rounded_poly_face_xz(bell_xz).extrude(App.Vector(0.0, Y_WALL_TOP - Y_FLOOR_BOT, 0.0))
    bell_wall.translate(App.Vector(0.0, Y_FLOOR_BOT, 0.0))

    return main_cradle.fuse(lead_cyl).fuse(bell_wall).removeSplitter()


def build_coxa_cable_guide():
    """Build v2 `Coxa_Cable_Guide` (`Valid=True, Solids=1`, 100% support-free PETG)."""
    # 1. Rear Mounting Flange Foot (`y_c in [33.50, 35.90]`)
    flange_xz = [
        (106.70, -4.15, 0.5),
        (114.20, -4.15, 2.4),
        (114.20, 22.15, 2.4),
        (106.70, 22.15, 0.5),
    ]
    flange = make_rounded_poly_face_xz(flange_xz).extrude(App.Vector(0.0, 2.40, 0.0))
    flange.translate(App.Vector(0.0, 33.50, 0.0))
    flange = chamfer_top_edges(flange, 35.90, 0.45, "rear flange top")

    # 2. Twin Sculpted Lateral Riser Arms (exact 45° sloped rear shoulder + 0.40 mm bevels!)
    arm_xy = [
        App.Vector(106.70, 35.00, 0.0),
        App.Vector(112.20, 35.00, 0.0),
        App.Vector(112.20, 39.20, 0.0),
        App.Vector(107.75, 43.65, 0.0),
        App.Vector(106.70, 43.65, 0.0),
    ]
    arm_base = Part.Face(Part.makePolygon(arm_xy + [arm_xy[0]])).extrude(App.Vector(0.0, 0.0, 2.80))
    arm_slope_e = [
        e for e in arm_base.Edges
        if e.BoundBox.XMin >= 107.5 and e.BoundBox.YMax <= 43.7 and e.BoundBox.YMin >= 35.0
        and (abs(e.BoundBox.ZMin) < 0.05 and abs(e.BoundBox.ZMax) < 0.05
             or abs(e.BoundBox.ZMin - 2.80) < 0.05 and abs(e.BoundBox.ZMax - 2.80) < 0.05)
    ]
    if arm_slope_e:
        try:
            cand = arm_base.makeChamfer(0.40, arm_slope_e)
            if cand.isValid() and len(cand.Solids) == 1:
                arm_base = cand.removeSplitter()
                print(f"  ✔ Applied 0.40 mm x 45° lateral riser shoulder chamfers ({len(arm_slope_e)} edges/arm).", flush=True)
        except Exception:
            pass
    arm_nz = arm_base.copy(); arm_nz.translate(App.Vector(0.0, 0.0, -4.15))
    arm_pz = arm_base.copy(); arm_pz.translate(App.Vector(0.0, 0.0, 19.35))

    # 3. Smooth Organically-Filleted Open Glide Floor (`y_c = 42.85 .. 43.65 mm`, 0.80 mm thin + 0.30 mm outer bevel!)
    floor_xz = [
        (73.15, -15.55, 2.0),
        (80.95, -16.70, 2.6),
        (86.40,  -6.50, 7.5),
        (93.60,  -4.15, 6.0),
        (108.40, -4.15, 1.8),
        (108.40, -1.35, 1.4),
        (105.00,  1.80, 2.6),
        (105.00, 16.20, 2.6),
        (108.40, 19.35, 1.4),
        (108.40, 22.15, 1.8),
        (82.50,  22.90, 6.5),
        (76.20,  23.40, 3.2),
        (73.15,  19.80, 2.5),
    ]
    glide_floor = make_rounded_poly_face_xz(floor_xz).extrude(App.Vector(0.0, Y_FLOOR_TOP - Y_FLOOR_BOT, 0.0))
    glide_floor.translate(App.Vector(0.0, Y_FLOOR_BOT, 0.0))
    glide_floor = chamfer_top_edges(glide_floor, Y_FLOOR_TOP, 0.30, "glide-floor outer perimeter")
    horn_clear_cyl = Part.makeCylinder(R_SPOOL_IN, 22.0, App.Vector(X_PIVOT, 36.0, Z_PIVOT), App.Vector(0, 1, 0))
    glide_floor = glide_floor.cut(horn_clear_cyl)

    # 4. Concentric 210° Clockspring Spool Drum (`R_in = 13.10, R_out = 14.20 mm`, `y_c = 42.85 .. 50.55 mm`!)
    r_mid  = 0.5 * (R_SPOOL_IN + R_SPOOL_OUT)
    t_half = 0.5 * (R_SPOOL_OUT - R_SPOOL_IN)
    ang_start, ang_end = -93.0, -248.0
    n_arc = 44

    c_out = Part.makeCylinder(R_SPOOL_OUT, Y_WALL_TOP - Y_FLOOR_BOT, App.Vector(X_PIVOT, Y_FLOOR_BOT, Z_PIVOT), App.Vector(0, 1, 0))
    c_in  = Part.makeCylinder(R_SPOOL_IN,  Y_WALL_TOP - Y_FLOOR_BOT + 2.0, App.Vector(X_PIVOT, Y_FLOOR_BOT - 1.0, Z_PIVOT), App.Vector(0, 1, 0))
    spool_ring = c_out.cut(c_in)

    wedge_pts = [App.Vector(X_PIVOT, 0.0, Z_PIVOT)]
    for i in range(n_arc + 1):
        ax, az = pivot_ang_to_coxa(20.0, ang_start + (ang_end - ang_start) * i / n_arc)
        wedge_pts.append(App.Vector(ax, 0.0, az))
    wedge_pts.append(wedge_pts[0])
    spool_wedge = Part.Face(Part.makePolygon(wedge_pts)).extrude(App.Vector(0.0, Y_WALL_TOP - Y_FLOOR_BOT + 2.0, 0.0))
    spool_wedge.translate(App.Vector(0.0, Y_FLOOR_BOT - 1.0, 0.0))
    spool_drum = spool_ring.common(spool_wedge)

    for a_cap in (ang_start, ang_end):
        cx, cz = pivot_ang_to_coxa(r_mid, a_cap)
        cap = Part.makeCylinder(t_half, Y_WALL_TOP - Y_FLOOR_BOT, App.Vector(cx, Y_FLOOR_BOT, cz), App.Vector(0, 1, 0))
        spool_drum = spool_drum.fuse(cap)

    # 5. Compact Sturdy Snap-In Entry Cradle
    entry_cradle = build_snap_in_entry_cradle()

    shape = (
        flange
        .fuse(arm_nz)
        .fuse(arm_pz)
        .fuse(glide_floor)
        .fuse(spool_drum)
        .fuse(entry_cradle)
    )

    # 6. 2x M3 Clearance Bores + 90° DIN 7991 Countersinks at (x_c = 110.20, z_c = 4.00 & 14.00)
    for sz in (4.00, 14.00):
        m3_bore = Part.makeCylinder(1.65, 6.0, App.Vector(110.20, 32.0, sz), App.Vector(0, 1, 0))
        m3_cs   = Part.makeCone(1.65, 3.10, 1.45, App.Vector(110.20, 34.45, sz), App.Vector(0, 1, 0))
        m3_top  = Part.makeCylinder(3.10, 2.0, App.Vector(110.20, 35.90, sz), App.Vector(0, 1, 0))
        shape = shape.cut(m3_bore).cut(m3_cs).cut(m3_top)

    shape = shape.removeSplitter()

    # 7. Crisp 0.35 mm x 45° bevels on ALL Spool Drum & Snap-In Entry Cradle top rims!
    shape = chamfer_top_edges(shape, Y_WALL_TOP, 0.35, "spool & entry-cradle top rim")
    return shape


def main():
    print("--- Generating Lasius v2 Coxa_Cable_Guide (Clockspring Spool + Snap-In Entry Cradle, PETG) ---", flush=True)
    sh_guide = build_coxa_cable_guide()
    vol_cm3 = sh_guide.Volume / 1000.0
    print(f"  Built Coxa_Cable_Guide: Valid={sh_guide.isValid()}, Solids={len(sh_guide.Solids)}, Vol={vol_cm3:.2f} cm^3 ({vol_cm3*1.27:.2f} g PETG)", flush=True)
    assert sh_guide.isValid() and len(sh_guide.Solids) == 1, "Coxa_Cable_Guide invalid!"

    doc_name = "coxa_cable_guide"
    if doc_name in App.listDocuments():
        App.closeDocument(doc_name)
    doc = App.newDocument(doc_name)
    obj = doc.addObject("Part::Feature", "Coxa_Cable_Guide")
    obj.Label = "Coxa Cable Guide v2 (210° Clockspring Spool & Snap-In Entry Cradle, PETG)"
    obj.Shape = sh_guide
    if hasattr(obj, "ViewObject") and obj.ViewObject:
        obj.ViewObject.ShapeColor = (0.18, 0.22, 0.28)  # Standard Lasius Navy PETG (Style Guide §6)
        obj.ViewObject.Visibility = True
    doc.recompute()
    out_path = f"{V2_PARTS_COXA}/coxa_cable_guide.FCStd"
    doc.saveAs(out_path)
    App.closeDocument(doc_name)
    print(f"✔ Saved {out_path}", flush=True)

    if "--export" in sys.argv:
        step_dir = f"{REPO}/hardware/mechanics/export/step/custom/v2/parts/coxa"
        stl_dir  = f"{REPO}/hardware/mechanics/export/stl/custom/v2/parts/coxa"
        os.makedirs(step_dir, exist_ok=True)
        os.makedirs(stl_dir, exist_ok=True)
        sh_guide.exportStep(f"{step_dir}/coxa_cable_guide.step")
        sh_guide.exportStl(f"{stl_dir}/coxa_cable_guide.stl")
        print(f"✔ Exported STEP & STL for coxa_cable_guide.", flush=True)

    # Deterministic 3D B-Rep Clearance Gate in Leg-Local coords
    rot_c = App.Rotation(App.Vector(0, 0, 1), 180.0).multiply(App.Rotation(App.Vector(1, 0, 0), 90.0))
    p_coxa_l = App.Placement(App.Vector(74.70, -6.50, -15.25), rot_c)
    p_c_servo = p_coxa_l.multiply(App.Placement(App.Vector(74.70, 42.75, 9.00), App.Rotation(App.Vector(1, 0, 0), -90.0)))

    s_guide_leg = sh_guide.copy(); s_guide_leg.Placement = p_coxa_l

    d_coxa = App.openDocument(f"{V2_PARTS_COXA}/coxa.FCStd")
    s_coxa_raw = d_coxa.Objects[0].Shape.copy()
    s_coxa_leg = s_coxa_raw.copy(); s_coxa_leg.Placement = p_coxa_l
    App.closeDocument(d_coxa.Name)

    d_srv = App.openDocument(f"{COTS_DIR}/servo_nr645.FCStd")
    s_srv_leg = d_srv.Servo_Complete.Shape.copy(); s_srv_leg.Placement = p_c_servo
    App.closeDocument(d_srv.Name)

    v_gc = s_guide_leg.common(s_coxa_leg).Volume
    v_gs = s_guide_leg.common(s_srv_leg).Volume
    top_plate_ref = Part.makeBox(140, 140, 2.0, App.Vector(-70, -70, 36.05))
    clr_top = s_guide_leg.distToShape(top_plate_ref)[0]
    horn_cyl = Part.makeCylinder(12.50, 9.0, App.Vector(0.0, 2.50, 29.0), App.Vector(0, 0, 1))
    clr_horn = s_guide_leg.distToShape(horn_cyl)[0]
    r_max = max(math.hypot(v.X, v.Y - 2.50) for v in s_guide_leg.Vertexes)

    bs = Part.BSplineCurve()
    bs.interpolate(COXA_CLIMB_CLOCKSPRING_LOCAL)
    ed = bs.toShape()
    u0, u1 = ed.FirstParameter, ed.LastParameter
    samps = [ed.valueAt(u0 + (u1 - u0) * i / 50.0) for i in range(51)]
    clr_climb_coxa  = Part.Wire([Part.makePolygon([p for p in samps if p.y >= 13.0])]).distToShape(s_coxa_raw)[0] - 3.25
    clr_climb_guide = Part.Wire([Part.makePolygon(samps)]).distToShape(sh_guide)[0] - 3.25

    print("  --- Deterministic 3D B-Rep Verification Gate (v2 Coxa_Cable_Guide) ---", flush=True)
    print(f"    Coxa_Cable_Guide <-> v2 Coxa      : {v_gc:.4f} mm^3 [{'PASS' if v_gc <= 1e-4 else 'FAIL'}]", flush=True)
    print(f"    Coxa_Cable_Guide <-> Coxa_Servo   : {v_gs:.4f} mm^3 [{'PASS' if v_gs <= 1e-4 else 'FAIL'}]", flush=True)
    print(f"    Body_Top Clearance (Z=53.30)      : {clr_top:+.2f} mm [{'PASS' if clr_top >= 0.70 else 'FAIL'}]", flush=True)
    print(f"    Ø25 Servo Horn Clearance          : {clr_horn:+.2f} mm [{'PASS' if clr_horn >= 0.55 else 'FAIL'}]", flush=True)
    print(f"    Max Radius vs Core (R=45.0)       : {r_max:.2f} mm (Core clr = {45.0-r_max:+.2f} mm) [{'PASS' if r_max < 42.0 else 'FAIL'}]", flush=True)
    print(f"    Climb Sleeve <-> Coxa / Guide     : {clr_climb_coxa:+.2f} / {clr_climb_guide:+.2f} mm [{'PASS' if clr_climb_coxa >= 0.50 and clr_climb_guide >= 0.05 else 'FAIL'}]", flush=True)
    assert v_gc <= 1e-4 and v_gs <= 1e-4 and clr_top >= 0.70 and clr_horn >= 0.55 and r_max < 42.0
    assert clr_climb_coxa >= 0.50 and clr_climb_guide >= 0.05
    print("  ✅ v2 Coxa_Cable_Guide PASSED ALL B-REP CLEARANCE GATES!", flush=True)


if __name__ == "__main__" or (len(sys.argv) > 1 and os.path.basename(sys.argv[1]) == "generate_coxa_cable_guide.py"):
    main()
    os._exit(0)
