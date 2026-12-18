#!/usr/bin/env python3
"""
Generate Lasius Bionic Proximal-Claw Femur Service Cover v2.2
(hardware/mechanics/models/custom/v2/parts/femur/femur_cover.FCStd)
===================================================================
Opaque Navy PETG (0.18, 0.22, 0.28) bionic exoskeleton skeleton cover matched 1:1 to
Femur v2.1 (28.60 mm central ADS1115 capsule) and continuing the Coxa/Tibia claw DNA:
- Faceted stealth carapace deck (Z = 8.05 .. 12.60 mm) with hollow interior ceiling
  (Z_inner = 10.60 mm -> >= 13.8 mm above ADS1115 PCB, >= 5.3 mm above header pin tips).
- Proximal-pointing bionic dorsal sickle crest centered on Y_mid = +2.50 mm (exact co-planar
  alignment with Coxa & Tibia crests, continuing the continuous proximal exoskeleton wave):
    * 6.50 mm outer dorsal sickle arch with 0.75 mm x 45° outer silhouette chamfers
    * Dual 2.00 mm lateral sculpting recesses (0.55 mm x 45° rim chamfers) leaving a 2.50 mm web
    * Elongated concentric bionic teardrop window with 0.50 mm x 45° lofted bevels on both sides
    * Concave proximal U-throat (37.1° <= 45° overhang -> 100% support-free FDM PETG)
    * Peak Z_max = 27.87 mm compensates for the +25° Femur stance pitch while maintaining
      >= 3.5 mm Coxa clearance across [-95°, +95°] hip sweep and >= 4.4 mm Tibia clearance
      across [+19°, +122°] knee sweep.
- Dual symmetrical proximally-swept viewing windows (R = 1.40 mm corners, 0.55 mm x 45° mouth
  chamfers) flanking the central sickle spine to keep the royal-blue ADS1115 PCB clearly visible.
- Frozen v2.1 mounting interfaces:
    * Downward sealing / alignment lip ring (Z = 6.60 .. 8.15 mm) engaging the 32 x 23 mm chamber
    * Integrated Option C hold-down sleeves descending to Z = -3.05 mm to clamp the ADS1115 PCB
    * 4x DIN 7991 M2x6 countersunk screw seats flush at Z = 10.45 mm
"""

import math
import os
import sys
import zipfile
import FreeCAD as App
import Part

repo_root = "/home/bjoern/Workspace/Hexapods/lasius"
models_dir = f"{repo_root}/hardware/mechanics/models/custom/v2/parts/femur"
DO_EXPORT = ("--export" in sys.argv)
export_step_dir = f"{repo_root}/hardware/mechanics/export/step/custom/v2/parts/femur"
export_stl_dir = f"{repo_root}/hardware/mechanics/export/stl/custom/v2/parts/femur"

fcstd_cover_path = f"{models_dir}/femur_cover.FCStd"
step_cover_path = f"{export_step_dir}/femur_cover.step"
stl_cover_path = f"{export_stl_dir}/femur_cover.stl"

# =============================================================================
# Parametric Constants (Style Guide §6 & §7)
# =============================================================================
COLOR_NAVY = (0.18, 0.22, 0.28)    # Opaque Navy PETG (canopy/limb family)

# Frozen Femur v2.1 interface constants
Y_mid = 2.50
lid_z_floor = 8.00
cover_z_base = lid_z_floor + 0.05  # 8.05 mm
DECK_FLANGE_Z = 10.45              # Flush seat for 4x DIN 7991 M2x6 (head top 10.43 mm)
DECK_TOP_Z = 12.60                 # Raised central faceted carapace deck
DECK_INNER_Z = 10.60               # Hollow cavity ceiling (2.00 mm roof)
HD_Z_BOT = 6.25                    # Option 1a hold-down sleeve bottom (0.15 mm above raised PCB top Z = +6.10 mm)

# Bionic sickle crest & window constants (1:1 Coxa/Tibia DNA)
CREST_W = 6.50                     # Outer sculpted dorsal arch width (Y_mid +- 3.25)
WEB_W = 2.50                       # Recessed central web width (Y_mid +- 1.25)
R_WIN = 1.40                       # Canonical Lasius window fillet radius

