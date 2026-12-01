#!/usr/bin/env python3
"""
Generate Lasius Hexapod Bionic Lightweight Monolithic Femur v2.1 (Variant A: "Skelett-Wangen")
===============================================================================================
- Double-ended open-end wrench ("zweiseitiger Maulschlüssel") topology with slimmed central
  ADS1115 capsule (28.60 mm waist width vs. 44.00 mm v2.0 baseline, -35% width) and
  through-cut 45-degree dual-triangle bionic truss windows in all 4 U-fork cheeks matching
  the visual DNA of `coxa.FCStd` and `tibia.FCStd`.
- Preserves 100% of frozen kinematic & COTS mounting interfaces:
  * Pivot-to-pivot length: L = 100.00 mm (X = 0.00 to X = 100.00 mm)
  * End head radius: R = 15.80 mm (Total length = 131.60 mm, End height = 31.60 mm)
  * Inner U-jaw span: Y = -22.00 mm rear to Y = +27.00 mm front (Y_mid = +2.50 mm, 1.00 mm symmetrical Coxa gap)
  * Recessed Ø25.30 x 2.30 mm front servo horn pockets (Y = 27.00..29.30 mm), outer front face Y = +33.00 mm
  * Deep 4.00 mm rear 684ZZ bearing seats (Y = -25.65..-21.65 mm) + integrated inner collar (Y = -21.35 mm)
  * Pivot bores: 2x Ø8.00 mm front hub bores + 2x 4 Ø2.00 mm horn bores on Ø16.00 mm BCD
- Encapsulated dust-sealed ADS1115 16-bit ADC chamber (32.0 x 23.0 mm, t_seal >= 1.60 mm)
  with identical Option C support cradles & centering pins (PCB at X=50, Y=2.5, Z=-4.80)
- Matching slim monolithic draped cover (`femur_cover.FCStd`) with 4x Ruthex M2 inserts
- Integrated dual 12.0 x 6.5 mm stadium cable tunnels with R = 1.50 mm chafe-prevention
  mouth fillets and micro zip-tie saddles.
"""

import math
import os
import sys
import FreeCAD as App
import Part

repo_root = "/home/bjoern/Workspace/Hexapods/lasius"
models_dir = f"{repo_root}/hardware/mechanics/models/custom/v2/parts/femur"
DO_EXPORT = ("--export" in sys.argv)
export_step_dir = f"{repo_root}/hardware/mechanics/export/step/custom/v2/parts/femur"
export_stl_dir = f"{repo_root}/hardware/mechanics/export/stl/custom/v2/parts/femur"

fcstd_femur_path = f"{models_dir}/femur.FCStd"
step_femur_path = f"{export_step_dir}/femur.step"
stl_femur_path = f"{export_stl_dir}/femur.stl"

# Shared canonical v2.1 Femur constants (imported by cover/assembly scripts if desired)
L_FEMUR = 100.00
R_END = 15.80
Z_WAIST = 10.60

Y_REAR_OUT = -28.00
Y_REAR_SEAT = -25.65
Y_REAR_IN = -22.00
Y_REAR_COLLAR = -21.35
Y_FRONT_IN = 27.00
Y_FRONT_HORN_SEAT = 29.30
Y_FRONT_SEAT = 31.50
Y_FRONT_OUT = 33.00
Y_MID = 0.5 * (Y_REAR_IN + Y_FRONT_IN)  # +2.50 mm

WAIST_HALF_W = 14.30      # 28.60 mm central capsule width (Y in [-11.80, +16.80])
CHAMBER_X_MIN = 34.00
CHAMBER_X_MAX = 66.00
CHAMBER_HALF_Y = 11.50    # 23.00 mm inner chamber width (ADS1115 PCB = 17.0 mm -> +3.0 mm/side)
CHAMBER_Z_FLOOR = -8.00   # 3.20 mm clearance under Z = -4.80 mm PCB; >= 2.60 mm solid bottom chord
LID_Z_FLOOR = 8.00        # >= 2.60 mm solid top chord rim

SCREW_COORDS = [
    (31.8, Y_MID - 10.6),
    (31.8, Y_MID + 10.6),
    (68.2, Y_MID - 10.6),
    (68.2, Y_MID + 10.6),
]

PIN_COORDS = [
    (39.90, Y_MID + 5.30),
    (60.10, Y_MID + 5.30),
]


