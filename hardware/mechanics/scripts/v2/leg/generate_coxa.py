#!/usr/bin/env python3
"""
Generate Lasius Hexapod Coxa Bracket v2 (Organic Lightweight Truss & Reinforced Bearing Gusset)
- Inherits exact kinematic & mounting interfaces from v1 coxa_bracket.FCStd
  (Chassis pivot bore, Coxa servo mounting, Femur servo pocket, Femur pivot axis)
- Key v2 Structural & Aesthetic Optimizations:
  1. Option A Inverted M4 Counter-Bearing Seat:
     Internal anti-rotation M4 hex nut pocket (SW 7.10 mm, depth 2.40 mm) with a solid
     0.60 mm retaining shoulder and coaxial D = 4.10 mm bore at local (X = 18.20, Y = 15.25),
     allowing the Femur to slide radially into the bracket with zero rear screw protrusion.
  2. 45-Degree Dual-Cheek Triangular Truss Gusset ("Versteifungs-Gusset"):
     Connects the lower counter-bearing tab base (X = 23.70, Z = -14.50) smoothly to the
     bridge cheeks (X = 38.20, Z = 0.00) exclusively on the front (Y in [0.0, 5.0]) and
     rear (Y in [25.5, 31.7]) side walls at an exact 45.0-degree angle, with fully-enclosed
     filleted triangular weight-relief windows and leaving the interior servo chamber
     (Y in [5.0, 25.5]) 100% open with zero hardware collisions.
  3. Organic 45-Degree Weight-Relief Truss Windows & Cavities:
     - Front & rear cheek flank 45-degree Warren truss windows under the Femur servo ears
       (X in [9.0, 24.0], Z in [2.5, 15.5]), eliminating all solid flat cheek plates.
     - Symmetrical 45-degree A-truss (chevron) windows in the central bridge (X in [28.5, 57.5]).
     - Rear tail 45-degree diagonal truss windows (X in [84.5, 106.0], Z in [2.0, 16.0]).
     - Symmetrical 45-degree A-truss windows in top and bottom Coxa servo casing walls.
     - Option A through-tunnel in rear tail block (X in [105.0, 116.0]).
  4. 100% Solid Femur Servo Mounting Shelf (Z = 15.50 mm) with all 4 screw bores intact.
"""

import math
import os
import sys
import FreeCAD as App
import Part

print("--- Generating Lasius Coxa v2 (Monolithic Joint Segment & Lightweight Truss) ---")

DO_EXPORT = ("--export" in sys.argv)
models_dir = "/home/bjoern/Workspace/Hexapods/lasius/hardware/mechanics/models"
v1_coxa_path = f"{models_dir}/custom/v1/parts/coxa_bracket.FCStd"
v2_coxa_path = f"{models_dir}/custom/v2/parts/coxa/coxa.FCStd"

export_step_dir = "/home/bjoern/Workspace/Hexapods/lasius/hardware/mechanics/export/step/custom/v2/parts/coxa"
export_stl_dir = "/home/bjoern/Workspace/Hexapods/lasius/hardware/mechanics/export/stl/custom/v2/parts/coxa"
step_coxa_path = f"{export_step_dir}/coxa.step"
stl_coxa_path = f"{export_stl_dir}/coxa.stl"


# Tibia-Standard Strut Parameters (from generate_tibia.py servo cage):
W_STRUT = 2.50    # mm (uniform perpendicular 45-deg strut width across all Coxa trusses)
R_FILLET = 1.40   # mm (fillet radius at all truss corners)
DX_45 = W_STRUT * math.sqrt(2.0)  # 3.5355 mm (delta along X/Z for exact 45-deg parallel lines)

# Integrated Support-Free Bionic Cable Retention Clips (-z_c / -Y_leg Unified Wire Flank)
# Both clips keep R_pivot < 45.0 mm (Chassis_Core yaw arc) and align 100% coaxially with cable travel:
#   - Clip #1 (Bridge Lower Cheek, s_clean_f): flat on y_c=0.00 bed, tangent to S-curve (32.33°)
#   - Clip #2 (Rear Cage Lower Rail, z_c=-4.15): flat on y_c=0.05 bed, coaxial with +x_c (-X_leg) -> exits
#     near the Coxa pivot (R=17.6 mm, Z_body=8.0 mm) into a free 3D S-/U-loop up to the Chassis Inter-Leg Bay!
COXA_CLIP1_X_SURF = 41.55
COXA_CLIP1_Z_SURF = -9.325
COXA_CLIP1_ANG_DEG = math.degrees(2.0 * math.atan2(5.175, 17.85))  # 32.33° exact S-curve inflection tangent
COXA_CLIP1_W = 6.80
COXA_CLIP1_W_TIP = 3.60
COXA_CLIP1_R_IN = 3.40
COXA_CLIP1_WALL = 2.20

COXA_CLIP2_X = 71.00
COXA_CLIP2_W = 6.80
COXA_CLIP2_W_TIP = 3.60
COXA_CLIP2_R_IN = 3.90
COXA_CLIP2_WALL = 2.20


def make_filleted_polygon_2d(pts, r_list):
    """
    Construct a planar Part.Face in XY plane from a list of vertices pts (CCW)
    with each corner i filleted with radius r_list[i].
    """
    n = len(pts)
    if isinstance(r_list, (int, float)):
        r_list = [float(r_list)] * n
    tangents_in, tangents_out, arcs = [], [], []
    for i in range(n):
        p_prev, p_curr, p_next = pts[(i - 1) % n], pts[i], pts[(i + 1) % n]
        r = r_list[i]
        v_in = (p_curr - p_prev).normalize()
        v_out = (p_next - p_curr).normalize()
        cross_z = v_in.x * v_out.y - v_in.y * v_out.x
        dot = max(-1.0, min(1.0, v_in.dot(v_out)))
        turn_angle = math.atan2(cross_z, dot)
        half_beta = 0.5 * (math.pi - abs(turn_angle))
        d = 0.0 if half_beta < 1e-4 else r / math.tan(half_beta)
        t1 = p_curr - v_in * d
        t2 = p_curr + v_out * d
        b = (v_out - v_in).normalize()
        if cross_z < 0:
            b = -b
        center = p_curr + b * (r / math.sin(half_beta))
        p_mid = center - b * r
        tangents_in.append(t1)
        tangents_out.append(t2)
        arcs.append(Part.Arc(t1, p_mid, t2).toShape() if d > 1e-4 else None)
    wire_edges = []
    for i in range(n):
        p_start, p_end = tangents_out[i], tangents_in[(i + 1) % n]
        if (p_end - p_start).Length > 1e-4:
            wire_edges.append(Part.makeLine(p_start, p_end))
        if arcs[(i + 1) % n] is not None:
            wire_edges.append(arcs[(i + 1) % n])
    return Part.Face(Part.Wire(wire_edges))


def extrude_face_xz(face_xy, y_pos, y_extrude):
    """
    Map an XY face to XZ plane at Y = y_pos and extrude by y_extrude along Y.
    """
    edges = []
    for e in face_xy.OuterWire.Edges:
        pts = [App.Vector(v.Point.x, y_pos, v.Point.y) for v in e.Vertexes]
        if "Line" in str(type(e.Curve)):
            edges.append(Part.makeLine(pts[0], pts[1]))
        else:
            pm = e.valueAt(0.5 * (e.FirstParameter + e.LastParameter))
            edges.append(Part.Arc(pts[0], App.Vector(pm.x, y_pos, pm.y), pts[1]).toShape())
    return Part.Face(Part.Wire(edges)).extrude(App.Vector(0.0, y_extrude, 0.0))


def make_rounded_rect_face_2d(x1, x2, y1, y2, r):
    """
    Construct a planar Part.Face in the XY plane representing a rectangle
    with 4 tangential circular arc corners of radius r.
    """
    k = r * (1.0 - 1.0 / math.sqrt(2.0))
    pts = [
        App.Vector(x1 + r, y2, 0.0),
        App.Vector(x2 - r, y2, 0.0),
        App.Vector(x2 - k, y2 - k, 0.0),
        App.Vector(x2, y2 - r, 0.0),
        App.Vector(x2, y1 + r, 0.0),
        App.Vector(x2 - k, y1 + k, 0.0),
        App.Vector(x2 - r, y1, 0.0),
        App.Vector(x1 + r, y1, 0.0),
        App.Vector(x1 + k, y1 + k, 0.0),
        App.Vector(x1, y1 + r, 0.0),
        App.Vector(x1, y2 - r, 0.0),
        App.Vector(x1 + k, y2 - k, 0.0),
    ]
    edges = [
        Part.makeLine(pts[0], pts[1]),
        Part.Arc(pts[1], pts[2], pts[3]).toShape(),
        Part.makeLine(pts[3], pts[4]),
        Part.Arc(pts[4], pts[5], pts[6]).toShape(),
        Part.makeLine(pts[6], pts[7]),
        Part.Arc(pts[7], pts[8], pts[9]).toShape(),
        Part.makeLine(pts[9], pts[10]),
        Part.Arc(pts[10], pts[11], pts[0]).toShape(),
    ]
    return Part.Face(Part.Wire(edges))


def make_bspline_interp_xy(pts_2d, periodic=False):
    """Construct a smooth G2-continuous B-Spline edge in the XY plane."""
    vecs = [App.Vector(p[0], p[1], 0.0) for p in pts_2d]
    bs = Part.BSplineCurve()
    bs.interpolate(vecs, PeriodicFlag=periodic)
    return bs.toShape()