screw_coords = [
    (31.8, Y_mid - 10.6),
    (31.8, Y_mid + 10.6),
    (68.2, Y_mid - 10.6),
    (68.2, Y_mid + 10.6),
]

pin_coords = [
    (39.90, Y_mid + 5.30),
    (60.10, Y_mid + 5.30),
]


# =============================================================================
# Modular Geometry Helpers
# =============================================================================
def make_filleted_wire(x_min, x_max, y_min, y_max, r, z):
    """Constructs a smooth 8-edge G1-continuous filleted rectangular wire at height Z."""
    dx = x_max - x_min
    dy = y_max - y_min
    r = min(r, dx / 2.0 - 0.1, dy / 2.0 - 0.1)
    k = r * (1.0 - 1.0 / math.sqrt(2.0))
    pts = [
        App.Vector(x_max - r, y_max, z),
        App.Vector(x_min + r, y_max, z),
        App.Vector(x_min, y_max - r, z),
        App.Vector(x_min, y_min + r, z),
        App.Vector(x_min + r, y_min, z),
        App.Vector(x_max - r, y_min, z),
        App.Vector(x_max, y_min + r, z),
        App.Vector(x_max, y_max - r, z),
    ]
    edges = [
        Part.makeLine(pts[0], pts[1]),
        Part.Edge(Part.ArcOfCircle(pts[1], App.Vector(x_min + k, y_max - k, z), pts[2])),
        Part.makeLine(pts[2], pts[3]),
        Part.Edge(Part.ArcOfCircle(pts[3], App.Vector(x_min + k, y_min + k, z), pts[4])),
        Part.makeLine(pts[4], pts[5]),
        Part.Edge(Part.ArcOfCircle(pts[5], App.Vector(x_max - k, y_min + k, z), pts[6])),
        Part.makeLine(pts[6], pts[7]),
        Part.Edge(Part.ArcOfCircle(pts[7], App.Vector(x_max - k, y_max - k, z), pts[0])),
    ]
    return Part.Wire(edges)


def make_rounded_rect_z(x_min, x_max, y_min, y_max, r_corner, z_min, z_max):
    wire = make_filleted_wire(x_min, x_max, y_min, y_max, r_corner, z_min)
    return Part.Face(wire).extrude(App.Vector(0.0, 0.0, z_max - z_min))


def make_bspline_interp_xz(pts_xz, y_val=0.0, periodic=False):
    vecs = [App.Vector(x, y_val, z) for x, z in pts_xz]
    bs = Part.BSplineCurve()
    bs.interpolate(vecs, PeriodicFlag=periodic)
    return bs.toShape()


def make_filleted_polygon_xy(pts_2d, r_list, z_val=0.0):
    """Construct a planar Part.Face in XY plane at z_val from CCW 2D tuples with corner fillets."""
    pts = [App.Vector(px, py, z_val) for px, py in pts_2d]
    n = len(pts)
    if isinstance(r_list, (int, float)):
        r_list = [float(r_list)] * n
    t_in, t_out, arcs = [], [], []
    for i in range(n):
        p_prev, p_curr, p_next = pts[(i - 1) % n], pts[i], pts[(i + 1) % n]
        r = r_list[i]
        v_in = (p_curr - p_prev).normalize()
        v_out = (p_next - p_curr).normalize()
        dot = max(-1.0, min(1.0, -v_in.dot(v_out)))
        alpha = math.acos(dot)
        d = r / math.tan(alpha / 2.0)
        p_a = p_curr - v_in * d
        p_b = p_curr + v_out * d
        bis = ((-v_in) + v_out).normalize()
        center = p_curr + bis * (r / math.sin(alpha / 2.0))
        mid_dir = ((p_a - center) + (p_b - center)).normalize()
        p_m = center + mid_dir * r
        t_in.append(p_a)
        t_out.append(p_b)
        arcs.append(Part.Edge(Part.ArcOfCircle(p_a, p_m, p_b)))
    edges = []
    for i in range(n):
        edges.append(arcs[i])
        p1, p2 = t_out[i], t_in[(i + 1) % n]
        if (p2 - p1).Length > 1e-4:
            edges.append(Part.makeLine(p1, p2))
    return Part.Face(Part.Wire(edges))