def make_filleted_polygon_2d(pts, r_list):
    """Construct a planar Part.Face in XY plane from CCW vertices with per-corner fillets."""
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
    """Map an XY face to XZ plane at Y = y_pos and extrude by y_extrude along Y."""
    edges = []
    for e in face_xy.OuterWire.Edges:
        pts = [App.Vector(v.Point.x, y_pos, v.Point.y) for v in e.Vertexes]
        if "Line" in str(type(e.Curve)):
            edges.append(Part.makeLine(pts[0], pts[1]))
        else:
            pm = e.valueAt(0.5 * (e.FirstParameter + e.LastParameter))
            edges.append(Part.Arc(pts[0], App.Vector(pm.x, y_pos, pm.y), pts[1]).toShape())
    return Part.Face(Part.Wire(edges)).extrude(App.Vector(0.0, y_extrude, 0.0))


def make_truss_chamfer_xz(face_xy, y_surface, out_dir, c=0.55, overshoot=0.80):
    """Exact 45° chamfer frustum cutter for an XZ truss window mouth at Y = y_surface.
    out_dir = +1.0 for outer normal +Y, -1.0 for outer normal -Y.
    """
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


def make_s_curve_2d(x0, y0, x1, y1, z):
    """Exact G1 tangent-continuous S-curve from (x0, y0) to (x1, y1) with horizontal end tangents."""
    dx = x1 - x0
    dy = y1 - y0
    dx_h = 0.5 * abs(dx)
    dy_h = 0.5 * abs(dy)
    r_arc = (dx_h**2 + dy_h**2) / (2.0 * dy_h)
    theta = math.asin(dx_h / r_arc)
    sx = 1.0 if dx >= 0 else -1.0
    sy = 1.0 if dy >= 0 else -1.0

    xm = 0.5 * (x0 + x1)
    ym = 0.5 * (y0 + y1)

    p0 = App.Vector(x0, y0, z)
    pm1 = App.Vector(
        x0 + sx * r_arc * math.sin(0.5 * theta),
        y0 + sy * (r_arc - r_arc * math.cos(0.5 * theta)),
        z,
    )
    p_inf = App.Vector(xm, ym, z)
    pm2 = App.Vector(
        x1 - sx * r_arc * math.sin(0.5 * theta),
        y1 - sy * (r_arc - r_arc * math.cos(0.5 * theta)),
        z,
    )
    p1 = App.Vector(x1, y1, z)

    return [
        Part.Edge(Part.ArcOfCircle(p0, pm1, p_inf)),
        Part.Edge(Part.ArcOfCircle(p_inf, pm2, p1)),
    ]


def make_rounded_rect_z(x_min, x_max, y_min, y_max, r_corner, z_min, z_max):
    k = r_corner * (1.0 - 1.0 / math.sqrt(2.0))
    pts = [
        (x_min + r_corner, y_max),
        (x_max - r_corner, y_max),
        (x_max - k, y_max - k),
        (x_max, y_max - r_corner),
        (x_max, y_min + r_corner),
        (x_max - k, y_min + k),
        (x_max - r_corner, y_min),
        (x_min + r_corner, y_min),
        (x_min + k, y_min + k),
        (x_min, y_min + r_corner),
        (x_min, y_max - r_corner),
        (x_min + k, y_max - k),
    ]
    v = [App.Vector(px, py, z_min) for px, py in pts]
    edges = [
        Part.makeLine(v[0], v[1]),
        Part.Edge(Part.ArcOfCircle(v[1], v[2], v[3])),
        Part.makeLine(v[3], v[4]),
        Part.Edge(Part.ArcOfCircle(v[4], v[5], v[6])),
        Part.makeLine(v[6], v[7]),
        Part.Edge(Part.ArcOfCircle(v[7], v[8], v[9])),
        Part.makeLine(v[9], v[10]),
        Part.Edge(Part.ArcOfCircle(v[10], v[11], v[0])),
    ]
    return Part.Face(Part.Wire(edges)).extrude(App.Vector(0.0, 0.0, z_max - z_min))