def build_bionic_dorsal_sickle_crest():
    """
    Bionic Dorsal Claw / Sickle Crest echoing Tibia v2 (`e_dorsal` + claw horn + teardrop window):
      - Positioned on the top cheek (y_c = 31.70 mm -> Z_world = 33.70 mm) centered on z_c = 9.00 mm.
      - Recessed central web (w = 2.50 mm, z_c in [7.75, 10.25]) sits 100% flush on the central
        A-truss spine (zero overhang over cheek truss windows!).
      - Sculpted outer dorsal sickle arch (w = 6.50 mm, z_c in [5.75, 12.25]) flares smoothly at 45°
        from the 2.50 mm web (100% support-free FDM PETG when printed flat on y_c = 0.00!) and
        creates a deep structural T-spine from the Femur hip (x_c = 12) to the Coxa bulkhead (x_c = 57).
      - Verified kinematic clearances:
        * >= 3.0 mm clear of Femur + Femur_Cover across full [-95°, +95°] hip pitch sweep
        * >= 1.0 mm clear of Coxa_Servo front ear (x_c >= 58.20), >= 2.0 mm clear of servo horn (62.20)
        * Peak y_c = 49.80 mm (Z_world = 51.80 mm) stays 1.50 mm below Body_Top (53.30 mm) and
          strictly inside the R = 45.0 mm Chassis_Core swing clearance arc!
    """
    # 1. Outer Bionic Dorsal Sickle Silhouette in Coxa local X-Y plane (Z = 0)
    p_front_base = App.Vector(12.00, 31.70, 0.0)
    p_horn_top   = App.Vector(58.60, 48.60, 0.0)
    p_horn_tip   = App.Vector(60.10, 47.05, 0.0)
    p_horn_bot   = App.Vector(58.80, 45.55, 0.0)
    p_rear_base  = App.Vector(57.20, 31.70, 0.0)

    # Flowing dorsal sickle arc from front hip base up to rear dorsal claw horn (echoing Tibia e_dorsal)
    # Clears Femur + Femur_Cover across the FULL [-95°, +95°] hip pitch sweep!
    e_dorsal = make_bspline_interp_xy([
        (p_front_base.x, p_front_base.y),
        (17.50, 33.30),
        (24.00, 35.40),
        (31.50, 38.60),
        (39.00, 43.40),
        (46.50, 47.80),
        (53.20, 49.60),
        (p_horn_top.x, p_horn_top.y),
    ])

    # Rounded rear claw horn tip (echoing Tibia e_horn_nose)
    e_horn_nose = Part.Arc(p_horn_top, p_horn_tip, p_horn_bot).toShape()

    # Concave bionic U-throat sweeping cleanly around Coxa_Servo front ear (x_c >= 58.20 at y_c <= 34)
    # Overhang angle from throat waist (54.4, 40.2) to horn tip (60.1, 47.05): atan(5.7/6.85) = 39.8° <= 45°!
    e_throat = make_bspline_interp_xy([
        (p_horn_bot.x, p_horn_bot.y),
        (56.20, 43.30),
        (54.40, 40.20),
        (54.80, 36.80),
        (56.40, 33.90),
        (p_rear_base.x, p_rear_base.y),
    ])

    # Sink base 2.00 mm into the solid 2.50 mm top-cheek central spine (y_c = 29.70) for monolithic fusion
    p_rear_root  = App.Vector(57.20, 29.70, 0.0)
    p_front_root = App.Vector(12.00, 29.70, 0.0)
    e_r_down = Part.makeLine(p_rear_base, p_rear_root)
    e_root   = Part.makeLine(p_rear_root, p_front_root)
    e_f_up   = Part.makeLine(p_front_root, p_front_base)

    outer_wire = Part.Wire([e_dorsal, e_horn_nose, e_throat, e_r_down, e_root, e_f_up])
    outer_face = Part.Face(outer_wire)

    # 2. Concentric Bionic Teardrop Window (echoing Tibia teardrop cutout, >= 3.6 mm dorsal & rear ribs!)
    teardrop_pts = [
        (31.50, 34.90),   # Sleek proximal sickle tip
        (34.50, 36.60),   # Concentric below e_dorsal (~4.2-4.8 mm dorsal rib!)
        (39.80, 39.60),
        (45.20, 42.60),
        (49.00, 43.50),   # Rounded distal bulb top
        (51.20, 41.70),   # Distal bulb apex (3.2 mm solid bridge to U-throat at 54.4!)
        (51.20, 38.30),
        (49.50, 35.50),   # Lower bulb curve
        (45.50, 34.30),   # Gently curved base (2.6 mm solid web above y_c = 31.70)
        (39.50, 34.20),
        (34.50, 34.40),
        (32.50, 34.60),
    ]
    td_wire = Part.Wire([make_bspline_interp_xy(teardrop_pts, periodic=True)])
    td_cut_solid = Part.Face(td_wire).extrude(App.Vector(0.0, 0.0, 20.0))
    td_cut_solid.translate(App.Vector(0.0, 0.0, -1.0))

    # 3. Monolithic 6.50 mm Sculpted Dorsal Sickle Solid (z_c in [5.75, 12.25]) with:
    #    - 0.75 mm x 45° outer silhouette chamfers on Z = 5.75 & 12.25 (applied on clean uncut solid!)
    #    - Exact planar 45.0° underside bevels from y_c = 31.70 (2.50 mm flush with central A-truss spine!)
    #      flaring smoothly to y_c = 33.70 (6.50 mm) -> ZERO stair-steps, ZERO overhang over truss windows!
    #    - Dual sculpted side relief recesses with 0.55 mm x 45° mouth chamfers + 0.50 mm x 45° teardrop bevels!
    z_mid = 9.00
    crest = outer_face.extrude(App.Vector(0.0, 0.0, 6.50))
    crest.translate(App.Vector(0.0, 0.0, z_mid - 3.25))

    # 3a. Outer dorsal sickle silhouette chamfer (0.75 mm x 45° on clean closed Z=5.75 & Z=12.25 loops!)
    sil_z_edges = [
        e for e in crest.Edges
        if e.BoundBox.ZLength < 0.05
        and (abs(e.BoundBox.ZMin - (z_mid - 3.25)) < 0.05 or abs(e.BoundBox.ZMin - (z_mid + 3.25)) < 0.05)
    ]
    if sil_z_edges:
        cand_c = crest.makeChamfer(0.75, sil_z_edges)
        if cand_c.isValid() and len(cand_c.Solids) == 1:
            crest = cand_c
            print(f"  Applied 0.75 mm x 45° outer silhouette chamfer to Coxa claw ({len(sil_z_edges)} edges).")

    # Cut exact 45.0° underside bevel prisms along -Z (z in [5.50, 7.75]) and +Z (z in [10.25, 12.50])
    # so the base at y_c <= 31.70 is strictly 2.50 mm wide (z in [7.75, 10.25])!
    bevel_neg = Part.Face(Part.makePolygon([
        App.Vector(5.0, 28.00, 5.00),
        App.Vector(5.0, 34.45, 5.00),
        App.Vector(5.0, 31.70, 7.75),
        App.Vector(5.0, 28.00, 7.75),
        App.Vector(5.0, 28.00, 5.00),
    ])).extrude(App.Vector(65.0, 0.0, 0.0))

    bevel_pos = Part.Face(Part.makePolygon([
        App.Vector(5.0, 28.00, 10.25),
        App.Vector(5.0, 31.70, 10.25),
        App.Vector(5.0, 34.45, 13.00),
        App.Vector(5.0, 28.00, 13.00),
        App.Vector(5.0, 28.00, 10.25),
    ])).extrude(App.Vector(65.0, 0.0, 0.0))

    crest = crest.cut(bevel_neg).cut(bevel_pos)

    # Dual lateral sculpting recesses (leaves 2.50 mm central web + ~4.4 mm sculpted 6.50 mm outer dorsal arch!)
    rim_inner_pts = [
        (27.00, 32.80),
        (30.50, 34.70),
        (35.50, 37.50),
        (41.00, 40.80),
        (46.50, 43.80),
        (50.60, 44.80),
        (52.40, 42.90),
        (52.60, 38.00),
        (51.20, 34.10),
        (47.50, 32.80),
        (36.00, 32.80),
    ]
    rim_inner_face = Part.Face(Part.Wire([make_bspline_interp_xy(rim_inner_pts, periodic=True)]))
    rec_neg = rim_inner_face.extrude(App.Vector(0.0, 0.0, 2.50))
    rec_neg.translate(App.Vector(0.0, 0.0, 5.25))  # z in [5.25, 7.75]
    rec_pos = rim_inner_face.extrude(App.Vector(0.0, 0.0, 2.50))
    rec_pos.translate(App.Vector(0.0, 0.0, 10.25)) # z in [10.25, 12.75]

    crest = crest.cut(rec_neg).cut(rec_pos).cut(td_cut_solid)

    # 3b. 0.55 mm x 45° chamfer on sculpted lateral pocket rims (Z = 5.75 & Z = 12.25)
    rim_e = [
        e for e in crest.Edges
        if e.BoundBox.YMax > 33.5 and e.BoundBox.YMax < 45.5
        and e.BoundBox.XMin > 26.0 and e.BoundBox.XMax < 53.5
        and e.BoundBox.ZLength < 0.05
        and (abs(e.BoundBox.ZMin - (z_mid - 3.25)) < 0.05 or abs(e.BoundBox.ZMin - (z_mid + 3.25)) < 0.05)
    ]
    if rim_e:
        cand_r = crest.makeChamfer(0.55, rim_e)
        if cand_r.isValid() and len(cand_r.Solids) == 1:
            crest = cand_r
            print(f"  Applied 0.55 mm x 45° lateral recess chamfer to Coxa claw ({len(rim_e)} edges).")

    # 3c. 0.50 mm x 45° smooth B-spline lofted chamfers on BOTH sides (Z = 7.75 & 10.25) of bionic teardrop window!
    def make_bspline_chamfer_xy(pts_2d, z_surface, out_dir, c=0.50, overshoot=0.35):
        n = len(pts_2d)
        area2 = sum(pts_2d[i][0] * pts_2d[(i + 1) % n][1] - pts_2d[(i + 1) % n][0] * pts_2d[i][1] for i in range(n))
        sgn = 1.0 if area2 > 0 else -1.0
        d = c + overshoot
        pts_out = []
        for i in range(n):
            p_prev = App.Vector(pts_2d[(i - 1) % n][0], pts_2d[(i - 1) % n][1], 0.0)
            p_curr = App.Vector(pts_2d[i][0], pts_2d[i][1], 0.0)
            p_next = App.Vector(pts_2d[(i + 1) % n][0], pts_2d[(i + 1) % n][1], 0.0)
            v1 = (p_curr - p_prev).normalize()
            v2 = (p_next - p_curr).normalize()
            n1 = App.Vector(sgn * v1.y, -sgn * v1.x, 0.0)
            n2 = App.Vector(sgn * v2.y, -sgn * v2.x, 0.0)
            nm = n1 + n2
            if nm.Length < 1e-6:
                nm = n1
            nm.normalize()
            cos_h = max(0.70, nm.dot(n1))
            pts_out.append((p_curr.x + nm.x * (d / cos_h), p_curr.y + nm.y * (d / cos_h)))
        w0 = Part.Wire([make_bspline_interp_xy(pts_2d, periodic=True)])
        w1 = Part.Wire([make_bspline_interp_xy(pts_out, periodic=True)])
        w0.translate(App.Vector(0.0, 0.0, z_surface - out_dir * c))
        w1.translate(App.Vector(0.0, 0.0, z_surface + out_dir * overshoot))
        return Part.makeLoft([w0, w1], True, True)

    crest = crest.cut(make_bspline_chamfer_xy(teardrop_pts, 7.75, -1.0, c=0.50, overshoot=0.35))
    crest = crest.cut(make_bspline_chamfer_xy(teardrop_pts, 10.25, +1.0, c=0.50, overshoot=0.35))
    print("  Applied 0.50 mm x 45° B-spline teardrop window chamfers to Coxa claw (both sides).")

    return crest.removeSplitter()