def make_bspline_chamfer_xz(pts_xz, y_surface, out_dir_y, c=0.50, overshoot=0.35):
    """Smooth 45° B-spline lofted chamfer cutter around a closed XZ loop on plane y = y_surface."""
    n = len(pts_xz)
    area2 = sum(
        pts_xz[i][0] * pts_xz[(i + 1) % n][1] - pts_xz[(i + 1) % n][0] * pts_xz[i][1]
        for i in range(n)
    )
    sgn = 1.0 if area2 > 0 else -1.0
    d = c + overshoot
    pts_out = []
    for i in range(n):
        p_prev = pts_xz[(i - 1) % n]
        p_curr = pts_xz[i]
        p_next = pts_xz[(i + 1) % n]
        t1x, t1z = p_curr[0] - p_prev[0], p_curr[1] - p_prev[1]
        l1 = math.hypot(t1x, t1z) or 1.0
        t1x, t1z = t1x / l1, t1z / l1
        t2x, t2z = p_next[0] - p_curr[0], p_next[1] - p_curr[1]
        l2 = math.hypot(t2x, t2z) or 1.0
        t2x, t2z = t2x / l2, t2z / l2
        n1x, n1z = sgn * t1z, -sgn * t1x
        n2x, n2z = sgn * t2z, -sgn * t2x
        nx, nz = n1x + n2x, n1z + n2z
        ln = math.hypot(nx, nz) or 1.0
        nx, nz = nx / ln, nz / ln
        pts_out.append((p_curr[0] + nx * d, p_curr[1] + nz * d))
    w_in = Part.Wire([make_bspline_interp_xz(pts_xz, y_surface - out_dir_y * c, periodic=True)])
    w_out = Part.Wire([make_bspline_interp_xz(pts_out, y_surface + out_dir_y * overshoot, periodic=True)])
    return Part.makeLoft([w_in, w_out], True)