def build_femur_shapes():
    # =========================================================================
    # 1. Side Silhouette (X-Z Plane): G1-Continuous Slim Hourglass Profile
    # =========================================================================
    R_vz = (50.0**2 + Z_WAIST**2 - R_END**2) / (2.0 * (R_END - Z_WAIST))
    Z_c = R_vz + Z_WAIST
    xt = R_END * (50.0 / (R_vz + R_END))
    zt = R_END * (Z_c / (R_vz + R_END))

    p_tl = App.Vector(xt, 0.0, zt)
    p_tr = App.Vector(L_FEMUR - xt, 0.0, zt)
    p_bl = App.Vector(xt, 0.0, -zt)
    p_br = App.Vector(L_FEMUR - xt, 0.0, -zt)

    e_xz = [
        Part.Edge(Part.ArcOfCircle(p_tl, App.Vector(-R_END, 0.0, 0.0), p_bl)),
        Part.Edge(Part.ArcOfCircle(p_bl, App.Vector(50.0, 0.0, -Z_WAIST), p_br)),
        Part.Edge(Part.ArcOfCircle(p_br, App.Vector(L_FEMUR + R_END, 0.0, 0.0), p_tr)),
        Part.Edge(Part.ArcOfCircle(p_tr, App.Vector(50.0, 0.0, Z_WAIST), p_tl)),
    ]
    envelope_xz = Part.Face(Part.Wire(e_xz)).extrude(App.Vector(0.0, 72.0, 0.0))
    envelope_xz.translate(App.Vector(0.0, -32.0, 0.0))

    # =========================================================================
    # 2. Top Silhouette (X-Y Plane): Double-Ended Wrench with Sleek 28.6 mm Waist
    # =========================================================================
    # Outer shoulders hold full 61.0 mm jaw width up to X = 23.50 / 76.50 mm
    # (reinforcing the U-throat shoulder neck around X = 27.8 mm against bending
    # stress concentration), then sweep via G1 S-curves into the slim 28.60 mm
    # central ADS1115 capsule (X in [39.50, 60.50], Y in [-11.80, +16.80]).
    z0 = -20.0
    x0, x1 = -18.0, 118.0
    x_sh_l, x_cap_l = 23.50, 39.50
    x_cap_r, x_sh_r = 60.50, 76.50
    yf_waist = Y_MID + WAIST_HALF_W  # +16.80
    yr_waist = Y_MID - WAIST_HALF_W  # -11.80

    edges_xy = [
        Part.makeLine(App.Vector(x0, Y_FRONT_OUT, z0), App.Vector(x_sh_l, Y_FRONT_OUT, z0)),
        *make_s_curve_2d(x_sh_l, Y_FRONT_OUT, x_cap_l, yf_waist, z0),
        Part.makeLine(App.Vector(x_cap_l, yf_waist, z0), App.Vector(x_cap_r, yf_waist, z0)),
        *make_s_curve_2d(x_cap_r, yf_waist, x_sh_r, Y_FRONT_OUT, z0),
        Part.makeLine(App.Vector(x_sh_r, Y_FRONT_OUT, z0), App.Vector(x1, Y_FRONT_OUT, z0)),
        Part.makeLine(App.Vector(x1, Y_FRONT_OUT, z0), App.Vector(x1, Y_REAR_OUT, z0)),
        Part.makeLine(App.Vector(x1, Y_REAR_OUT, z0), App.Vector(x_sh_r, Y_REAR_OUT, z0)),
        *make_s_curve_2d(x_sh_r, Y_REAR_OUT, x_cap_r, yr_waist, z0),
        Part.makeLine(App.Vector(x_cap_r, yr_waist, z0), App.Vector(x_cap_l, yr_waist, z0)),
        *make_s_curve_2d(x_cap_l, yr_waist, x_sh_l, Y_REAR_OUT, z0),
        Part.makeLine(App.Vector(x_sh_l, Y_REAR_OUT, z0), App.Vector(x0, Y_REAR_OUT, z0)),
        Part.makeLine(App.Vector(x0, Y_REAR_OUT, z0), App.Vector(x0, Y_FRONT_OUT, z0)),
    ]
    envelope_xy = Part.Face(Part.Wire(edges_xy)).extrude(App.Vector(0.0, 0.0, 40.0))
    base_solid = envelope_xz.common(envelope_xy)

    # =========================================================================
    # 3. Cut the Two U-Openings (Frozen Kinematic Clearances)
    # =========================================================================
    def make_u_cutout(x_throat, x_outer, r_fillet=6.0, z_min=-22.0, z_max=22.0):
        y1, y2 = Y_REAR_IN, Y_FRONT_IN
        k = r_fillet / math.sqrt(2.0)
        if x_outer < x_throat:
            xc = x_throat - r_fillet
            pts = [
                App.Vector(x_outer, y2, z_min),
                App.Vector(xc, y2, z_min),
                App.Vector(xc + k, y2 - r_fillet + k, z_min),
                App.Vector(x_throat, y2 - r_fillet, z_min),
                App.Vector(x_throat, y1 + r_fillet, z_min),
                App.Vector(xc + k, y1 + r_fillet - k, z_min),
                App.Vector(xc, y1, z_min),
                App.Vector(x_outer, y1, z_min),
            ]
        else:
            xc = x_throat + r_fillet
            pts = [
                App.Vector(x_outer, y2, z_min),
                App.Vector(xc, y2, z_min),
                App.Vector(xc - k, y2 - r_fillet + k, z_min),
                App.Vector(x_throat, y2 - r_fillet, z_min),
                App.Vector(x_throat, y1 + r_fillet, z_min),
                App.Vector(xc - k, y1 + r_fillet - k, z_min),
                App.Vector(xc, y1, z_min),
                App.Vector(x_outer, y1, z_min),
            ]
        edges = [
            Part.makeLine(pts[0], pts[1]),
            Part.Edge(Part.ArcOfCircle(pts[1], pts[2], pts[3])),
            Part.makeLine(pts[3], pts[4]),
            Part.Edge(Part.ArcOfCircle(pts[4], pts[5], pts[6])),
            Part.makeLine(pts[6], pts[7]),
            Part.makeLine(pts[7], pts[0]),
        ]
        return Part.Face(Part.Wire(edges)).extrude(App.Vector(0.0, 0.0, z_max - z_min))

    base_solid = base_solid.cut(make_u_cutout(26.00, -20.0, 6.0))
    base_solid = base_solid.cut(make_u_cutout(74.00, 120.0, 6.0))

    # =========================================================================
    # 4. Style-Guide §4.1 Tactile & Stress-Relief Exterior Fillets (BEFORE cuts)
    # =========================================================================
    # Applied on the clean unbroken G1-continuous outer silhouette before lid rebate & cheek
    # windows: filleting the bottom outer silhouette edges automatically propagates around the
    # entire G1-tangent perimeter (bottom hourglass -> end circular heads -> top hourglass),
    # delivering a smooth R = 1.00 mm organic edge break that directly relieves the curved
    # shoulder-neck bending stress concentration (X ~ 27.8 mm) while preserving full bed
    # contact on Y = -28.00 mm and a crisp 1.60 mm cover seating wall above LID_Z_FLOOR = 8.00 mm.
    outer_loop_edges = []
    for e in base_solid.Edges:
        bb = e.BoundBox
        is_inner_u = (
            (-22.1 < bb.YMin and bb.YMax < 27.1)
            and (bb.XMax < 26.2 or bb.XMin > 73.8)
        )
        if not is_inner_u and bb.ZMax < -10.0:
            outer_loop_edges.append(e)
    if outer_loop_edges:
        f_ext = base_solid.makeFillet(1.00, outer_loop_edges)
        assert f_ext.isValid() and len(f_ext.Solids) == 1, "Outer silhouette fillet failed!"
        base_solid = f_ext
        print(f"  Applied R = 1.00 mm G1-propagated outer silhouette/neck fillets ({len(outer_loop_edges)} seed edges).")

    # =========================================================================
    # 5. Integrated Inner 684ZZ Bearing Support Collars (Frozen)
    # =========================================================================
    for px in (0.0, 100.0):
        collar = Part.makeCylinder(
            7.00,
            Y_REAR_COLLAR - Y_REAR_IN,
            App.Vector(px, Y_REAR_IN, 0.0),
            App.Vector(0.0, 1.0, 0.0),
        )
        base_solid = base_solid.fuse(collar)

    # =========================================================================
    # 6. Variant A ("Skelett-Wangen"): Bionic 45-Degree Cheek Truss Windows
    #    & Sealed Capsule Side Chevron Relief (Style-Guide Section 3)
    # =========================================================================
    # - 4x through-cut dual-triangle 45-degree truss windows in the U-fork cheeks
    #   (X in [14.5, 25.2] & [74.8, 85.5], R = 1.40 mm corner fillets, 2.50 mm central rib,
    #   >= 3.2 mm solid top/bottom chords, full R = 14.5 mm circular boss around hubs).
    #   Prints 100% support-free when lying flat on rear cheek (Y = -28.0 mm)!
    R_WIN = 1.40
    cheek_polys = [
        # Left cheek (Hip -> Waist): upper & lower bionic triangles
        [App.Vector(14.50,  1.60, 0.0), App.Vector(25.20,  1.60, 0.0), App.Vector(14.50,  9.40, 0.0)],
        [App.Vector(14.50, -1.60, 0.0), App.Vector(14.50, -9.40, 0.0), App.Vector(25.20, -1.60, 0.0)],
        # Right cheek (Waist -> Knee): mirrored upper & lower triangles
        [App.Vector(85.50,  1.60, 0.0), App.Vector(85.50,  9.40, 0.0), App.Vector(74.80,  1.60, 0.0)],
        [App.Vector(85.50, -1.60, 0.0), App.Vector(74.80, -1.60, 0.0), App.Vector(85.50, -9.40, 0.0)],
    ]
    for poly in cheek_polys:
        face = make_filleted_polygon_2d(poly, R_WIN)
        base_solid = base_solid.cut(extrude_face_xz(face, 26.0, 10.0))
        base_solid = base_solid.cut(extrude_face_xz(face, -30.0, 10.0))
        # 0.55 mm x 45° outer mouth chamfers along all 45° cheek truss struts (front +33.0 & bed -28.0)
        base_solid = base_solid.cut(make_truss_chamfer_xz(face, Y_FRONT_OUT, +1.0, c=0.55))
        base_solid = base_solid.cut(make_truss_chamfer_xz(face, Y_REAR_OUT,  -1.0, c=0.55))

    # Subtle 1.20 mm sculpted 45-degree side chevron relief on the slim central capsule
    # (preserves unbroken t_seal = 1.60 mm dust-tight inner wall around ADS1115 chamber!)
    p_cap_rel = [
        App.Vector(40.50, -5.60, 0.0),
        App.Vector(59.50, -5.60, 0.0),
        App.Vector(50.00,  3.90, 0.0),
    ]
    f_cap_rel = make_filleted_polygon_2d(p_cap_rel, 1.50)
    y_seal_f = Y_MID + CHAMBER_HALF_Y + 1.60  # +15.60 (1.20 mm relief from +16.80)
    y_seal_r = Y_MID - CHAMBER_HALF_Y - 1.60  # -10.60 (1.20 mm relief from -11.80)
    base_solid = base_solid.cut(extrude_face_xz(f_cap_rel, y_seal_f, 10.0))
    base_solid = base_solid.cut(extrude_face_xz(f_cap_rel, -22.0, y_seal_r - (-22.0)))
    # Matching 0.55 mm x 45° outer mouth chamfers on both capsule side chevron reliefs (+16.80 & -11.80)
    base_solid = base_solid.cut(make_truss_chamfer_xz(f_cap_rel, y_seal_f + 1.20, +1.0, c=0.55))
    base_solid = base_solid.cut(make_truss_chamfer_xz(f_cap_rel, y_seal_r - 1.20, -1.0, c=0.55))

    # =========================================================================
    # 7. Frozen Pivot Hub Bores (2x Ø8.0 mm), Horn Pockets & 684ZZ Bearing Seats
    # =========================================================================
    for px in (0.0, 100.0):
        hub_front = Part.makeCylinder(4.00, 20.0, App.Vector(px, 20.0, 0.0), App.Vector(0.0, 1.0, 0.0))
        horn_pocket = Part.makeCylinder(
            12.65,
            Y_FRONT_HORN_SEAT - Y_FRONT_IN,
            App.Vector(px, Y_FRONT_IN, 0.0),
            App.Vector(0.0, 1.0, 0.0),
        )
        base_solid = base_solid.cut(hub_front).cut(horn_pocket)

        for dx, dz in [(8.0, 0.0), (-8.0, 0.0), (0.0, 8.0), (0.0, -8.0)]:
            horn_cyl = Part.makeCylinder(1.00, 20.0, App.Vector(px + dx, 20.0, dz), App.Vector(0.0, 1.0, 0.0))
            m2_cbore = Part.makeCylinder(
                2.15,
                Y_FRONT_OUT - Y_FRONT_SEAT + 0.1,
                App.Vector(px + dx, Y_FRONT_SEAT, dz),
                App.Vector(0.0, 1.0, 0.0),
            )
            base_solid = base_solid.cut(horn_cyl).cut(m2_cbore)

        rear_lip_bore = Part.makeCylinder(3.30, 10.0, App.Vector(px, -30.0, 0.0), App.Vector(0.0, 1.0, 0.0))
        rear_bearing_seat = Part.makeCylinder(4.025, 4.00, App.Vector(px, -21.65, 0.0), App.Vector(0.0, -1.0, 0.0))
        spot_rear = Part.makeCylinder(
            4.80,
            Y_REAR_SEAT - Y_REAR_OUT + 0.1,
            App.Vector(px, Y_REAR_SEAT, 0.0),
            App.Vector(0.0, -1.0, 0.0),
        )
        base_solid = base_solid.cut(rear_lip_bore).cut(rear_bearing_seat).cut(spot_rear)

    # =========================================================================
    # 8. Encapsulated Slim ADS1115 Chamber, Cover Rebate & Option C Pins
    # =========================================================================
    lid_prism = make_rounded_rect_z(
        29.2, 70.8, Y_MID - 13.6, Y_MID + 13.6, 3.6, LID_Z_FLOOR, 20.0
    )
    chamber_pocket = make_rounded_rect_z(
        CHAMBER_X_MIN,
        CHAMBER_X_MAX,
        Y_MID - CHAMBER_HALF_Y,
        Y_MID + CHAMBER_HALF_Y,
        3.2,
        CHAMBER_Z_FLOOR,
        20.0,
    )
    base_solid = base_solid.cut(lid_prism).cut(chamber_pocket)

    # Option C Support Cradles & Vertical Centering Pins (PCB at Z = -4.80 mm)
    z_pcb_bot = -4.80
    cradle_h = z_pcb_bot - CHAMBER_Z_FLOOR  # 3.20 mm
    cradle_1 = Part.makeBox(6.5, 8.0, cradle_h, App.Vector(36.0, Y_MID + 0.5, CHAMBER_Z_FLOOR))
    cradle_2 = Part.makeBox(6.5, 8.0, cradle_h, App.Vector(57.5, Y_MID + 0.5, CHAMBER_Z_FLOOR))
    base_solid = base_solid.fuse(cradle_1).fuse(cradle_2)

    for px_pin, py_pin in PIN_COORDS:
        c_pin = Part.makeCylinder(1.075, 2.20, App.Vector(px_pin, py_pin, z_pcb_bot))
        c_tip = Part.makeCone(1.075, 0.72, 0.40, App.Vector(px_pin, py_pin, z_pcb_bot + 2.20))
        base_solid = base_solid.fuse(c_pin).fuse(c_tip)

    # 4x blind Ruthex M2 heat-set insert pockets (Ø3.20 x 4.30 mm) + Ø2.10 mm screw tip clearance bore
    for sx, sy in SCREW_COORDS:
        m2_ruthex = Part.makeCylinder(1.60, 4.40, App.Vector(sx, sy, LID_Z_FLOOR - 4.30))
        m2_clear = Part.makeCylinder(1.05, 5.60, App.Vector(sx, sy, LID_Z_FLOOR - 5.50))
        base_solid = base_solid.cut(m2_ruthex).cut(m2_clear)

    # =========================================================================
    # 9. Integrated Cable Channels (12.0 x 6.5 mm Stadium Ducts) & Zip-Tie Saddles
    # =========================================================================
    def make_cable_tunnel_x(x_start, x_end, y_center, z_center, width_y=12.0, height_z=6.5):
        r = 0.5 * height_z
        dy_half = 0.5 * width_y - r
        box = Part.makeBox(
            x_end - x_start,
            2.0 * dy_half,
            height_z,
            App.Vector(x_start, y_center - dy_half, z_center - r),
        )
        c1 = Part.makeCylinder(r, x_end - x_start, App.Vector(x_start, y_center - dy_half, z_center), App.Vector(1, 0, 0))
        c2 = Part.makeCylinder(r, x_end - x_start, App.Vector(x_start, y_center + dy_half, z_center), App.Vector(1, 0, 0))
        return box.fuse(c1).fuse(c2)

    tunnel_l = make_cable_tunnel_x(25.0, 35.5, Y_MID, -1.0)
    tunnel_r = make_cable_tunnel_x(64.5, 75.0, Y_MID, -1.0)
    base_solid = base_solid.cut(tunnel_l).cut(tunnel_r)

    # R = 1.50 mm chafe-prevention mouth fillets on all 4 cable tunnel openings
    mouth_xs = (26.00, CHAMBER_X_MIN, CHAMBER_X_MAX, 74.00)
    tunnel_mouth_edges = []
    for e in base_solid.Edges:
        bb = e.BoundBox
        if abs(bb.XMax - bb.XMin) < 0.05 and any(abs(bb.XMin - mx) < 0.08 for mx in mouth_xs):
            if bb.YMin >= Y_MID - 6.20 and bb.YMax <= Y_MID + 6.20 and bb.ZMin >= -4.40 and bb.ZMax <= 2.40:
                tunnel_mouth_edges.append(e)
    print(f"  Applying R = 1.50 mm chafe-prevention fillets to {len(tunnel_mouth_edges)} cable tunnel mouth edges...")
    assert len(tunnel_mouth_edges) >= 16, f"Expected >= 16 tunnel mouth edges, got {len(tunnel_mouth_edges)}"
    filleted = base_solid.makeFillet(1.50, tunnel_mouth_edges)
    assert filleted.isValid() and len(filleted.Solids) == 1, "Cable tunnel mouth fillet produced invalid solid!"
    base_solid = filleted

    # Station 2: Micro zip-tie saddles centered in bulkhead tunnel floors (for 2.5 mm cable ties)
    for sx in (28.0, 30.5, 68.2, 70.7):
        base_solid = base_solid.cut(Part.makeBox(1.30, 2.80, 10.0, App.Vector(sx, Y_MID - 1.40, -10.0)))

    base_solid = base_solid.removeSplitter()
    assert base_solid.isValid() and len(base_solid.Solids) == 1, "Femur_Body solid invalid!"
    return base_solid