def make_truss_chamfer_xz(face_xy, y_surface, out_dir, c=0.55, overshoot=0.80):
    """Exact 45° chamfer frustum cutter for an XZ truss window mouth at Y = y_surface."""
    w0 = face_xy.OuterWire.copy()
    d = c + overshoot
    w1 = w0.makeOffset2D(d)
    if Part.Face(w1).Area < Part.Face(w0).Area:
        w1 = w0.makeOffset2D(-d)
    w1.translate(App.Vector(0.0, 0.0, -out_dir * d))
    loft = Part.makeLoft([w0, w1], True, True)
    loft.rotate(App.Vector(0, 0, 0), App.Vector(1, 0, 0), 90.0)
    loft.translate(App.Vector(0.0, y_surface - out_dir * c, 0.0))
    return loft


def make_truss_chamfer_xy(face_xy, z_surface, out_dir, c=0.55, overshoot=0.80):
    """Exact 45° chamfer frustum cutter for an XY truss window mouth at Z = z_surface."""
    w0 = face_xy.OuterWire.copy()
    d = c + overshoot
    w1 = w0.makeOffset2D(d)
    if Part.Face(w1).Area < Part.Face(w0).Area:
        w1 = w0.makeOffset2D(-d)
    w0.translate(App.Vector(0.0, 0.0, z_surface - out_dir * c))
    w1.translate(App.Vector(0.0, 0.0, z_surface + out_dir * overshoot))
    return Part.makeLoft([w0, w1], True, True)


def make_hex_nut_pocket_z(cx, cy, z_bottom, z_top, sw=7.10):
    """
    Construct an internal anti-rotation M4 hex nut pocket (across flats = sw).
    """
    r_circum = sw / math.sqrt(3.0)
    pts = []
    for i in range(6):
        ang = math.radians(60.0 * i)
        pts.append(App.Vector(cx + r_circum * math.cos(ang), cy + r_circum * math.sin(ang), z_bottom))
    pts.append(pts[0])
    wire = Part.makePolygon(pts)
    return Part.Face(wire).extrude(App.Vector(0.0, 0.0, z_top - z_bottom))