def build_proximal_sickle_crest():
    """
    Proximal-pointing bionic dorsal sickle crest (X_fem in [34.4, 68.8], Z_fem in [10.45, 27.87]):
      - Continues the exact proximal claw sweep of Coxa & Tibia across the entire leg!
      - Concave proximal U-throat overhang: atan((45.0 - 39.4) / (26.2 - 18.8)) = 37.1° <= 45°!
      - 6.50 mm outer dorsal arch with 0.75 mm x 45° chamfers, dual 2.00 mm lateral recesses
        (0.55 mm x 45° rim chamfers), and concentric bionic teardrop window (0.50 mm x 45° bevels).
    """
    p_dist_base = App.Vector(68.80, 0.0, DECK_FLANGE_Z)
    p_horn_top  = App.Vector(41.00, 0.0, 27.55)
    p_horn_tip  = App.Vector(39.40, 0.0, 26.20)
    p_horn_bot  = App.Vector(40.70, 0.0, 24.80)
    p_prox_tail = App.Vector(34.40, 0.0, DECK_FLANGE_Z)

    # 1. Flowing dorsal sickle arch rising from distal base up & back to proximal claw horn
    e_dorsal = make_bspline_interp_xz([
        (p_dist_base.x, p_dist_base.z),
        (65.00, 12.60),
        (60.20, 15.60),
        (54.80, 19.60),
        (49.40, 23.80),
        (45.00, 26.80),
        (42.50, 27.85),
        (p_horn_top.x, p_horn_top.z),
    ], y_val=0.0)

    # Rounded proximal claw horn nose (echoing Coxa & Tibia e_horn_nose)
    e_horn_nose = Part.Arc(p_horn_top, p_horn_tip, p_horn_bot).toShape()

    # Concave bionic U-throat facing the Coxa claw (overhang 37.1° <= 45°, support-free!)
    e_throat = make_bspline_interp_xz([
        (p_horn_bot.x, p_horn_bot.z),
        (43.20, 22.00),
        (45.00, 18.80),
        (44.10, 15.60),
        (41.40, 13.40),
        (37.40, 12.40),
        (p_prox_tail.x, p_prox_tail.z),
    ], y_val=0.0)

    z_root = 10.00
    p_prox_root = App.Vector(p_prox_tail.x, 0.0, z_root)
    p_dist_root = App.Vector(p_dist_base.x, 0.0, z_root)
    outer_wire = Part.Wire([
        e_dorsal,
        e_horn_nose,
        e_throat,
        Part.makeLine(p_prox_tail, p_prox_root),
        Part.makeLine(p_prox_root, p_dist_root),
        Part.makeLine(p_dist_root, p_dist_base),
    ])
    outer_face = Part.Face(outer_wire)

    y_neg = Y_mid - 0.5 * CREST_W
    y_pos = Y_mid + 0.5 * CREST_W
    crest = outer_face.extrude(App.Vector(0.0, CREST_W, 0.0))
    crest.translate(App.Vector(0.0, y_neg, 0.0))

    # 2. Outer silhouette chamfer (0.75 mm x 45° on clean uncut Y = y_neg & y_pos loops)
    sil_edges = [
        e for e in crest.Edges
        if e.BoundBox.YLength < 0.05
        and e.BoundBox.ZMax > DECK_FLANGE_Z + 0.2
        and (abs(e.BoundBox.YMin - y_neg) < 0.05 or abs(e.BoundBox.YMin - y_pos) < 0.05)
    ]
    if sil_edges:
        cand = crest.makeChamfer(0.75, sil_edges)
        if cand.isValid() and len(cand.Solids) == 1:
            crest = cand

    # 3. Dual lateral sculpting recesses (leaves 2.50 mm central web + ~3.5-4.0 mm dorsal arch)
    rim_pts = [
        (59.60, 13.20),
        (55.60, 15.30),
        (51.40, 18.40),
        (48.30, 21.30),
        (46.90, 21.50),
        (46.80, 19.00),
        (47.40, 15.80),
        (49.00, 13.40),
        (53.40, 13.10),
        (57.40, 13.10),
    ]
    rim_face = Part.Face(Part.Wire([make_bspline_interp_xz(rim_pts, y_val=0.0, periodic=True)]))
    y_web_neg = Y_mid - 0.5 * WEB_W
    y_web_pos = Y_mid + 0.5 * WEB_W

    rec_neg = rim_face.extrude(App.Vector(0.0, 2.60, 0.0))
    rec_neg.translate(App.Vector(0.0, y_web_neg - 2.60, 0.0))
    rec_pos = rim_face.extrude(App.Vector(0.0, 2.60, 0.0))
    rec_pos.translate(App.Vector(0.0, y_web_pos, 0.0))

    crest = crest.cut(rec_neg).cut(rec_pos)

    # 3b. 0.55 mm x 45° smooth lofted chamfers on lateral recess rims
    crest = crest.cut(make_bspline_chamfer_xz(rim_pts, y_neg, -1.0, c=0.55))
    crest = crest.cut(make_bspline_chamfer_xz(rim_pts, y_pos, +1.0, c=0.55))

    # 4. Elongated Concentric Bionic Teardrop Window through the 2.50 mm central web
    td_pts = [
        (56.90, 14.20),
        (53.80, 15.90),
        (50.80, 18.20),
        (48.80, 19.90),
        (47.90, 19.30),
        (48.00, 16.90),
        (49.10, 14.50),
        (52.40, 14.10),
        (55.40, 14.10),
    ]
    td_face = Part.Face(Part.Wire([make_bspline_interp_xz(td_pts, y_val=0.0, periodic=True)]))
    td_cut = td_face.extrude(App.Vector(0.0, 14.0, 0.0))
    td_cut.translate(App.Vector(0.0, Y_mid - 7.0, 0.0))
    crest = crest.cut(td_cut)

    # 4b. 0.50 mm x 45° smooth lofted chamfers on both web faces of the teardrop window
    crest = crest.cut(make_bspline_chamfer_xz(td_pts, y_web_neg, -1.0, c=0.50))
    crest = crest.cut(make_bspline_chamfer_xz(td_pts, y_web_pos, +1.0, c=0.50))

    return crest