_is_main = (__name__ in ("__main__", "generate_femur")) or (
    len(sys.argv) > 1 and os.path.basename(sys.argv[1]) == os.path.basename(__file__)
)
if _is_main and not getattr(sys, "_generate_femur_ran", False):
    sys._generate_femur_ran = True
    import traceback
    try:
        print("--- Generating Lasius Bionic Lightweight Femur v2.1 (Variant A: Skelett-Wangen) ---")
        femur_body = build_femur_shapes()
        mass_g = (femur_body.Volume / 1000.0) * 1.27
        print(
            f"Femur_Body Valid: {femur_body.isValid()}, Solids: {len(femur_body.Solids)}, "
            f"Volume: {femur_body.Volume:.1f} mm^3 ({mass_g:.2f} g PETG solid), BB: {femur_body.BoundBox}"
        )

        os.makedirs(models_dir, exist_ok=True)
        if DO_EXPORT:
            os.makedirs(export_step_dir, exist_ok=True)
            os.makedirs(export_stl_dir, exist_ok=True)

        try:
            App.closeDocument("femur")
        except Exception:
            pass

        doc = App.newDocument("femur")
        obj_body = doc.addObject("Part::Feature", "Femur_Body")
        obj_body.Label = "Femur Housing v2.1 (Bionic Skeleton-Cheek Monolithic, PETG)"
        obj_body.Shape = femur_body

        if hasattr(obj_body, "ViewObject") and obj_body.ViewObject is not None:
            obj_body.ViewObject.Visibility = True
            obj_body.ViewObject.ShapeColor = (0.12, 0.35, 0.65)

        doc.recompute()
        doc.saveAs(fcstd_femur_path)
        print(f"✔ Saved FreeCAD model: {fcstd_femur_path}")

        if DO_EXPORT:
            femur_body.exportStep(step_femur_path)
            femur_body.exportStl(stl_femur_path)
            print(f"✔ Exported STEP: {step_femur_path}")
            print(f"✔ Exported STL:  {stl_femur_path}")

        App.closeDocument("femur")
        print("✔ Femur v2.1 Generation Complete")
    except Exception:
        traceback.print_exc()
        os._exit(1)