def build_coxa_bracket_v2_shape():
    doc_v1 = App.openDocument(v1_coxa_path)
    v1_shape = doc_v1.getObject("Coxa_Bracket").Shape.copy()
    App.closeDocument(doc_v1.Name)

    # -------------------------------------------------------------
    # 0. Clean Core: Strip Old v1 Cheek Volumes to Prevent Face Segmentation
    # -------------------------------------------------------------
    # In v1, the cheek areas (Y in [0, 5] and [25.5, 31.7]) had fragmented internal
    # faces, fillets, and seams. Cutting these zones away prior to fusing the new
    # monolithic v2 cheeks guarantees 100% seamless, non-segmented outer lateral faces.
    # Junction to rear Coxa cage is at exactly X = 59.40 mm so cheeks and cage faces unify.
    X_JUNCTION = 59.40
    box_clean_f = Part.makeBox(X_JUNCTION + 0.5, 6.0, 55.0, App.Vector(-0.5, -1.0, -20.0))
    box_clean_r = Part.makeBox(X_JUNCTION + 0.5, 8.0, 55.0, App.Vector(-0.5, 25.5, -20.0))
    core = v1_shape.cut(box_clean_f).cut(box_clean_r)

    # Solidify Femur Mounting Flange (Z = 15.50, X in [49.80, 57.40], Y in [5.00, 25.50])
    plug_shelf_top = Part.makeBox(57.40 - 52.40, 12.45 - 5.00, 15.50 - 11.50, App.Vector(52.40, 5.00, 11.50))
    core = core.fuse(plug_shelf_top)

    # Heal Legacy v1 Wrong-Side (+z_c / +Y_leg) Coxa Cable Exit Cutout + Obsolete Offset Screw Bores:
    # In v1, the Coxa servo cable exited toward +z_c (+Y_leg, horn side), opposite to v2's unified
    # -z_c (-Y_leg) wire flank. We solidify the +z_c bulkhead seamlessly (matching the exact 45° bevel
    # (57.40, 20.15) -> (59.40, 22.15) of the upper bulkhead) and open a 100% support-free 45° chevron
    # cable exit arch on the unified -z_c (-Y_leg) flank in Step 4 instead!
    plug_posz_face = Part.Face(Part.makePolygon([
        App.Vector(57.40, 13.00, 0.0),
        App.Vector(66.50, 13.00, 0.0),
        App.Vector(66.50, 22.15, 0.0),
        App.Vector(59.40, 22.15, 0.0),
        App.Vector(57.40, 20.15, 0.0),
        App.Vector(57.40, 13.00, 0.0),
    ]))
    plug_posz = extrude_face_xz(plug_posz_face, 3.85, 9.15)  # y_c in [3.85, 13.00] (solid floor to upper wall)
    # Also heal upper sliver (y_c in [8.20, 10.00]) of legacy grommet-tip pocket around Femur M3_3 boss
    # and obsolete v1 offset Coxa servo pilot holes (x_c = 60.55, y_c in [13.50, 31.00]) before v2 re-bore
    plug_grom_top = Part.makeBox(57.40 - 52.40, 10.00 - 8.20, 12.00 - 7.50, App.Vector(52.40, 8.20, 7.50))
    # Plug legacy v1 rear-lower Femur M3 through-bore behind z_c = 8.50 so the entire Femur screw block
    # (x_c in [49.80, 57.40], y_c in [8.20, 25.50]) is 100% solid full-depth PETG behind the M3x10 screw tip (z_c = 9.10)!
    plug_fem_m3_back = Part.makeCylinder(1.75, 9.00, App.Vector(53.70, 10.25, -0.20))
    plug_v1_screws = Part.makeBox(63.20 - 58.80, 31.00 - 13.50, 16.00 - 2.00, App.Vector(58.80, 13.50, 2.00))
    core = core.fuse(plug_posz).fuse(plug_grom_top).fuse(plug_fem_m3_back).fuse(plug_v1_screws)

    # -------------------------------------------------------------
    # 0b. Front-Bottom Nose Corner: Update Middle Core (Y in [5.0, 25.5]) from R = 2.0 to R = 4.50 mm
    # -------------------------------------------------------------
    # In v1, the bottom nose edge was filleted with R = 2.0 mm.
    # To match the front and rear cheeks (which have R_FRONT = 4.50 mm),
    # cut away the corner material outside the R = 4.50 mm cylinder centered at (4.50, Y, 4.50).
    R_FRONT = 4.50
    box_nose_cut = Part.makeBox(R_FRONT + 1.0, 33.7, R_FRONT + 1.0, App.Vector(-1.0, -1.0, -1.0))
    cyl_nose_round = Part.makeCylinder(R_FRONT, 35.7, App.Vector(R_FRONT, -2.0, R_FRONT), App.Vector(0, 1, 0))
    cutter_nose = box_nose_cut.cut(cyl_nose_round)
    core = core.cut(cutter_nose)

    # -------------------------------------------------------------
    # 1. Option A Inverted M4 Counter-Bearing Seat (X = 18.20, Y = 15.25)
    # -------------------------------------------------------------
    cx, cy = 18.20, 15.25
    heal_plug = Part.makeCylinder(4.50, 3.00, App.Vector(cx, cy, -14.50))
    core = core.fuse(heal_plug)

    screw_bore = Part.makeCylinder(2.05, 5.00, App.Vector(cx, cy, -15.50))
    nut_pocket = make_hex_nut_pocket_z(cx, cy, -13.70, -11.50, sw=7.10)
    core = core.cut(screw_bore).cut(nut_pocket)

    # -------------------------------------------------------------
    # 1b. Coxa Pivot Axis (X = 74.70, Z = 9.00): Heal Legacy Ball Bearing Pocket
    # -------------------------------------------------------------
    # In v1, there was an 8.0 mm ball bearing pocket with countersink on the front rib.
    # The ball bearing is housed in the chassis bottom plate; here only the 3 mm screw
    # penetrates the Coxa Bracket wall (Y in [0.00, 4.00]) as the pivot pin.
    px_pivot, pz_pivot = 74.70, 9.00
    plug_pivot_pocket = Part.makeCylinder(4.05, 4.00, App.Vector(px_pivot, 0.00, pz_pivot), App.Vector(0, 1, 0))
    core = core.fuse(plug_pivot_pocket)

    # -------------------------------------------------------------
    # 2. Monolithic Seamless Cheeks (G1 S-curves + Front Apex Rounding)
    # -------------------------------------------------------------
    def make_s_curve_edges(p1, p2):
        dx = p2.x - p1.x
        dz = p2.z - p1.z
        dx_h = 0.5 * abs(dx)
        dz_h = 0.5 * abs(dz)
        r = (dx_h**2 + dz_h**2) / (2.0 * dz_h)
        p_inf = App.Vector(p1.x + 0.5 * dx, 0.0, p1.z + 0.5 * dz)
        ang = math.atan2(r - dz_h, dx_h)
        sign_x = 1.0 if dx > 0 else -1.0
        sign_z = 1.0 if dz > 0 else -1.0
        pm1 = App.Vector(p1.x + sign_x * r * math.sin(0.5 * (math.pi/2 - ang)), 0.0, p1.z + sign_z * (r - r * math.cos(0.5 * (math.pi/2 - ang))))
        pm2 = App.Vector(p2.x - sign_x * r * math.sin(0.5 * (math.pi/2 - ang)), 0.0, p2.z - sign_z * (r - r * math.cos(0.5 * (math.pi/2 - ang))))
        e1 = Part.Edge(Part.Arc(p1, pm1, p_inf))
        e2 = Part.Edge(Part.Arc(p_inf, pm2, p2))
        return [e1, e2]

    R_FRONT = 4.50
    p_rear_top = App.Vector(X_JUNCTION, 0.0, 22.15)
    p_rear_bot = App.Vector(X_JUNCTION, 0.0, -4.15)
    e_rear_vert = [Part.makeLine(p_rear_top, p_rear_bot)]

    # -----------------------------------------------------------------
    # Symmetrical Profile (Top & Bottom identical, mirrored about Z = 9.00 mm):
    # Z_top(x) = 18.00 - Z_bot(x)
    # -----------------------------------------------------------------
    # Bottom Profile:
    # 1. Harmonic G1 S-curve from rear Coxa cage floor (X_JUNCTION, -4.15) down to rear of tab (23.70, -14.50)
    p_tab_rear = App.Vector(23.70, 0.0, -14.50)
    e_bot_s_curve = make_s_curve_edges(p_rear_bot, p_tab_rear)

    # 2. Flat bottom fully flanking counter-bearing tab from X = 23.70 to X = 9.20 at Z = -14.50
    p_tab_fillet_end = App.Vector(9.20, 0.0, -14.50)
    e_tab_bottom = [Part.makeLine(p_tab_rear, p_tab_fillet_end)]

    # 3. Front tab fillet R = 2.0 mm from (9.20, -14.50) up to (7.20, -12.50)
    p_tab_vert_start = App.Vector(7.20, 0.0, -12.50)
    p_tab_fillet_mid = App.Vector(7.20 + 2.0 * (1.0 - math.cos(math.pi / 4)), 0.0, -14.50 + 2.0 * (1.0 - math.sin(math.pi / 4)))
    e_tab_fillet = [Part.Edge(Part.Arc(p_tab_fillet_end, p_tab_fillet_mid, p_tab_vert_start))]

    # 4. Vertical tab front face from (7.20, -12.50) up to (7.20, 0.00)
    p_tab_top_front = App.Vector(7.20, 0.0, 0.00)
    e_tab_vert = [Part.makeLine(p_tab_vert_start, p_tab_top_front)]

    # 5. Nose bottom line from (7.20, 0.00) to (R_FRONT, 0.00)
    p_front_bot = App.Vector(R_FRONT, 0.0, 0.00)
    e_nose_bot = [Part.makeLine(p_tab_top_front, p_front_bot)]

    # 6. Front nose corner arcs (R = 4.50 mm)
    p_mid_bot = App.Vector(R_FRONT - R_FRONT * math.cos(math.pi / 4), 0.0, R_FRONT - R_FRONT * math.sin(math.pi / 4))
    e_arc_bot = Part.Edge(Part.Arc(p_front_bot, p_mid_bot, App.Vector(0.0, 0.0, R_FRONT)))
    e_front_mid = [Part.makeLine(App.Vector(0.0, 0.0, R_FRONT), App.Vector(0.0, 0.0, 18.00 - R_FRONT))]
    p_front_top = App.Vector(R_FRONT, 0.0, 18.00)
    p_mid_top = App.Vector(R_FRONT - R_FRONT * math.cos(math.pi / 4), 0.0, 18.00 - R_FRONT + R_FRONT * math.sin(math.pi / 4))
    e_arc_top = Part.Edge(Part.Arc(App.Vector(0.0, 0.0, 18.00 - R_FRONT), p_mid_top, p_front_top))

    # Top Profile (Identical mirror of bottom):
    # 7. Nose top line from (R_FRONT, 18.00) to (7.20, 18.00)
    p_crest_top_front = App.Vector(7.20, 0.0, 18.00)
    e_nose_top = [Part.makeLine(p_front_top, p_crest_top_front)]

    # 8. Vertical crest front face from (7.20, 18.00) up to (7.20, 30.50)
    p_crest_vert_start = App.Vector(7.20, 0.0, 30.50)
    e_crest_vert = [Part.makeLine(p_crest_top_front, p_crest_vert_start)]

    # 9. Crest fillet R = 2.0 mm from (7.20, 30.50) up to (9.20, 32.50)
    p_crest_fillet_end = App.Vector(9.20, 0.0, 32.50)
    p_crest_fillet_mid = App.Vector(7.20 + 2.0 * (1.0 - math.cos(math.pi / 4)), 0.0, 32.50 - 2.0 * (1.0 - math.sin(math.pi / 4)))
    e_crest_fillet = [Part.Edge(Part.Arc(p_crest_vert_start, p_crest_fillet_mid, p_crest_fillet_end))]

    # 10. Flat crest top from X = 9.20 to X = 23.70 at Z = 32.50
    p_crest_rear = App.Vector(23.70, 0.0, 32.50)
    e_crest_top = [Part.makeLine(p_crest_fillet_end, p_crest_rear)]

    # 11. Harmonic G1 S-curve from (23.70, 32.50) down to Coxa cage roof (X_JUNCTION, 22.15)
    e_top_s_curve = make_s_curve_edges(p_crest_rear, p_rear_top)

    all_edges = (
        e_nose_top
        + e_crest_vert
        + e_crest_fillet
        + e_crest_top
        + e_top_s_curve
        + e_rear_vert
        + e_bot_s_curve
        + e_tab_bottom
        + e_tab_fillet
        + e_tab_vert
        + e_nose_bot
        + [e_arc_bot]
        + e_front_mid
        + [e_arc_top]
    )
    clean_cheek_wire = Part.Wire(all_edges)
    clean_cheek_face = Part.Face(clean_cheek_wire)

    # Extrude cheeks: Front Y in [0.00, 5.00] (5.00 mm), Rear Y in [25.50, 31.70] (6.20 mm)
    s_clean_f = clean_cheek_face.extrude(App.Vector(0.0, 5.00, 0.0))
    s_clean_r = clean_cheek_face.extrude(App.Vector(0.0, 6.20, 0.0))
    s_clean_r.translate(App.Vector(0.0, 25.50, 0.0))

    # Style-Guide §4.1 Tactile Exterior Edge Breaks (BEFORE cuts — clean unbroken outer cheek loops!):
    #   - Bed-side flank (Y = 0.00): 0.70 mm x 45° DfAM chamfer (zero overhang curl, eliminates elephant foot!)
    #   - Free upper flank (Y = 31.70): R = 1.00 mm smooth organic fillet (matches Femur v2.1 1:1!)
    try:
        bed_edges_f = [
            e for e in s_clean_f.Edges
            if abs(e.BoundBox.YMin) < 0.05 and abs(e.BoundBox.YMax) < 0.05
            and e.CenterOfMass.x < 57.5
        ]
        if bed_edges_f:
            cand = s_clean_f.makeChamfer(0.70, bed_edges_f)
            if cand.isValid() and len(cand.Solids) == 1:
                s_clean_f = cand
                print(f"  Applied 0.70 mm x 45° bed-side chamfer to Coxa lower cheek ({len(bed_edges_f)} edges).")
    except Exception as exc:
        print(f"  [info] Coxa bed-side chamfer skipped ({exc}).")

    try:
        top_edges_r = [
            e for e in s_clean_r.Edges
            if abs(e.BoundBox.YMin - 31.70) < 0.05 and abs(e.BoundBox.YMax - 31.70) < 0.05
            and e.CenterOfMass.x < 57.5
        ]
        if top_edges_r:
            cand = s_clean_r.makeFillet(1.00, top_edges_r)
            if cand.isValid() and len(cand.Solids) == 1:
                s_clean_r = cand
                print(f"  Applied R = 1.00 mm tactile outer fillet to Coxa upper cheek ({len(top_edges_r)} edges).")
    except Exception as exc:
        print(f"  [info] Coxa upper cheek fillet skipped ({exc}).")

    shape = core.fuse(s_clean_f).fuse(s_clean_r)

    # -------------------------------------------------------------
    # 3. Clean Re-Bore of Femur Servo Mounting Screws (4x M3 Pilot Ø2.80 mm)
    #    Aligned 1:1 with Torcster NR-645 flange holes (X = 5.20 & 53.70, Y = 10.25 & 20.25)
    #    Note: Rear-lower hole (53.70, 10.25) is a clean blind bore from z_c = 8.00..20.00
    #    (M3x10 screw tip ends at z_c = 9.10 -> +1.10 mm reserve) so it never breaks into the
    #    -z_c Coxa cable exit arch (z_c <= 7.50)!
    # -------------------------------------------------------------
    for fx in (5.20, 53.70):
        for fy in (10.25, 20.25):
            if fx == 53.70 and fy == 10.25:
                shape = shape.cut(Part.makeCylinder(1.40, 11.50, App.Vector(fx, fy, 8.50)))
            else:
                shape = shape.cut(Part.makeCylinder(1.40, 20.00, App.Vector(fx, fy, 0.00)))

    # -------------------------------------------------------------
    # 4. Coxa Servo Pocket Clearance, Unified -z_c (-Y_leg) Cable Exit Arch & Pivot Axis M4 Countersink
    # -------------------------------------------------------------
    # A. Lower Coxa servo ear mounting shelf by 0.75 mm to Y = 30.90 mm so Coxa_Servo
    #    at Y = 42.75 mm sits with its horn at Y = 51.25 mm (Z_world = 53.25 mm,
    #    0.05 mm below Body_Top at Z_world = 53.30 mm -> zero collision!)
    servo_ear_recess = Part.makeBox(56.00, 5.00, 21.00, App.Vector(58.00, 30.90, -1.50))
    # B. Clear Coxa servo body pocket (X in [65.50, 106.40], Z in [-1.15, 19.15], Y in [3.85, 32.00])
    servo_body_clear = Part.makeBox(40.90, 28.15, 20.30, App.Vector(65.50, 3.85, -1.15))

    # B2. Compact Flat-Topped -z_c (-Y_leg) Coxa Servo Cable Exit Portal (Clean Step-Free Rectangle!)
    #     - Preserves 100% of the Femur_Servo_Screw_M3_3 mounting block (x_c in [49.80, 57.40] stays
    #       completely solid on -z_c, full material around lower Femur servo screw at (53.70, 10.25)!).
    #     - Clean, step-free rectangular opening across x_c in [57.40, 65.50], y_c in [3.85, 10.50]
    #       (6.65 mm clear height flush with pocket floor y_c = 3.85 all the way to the Femur servo
    #       block at x_c = 57.40; leaves 3.85 mm solid floor above y_c = 0.00 bed!).
    #     - Grommet tip sleeve (x_c in [52.40, 58.70], y_c in [5.00, 8.20], z_c in [5.50, 11.50]):
    #       clears rigid CAD grommet tip (5.45..7.45) while staying 0.65 mm below Femur M3_3 bore (8.85)
    #       and leaving z_c in [0.00, 5.50] 100% solid!
    exit_slot_face = make_filleted_polygon_2d([
        App.Vector(57.40,  3.85, 0.0),
        App.Vector(65.50,  3.85, 0.0),
        App.Vector(65.50, 10.50, 0.0),
        App.Vector(57.40, 10.50, 0.0),
    ], [0.0, 0.0, 1.00, 1.00])
    cable_exit_main = exit_slot_face.extrude(App.Vector(0.0, 0.0, 18.00))
    cable_exit_main.translate(App.Vector(0.0, 0.0, -5.00))  # z_c in [-5.00, +13.00]

    grommet_tip_clear = Part.makeBox(6.60, 3.20, 6.00, App.Vector(52.40, 5.00, 5.50))  # y in [5.0, 8.2], z in [5.5, 11.5]
    # Cable-safe 0.45 mm x 45° outer mouth chamfer on -z_c = -4.15 exit rim
    cable_exit_mouth_chamfer = make_truss_chamfer_xy(exit_slot_face, -4.15, -1.0, c=0.45)

    shape = (
        shape.cut(servo_ear_recess)
        .cut(servo_body_clear)
        .cut(cable_exit_main)
        .cut(grommet_tip_clear)
        .cut(cable_exit_mouth_chamfer)
    )

    # Re-drill 4x Coxa servo mounting screw holes (M3 Pilot Ø2.80 mm, aligned 1:1 with NR-645 X = 61.70 & 110.20, Z = 4.00 & 14.00!)
    # Front pair (x_c = 61.70) starts at y_c = 18.00 (6.55 mm deeper than M3x10 screw tip at 24.55,
    # keeping 7.50 mm of solid PETG above the flat cable exit roof at y_c = 10.50!).
    for sx_c in (61.70, 110.20):
        y_bore_start = 18.00 if sx_c == 61.70 else 15.00
        for sz_c in (4.00, 14.00):
            shape = shape.cut(Part.makeCylinder(1.40, 35.00 - y_bore_start, App.Vector(sx_c, y_bore_start, sz_c), App.Vector(0, 1, 0)))

    # C. Coxa Pivot Axis (X = 74.70, Z = 9.00):
    #    - Coaxial M4 through-bore (D = 4.10 mm, R = 2.05 mm)
    #    - Internal 90-deg M4 countersink cone on inside floor (Y in [1.70, 3.80], R = 2.05..4.15 mm)
    #      so Chassis_Screw at Z_leg = -11.45 mm (Y = 3.80 mm) seats flush below Coxa_Servo (Y = 3.95 mm)
    #    - Underside shim washer recess (D = 6.20 mm, Y in [-0.10, +0.35 mm]) for 0.30 mm Passscheibe
    #    - 0.05 mm underside axial relief (Y in [-0.10, +0.05 mm] for X > 58.0) so Coxa clears Body_Bottom
    bore_pivot_m4 = Part.makeCylinder(2.05, 6.00, App.Vector(74.70, -1.00, 9.00), App.Vector(0, 1, 0))
    csink_pivot_m4 = Part.makeCone(2.05, 4.15, 2.10, App.Vector(74.70, 1.70, 9.00), App.Vector(0, 1, 0))
    head_clear_m4 = Part.makeCylinder(4.15, 1.00, App.Vector(74.70, 3.80, 9.00), App.Vector(0, 1, 0))
    washer_recess_m4 = Part.makeCylinder(3.10, 0.45, App.Vector(74.70, -0.10, 9.00), App.Vector(0, 1, 0))
    bottom_relief = Part.makeBox(65.00, 0.15, 40.00, App.Vector(58.00, -0.10, -10.00))
    shape = (
        shape.cut(bore_pivot_m4)
        .cut(csink_pivot_m4)
        .cut(head_clear_m4)
        .cut(washer_recess_m4)
        .cut(bottom_relief)
    )

    # -------------------------------------------------------------
    # 5. Cheek 45-Degree Bionic Truss Windows (Konzept 1: Symmetrical A-Truss & Flank Windows)
    # -------------------------------------------------------------
    # Implements Style-Guide Section 3 compliant 45-degree Warren and A-truss windows
    # across the front cheek (Y in [0.00, 5.00]) and rear cheek (Y in [25.50, 31.70]),
    # perfectly mirrored about the horizontal midline Z = 9.00 mm (Z_top(x) = 18.00 - Z_bot(x)).
    # Interior hardware chamber (Y in [5.00, 25.50]) is left 100% untouched.

    # A. Flank Windows (Zone 1: X in [9.70, 21.70] — clean 0.52 mm top flat with R=1.40, zero micro-sliver!)
    # Upper flank window above Femur servo mounting belt (Z in [20.50, 30.00]):
    p_flank_top = [
        App.Vector(9.70, 20.50, 0.0),
        App.Vector(21.70, 20.50, 0.0),
        App.Vector(21.70, 30.00, 0.0),
        App.Vector(19.20, 30.00, 0.0),
    ]
    f_fl_t = make_filleted_polygon_2d(p_flank_top, R_FILLET)

    # Lower flank window flanking counter-bearing tab (Z in [-12.00, -2.50]):
    p_flank_bot = [
        App.Vector(9.70, -2.50, 0.0),
        App.Vector(19.20, -12.00, 0.0),
        App.Vector(21.70, -12.00, 0.0),
        App.Vector(21.70, -2.50, 0.0),
    ]
    f_fl_b = make_filleted_polygon_2d(p_flank_bot, R_FILLET)

    # B. Central Bridge Windows (Zone 2: X in [27.00, 51.50])
    # 1. Inner Upper Triangle (Chevron half, hypotenuse at -45 deg, bottom at Z = 10.25):
    p_chev_sp_t = [
        App.Vector(27.00, 10.25, 0.0),
        App.Vector(44.75, 10.25, 0.0),
        App.Vector(27.00, 28.00, 0.0),
    ]
    f_chev_sp_t = make_filleted_polygon_2d(p_chev_sp_t, R_FILLET)

    # 2. Inner Lower Triangle (mirror across Z = 9.00 mm, hypotenuse at +45 deg, top at Z = 7.75):
    p_chev_sp_b = [
        App.Vector(27.00, -10.00, 0.0),
        App.Vector(44.75, 7.75, 0.0),
        App.Vector(27.00, 7.75, 0.0),
    ]
    f_chev_sp_b = make_filleted_polygon_2d(p_chev_sp_b, R_FILLET)

    # 3. Outer Upper Trapezoid (parallel 45-deg strut, S-curve chord margin >= 2.50 mm):
    p_br_top = [
        App.Vector(29.00, 29.54, 0.0),
        App.Vector(48.29, 10.25, 0.0),
        App.Vector(51.50, 10.25, 0.0),
        App.Vector(51.50, 19.80, 0.0),
    ]
    f_br_t = make_filleted_polygon_2d(p_br_top, R_FILLET)

    # 4. Outer Lower Trapezoid (exact mirror of p_br_top across Z = 9.00 mm -> 2.50 mm central rib!):
    p_br_bot = [
        App.Vector(29.00, -11.54, 0.0),
        App.Vector(51.50, -1.80, 0.0),
        App.Vector(51.50, 7.75, 0.0),
        App.Vector(48.29, 7.75, 0.0),
    ]
    f_br_b = make_filleted_polygon_2d(p_br_bot, R_FILLET)

    # Cut both Front Cheek (Y in [0.00, 5.00]) and Rear Cheek (Y in [25.50, 31.70])
    # + 0.55 mm x 45° outer mouth chamfers along all 45° truss struts (Y = 0.00 bed & Y = 31.70 outer!)
    for f in [f_fl_t, f_fl_b, f_chev_sp_t, f_chev_sp_b, f_br_t, f_br_b]:
        cut_f = extrude_face_xz(f, -1.0, 7.0)
        cut_r = extrude_face_xz(f, 24.5, 8.5)
        shape = shape.cut(cut_f).cut(cut_r)
        shape = shape.cut(make_truss_chamfer_xz(f, 0.00, -1.0, c=0.55))
        shape = shape.cut(make_truss_chamfer_xz(f, 31.70, +1.0, c=0.55))

    # -------------------------------------------------------------
    # 6. Front Wall Central Bulkhead Weight-Relief Window - REMOVED
    # -------------------------------------------------------------
    # Kept completely solid so the Coxa servo screw block (X = 66.30, Y in [3.95, 5.00])
    # is 100% solid, un-notched, and robust for screw threads.

    # -------------------------------------------------------------
    # 7. Rear Tail 45-Degree Diagonal Truss Windows (Tibia Standard w = 2.50 mm)
    # -------------------------------------------------------------
    # Exact 45.0-deg parallel diagonal struts with uniform width w = 2.50 mm (DX_45 = 3.536 mm)
    p_t_bot = [App.Vector(90.50, 2.50, 0.0), App.Vector(103.50, 2.50, 0.0), App.Vector(103.50, 15.50, 0.0)]
    f_t_bot = make_filleted_polygon_2d(p_t_bot, R_FILLET)

    p_t_top = [App.Vector(87.00, 2.54, 0.0), App.Vector(99.96, 15.50, 0.0), App.Vector(87.00, 15.50, 0.0)]
    f_t_top = make_filleted_polygon_2d(p_t_top, R_FILLET)

    for ft in (f_t_bot, f_t_top):
        shape = shape.cut(extrude_face_xz(ft, -1.0, 6.0))
        shape = shape.cut(make_truss_chamfer_xz(ft, 0.05, -1.0, c=0.55))

    # -------------------------------------------------------------
    # 8. Rear Tail Block — Organic Corner Relief & Micro-Zip-Tie Saddle
    #    (Full-height 45° Diamond Truss for Coxa Servo Cage is cut in Step 10b
    #     AFTER fusing the raised Y=42.75 mm upper shear cheeks!)
    # -------------------------------------------------------------
    # The rear tail block (X in [105.0, 115.0]) stays solid around the Coxa servo screws (X = 109.7),
    # while eliminating the boxy 90° exterior rear corners at X = 115.0 with clean R = 3.50 mm rounds.
    r_tail_c = 3.50
    for y_c_corner, y_dir in [(0.00, +1.0), (31.70, -1.0)]:
        box_tc = Part.makeBox(r_tail_c + 1.0, r_tail_c + 1.0, 40.0,
                              App.Vector(115.00 - r_tail_c, y_c_corner if y_dir > 0 else y_c_corner - r_tail_c - 1.0, -10.0))
        cyl_tc = Part.makeCylinder(r_tail_c, 44.0,
                                   App.Vector(115.00 - r_tail_c, y_c_corner + y_dir * r_tail_c, -12.0),
                                   App.Vector(0, 0, 1))
        shape = shape.cut(box_tc.cut(cyl_tc))

    # (Legacy v1 +z_c zip-tie saddle s_coxa1/s_coxa2 removed: all v2 wiring runs on the unified -z_c flank!)

    # Clean splitters before rear perimeter fillet/chamfer so edges are unsegmented
    shape = shape.removeSplitter()

    # 9b. Hip/Coxa Servo Cage Top Perimeter Rim (Style Guide §4.1):
    #     - Continuous swept R = 1.00 mm outer perimeter fillet on BOTH Z = +22.15 & Z = -4.15
    #       from X = 59.40 (seamless G2 continuation of upper cheek!) around rear R = 3.50 corners to Y = 0.05!
    #     - Crisp 0.55 mm x 45° chamfer along the inner top U-rim around the Hip/Coxa Servo recess
    #       (Y = 31.70, Z = -1.50 / +19.50 / X = 58.0 -> fits cleanly inside 0.80 mm step above Y = 30.90!).
    k_tc = r_tail_c * (1.0 - 1.0 / math.sqrt(2.0))
    for z_face, sign_z in [(22.15, +1.0), (-4.15, -1.0)]:
        p0 = App.Vector(X_JUNCTION, 31.70, z_face)
        p1 = App.Vector(115.00 - r_tail_c, 31.70, z_face)
        p1m = App.Vector(115.00 - k_tc, 31.70 - k_tc, z_face)
        p2 = App.Vector(115.00, 31.70 - r_tail_c, z_face)
        p3 = App.Vector(115.00, 0.05 + r_tail_c, z_face)
        p3m = App.Vector(115.00 - k_tc, 0.05 + k_tc, z_face)
        p4 = App.Vector(115.00 - r_tail_c, 0.05, z_face)
        p5 = App.Vector(X_JUNCTION, 0.05, z_face)
        spine_rear = Part.Wire([
            Part.makeLine(p0, p1),
            Part.Arc(p1, p1m, p2).toShape(),
            Part.makeLine(p2, p3),
            Part.Arc(p3, p3m, p4).toShape(),
            Part.makeLine(p4, p5),
        ])
        r_f, ext = 1.00, 0.60
        q0 = App.Vector(X_JUNCTION, 31.70 - r_f, z_face)
        qm = App.Vector(
            X_JUNCTION,
            31.70 - r_f + r_f / math.sqrt(2.0),
            z_face - sign_z * (r_f - r_f / math.sqrt(2.0)),
        )
        q1 = App.Vector(X_JUNCTION, 31.70, z_face - sign_z * r_f)
        q2 = App.Vector(X_JUNCTION, 31.70 + ext, z_face - sign_z * r_f)
        q3 = App.Vector(X_JUNCTION, 31.70 + ext, z_face + sign_z * ext)
        q4 = App.Vector(X_JUNCTION, 31.70 - r_f, z_face + sign_z * ext)
        prof_f = Part.Wire([
            Part.Arc(q0, qm, q1).toShape(),
            Part.makeLine(q1, q2),
            Part.makeLine(q2, q3),
            Part.makeLine(q3, q4),
            Part.makeLine(q4, q0),
        ])
        shape = shape.cut(spine_rear.makePipeShell([prof_f], True, True, 1))
    print("  Applied seamless R = 1.00 mm outer perimeter fillet around Coxa rear Hip-Servo cage.")

    inner_top_rear = [
        e for e in shape.Edges
        if e.BoundBox.XMin >= 57.9 and e.BoundBox.XMax <= 114.0
        and abs(e.BoundBox.YMin - 31.70) < 0.05 and abs(e.BoundBox.YMax - 31.70) < 0.05
        and (
            (abs(e.BoundBox.ZMin - (-1.50)) < 0.1 and e.BoundBox.ZLength < 0.1)
            or (abs(e.BoundBox.ZMin - 19.50) < 0.1 and e.BoundBox.ZLength < 0.1)
            or (abs(e.BoundBox.XMin - 58.0) < 0.1 and e.BoundBox.XLength < 0.1
                and e.BoundBox.ZMin >= -1.6 and e.BoundBox.ZMax <= 19.6)
        )
    ]
    if inner_top_rear:
        cand_in = shape.makeChamfer(0.55, inner_top_rear)
        if cand_in.isValid() and len(cand_in.Solids) == 1:
            shape = cand_in
            print(f"  Applied 0.55 mm x 45° inner U-rim chamfer around Hip-Servo pocket ({len(inner_top_rear)} edges).")

    # 10. Fuse Raised Coxa-Servo Upper Shear Cheeks (Y_coxa = 31.70 -> 42.75 mm, flush with NR-645 top!)
    #     - Extends both existing 3.00 mm lateral cage walls (Z in [-4.15, -1.15] & [+19.15, +22.15])
    #       vertically (0° overhang, 100% support-free!) to clamp the upper NR-645 gearhead laterally,
    #       taking radial horn shear & bending loads directly off the plastic servo ears & M3 screws!
    #     - Strictly spans X in [65.50, 106.40] (clears both mounting ears & all 4x M3x10 screws 100%,
    #       R_max = 34.32 mm < 45.00 mm Core arc, 4.50 mm clear of horn, 8.55 mm clear of Body_Top!).
    #     - Features 45° bionic top shoulder bevels, R = 1.00 mm Style-Guide outer edge fillet, and
    #       0.45 mm x 45° inner lead-in chamfer for effortless servo drop-in assembly.
    y_shear_bot = 27.50   # sunk 4.20 mm solidly into upper rail
    y_shear_top = 42.75   # exact top face of NR-645 servo gearhead
    x_s1, x_s2 = 65.50, 106.40
    ch_s = 2.50           # 45° bionic shoulder bevels at front & rear top corners (>= 3.2 mm corner wall!)
    shear_pts = [
        App.Vector(x_s1,        y_shear_bot,        0.0),
        App.Vector(x_s2,        y_shear_bot,        0.0),
        App.Vector(x_s2,        y_shear_top - ch_s, 0.0),
        App.Vector(x_s2 - ch_s, y_shear_top,        0.0),
        App.Vector(x_s1 + ch_s, y_shear_top,        0.0),
        App.Vector(x_s1,        y_shear_top - ch_s, 0.0),
    ]
    shear_face = make_filleted_polygon_2d(shear_pts, [0.0, 0.0, 1.60, 1.60, 1.60, 1.60])
    for z_lo, z_out, z_in in [(-4.15, -4.15, -1.15), (19.15, 22.15, 19.15)]:
        cheek_up = shear_face.extrude(App.Vector(0.0, 0.0, 3.00))
        cheek_up.translate(App.Vector(0.0, 0.0, z_lo))
        # Outer R = 1.00 mm Style-Guide fillet on upper silhouette edges (Y > 31.6)
        out_e = [
            e for e in cheek_up.Edges
            if abs(e.BoundBox.ZMin - z_out) < 0.05 and abs(e.BoundBox.ZMax - z_out) < 0.05
            and e.BoundBox.YMax > 31.8
        ]
        if out_e:
            c_out = cheek_up.makeFillet(1.00, out_e)
            if c_out.isValid() and len(c_out.Solids) == 1:
                cheek_up = c_out
        # Inner 0.45 mm x 45° servo drop-in lead-in chamfer along upper inner rim
        in_e = [
            e for e in cheek_up.Edges
            if abs(e.BoundBox.ZMin - z_in) < 0.05 and abs(e.BoundBox.ZMax - z_in) < 0.05
            and e.BoundBox.YMax > 31.8
        ]
        if in_e:
            c_in = cheek_up.makeChamfer(0.45, in_e)
            if c_in.isValid() and len(c_in.Solids) == 1:
                cheek_up = c_in
        shape = shape.fuse(cheek_up)
    print("  Added raised Coxa-Servo upper shear cheeks (Y = 31.70 -> 42.75 mm, R=1.00 outer, 0.45 inner lead-in).")

    # 10b. Unified 2-Tier 45° Truss with Mittelgurt Aligned 1:1 to Lying Femur-Servo Upper Cheek (s_clean_r)!
    #      - Lower Rail  (Y =  0.05.. 6.00 mm): continues lying Femur-Servo lower cheek (s_clean_f, Y = 0..5.0)
    #      - Lower Tier  (Y =  6.00..25.50 mm): bold 45° A-Truss (center ▲ pentagon + 2x 14.4 mm side triangles)
    #      - Mittelgurt  (Y = 25.50..31.00 mm): 5.50 mm continuous structural beam directly continuing s_clean_r
    #        (Y = 25.50..31.70 mm) AND supporting the Coxa_Servo flange shelf (Y = 30.90 mm)!
    #      - Upper Tier  (Y = 31.00..39.75 mm): rigid 5-triangle 45° Warren-Truss (◤▲▼▲◥, w = 2.50 mm,
    #        max bridge 13.96 mm -> 100% support-free!) bracing the 3.00 mm upper gearhead shear belt (39.75..42.75)!
    dx_x1, dx_x2 = 68.00, 103.90
    xc_2 = 0.5 * (dx_x1 + dx_x2)  # 85.95 mm
    half_dx45 = 0.5 * DX_45       # 1.7678 mm -> exact 2.500 mm perpendicular diagonal width

    # --- Tier 1 (Lower Bay: Y = 6.00 .. 25.50 mm, exact bottom of s_clean_r!) ---
    y1_lo, y1_hi = 6.00, 25.50
    x_a1, x_a2 = 69.95, 101.95    # 32.00 mm base -> 45° roof rises 16.00 mm from Y = 9.50 to apex (85.95, 25.50)!
    y_knee = y1_hi - 0.5 * (x_a2 - x_a1)  # 9.50 mm
    f_t1_ctr = make_filleted_polygon_2d([
        App.Vector(x_a1, y1_lo,  0.0),
        App.Vector(x_a2, y1_lo,  0.0),
        App.Vector(x_a2, y_knee, 0.0),
        App.Vector(xc_2, y1_hi,  0.0),
        App.Vector(x_a1, y_knee, 0.0),
    ], R_FILLET)
    # Flanking 45° right triangles offset by exact DX_45 = 3.5355 mm from center 45° roof (14.41 mm legs!)
    l_flank = (xc_2 - dx_x1) - DX_45  # 14.4145 mm
    f_t1_l = make_filleted_polygon_2d([
        App.Vector(dx_x1,           y1_hi - l_flank, 0.0),
        App.Vector(dx_x1 + l_flank, y1_hi,           0.0),
        App.Vector(dx_x1,           y1_hi,           0.0),
    ], R_FILLET)
    f_t1_r = make_filleted_polygon_2d([
        App.Vector(dx_x2 - l_flank, y1_hi,           0.0),
        App.Vector(dx_x2,           y1_hi - l_flank, 0.0),
        App.Vector(dx_x2,           y1_hi,           0.0),
    ], R_FILLET)

    # --- Tier 2 (Upper Shear Bay: Y = 31.00 .. 39.75 mm, 5-triangle 45° Warren-Truss ◤▲▼▲◥!) ---
    y2_lo, y2_hi = 31.00, 39.75
    r_up = 1.10
    h_tri = (y2_hi - y2_lo) - half_dx45  # 6.9822 mm -> 13.96 mm max top bridge, exact 45° legs!
    xp_l = xc_2 - 0.25 * (dx_x2 - dx_x1)  # 76.975 mm (left ▲ peak)
    xp_r = xc_2 + 0.25 * (dx_x2 - dx_x1)  # 94.925 mm (right ▲ peak)

    f_t2_ol = make_filleted_polygon_2d([
        App.Vector(dx_x1,         y2_hi - h_tri, 0.0),
        App.Vector(dx_x1 + h_tri, y2_hi,         0.0),
        App.Vector(dx_x1,         y2_hi,         0.0),
    ], r_up)
    f_t2_al = make_filleted_polygon_2d([
        App.Vector(xp_l - h_tri, y2_lo,         0.0),
        App.Vector(xp_l + h_tri, y2_lo,         0.0),
        App.Vector(xp_l,         y2_lo + h_tri, 0.0),
    ], r_up)
    f_t2_mid = make_filleted_polygon_2d([
        App.Vector(xc_2 - h_tri, y2_hi,         0.0),
        App.Vector(xc_2,         y2_hi - h_tri, 0.0),
        App.Vector(xc_2 + h_tri, y2_hi,         0.0),
    ], r_up)
    f_t2_ar = make_filleted_polygon_2d([
        App.Vector(xp_r - h_tri, y2_lo,         0.0),
        App.Vector(xp_r + h_tri, y2_lo,         0.0),
        App.Vector(xp_r,         y2_lo + h_tri, 0.0),
    ], r_up)
    f_t2_or = make_filleted_polygon_2d([
        App.Vector(dx_x2 - h_tri, y2_hi,         0.0),
        App.Vector(dx_x2,         y2_hi - h_tri, 0.0),
        App.Vector(dx_x2,         y2_hi,         0.0),
    ], r_up)

    for f_w, c_ch in [
        (f_t1_ctr, 0.55), (f_t1_l, 0.55), (f_t1_r, 0.55),
        (f_t2_ol,  0.45), (f_t2_al, 0.45), (f_t2_mid, 0.45), (f_t2_ar, 0.45), (f_t2_or, 0.45),
    ]:
        # Cut +Z lateral wall (Z in [19.15, 22.15]) + 45° outer mouth chamfer (Z = +22.15)
        cut_pz = f_w.extrude(App.Vector(0.0, 0.0, 8.0))
        cut_pz.translate(App.Vector(0.0, 0.0, 17.0))
        shape = shape.cut(cut_pz).cut(make_truss_chamfer_xy(f_w, 22.15, +1.0, c=c_ch))
        # Cut -Z lateral wall (Z in [-4.15, -1.15]) + 45° outer mouth chamfer (Z = -4.15)
        cut_nz = f_w.extrude(App.Vector(0.0, 0.0, 8.0))
        cut_nz.translate(App.Vector(0.0, 0.0, -6.0))
        shape = shape.cut(cut_nz).cut(make_truss_chamfer_xy(f_w, -4.15, -1.0, c=c_ch))
    print("  Cut 2-tier 45° Truss (Lower A-Truss + 5.5 mm Mittelgurt aligned to s_clean_r + Upper 5-triangle Warren-Truss).")

    # 11. Fuse Bionic Dorsal Claw / Sickle Crest (Tibia-matched morphology + structural T-spine stiffening!)
    dorsal_crest = build_bionic_dorsal_sickle_crest()
    shape = shape.fuse(dorsal_crest)

    # 12. Fuse 2x Integrated Support-Free BIONIC CLAW CABLE TALONS along -z_c (-Y_leg Wire Flank)
    #     Directly transfers the Lasius v2 dorsal sickle-claw DNA (`e_dorsal` sweeping B-spline spine,
    #     tapered raptor-beak tip `e_horn_nose`, concave U-throat `e_throat`, symmetric axial width taper
    #     from sturdy bed root to sleek claw tip, and verified 0.60-0.70 mm x 45° faceted chitin chamfers!)
    def make_coxa_bionic_talon_clip(width_base, width_tip, r_in, wall, y_bed, y_anchor_top, anchor_depth):
        """
        Build a sculpted, axially-tapered bionic raptor-claw cable talon in local (u=outward normal, v=y_c, w=cable axis).
        Sits flat on v = y_bed (0° overhang!), tapers symmetrically in width from `width_base` at the bed to
        `width_tip` at the curved raptor beak (positive pyramidal draft -> 100% support-free!), with smooth
        B-spline sickle curvature (min radius > 1.2 mm) and verified 0.60-0.70 mm x 45° faceted silhouette chamfers!
        """
        u_gap = 0.15
        u_ctr = u_gap + r_in
        u_in = u_gap + 2.0 * r_in
        u_out = u_in + wall
        v_floor = y_bed + 2.00
        v_ctr = v_floor + r_in

        # Sweeping 14°-tilted raptor-claw beak nose (R = 0.90 mm -> allows crisp 0.60-0.65 mm faceted chamfers!)
        r_tip = 0.90
        u_tc = u_in - 1.50
        v_tc = v_ctr + r_in + 0.70
        u_heel = u_out - 2.65
        a_tip = math.radians(14.0)
        ca, sa = math.cos(a_tip), math.sin(a_tip)

        p_root_bot  = App.Vector(-anchor_depth, y_bed, 0.0)
        p_heel      = App.Vector(u_heel,        y_bed, 0.0)
        p_horn_top  = App.Vector(u_tc - r_tip * sa, v_tc + r_tip * ca, 0.0)
        p_horn_tip  = App.Vector(u_tc - r_tip * ca, v_tc - r_tip * sa, 0.0)
        p_horn_bot  = App.Vector(u_tc + r_tip * sa, v_tc - r_tip * ca, 0.0)
        v_ci = min(v_ctr, y_anchor_top)
        u_ci = u_ctr - math.sqrt(max(0.0, r_in * r_in - (v_ctr - v_ci) ** 2))
        p_cradle_o  = App.Vector(u_in,          v_ctr, 0.0)
        p_cradle_b  = App.Vector(u_ctr,         v_floor, 0.0)
        p_cradle_i  = App.Vector(u_ci,          v_ci,  0.0)
        p_root_top  = App.Vector(-anchor_depth, y_anchor_top, 0.0)
        p_wall_top  = App.Vector(u_gap,         y_anchor_top, 0.0)

        # 1. Flat bed heel + smooth sweeping outer sickle spine (`e_dorsal`, strictly >= y_bed!)
        e_bed = Part.makeLine(p_root_bot, p_heel)
        e_dorsal = make_bspline_interp_xy([
            (p_heel.x,      p_heel.y),
            (u_heel + 1.05, y_bed + 0.50),
            (u_out - 0.15,  y_bed + 2.05),
            (u_out + 0.35,  v_ctr - 0.05),
            (u_out - 0.20,  v_ctr + 0.80 * r_in),
            (u_in + 0.45,   v_tc + r_tip + 0.45),
            (p_horn_top.x,  p_horn_top.y),
        ])

        # 2. Smoothly rounded raptor-beak nose (`e_horn_nose`)
        e_horn_nose = Part.Arc(p_horn_top, p_horn_tip, p_horn_bot).toShape()

        # 3. Concave bionic hook throat curving smoothly into exact circular wire cradle
        e_throat = make_bspline_interp_xy([
            (p_horn_bot.x, p_horn_bot.y),
            (u_in - 0.35,  v_ctr + 0.55 * r_in),
            (p_cradle_o.x, p_cradle_o.y),
        ])
        e_cradle = Part.Arc(p_cradle_o, p_cradle_b, p_cradle_i).toShape()
        if y_anchor_top > v_ctr + 0.05:
            e_inner_ret = [Part.makeLine(p_cradle_i, p_wall_top), Part.makeLine(p_wall_top, p_root_top)]
        else:
            e_inner_ret = [Part.makeLine(p_cradle_i, p_root_top)]
        e_back = Part.makeLine(p_root_top, p_root_bot)

        talon_wire = Part.Wire([e_bed, e_dorsal, e_horn_nose, e_throat, e_cradle] + e_inner_ret + [e_back])
        talon = Part.Face(talon_wire).extrude(App.Vector(0.0, 0.0, width_base))

        # 4. Symmetric inward axial raptor-claw taper (wide organic root -> sleek curved talon tip, ~8° positive draft!)
        #    Right-hand rule around +X: +ang_tap tilts +Y toward +Z (inward from z=0); -ang_tap tilts +Y toward -Z!
        v_top = v_tc + r_tip + 0.60
        ang_tap = math.degrees(math.atan(0.5 * (width_base - width_tip) / (v_top - y_bed)))
        cut_l = Part.makeBox(40.0, 40.0, 20.0, App.Vector(-10.0, y_bed - 5.0, -20.0))
        cut_l.rotate(App.Vector(0.0, y_bed - 0.5, 0.0), App.Vector(1.0, 0.0, 0.0), +ang_tap)
        cut_r = Part.makeBox(40.0, 40.0, 20.0, App.Vector(-10.0, y_bed - 5.0, width_base))
        cut_r.rotate(App.Vector(0.0, y_bed - 0.5, width_base), App.Vector(1.0, 0.0, 0.0), -ang_tap)
        talon = talon.cut(cut_l).cut(cut_r)

        # 5. Signature Lasius 0.60-0.70 mm x 45° faceted silhouette chamfers around BOTH complete tapered flank loops!
        flank_faces = [
            fa for fa in talon.Faces
            if "Plane" in str(type(fa.Surface)) and abs(fa.normalAt(0, 0).z) > 0.90
        ]
        all_flank_e = [e for fa in flank_faces for e in fa.Edges]
        ch_applied = 0.0
        for c_val in (0.70, 0.65, 0.60, 0.55, 0.50):
            try:
                cand = talon.makeChamfer(c_val, all_flank_e)
                if cand.isValid() and len(cand.Solids) == 1:
                    talon = cand
                    ch_applied = c_val
                    break
            except Exception:
                pass
        assert ch_applied > 0.0, "Coxa bionic talon silhouette chamfer failed!"
        return talon.removeSplitter(), ch_applied

    # 12a. Coxa Bionic Talon #1 — Bridge Lower Cheek (s_clean_f, flat on y_c = 0.00, tangent to S-curve!)
    clip1_local, ch_c1 = make_coxa_bionic_talon_clip(
        width_base=COXA_CLIP1_W,
        width_tip=COXA_CLIP1_W_TIP,
        r_in=COXA_CLIP1_R_IN,
        wall=COXA_CLIP1_WALL,
        y_bed=0.00,
        y_anchor_top=5.00,
        anchor_depth=1.40,
    )
    ang1 = math.radians(COXA_CLIP1_ANG_DEG)
    tx1, tz1 = math.cos(ang1), math.sin(ang1)    # S-curve tangent (+x_c, +z_c)
    nx1, nz1 = math.sin(ang1), -math.cos(ang1)   # Outward normal (+x_c, -z_c)
    ox1 = COXA_CLIP1_X_SURF - 0.5 * COXA_CLIP1_W * tx1
    oz1 = COXA_CLIP1_Z_SURF - 0.5 * COXA_CLIP1_W * tz1
    mat1 = App.Matrix()
    mat1.A11, mat1.A12, mat1.A13, mat1.A14 = nx1, 0.0, tx1, ox1
    mat1.A21, mat1.A22, mat1.A23, mat1.A24 = 0.0, 1.0, 0.0, 0.0
    mat1.A31, mat1.A32, mat1.A33, mat1.A34 = nz1, 0.0, tz1, oz1
    clip1 = clip1_local.transformGeometry(mat1)
    shape = shape.fuse(clip1)

    # 12b. Coxa Bionic Talon #2 — Rear Cage Lower Rail (z_c = -4.15, flat on y_c = 0.05, clears Tier-1 A-Truss!)
    clip2_local, ch_c2 = make_coxa_bionic_talon_clip(
        width_base=COXA_CLIP2_W,
        width_tip=COXA_CLIP2_W_TIP,
        r_in=COXA_CLIP2_R_IN,
        wall=COXA_CLIP2_WALL,
        y_bed=0.05,
        y_anchor_top=5.35,
        anchor_depth=1.95,
    )
    # Map (u -> -z_c from -4.15, v -> y_c, w -> x_c from COXA_CLIP2_X - 0.5*W)
    mat2 = App.Matrix()
    mat2.A11, mat2.A12, mat2.A13, mat2.A14 =  0.0, 0.0, 1.0, COXA_CLIP2_X - 0.5 * COXA_CLIP2_W
    mat2.A21, mat2.A22, mat2.A23, mat2.A24 =  0.0, 1.0, 0.0, 0.0
    mat2.A31, mat2.A32, mat2.A33, mat2.A34 = -1.0, 0.0, 0.0, -4.15
    clip2 = clip2_local.transformGeometry(mat2)
    shape = shape.fuse(clip2)
    print(
        f"  Added 2x support-free Tapered BIONIC CLAW Cable Talons along Coxa -z_c (-Y_leg) flank "
        f"(chamfers: #1={ch_c1:.2f} mm, #2={ch_c2:.2f} mm; Clip #3 removed for free Inter-Leg Bay S-loop)."
    )

    cand_clean = shape.removeSplitter()
    if cand_clean.isValid() and len(cand_clean.Solids) == 1 and abs(cand_clean.Volume - shape.Volume) < 1.0:
        shape = cand_clean
    return shape