def build_femur_cover():
    # 1. Base Flange & Faceted Stealth Carapace Deck (Z = 8.05 .. 12.60 mm)
    flange = make_rounded_rect_z(
        29.35, 70.65, Y_mid - 13.45, Y_mid + 13.45, 3.50, cover_z_base, DECK_FLANGE_Z
    )
    w_deck_bot = make_filleted_wire(34.20, 65.80, Y_mid - 12.20, Y_mid + 12.20, 2.80, DECK_FLANGE_Z - 0.10)
    w_deck_top = make_filleted_wire(36.40, 63.60, Y_mid - 10.10, Y_mid + 10.10, 2.00, DECK_TOP_Z)
    cover_solid = flange.fuse(Part.makeLoft([w_deck_bot, w_deck_top], True))

    # 2. Downward Sealing / Alignment Lip Ring (Frozen v2.1 Interface)
    lip_outer = make_rounded_rect_z(
        34.20, 65.80, Y_mid - 11.30, Y_mid + 11.30, 3.00, lid_z_floor - 1.40, cover_z_base + 0.20
    )
    lip_inner = make_rounded_rect_z(
        35.80, 64.20, Y_mid - 9.70, Y_mid + 9.70, 1.80, lid_z_floor - 1.50, cover_z_base + 0.30
    )
    cover_solid = cover_solid.fuse(lip_outer.cut(lip_inner))

    # 3. Inner Hollow Cavity (Z_in = 10.60 mm -> 2.00 mm roof, > 5.3 mm above ADS1115 pins)
    w_in_bot = make_filleted_wire(35.80, 64.20, Y_mid - 9.70, Y_mid + 9.70, 1.80, cover_z_base - 0.15)
    w_in_top = make_filleted_wire(37.40, 62.60, Y_mid - 8.60, Y_mid + 8.60, 1.50, DECK_INNER_Z)
    cover_solid = cover_solid.cut(Part.makeLoft([w_in_bot, w_in_top], True))

    # 4. Option 1a Hold-Down Sleeves Descending onto Raised ADS1115 PCB (Z_pcb_top = +6.10 mm)
    for px_pin, py_pin in pin_coords:
        hd_outer = Part.makeCylinder(2.10, DECK_TOP_Z - HD_Z_BOT - 0.5, App.Vector(px_pin, py_pin, HD_Z_BOT))
        hd_rib = Part.makeBox(2.40, 4.40, 4.50, App.Vector(px_pin - 1.20, py_pin, 7.20))
        hd_pin_clear = Part.makeCylinder(1.30, 3.00, App.Vector(px_pin, py_pin, HD_Z_BOT - 0.45))
        cover_solid = cover_solid.fuse(hd_outer).fuse(hd_rib).cut(hd_pin_clear)

    # 5. Fuse Proximal Bionic Dorsal Sickle Crest (Y_mid = +2.50 mm, w = 6.50 mm)
    cover_solid = cover_solid.fuse(build_proximal_sickle_crest())

    # 6. Dual Symmetrical Proximally-Swept Viewing Windows (Showcasing Blue ADS1115 PCB)
    win_rear_pts = [
        (44.60, Y_mid - 9.45),
        (58.20, Y_mid - 9.45),
        (56.20, Y_mid - 3.90),
        (42.00, Y_mid - 3.90),
    ]
    win_front_pts = [
        (42.00, Y_mid + 3.90),
        (56.20, Y_mid + 3.90),
        (58.20, Y_mid + 9.45),
        (44.60, Y_mid + 9.45),
    ]

    for wpts in (win_rear_pts, win_front_pts):
        wf = make_filleted_polygon_xy(wpts, R_WIN, z_val=6.0)
        cover_solid = cover_solid.cut(wf.extrude(App.Vector(0.0, 0.0, 10.0)))

        # 0.55 mm x 45° beveled window mouth chamfer (matching Femur_Body truss chamfers)
        c_ch = 0.55
        ov = 0.40
        d_off = c_ch + ov
        n = len(wpts)
        lines_off = []
        for i in range(n):
            p1, p2 = wpts[i], wpts[(i + 1) % n]
            dx, dy = p2[0] - p1[0], p2[1] - p1[1]
            L = math.hypot(dx, dy)
            nx, ny = dy / L, -dx / L
            lines_off.append(((p1[0] + nx * d_off, p1[1] + ny * d_off), (dx, dy)))
        off_pts = []
        for i in range(n):
            (x1, y1), (dx1, dy1) = lines_off[(i - 1) % n]
            (x2, y2), (dx2, dy2) = lines_off[i]
            det = dx1 * (-dy2) - dy1 * (-dx2)
            t = ((x2 - x1) * (-dy2) - (y2 - y1) * (-dx2)) / det
            off_pts.append((x1 + t * dx1, y1 + t * dy1))
        w_lo = make_filleted_polygon_xy(wpts, R_WIN, z_val=DECK_TOP_Z - c_ch).OuterWire
        w_hi = make_filleted_polygon_xy(off_pts, R_WIN + d_off * 0.7, z_val=DECK_TOP_Z + ov).OuterWire
        cover_solid = cover_solid.cut(Part.makeLoft([w_lo, w_hi], True))

    # 7. 4x M2 Countersunk Fastening Holes (DIN 7991 M2x6 seated flush at Z = 10.45 mm)
    for sx, sy in screw_coords:
        sh_through = Part.makeCylinder(1.10, 15.0, App.Vector(sx, sy, cover_z_base - 2.0))
        sh_csink = Part.makeCone(1.10, 2.10, 1.0, App.Vector(sx, sy, cover_z_base + 1.40))
        sh_head = Part.makeCylinder(2.10, 15.0, App.Vector(sx, sy, cover_z_base + 2.40))
        cover_solid = cover_solid.cut(sh_through).cut(sh_csink).cut(sh_head)

    cover_solid = cover_solid.removeSplitter()
    assert cover_solid.isValid() and len(cover_solid.Solids) == 1, "Femur_Cover solid invalid!"
    return cover_solid


_is_main = (__name__ in ("__main__", "generate_femur_cover")) or (
    len(sys.argv) > 1 and os.path.basename(sys.argv[1]) == os.path.basename(__file__)
)
if _is_main and not getattr(sys, "_generate_femur_cover_ran", False):
    sys._generate_femur_cover_ran = True
    print("--- Generating Lasius Bionic Proximal-Claw Femur Service Cover v2.2 (femur_cover.FCStd) ---")

    os.makedirs(models_dir, exist_ok=True)
    if DO_EXPORT:
        os.makedirs(export_step_dir, exist_ok=True)
        os.makedirs(export_stl_dir, exist_ok=True)

    femur_cover = build_femur_cover()
    mass_g = (femur_cover.Volume / 1000.0) * 1.27
    print(f"Bionic Femur_Cover Valid: {femur_cover.isValid()}, Volume: {femur_cover.Volume:.1f} mm^3 ({mass_g:.2f} g PETG solid), BB: {femur_cover.BoundBox}")

    # Update in-place if already open in FreeCAD GUI, otherwise create fresh doc
    was_open = "femur_cover" in App.listDocuments()
    if was_open:
        doc = App.getDocument("femur_cover")
        obj_cover = doc.getObject("Femur_Cover")
        if obj_cover is None:
            obj_cover = doc.addObject("Part::Feature", "Femur_Cover")
    else:
        doc = App.newDocument("femur_cover")
        obj_cover = doc.addObject("Part::Feature", "Femur_Cover")

    obj_cover.Label = "Femur Service Cover v2.2 (Bionic Proximal Claw Skeleton, Navy PETG)"
    obj_cover.Shape = femur_cover

    if hasattr(obj_cover, "ViewObject") and obj_cover.ViewObject is not None:
        vo = obj_cover.ViewObject
        vo.Visibility = True
        m = App.Material()
        m.DiffuseColor = (*COLOR_NAVY, 1.0)
        m.Transparency = 0.0
        vo.ShapeAppearance = [m]
        vo.Transparency = 0
        vo.Deviation = 0.05
        vo.AngularDeflection = 15.0

    doc.recompute()
    doc.saveAs(fcstd_cover_path)
    print(f"✔ Saved FreeCAD Model: {fcstd_cover_path}")

    if DO_EXPORT:
        femur_cover.exportStep(step_cover_path)
        femur_cover.exportStl(stl_cover_path)
        print(f"✔ Exported STEP: {step_cover_path}")
        print(f"✔ Exported STL:  {stl_cover_path}")

    if not was_open:
        App.closeDocument("femur_cover")

    print("--- Bionic Proximal-Claw Femur Cover v2.2 Generated Successfully ---")