if __name__ in ("__main__", "generate_coxa"):
    shape_v2 = build_coxa_bracket_v2_shape()
    print(
        f"Coxa v2 Valid: {shape_v2.isValid()}, Solids: {len(shape_v2.Solids)}, "
        f"Volume: {shape_v2.Volume:.1f} mm^3, Mass (PETG): {shape_v2.Volume * 1.27 / 1000.0:.1f} g"
    )

    os.makedirs(os.path.dirname(v2_coxa_path), exist_ok=True)

    doc = App.newDocument("coxa")
    obj = doc.addObject("Part::Feature", "Coxa")
    obj.Label = "Coxa v2 (Monolithic Joint Segment & Lightweight Truss)"
    obj.Shape = shape_v2

    doc.recompute()
    doc.saveAs(v2_coxa_path)
    print(f"Saved FreeCAD model: {v2_coxa_path}")

    if DO_EXPORT:
        os.makedirs(export_step_dir, exist_ok=True)
        os.makedirs(export_stl_dir, exist_ok=True)
        shape_v2.exportStep(step_coxa_path)
        shape_v2.exportStl(stl_coxa_path)
        print(f"Exported STEP & STL: {step_coxa_path}, {stl_coxa_path}")

    App.closeDocument("coxa")
    sys.exit(0)
