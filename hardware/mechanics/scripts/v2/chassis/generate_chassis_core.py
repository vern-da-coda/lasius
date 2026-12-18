#!/usr/bin/env python3
"""
Generate Lasius Two-Level Segmented Monocoque Central Core & Assembly v2 (FreeCAD 1.1+)
=======================================================================================
Architecture (Option 1 — Form-Fit 2-Level Split + 4x M3 x 50 mm Metal Tie-Rod Standoffs):
#   - Pure analytical G1-continuous 3D-printed monocoque central core spanning the 51.30 mm
#     vertical gap between Body_Bottom (Z = 2.00 mm) and Body_Top (Z = 53.30 mm), spanning
#     X in [-84.5, +79.0 mm] with a compact centered Front Male Vertical Dovetail Key
#     (allowing the 2x Z-stacked MZ996 neck servos to tuck 100% inside the CFRP plates!)
#     and unchanged Rear Female Vertical Dovetail Socket (Gaster / Power-Gaster G2).
  - Horizontally segmented at parametric Z_SPLIT = 24.00 mm (underside of Intermediate Deck)
    so Level 1 (battery bay) can be iterated & reprinted independently (~52 g, ~1.5 h)
    without disturbing Level 2's bolted electronics — while eliminating 100% of interior
    3D-printing supports under the floating Intermediate Deck!
    * Level 1 — chassis_core_lower.FCStd (Z = 0.02 .. 23.99 mm + male alignment features):
      - Flush sharp-cornered lower plug (Z = 0.02 .. 2.00 mm, 159.8 x 49.8 mm) sealing
        Body_Bottom's 160 x 50 mm cutout with zero protrusion above Z = 2.00 mm.
      - CoG-balanced Front-Center Battery & XT60 Bay (X in [-40.0, +76.0 mm]) with
        support-free 45° corbelled LiPo stop shoulders and arched rear bulkhead wall.
      - Closed Rear ToF & Power-Riser Zone (X in [-82.5, -42.5 mm]) above Belly Pan ToF.
      - Triple form-fit male interface (preserving full 1.60 mm outer hull wall thickness!):
        1) 4x concentric pillar centering collars (Ø8.30 x 2.26 mm, 45° top chamfer) at (±45, ±30)
        2) 5x segmented internal perimeter alignment tongues (1.80 mm wide, Z = 23.99..25.85 mm,
           45° support-free underside gusset ramps inside Lower wall: 1x Front, 2x Rear flanking
           rear_pwr_slot, 2x Middle-Waist curves)
        3) Seamless flush outer G1 hull across Z_SPLIT = 24.00 mm (zero external V-groove bevel!).
    * Level 2 — chassis_core_upper.FCStd (Z = 24.01 .. 53.28 mm — prints 100% support-free!):
      - Solid Intermediate Deck (Zwischenboden, Z = 24.01 .. 26.00 mm) flat on build plate!
      - 4x recessed pillar centering sockets (Ø8.60 x 2.49 mm + support-free 45° conical roof)
        + 5x through-deck perimeter tongue notches (0.15 mm slip clearance, zero overhang!).
      - 10x integrated M2.5 PCB mounting bosses (2x PCA9685 + central Sensor Hub / TCA9548A).
      - 3x Intermediate Deck pass-through slots (ToF I2C, mid XT60 riser, rear power riser).
      - 6x upward-open under-Body_Top U-notches (W = 8.50 mm, R = 4.25 mm bottom centered at Z = 49.05 mm,
        Z = 44.80 .. 53.28 mm) positioned opposite each leg's neutral stance (ML/MR at (0, ±29),
        FL/FR/RL/RR at alpha = 50° on R = 45.0 mm corner arcs) with protective 45° outer/inner chamfers
        and 6x support-free internal micro-zip-tie strain-relief lug pairs (Z = 42.40 .. 51.40 mm).
      - 100% solid & seamless outer side walls below Z = 44.80 mm (zero old mid-height bay ports).
    * Vertical Z-Clamping (Option 1):
      - 4x COTS M3 x 50.0 mm round metal female-female standoff sleeves (Ø5.0 mm OD,
        standoff_m3x50_round.FCStd) seated inside continuous Ø5.25 mm pillar bores at
        (±45.0, ±30.0 mm), Z = 2.65 .. 52.65 mm (0.65 mm preload margin to both CFRP plates).
      - Existing Belly_Pan (4x M3x10/12 up) and RPi_Mount (4x M3x10/12 down) thread directly
        into the metal sleeves: zero changes to Belly_Pan/RPi_Mount, zero Ruthex M3 inserts
        needed in Core, 100% metal tensile load path across the Z-seam!
"""

import math
import os
import sys
import FreeCAD as App
import Part

print("--- Generating Lasius Segmented 2-Level Monocoque Central Core (Lower + Upper + Assembly) ---")

repo_root = "/home/bjoern/Workspace/Hexapods/lasius"
models_dir = f"{repo_root}/hardware/mechanics/models/custom/v2/parts/chassis"
asm_dir = f"{repo_root}/hardware/mechanics/models/custom/v2/subassemblies"
cots_dir = f"{repo_root}/hardware/mechanics/models/cots"
export_step_dir = f"{repo_root}/hardware/mechanics/export/step/custom/v2"
export_stl_dir = f"{repo_root}/hardware/mechanics/export/stl/custom/v2"

os.makedirs(models_dir, exist_ok=True)
os.makedirs(asm_dir, exist_ok=True)
if "--export" in sys.argv:
    os.makedirs(f"{export_step_dir}/parts/chassis", exist_ok=True)
    os.makedirs(f"{export_stl_dir}/parts/chassis", exist_ok=True)

# -----------------------------------------------------------------------------
# Master Parametric Constants (adjust Z_SPLIT to resize Level 1 height cleanly)
# -----------------------------------------------------------------------------
Z_BASE = 2.02             # Top of Body_Bottom CFRP plate (Z = 2.00) + 0.02 mm CAD clearance
Z_TOP = 53.28             # Bottom of Body_Top CFRP plate (Z = 53.30) - 0.02 mm CAD clearance
Z_SPLIT = 24.00           # Horizontal segmentation plane (underside of Intermediate Deck)
SEAM_HALF_GAP = 0.01      # 0.02 mm nominal CAD Z-gap for clean 0.0000 mm^3 B-Rep contact check
Z_LOWER_TOP = Z_SPLIT - SEAM_HALF_GAP   # 23.99 mm
Z_UPPER_BOT = Z_SPLIT + SEAM_HALF_GAP   # 24.01 mm
DECK_THICKNESS = 2.00
Z_DECK_TOP = Z_SPLIT + DECK_THICKNESS   # 26.00 mm

T_WALL = 1.60             # Full outer hull wall thickness (never thinned at the seam!)
R_PILLAR = 5.00           # Structural corner pillar radius (Ø10.0 mm -> >= 2.38 mm radial wall)
R_STANDOFF_BORE = 2.625   # Ø5.25 mm through-bore for COTS Ø5.0 mm M3 x 50 mm metal standoff sleeve

# Pillar Centering Collars (Male on Lower -> Female socket with 45° roof in Upper)
R_COLLAR_MALE = 4.15      # Ø8.30 mm -> 1.525 mm solid ring wall (4 perimeters around Ø5.25 bore!)
Z_COLLAR_MALE_TOP = Z_SPLIT + 2.25      # 26.25 mm (protrudes 2.26 mm into Upper)
COLLAR_CHAMFER = 0.50     # 45° lead-in chamfer on top of male collar
R_COLLAR_FEMALE = 4.30    # Ø8.60 mm -> 0.15 mm radial slip-fit clearance
Z_COLLAR_FEMALE_TOP = Z_SPLIT + 2.50    # 26.50 mm (0.25 mm axial top clearance + 45° roof to bore)

# Internal Perimeter Alignment Tongues (Full outer 1.60 mm wall preserved!)
TONGUE_W = 1.80           # Radial thickness inward from inner_face_valid
TONGUE_CLEAR_XY = 0.15    # Slip-fit clearance around tongue in Upper's deck notch
Z_TONGUE_TOP = Z_DECK_TOP - 0.15        # 25.85 mm (strictly recessed below Z = 26.00 deck!)
Z_TONGUE_RAMP_BOT = Z_LOWER_TOP - TONGUE_W  # 22.19 mm (exact 45° support-free underside ramp!)

# Seamless flush outer hull at Z_SPLIT (no external V-shadow-groove bevel between Lower & Upper!)

# Front / Rear Longitudinal Envelope (Front shortened to +79.00 mm for recessed 2x MZ996 neck servos!)
X_FRONT = 79.00           # Clears PCA9685_Left (<=74.5) & 2S LiPo (<=72.0) with full 1.60 mm wall + tongue
X_REAR = -84.50           # Unchanged for Gaster / Power-Gaster G2

# Front Male Vertical Dovetail Key (projects cleanly into Head_Mount between MZ996 rear flange ears |Y|>=9.6!)
FRONT_DT_X_THROAT = X_FRONT   # 79.00 mm
FRONT_DT_X_BASE = 85.00       # 6.00 mm dovetail engagement depth (2.65 mm clear of MZ996 bodies X>=87.65)
FRONT_DT_W_THROAT = 9.00      # |Y| <= 4.50 mm (leaves 1.70 mm solid walls flanking 5.60 mm cable tunnel)
FRONT_DT_W_BASE = 12.60       # |Y| <= 6.30 mm (leaves 3.60 mm solid M3x6 flange screw depth in Head_Mount!)

STANDOFFS = [
    (45.0, 30.0),
    (45.0, -30.0),
    (-45.0, 30.0),
    (-45.0, -30.0),
]

# Under-Body_Top 6x U-Notch Master Parameters (exported for wiring harness & verification scripts!)
UNOTCH_W = 8.50               # Clear notch width (mm) -> +1.00 mm/side around Ø 6.5 mm PET sleeve
UNOTCH_R = UNOTCH_W / 2.0     # 4.25 mm semicircular bottom radius
UNOTCH_Z_CTR = 49.05          # Sleeve center Z (bottom apex at 44.80 mm, +1.00 mm below Body_Top 53.30!)
UNOTCH_Z_BOT = UNOTCH_Z_CTR - UNOTCH_R  # 44.80 mm
CORNER_ALPHA_DEG = 50.0       # Exact angle on R = 45.00 mm arc around (±86, ±65) -> +3.05 mm bridge to M3x50 pillar!


def get_unotch_specs():
    """Return exact wall-surface centers, outward normals (toward Coxa pivot), and wall tangents for all 6 U-notches."""
    specs = []
    for tag, sy in [("ML", +1.0), ("MR", -1.0)]:
        p_out = App.Vector(0.0, sy * 29.00, UNOTCH_Z_CTR)
        p_in  = App.Vector(0.0, sy * (29.00 - T_WALL), UNOTCH_Z_CTR)
        n_out = App.Vector(0.0, sy, 0.0)
        t_wall = App.Vector(1.0, 0.0, 0.0)
        specs.append((tag, p_out, p_in, n_out, t_wall))

    a = math.radians(CORNER_ALPHA_DEG)
    ca, sa = math.cos(a), math.sin(a)
    for tag, sx, sy in [("FL", +1.0, +1.0), ("FR", +1.0, -1.0), ("RL", -1.0, +1.0), ("RR", -1.0, -1.0)]:
        n_out  = App.Vector(sx * ca, sy * sa, 0.0)
        t_wall = App.Vector(-sx * sa, sy * ca, 0.0)
        p_out  = App.Vector(sx * (86.0 - 45.0 * ca), sy * (65.0 - 45.0 * sa), UNOTCH_Z_CTR)
        p_in   = App.Vector(sx * (86.0 - (45.0 + T_WALL) * ca), sy * (65.0 - (45.0 + T_WALL) * sa), UNOTCH_Z_CTR)
        specs.append((tag, p_out, p_in, n_out, t_wall))
    return specs


def make_unotch_cutter(p_out, n_out, t_wall, width=UNOTCH_W, z_ctr=UNOTCH_Z_CTR, z_top=Z_TOP + 2.0, depth_out=4.0, depth_in=3.40):
    """Build an upward-open U-notch cutter extruded radially through the hull wall along -n_out."""
    r = width / 2.0
    ez = App.Vector(0.0, 0.0, 1.0)
    o = App.Vector(p_out.x, p_out.y, 0.0) + n_out * depth_out
    p_tl = o - t_wall * r + ez * z_top
    p_bl = o - t_wall * r + ez * z_ctr
    p_bm = o + ez * (z_ctr - r)
    p_br = o + t_wall * r + ez * z_ctr
    p_tr = o + t_wall * r + ez * z_top
    edges = [
        Part.makeLine(p_tr, p_tl),
        Part.makeLine(p_tl, p_bl),
        Part.Arc(p_bl, p_bm, p_br).toShape(),
        Part.makeLine(p_br, p_tr),
    ]
    return Part.Face(Part.Wire(edges)).extrude(-n_out * (depth_out + depth_in))


def make_unotch_strain_relief_lugs(p_in, n_out, t_wall):
    """Build twin 100% support-free 45°-corbelled internal micro-zip-tie anchor ribs behind each U-notch."""
    n_in = -n_out
    ez = App.Vector(0.0, 0.0, 1.0)
    base_pt = App.Vector(p_in.x, p_in.y, 0.0)
    z_ramp_lo, z_body_lo, z_body_hi = 42.40, 45.80, 51.40
    d_in, d_embed = 3.40, 1.00
    lugs = []
    for sign_t in (-1.0, +1.0):
        t_start = sign_t * (UNOTCH_W / 2.0 + 0.65)
        t_thick = 2.20
        o0 = base_pt + t_wall * t_start
        p0 = o0 - n_in * d_embed + ez * z_ramp_lo
        p1 = o0 + ez * z_ramp_lo
        p2 = o0 + n_in * d_in + ez * z_body_lo
        p3 = o0 + n_in * d_in + ez * z_body_hi
        p4 = o0 - n_in * d_embed + ez * z_body_hi
        rib = Part.Face(Part.Wire([
            Part.makeLine(p0, p1), Part.makeLine(p1, p2), Part.makeLine(p2, p3),
            Part.makeLine(p3, p4), Part.makeLine(p4, p0),
        ])).extrude(t_wall * (sign_t * t_thick))

        e0 = o0 + n_in * 0.75 + ez * 46.60
        e1 = o0 + n_in * 2.25 + ez * 46.60
        e2 = o0 + n_in * 2.25 + ez * 49.40
        e3 = o0 + n_in * 1.50 + ez * 50.15
        e4 = o0 + n_in * 0.75 + ez * 49.40
        eye_cut = Part.Face(Part.Wire([
            Part.makeLine(e0, e1), Part.makeLine(e1, e2), Part.makeLine(e2, e3),
            Part.makeLine(e3, e4), Part.makeLine(e4, e0),
        ])).extrude(t_wall * (sign_t * (t_thick + 2.0)))
        eye_cut.translate(-t_wall * (sign_t * 1.0))
        lugs.append(rib.cut(eye_cut))
    return lugs[0].fuse(lugs[1])


# -----------------------------------------------------------------------------
# Geometry Helpers
# -----------------------------------------------------------------------------
def make_rounded_rect_wire_xy(x_min, x_max, y_min, y_max, r_corner, z_val=0.0):
    """Constructs a closed filleted 2D Part.Wire in the X-Y plane at Z = z_val."""
    dx = x_max - x_min
    dy = y_max - y_min
    r = min(r_corner, dx / 2.0 - 0.1, dy / 2.0 - 0.1)
    k = r * (1.0 - 1.0 / math.sqrt(2.0))
    pts = [
        (x_min + r, y_max),
        (x_max - r, y_max),
        (x_max - k, y_max - k),
        (x_max, y_max - r),
        (x_max, y_min + r),
        (x_max - k, y_min + k),
        (x_max - r, y_min),
        (x_min + r, y_min),
        (x_min + k, y_min + k),
        (x_min, y_min + r),
        (x_min, y_max - r),
        (x_min + k, y_max - k),
    ]
    v = [App.Vector(px, py, z_val) for px, py in pts]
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
    return Part.Wire(edges)


def make_rounded_rect_solid(x_min, x_max, y_min, y_max, r_corner, z_min, z_max):
    """Constructs a filleted 3D solid prism in the X-Y plane extruded along Z."""
    face = Part.Face(make_rounded_rect_wire_xy(x_min, x_max, y_min, y_max, r_corner, z_min))
    return face.extrude(App.Vector(0.0, 0.0, z_max - z_min))


def make_rounded_rect_chamfer_z(x_min, x_max, y_min, y_max, r_corner, z_surf, out_dir, c=0.50, overshoot=0.60):
    """Exact analytical 45° chamfer frustum cutter for a rounded-rect aperture at Z = z_surf.
    out_dir = +1.0 chamfers an upward-facing rim; out_dir = -1.0 chamfers a downward-facing rim.
    """
    d = c + overshoot
    w_in = make_rounded_rect_wire_xy(x_min, x_max, y_min, y_max, r_corner, z_surf - out_dir * c)
    w_out = make_rounded_rect_wire_xy(x_min - d, x_max + d, y_min - d, y_max + d, r_corner + d, z_surf + out_dir * overshoot)
    return Part.makeLoft([w_in, w_out], True, True)


def apply_convex_chamfer(solid, label, size, pred):
    """Safely applies a 45° chamfer to convex sharp edges matching pred(e, mid, bb)."""
    edges = []
    for e in solid.Edges:
        faces = solid.ancestorsOfType(e, Part.Face)
        if len(faces) != 2:
            continue
        mid = e.valueAt(0.5 * (e.FirstParameter + e.LastParameter))
        bb = e.BoundBox
        if not pred(e, mid, bb):
            continue
        try:
            u1, v1 = faces[0].Surface.parameter(mid)
            n1 = faces[0].normalAt(u1, v1)
            u2, v2 = faces[1].Surface.parameter(mid)
            n2 = faces[1].normalAt(u2, v2)
            ang = math.degrees(math.acos(max(-1.0, min(1.0, n1.dot(n2)))))
            if ang < 25.0:
                continue
            n_avg = n1 + n2
            if n_avg.Length < 1e-6:
                continue
            n_avg.normalize()
            if solid.isInside(mid - n_avg * 0.12, 0.01, False) and not solid.isInside(mid + n_avg * 0.12, 0.01, False):
                edges.append(e)
        except Exception:
            continue
    if not edges:
        print(f"  [WARN] {label}: 0 edges matched")
        return solid
    cand = solid.makeChamfer(size, edges)
    if not cand.isValid() or len(cand.Solids) != 1:
        raise RuntimeError(f"Chamfer '{label}' ({len(edges)} edges @ {size} mm) produced invalid solid: valid={cand.isValid()}, solids={len(cand.Solids)}")
    print(f"  ✔ Chamfer {label}: {len(edges)} edges @ {size:.2f} mm x 45°")
    return cand


def make_dovetail_prism(x_throat, x_base, w_throat, w_base, z_min, z_max, x_overshoot=0.0):
    """Constructs a dovetail prism in the X-Y plane extruded along Z."""
    if abs(x_overshoot) > 1e-4:
        pts = [
            (x_throat + x_overshoot,  w_throat / 2.0),
            (x_throat,                w_throat / 2.0),
            (x_base,                  w_base / 2.0),
            (x_base,                 -w_base / 2.0),
            (x_throat,               -w_throat / 2.0),
            (x_throat + x_overshoot, -w_throat / 2.0),
        ]
    else:
        pts = [
            (x_throat,  w_throat / 2.0),
            (x_base,    w_base / 2.0),
            (x_base,   -w_base / 2.0),
            (x_throat, -w_throat / 2.0),
        ]
    v = [App.Vector(px, py, z_min) for px, py in pts]
    edges = [Part.makeLine(v[i], v[(i + 1) % len(v)]) for i in range(len(v))]
    face = Part.Face(Part.Wire(edges))
    return face.extrude(App.Vector(0.0, 0.0, z_max - z_min))


def make_filleted_boss(x_start, x_end, y_half, r_corner, z_min, z_max):
    """Constructs a filleted rectangular boss in X-Y extruded along Z."""
    dx = abs(x_end - x_start)
    xmin = min(x_start, x_end)
    xmax = max(x_start, x_end)
    ymin = -y_half
    ymax = y_half
    r = min(r_corner, dx / 2.0 - 0.1, y_half - 0.1)
    k = r * (1.0 - 1.0 / math.sqrt(2.0))
    if x_end > x_start:  # Front boss
        pts = [
            (xmin, ymax),
            (xmax - r, ymax),
            (xmax - k, ymax - k),
            (xmax, ymax - r),
            (xmax, ymin + r),
            (xmax - k, ymin + k),
            (xmax - r, ymin),
            (xmin, ymin),
        ]
    else:  # Rear boss
        pts = [
            (xmax, ymin),
            (xmin + r, ymin),
            (xmin + k, ymin + k),
            (xmin, ymin + r),
            (xmin, ymax - r),
            (xmin + k, ymax - k),
            (xmin + r, ymax),
            (xmax, ymax),
        ]
    v = [App.Vector(px, py, z_min) for px, py in pts]
    wire = Part.Wire(Part.makePolygon(v + [v[0]]))
    face = Part.Face(wire)
    return face.extrude(App.Vector(0.0, 0.0, z_max - z_min))


def make_organic_port_cutter(x_center, z_center, width, height, r_corner, y_min, y_max):
    """Constructs an organic, corner-filleted bionic aperture cutter in the X-Z plane, extruded along Y."""
    dx = width
    dz = height
    r = min(r_corner, dx / 2.0 - 0.1, dz / 2.0 - 0.1)
    x1, x2 = x_center - dx / 2.0, x_center + dx / 2.0
    z1, z2 = z_center - dz / 2.0, z_center + dz / 2.0
    k = r * (1.0 - 1.0 / math.sqrt(2.0))
    pts = [
        (x1 + r, z2),
        (x2 - r, z2),
        (x2 - k, z2 - k),
        (x2, z2 - r),
        (x2, z1 + r),
        (x2 - k, z1 + k),
        (x2 - r, z1),
        (x1 + r, z1),
        (x1 + k, z1 + k),
        (x1, z1 + r),
        (x1, z2 - r),
        (x1 + k, z2 - k),
    ]
    v = [App.Vector(px, y_min, pz) for px, pz in pts]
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
    face = Part.Face(Part.Wire(edges))
    return face.extrude(App.Vector(0.0, y_max - y_min, 0.0))


def make_loft_ring_band(outer_2d_lo, inner_2d_lo, z_lo, outer_2d_hi, inner_2d_hi, z_hi):
    """Creates a clean annular loft/cut solid between two concentric 2D profiles (e.g., 45° perimeter bevel)."""
    w_o_lo = outer_2d_lo.OuterWire.copy()
    w_o_lo.translate(App.Vector(0, 0, z_lo))
    w_o_hi = outer_2d_hi.OuterWire.copy()
    w_o_hi.translate(App.Vector(0, 0, z_hi))
    solid_outer = Part.makeLoft([w_o_lo, w_o_hi], True, True)

    w_i_lo = inner_2d_lo.OuterWire.copy()
    w_i_lo.translate(App.Vector(0, 0, z_lo))
    w_i_hi = inner_2d_hi.OuterWire.copy()
    w_i_hi.translate(App.Vector(0, 0, z_hi))
    solid_inner = Part.makeLoft([w_i_lo, w_i_hi], True, True)
    return solid_outer.cut(solid_inner)


# -----------------------------------------------------------------------------
# 0. Shared Pure Analytical G1-Continuous 2D Bionic Hull Profile
# -----------------------------------------------------------------------------
def arc_mid_by_angle(cx, cy, r, p1, p2, ccw=True):
    a1 = math.atan2(p1.y - cy, p1.x - cx)
    a2 = math.atan2(p2.y - cy, p2.x - cx)
    da = (a2 - a1) % (2.0 * math.pi)
    if not ccw:
        da = da - 2.0 * math.pi
    am = a1 + 0.5 * da
    return App.Vector(cx + r * math.cos(am), cy + r * math.sin(am), 0.0)


d_fc = math.hypot(86.0 - 45.0, 65.0 - 30.0)
R_ear = d_fc - 45.0  # 8.9073 mm -> exact G1 tangency with R = 45.00 mm front/rear coxa swing circles
ux_fc, uy_fc = (86.0 - 45.0) / d_fc, (65.0 - 30.0) / d_fc
T_fc_x, T_fc_y = 45.0 + R_ear * ux_fc, 30.0 + R_ear * uy_fc

a_w = 29.0 - R_ear
Yw = (45.0**2 + 30.0**2 - a_w**2) / (60.0 - 2.0 * a_w)  # 127.2434 mm
Rw = Yw - 29.0  # 98.2434 mm
d_we = math.hypot(45.0, Yw - 30.0)
T_we_x = 45.0 * (1.0 - R_ear / d_we)
T_we_y = 30.0 + (Yw - 30.0) * (R_ear / d_we)
y_f_front = 65.0 - math.sqrt(45.0**2 - (86.0 - X_FRONT)**2)
y_r_rear = 65.0 - math.sqrt(45.0**2 - (86.0 - abs(X_REAR))**2)

REAR_CORNER_CHAMF = 0.80  # 0.80 mm x 45° bevel on exposed rear vertical corners (clear of r_boss |Y|<=14.0!)
x_r_arc = X_REAR + REAR_CORNER_CHAMF
y_r_arc = 65.0 - math.sqrt(45.0**2 - (86.0 - abs(x_r_arc))**2)

p_f0     = App.Vector(X_FRONT, 0.0, 0.0)
p_f1     = App.Vector(X_FRONT, y_f_front, 0.0)
p_tfc    = App.Vector( T_fc_x, T_fc_y, 0.0)
p_twe    = App.Vector( T_we_x, T_we_y, 0.0)
p_twe_r  = App.Vector(-T_we_x, T_we_y, 0.0)
p_tfc_r  = App.Vector(-T_fc_x, T_fc_y, 0.0)
p_r1_arc = App.Vector(x_r_arc, y_r_arc, 0.0)
p_r1_b   = App.Vector(X_REAR, y_r_rear - REAR_CORNER_CHAMF, 0.0)
p_r0     = App.Vector(X_REAR, 0.0, 0.0)

upper_edges = [
    Part.makeLine(p_f0, p_f1),
    Part.Edge(Part.ArcOfCircle(p_f1, arc_mid_by_angle(86.0, 65.0, 45.0, p_f1, p_tfc, ccw=False), p_tfc)),
    Part.Edge(Part.ArcOfCircle(p_tfc, arc_mid_by_angle(45.0, 30.0, R_ear, p_tfc, p_twe, ccw=True), p_twe)),
    Part.Edge(Part.ArcOfCircle(p_twe, arc_mid_by_angle(0.0, Yw, Rw, p_twe, p_twe_r, ccw=False), p_twe_r)),
    Part.Edge(Part.ArcOfCircle(p_twe_r, arc_mid_by_angle(-45.0, 30.0, R_ear, p_twe_r, p_tfc_r, ccw=True), p_tfc_r)),
    Part.Edge(Part.ArcOfCircle(p_tfc_r, arc_mid_by_angle(-86.0, 65.0, 45.0, p_tfc_r, p_r1_arc, ccw=False), p_r1_arc)),
    Part.makeLine(p_r1_arc, p_r1_b),
    Part.makeLine(p_r1_b, p_r0),
]

lower_edges = []
for e in reversed(upper_edges):
    c = e.Curve
    v0 = e.Vertexes[0].Point
    v1 = e.Vertexes[-1].Point
    m0 = App.Vector(v1.x, -v1.y, 0.0)
    m1 = App.Vector(v0.x, -v0.y, 0.0)
    if isinstance(c, Part.Line):
        lower_edges.append(Part.makeLine(m0, m1))
    else:
        pm = c.value(0.5 * (e.FirstParameter + e.LastParameter))
        lower_edges.append(Part.Edge(Part.ArcOfCircle(m0, App.Vector(pm.x, -pm.y, 0.0), m1)))

outer_2d_face = Part.Face(Part.Wire(Part.__sortEdges__(upper_edges + lower_edges)))
inner_2d_face = outer_2d_face.Faces[0].makeOffset2D(-T_WALL).Faces[0]
skin_trim_2d = outer_2d_face.Faces[0].makeOffset2D(-0.80).Faces[0]

# Exact concentric inner perimeter band for segmented alignment tongues (follows analytical G1 wall!):
# - Male tongue strip:   inside inner_2d_face, width TONGUE_W (1.80 mm), with 0.15 mm clearance to Upper wall!
#   Wait: leaving 0.15 mm radial clearance between male tongue OUTER face and Upper inner_2d_face makes
#   assembly silky-smooth on FDM without scraping — wait: let's seat male tongue flush against Lower's
#   inner wall (outer = inner_2d_face - 0.15 mm? No, if Lower inner wall IS inner_2d_face, stepping tongue
#   inward by 0.15 mm from inner_2d_face at Z > Z_LOWER_TOP OR keeping Upper's notch cut from
#   inner_2d_face_plus_0.00? Even cleaner:
#   - On Lower: tongue sits strictly flush inside inner_2d_face, outer face offset -0.15 mm from inner_2d_face
#     above Z_LOWER_TOP so Upper's 1.60 mm inner wall clears by 0.15 mm on the outside AND 0.15 mm on the inside!
#   Let's check widths:
#     * Male tongue radial band:  offset -(T_WALL + 0.15) to -(T_WALL + 0.15 + TONGUE_W) -> width 1.80 mm (4.5 perimeters!)
#     * Female deck notch band:   offset -(T_WALL - 0.05) to -(T_WALL + 0.15 + TONGUE_W + 0.15) -> cut into Upper's
#       Intermediate Deck (Z = 24.01..26.05), preserving full 1.60 mm outer wall (only touches inner_2d_face)!
#     * Below Z_LOWER_TOP, the 45° underside support-free ramp blends from inner_2d_face (at Z = Z_LOWER_TOP - 1.95)
#       inward to -(T_WALL + 0.15 + TONGUE_W) (at Z = Z_LOWER_TOP), solidly fused into Lower's 1.60 mm wall!
tongue_outer_2d = outer_2d_face.Faces[0].makeOffset2D(-(T_WALL + TONGUE_CLEAR_XY)).Faces[0]
tongue_inner_2d = outer_2d_face.Faces[0].makeOffset2D(-(T_WALL + TONGUE_CLEAR_XY + TONGUE_W)).Faces[0]
tongue_band_2d = tongue_outer_2d.cut(tongue_inner_2d)

notch_inner_2d = outer_2d_face.Faces[0].makeOffset2D(-(T_WALL + TONGUE_CLEAR_XY + TONGUE_W + TONGUE_CLEAR_XY)).Faces[0]
notch_band_2d = inner_2d_face.cut(notch_inner_2d)

# 5x Strategic Perimeter Alignment Tongue Windows (100% clear of LiPo, PCA9685, Sensor Hub, deck slots, saddles):
#   1. Front Bulkhead:       X in [+75.0, +79.0], Y in [-13.5, +13.5] (27.0 mm span, clears PCA9685 <=74.5!)
#   2. Rear Left Flanking:   X in [-84.5, -78.0], Y in [+11.0, +16.5] (clear of rear_pwr_slot |Y|<=9.0)
#   3. Rear Right Flanking:  X in [-84.5, -78.0], Y in [-16.5, -11.0]
#   4. Left Middle Waist:    X in [-11.0, +11.0], Y in [+22.0, +32.0] (22.0 mm curved span bracing waist!)
#   5. Right Middle Waist:   X in [-11.0, +11.0], Y in [-32.0, -22.0]
TONGUE_WINDOWS = [
    ( 75.00, X_FRONT, -13.50,  13.50),  # 1. Front Bulkhead
    (-84.50, -78.00,  11.00,  16.50),   # 2. Rear Left Flanking
    (-84.50, -78.00, -16.50, -11.00),   # 3. Rear Right Flanking
    (-11.00,  11.00,  22.00,  32.00),   # 4. Left Middle Waist
    (-11.00,  11.00, -32.00, -22.00),   # 5. Right Middle Waist
]


def build_tongue_window_mask(z_min, z_max, pad_xy=0.0):
    """Builds the union of the 5 perimeter alignment window boxes (expanded by pad_xy for female notches)."""
    boxes = []
    for x1, x2, y1, y2 in TONGUE_WINDOWS:
        # Expand along the tangent direction (Y for front/rear bulkheads, X for waist walls)
        if abs(x1) > 70.0:  # Front / Rear bulkhead -> expand Y
            b = Part.makeBox(x2 - x1 + 2.0, (y2 - y1) + 2.0 * pad_xy, z_max - z_min,
                             App.Vector(x1 - 1.0, y1 - pad_xy, z_min))
        else:  # Middle waist -> expand X
            b = Part.makeBox((x2 - x1) + 2.0 * pad_xy, y2 - y1 + 2.0, z_max - z_min,
                             App.Vector(x1 - pad_xy, y1 - 1.0, z_min))
        boxes.append(b)
    mask = boxes[0]
    for b in boxes[1:]:
        mask = mask.fuse(b)
    return mask


# Seamless outer hull across Z_SPLIT = 24.00 mm (external V-shadow-groove bevels intentionally omitted!)


# =============================================================================
# 1. Build Part 1: chassis_core_lower.FCStd (Level 1 — Battery & ToF Tub)
# =============================================================================
def build_chassis_core_lower():
    doc_name = "chassis_core_lower"
    try:
        App.closeDocument(doc_name)
    except Exception:
        pass
    doc = App.newDocument(doc_name)
    fcstd_path = f"{models_dir}/chassis_core_lower.FCStd"

    h_lower = Z_LOWER_TOP - Z_BASE  # 21.97 mm

    # 1.1 Outer G1 Hull (Z = 2.02 .. 23.99 mm) + Flush Body_Bottom Sealing Plug (Z = 0.02 .. 2.00 mm)
    hull = outer_2d_face.extrude(App.Vector(0.0, 0.0, h_lower))
    hull.translate(App.Vector(0.0, 0.0, Z_BASE))

    win_plug_len = (X_FRONT - 0.10) - (-79.90)  # 158.80 mm (X in [-79.90, +78.90], flush inside X_FRONT!)
    win_plug_lower = Part.makeBox(win_plug_len, 49.80, 1.98, App.Vector(-79.90, -24.90, 0.02))
    hull_z_bridge = outer_2d_face.extrude(App.Vector(0.0, 0.0, 1.70))
    hull_z_bridge.translate(App.Vector(0.0, 0.0, 1.96))
    win_plug_bridge = Part.makeBox(win_plug_len, 49.80, 1.64, App.Vector(-79.90, -24.90, 1.98)).common(hull_z_bridge)
    solid = hull.fuse(win_plug_bridge).fuse(win_plug_lower)

    # 1.2 Open-Top Level 1 Tub Cavity (Z = 3.62 .. 25.00 mm)
    inner_tub = inner_2d_face.extrude(App.Vector(0.0, 0.0, Z_LOWER_TOP - 3.62 + 1.0))
    inner_tub.translate(App.Vector(0.0, 0.0, 3.62))
    solid = solid.cut(inner_tub)

    # 1.3 4x Corner Standoff Pillars (Z = 2.02 .. 23.99 mm) + Male Centering Collars (Z = 23.99 .. 26.25 mm)
    inner_skin_trim_lo = skin_trim_2d.extrude(App.Vector(0.0, 0.0, h_lower))
    inner_skin_trim_lo.translate(App.Vector(0.0, 0.0, Z_BASE))
    for sx, sy in STANDOFFS:
        cyl = Part.makeCylinder(R_PILLAR, h_lower, App.Vector(sx, sy, Z_BASE), App.Vector(0, 0, 1))
        if sy > 0:
            bridge = Part.makeBox(2.0 * R_PILLAR, 9.50, h_lower, App.Vector(sx - R_PILLAR, sy, Z_BASE))
        else:
            bridge = Part.makeBox(2.0 * R_PILLAR, 9.50, h_lower, App.Vector(sx - R_PILLAR, sy - 9.50, Z_BASE))
        pillar = cyl.fuse(bridge).common(inner_skin_trim_lo)

        # Male concentric alignment collar with 45° top lead-in chamfer (4 perimeters thick!)
        h_collar_cyl = (Z_COLLAR_MALE_TOP - COLLAR_CHAMFER) - (Z_LOWER_TOP - 0.50)
        collar_cyl = Part.makeCylinder(
            R_COLLAR_MALE, h_collar_cyl,
            App.Vector(sx, sy, Z_LOWER_TOP - 0.50), App.Vector(0, 0, 1),
        )
        collar_chamf = Part.makeCone(
            R_COLLAR_MALE, R_COLLAR_MALE - COLLAR_CHAMFER, COLLAR_CHAMFER,
            App.Vector(sx, sy, Z_COLLAR_MALE_TOP - COLLAR_CHAMFER), App.Vector(0, 0, 1),
        )
        solid = solid.fuse(pillar).fuse(collar_cyl).fuse(collar_chamf)

    # 1.4 5x Segmented Internal Perimeter Alignment Tongues (with 45° support-free underside ramps!)
    #     Ramp rises from inner_2d_face at Z_RAMP_BOT (22.04) to tongue_inner_2d at Z_LOWER_TOP (23.99),
    #     then the straight tongue rises from Z_LOWER_TOP to Z_TONGUE_TOP (25.85) with 0.40 mm 45° top inner bevel!
    z_ramp_bot = Z_LOWER_TOP - (TONGUE_W + TONGUE_CLEAR_XY)  # 22.04 mm -> exact 45° print angle!
    ramp_ring = make_loft_ring_band(
        skin_trim_2d, inner_2d_face, z_ramp_bot,
        skin_trim_2d, tongue_inner_2d, Z_LOWER_TOP,
    )
    tongue_straight_h = (Z_TONGUE_TOP - 0.40) - (Z_LOWER_TOP - 0.05)
    tongue_ring_straight = tongue_band_2d.extrude(App.Vector(0.0, 0.0, tongue_straight_h))
    tongue_ring_straight.translate(App.Vector(0.0, 0.0, Z_LOWER_TOP - 0.05))
    tongue_top_inner_2d = outer_2d_face.Faces[0].makeOffset2D(-(T_WALL + TONGUE_CLEAR_XY + TONGUE_W - 0.40)).Faces[0]
    tongue_ring_chamf = make_loft_ring_band(
        tongue_outer_2d, tongue_inner_2d, Z_TONGUE_TOP - 0.40,
        tongue_outer_2d, tongue_top_inner_2d, Z_TONGUE_TOP,
    )
    tongue_mask = build_tongue_window_mask(z_ramp_bot - 0.50, Z_TONGUE_TOP + 0.50, pad_xy=0.0)
    tongues_solid = ramp_ring.fuse(tongue_ring_straight).fuse(tongue_ring_chamf).common(tongue_mask)
    solid = solid.fuse(tongues_solid)

    # 1.5 CoG-Balanced Level 1 Interior (Battery & XT60 Bay + Rear ToF/Riser Zone):
    # 1.5a Rear Battery-Bay Bulkhead Wall at X = -42.5 .. -40.5 mm with 45° support-free arched wireway!
    part1 = Part.makeBox(2.00, 58.00, Z_LOWER_TOP - 3.62, App.Vector(-42.50, -29.00, 3.62)).common(inner_tub)
    arch_pts = [
        App.Vector(-43.50, -12.00, 3.50),
        App.Vector(-43.50,  12.00, 3.50),
        App.Vector(-43.50,  12.00, 14.50),
        App.Vector(-43.50,   5.50, 21.00),
        App.Vector(-43.50,  -5.50, 21.00),
        App.Vector(-43.50, -12.00, 14.50),
    ]
    arch_face = Part.Face(Part.makePolygon(arch_pts + [arch_pts[0]]))
    part1_arch_cut = arch_face.extrude(App.Vector(4.00, 0.0, 0.0))
    solid = solid.fuse(part1.cut(part1_arch_cut))

    # 1.5b Support-Free 45° Corbelled LiPo Shoulder Retention Stop Ribs (X = -2.2 .. -0.6 mm):
    #      Anchored solidly to Lower's side floor ledges (|Y| >= 19.2 mm) & side walls so Lower is
    #      1 single manifold solid and prints 100% support-free, while positively blocking the 72 mm
    #      2S LiPo (Y in [-16.5, +16.5], X in [0, +72]) and leaving a 20 mm wide central lead archway!
    for sy_sign in (+1.0, -1.0):
        rib_pts = [
            App.Vector(-2.20, sy_sign * 29.00, 3.62),
            App.Vector(-2.20, sy_sign * 19.20, 3.62),
            App.Vector(-2.20, sy_sign * 19.20, 8.20),
            App.Vector(-2.20, sy_sign * 10.00, 17.40),
            App.Vector(-2.20, sy_sign * 10.00, Z_LOWER_TOP),
            App.Vector(-2.20, sy_sign * 29.00, Z_LOWER_TOP),
        ]
        rib_face = Part.Face(Part.makePolygon(rib_pts + [rib_pts[0]]))
        rib_solid = rib_face.extrude(App.Vector(1.60, 0.0, 0.0)).common(inner_tub)
        solid = solid.fuse(rib_solid)

    # 1.6 Floor Apertures through Bottom Sealing Plate (Battery Hatch + Rear ToF Cable Slot)
    #     with analytical 45° protective bevels on both inner (Z=3.62) & lower (Z=0.02) rims!
    bat_service_cut = make_rounded_rect_solid(-40.0, 75.0, -19.0, 19.0, 4.5, -0.50, 4.50)
    bat_chamf_top = make_rounded_rect_chamfer_z(-40.0, 75.0, -19.0, 19.0, 4.5, 3.62, +1.0, c=0.50)
    bat_chamf_bot = make_rounded_rect_chamfer_z(-40.0, 75.0, -19.0, 19.0, 4.5, 0.02, -1.0, c=0.45)
    tof_ch = make_rounded_rect_solid(-67.5, -49.5, -10.0, -5.0, 1.5, -0.50, 4.50)
    tof_chamf_top = make_rounded_rect_chamfer_z(-67.5, -49.5, -10.0, -5.0, 1.5, 3.62, +1.0, c=0.45)
    tof_chamf_bot = make_rounded_rect_chamfer_z(-67.5, -49.5, -10.0, -5.0, 1.5, 0.02, -1.0, c=0.45)
    solid = (
        solid.cut(bat_service_cut)
             .cut(bat_chamf_top)
             .cut(bat_chamf_bot)
             .cut(tof_ch)
             .cut(tof_chamf_top)
             .cut(tof_chamf_bot)
    )

    # 1.7 Rear Female Vertical Dovetail Socket (unchanged for Gaster / Power-Gaster G2)
    r_boss = make_filleted_boss(-84.00, -92.50, 14.00, 2.50, Z_BASE, Z_LOWER_TOP)
    solid = solid.fuse(r_boss)

    r_cut = make_dovetail_prism(-92.50, -85.50, 14.00, 22.00, 6.00, Z_LOWER_TOP + 1.0, x_overshoot=-2.0)
    solid = solid.cut(r_cut)

    # 1.8 Seamless flush Z_SPLIT outer rim (no external seam bevel -> Lower & Upper mate seamlessly!)
    # 1.8b Front Centered Male Vertical Dovetail Key
    f_key_lo = make_dovetail_prism(
        FRONT_DT_X_THROAT, FRONT_DT_X_BASE, FRONT_DT_W_THROAT, FRONT_DT_W_BASE,
        Z_BASE, Z_LOWER_TOP, x_overshoot=-1.20,
    )
    solid = solid.fuse(f_key_lo)

    # 1.9 Cut 4x Continuous Ø5.25 mm Through-Bores for M3 x 50 mm Metal Standoff Sleeves (LAST!)
    for sx, sy in STANDOFFS:
        bore = Part.makeCylinder(R_STANDOFF_BORE, 32.0, App.Vector(sx, sy, 0.0), App.Vector(0, 0, 1))
        solid = solid.cut(bore)

    solid = solid.removeSplitter()

    # 1.10 Free-Edge 45° Protective Chamfers (strictly avoiding Body_Bottom, Z_SPLIT, Front/Rear mating seams!)
    solid = apply_convex_chamfer(
        solid, "Lower bulkhead wireway arch", 0.45,
        lambda e, m, bb: (abs(m.x + 42.5) < 0.1 or abs(m.x + 40.5) < 0.1) and abs(m.y) <= 12.2 and bb.ZMax < 23.5 and bb.ZMin > 3.7,
    )
    solid = apply_convex_chamfer(
        solid, "Lower LiPo stop ribs", 0.40,
        lambda e, m, bb: (abs(m.x + 2.2) < 0.1 or abs(m.x + 0.6) < 0.1) and 9.8 <= abs(m.y) <= 19.4 and bb.ZMax < 23.8 and bb.ZMin > 3.7,
    )
    solid = solid.removeSplitter()

    part_obj = doc.addObject("Part::Feature", "Chassis_Core_Lower")
    part_obj.Label = "Chassis Monocoque Core — Level 1 Lower Tub (v2)"
    part_obj.Shape = solid
    if hasattr(part_obj, "ViewObject") and part_obj.ViewObject is not None:
        part_obj.ViewObject.Visibility = True
        part_obj.ViewObject.ShapeColor = (0.20, 0.22, 0.25)
    doc.recompute()
    doc.saveAs(fcstd_path)

    if "--export" in sys.argv:
        solid.exportStep(f"{export_step_dir}/parts/chassis/chassis_core_lower.step")
        solid.exportStl(f"{export_stl_dir}/parts/chassis/chassis_core_lower.stl")

    vol_cm3 = solid.Volume / 1000.0
    print(f"✔ Saved Lower Core -> {fcstd_path} | Valid={solid.isValid()}, Solids={len(solid.Solids)}, Vol={vol_cm3:.1f} cm^3 ({vol_cm3*1.27:.1f} g solid)")
    App.closeDocument(doc_name)
    return solid, fcstd_path


# =============================================================================
# 2. Build Part 2: chassis_core_upper.FCStd (Level 2 — 100% Support-Free Electronics Tub)
# =============================================================================
def build_chassis_core_upper():
    doc_name = "chassis_core_upper"
    try:
        App.closeDocument(doc_name)
    except Exception:
        pass
    doc = App.newDocument(doc_name)
    fcstd_path = f"{models_dir}/chassis_core_upper.FCStd"

    h_upper = Z_TOP - Z_UPPER_BOT  # 29.27 mm

    # 2.1 Outer G1 Hull (Z = 24.01 .. 53.28 mm) + Open-Top Cavity above Intermediate Deck (Z >= 26.00)
    hull = outer_2d_face.extrude(App.Vector(0.0, 0.0, h_upper))
    hull.translate(App.Vector(0.0, 0.0, Z_UPPER_BOT))

    inner_tub = inner_2d_face.extrude(App.Vector(0.0, 0.0, Z_TOP - Z_DECK_TOP + 2.0))
    inner_tub.translate(App.Vector(0.0, 0.0, Z_DECK_TOP))
    solid = hull.cut(inner_tub)

    # 2.2 4x Corner Standoff Pillars (Z = 24.01 .. 53.28 mm) strictly inside inner skin
    inner_skin_trim_hi = skin_trim_2d.extrude(App.Vector(0.0, 0.0, h_upper))
    inner_skin_trim_hi.translate(App.Vector(0.0, 0.0, Z_UPPER_BOT))
    for sx, sy in STANDOFFS:
        cyl = Part.makeCylinder(R_PILLAR, h_upper, App.Vector(sx, sy, Z_UPPER_BOT), App.Vector(0, 0, 1))
        if sy > 0:
            bridge = Part.makeBox(2.0 * R_PILLAR, 9.50, h_upper, App.Vector(sx - R_PILLAR, sy, Z_UPPER_BOT))
        else:
            bridge = Part.makeBox(2.0 * R_PILLAR, 9.50, h_upper, App.Vector(sx - R_PILLAR, sy - 9.50, Z_UPPER_BOT))
        pillar = cyl.fuse(bridge).common(inner_skin_trim_hi)
        solid = solid.fuse(pillar)

    # 2.3 Pass-Through Wire Slots in Intermediate Deck (Z = 23.50 .. 26.50 mm)
    tof_slot = make_rounded_rect_solid(-19.0, -13.0, -23.0, -17.0, 1.5, Z_SPLIT - 0.50, Z_DECK_TOP + 0.50)
    pwr_mid_slot = make_rounded_rect_solid(-21.0, -15.0, 21.0, 26.5, 1.5, Z_SPLIT - 0.50, Z_DECK_TOP + 0.50)
    rear_pwr_slot = make_rounded_rect_solid(-81.0, -76.5, -9.0, 9.0, 1.8, Z_SPLIT - 0.50, Z_DECK_TOP + 0.50)
    solid = solid.cut(tof_slot).cut(pwr_mid_slot).cut(rear_pwr_slot)

    # 2.4 6x Under-Body_Top U-Notches (W=8.50 mm, Z=44.80..53.28 mm) + 6x Internal Zip-Tie Anchor Lug Pairs
    #     (Replaces the 4 old mid-height bay ports & 8 deck zip-tie saddles -> unbroken hull below Z=44.80 mm!)
    unotch_specs = get_unotch_specs()
    for tag, p_out, p_in, n_out, t_wall in unotch_specs:
        lugs = make_unotch_strain_relief_lugs(p_in, n_out, t_wall).common(inner_skin_trim_hi)
        solid = solid.fuse(lugs)
    for tag, p_out, p_in, n_out, t_wall in unotch_specs:
        u_cut = make_unotch_cutter(p_out, n_out, t_wall, width=UNOTCH_W, z_ctr=UNOTCH_Z_CTR, z_top=Z_TOP + 2.0, depth_out=4.0, depth_in=3.40)
        solid = solid.cut(u_cut)

    # 2.5 Integrated PCB Screw Bosses on Intermediate Deck (Z = 26.00 .. 27.98 mm)
    #     - 8x PCA9685 bosses (Y = ±7.00 mm): Ø1.70 mm (R=0.85) M2 pilot bores -> ISO 7380 M2x5 clears 6-pin I2C shroud!
    #     - 2x Sensor Hub bosses (0.0, ±13.0): Ø2.05 mm (R=1.025) M2.5 pilot bores -> ISO 7380 M2.5x5!
    PCA_Y_OFFSET = 7.00
    boss_h = 1.98
    bosses = [
        # Front PCA9685 (center: +43.25, -7.00, pattern: 56.0 x 19.0, M2)
        (43.25 + 28.00, -PCA_Y_OFFSET + 9.50, 0.85),
        (43.25 + 28.00, -PCA_Y_OFFSET - 9.50, 0.85),
        (43.25 - 28.00, -PCA_Y_OFFSET + 9.50, 0.85),
        (43.25 - 28.00, -PCA_Y_OFFSET - 9.50, 0.85),
        # Rear PCA9685 (center: -43.25, +7.00, pattern: 56.0 x 19.0 — exact 180° point-symmetry, M2!)
        (-43.25 + 28.00, +PCA_Y_OFFSET + 9.50, 0.85),
        (-43.25 + 28.00, +PCA_Y_OFFSET - 9.50, 0.85),
        (-43.25 - 28.00, +PCA_Y_OFFSET + 9.50, 0.85),
        (-43.25 - 28.00, +PCA_Y_OFFSET - 9.50, 0.85),
        # Center Sensor Hub / TCA9548A (0.0, ±13.0, M2.5)
        (0.00,  13.00, 1.025),
        (0.00, -13.00, 1.025),
    ]
    for bx, by, r_bore in bosses:
        boss = Part.makeCylinder(2.60, boss_h, App.Vector(bx, by, Z_DECK_TOP), App.Vector(0, 0, 1))
        bore = Part.makeCylinder(r_bore, DECK_THICKNESS + boss_h + 0.5, App.Vector(bx, by, Z_SPLIT), App.Vector(0, 0, 1))
        solid = solid.fuse(boss).cut(bore)

    # 2.6 Rear Vertical Dovetail Socket (Upper segment: Z = 24.01 .. 53.28 mm, unchanged for Gaster)
    r_boss = make_filleted_boss(-84.00, -92.50, 14.00, 2.50, Z_UPPER_BOT, Z_TOP)
    solid = solid.fuse(r_boss)

    r_cut = make_dovetail_prism(-92.50, -85.50, 14.00, 22.00, Z_UPPER_BOT - 1.0, Z_TOP + 2.0, x_overshoot=-2.0)
    solid = solid.cut(r_cut)

    # 2.7 5x Through-Deck Female Alignment Tongue Notches (Z = 24.01 .. 26.05 mm -> 0.0 mm overhang!)
    #     Preserves full 1.60 mm outer hull wall; 0.15 mm slip-fit clearance on all sides of Lower tongues!
    notch_ring = notch_band_2d.extrude(App.Vector(0.0, 0.0, DECK_THICKNESS + 0.50))
    notch_ring.translate(App.Vector(0.0, 0.0, Z_SPLIT - 0.20))
    notch_mask = build_tongue_window_mask(Z_SPLIT - 0.50, Z_DECK_TOP + 0.60, pad_xy=TONGUE_CLEAR_XY)
    solid = solid.cut(notch_ring.common(notch_mask))

    # 2.8 Seamless flush Z_SPLIT outer rim (no external seam bevel -> Upper & Lower mate seamlessly!)
    # 2.8b Front Centered Male Vertical Dovetail Key + Front/Rear Cable Tunnels
    f_key_hi = make_dovetail_prism(
        FRONT_DT_X_THROAT, FRONT_DT_X_BASE, FRONT_DT_W_THROAT, FRONT_DT_W_BASE,
        Z_UPPER_BOT, Z_TOP, x_overshoot=-1.20,
    )
    solid = solid.fuse(f_key_hi)

    # Support-free 45° arched front cable tunnel (W=5.60 mm -> leaves 1.70 mm solid dovetail throat walls!)
    fc_pts = [
        App.Vector(74.00, -2.80, Z_DECK_TOP + 2.50),
        App.Vector(74.00, +2.80, Z_DECK_TOP + 2.50),
        App.Vector(74.00, +2.80, Z_DECK_TOP + 8.50),
        App.Vector(74.00,  0.00, Z_DECK_TOP + 11.30),
        App.Vector(74.00, -2.80, Z_DECK_TOP + 8.50),
    ]
    cable_cut_front = Part.Face(Part.makePolygon(fc_pts + [fc_pts[0]])).extrude(App.Vector(14.00, 0.0, 0.0))
    cable_cut_rear = Part.makeBox(20.00, 16.00, 10.00, App.Vector(-95.00, -8.00, Z_DECK_TOP + 1.00))
    solid = solid.cut(cable_cut_front).cut(cable_cut_rear)

    # 2.9 4x Recessed Pillar Centering Sockets (Ø8.60 x 2.49 mm + support-free 45° conical roof)
    #     + Continuous Ø5.25 mm Standoff Through-Bores (LAST!)
    cone_h = R_COLLAR_FEMALE - R_STANDOFF_BORE  # 1.675 mm -> exact 45° support-free internal ceiling!
    for sx, sy in STANDOFFS:
        socket_cyl = Part.makeCylinder(
            R_COLLAR_FEMALE, Z_COLLAR_FEMALE_TOP - (Z_UPPER_BOT - 0.50),
            App.Vector(sx, sy, Z_UPPER_BOT - 0.50), App.Vector(0, 0, 1),
        )
        socket_roof = Part.makeCone(
            R_COLLAR_FEMALE, R_STANDOFF_BORE, cone_h,
            App.Vector(sx, sy, Z_COLLAR_FEMALE_TOP), App.Vector(0, 0, 1),
        )
        bore = Part.makeCylinder(
            R_STANDOFF_BORE, h_upper + 4.0,
            App.Vector(sx, sy, Z_UPPER_BOT - 1.0), App.Vector(0, 0, 1),
        )
        solid = solid.cut(socket_cyl).cut(socket_roof).cut(bore)

    solid = solid.removeSplitter()

    # 2.10 Free-Edge 45° Protective & Tactile Chamfers (strictly avoiding Body_Top, Z_SPLIT, Front/Rear mating seams!)
    #      - 6x Under-Body_Top U-Notches (outer 0.50 mm + inner 0.35 mm cable-safe bevels)
    #      - 3x Intermediate Deck pass-through wire slots (top & bottom rims, 0.50 mm)
    #      - Front & rear arched cable tunnel mouths (0.45 mm)
    def near_any_unotch(m, on_outer=True):
        if m.z < UNOTCH_Z_BOT - 0.15 or m.z > Z_TOP - 0.05:
            return False
        for _, p_out, p_in, n_out, t_wall in unotch_specs:
            p_ref = p_out if on_outer else p_in
            d = App.Vector(m.x - p_ref.x, m.y - p_ref.y, 0.0)
            if abs(d.dot(n_out)) < 0.45 and abs(d.dot(t_wall)) <= UNOTCH_R + 0.35:
                return True
        return False

    solid = apply_convex_chamfer(
        solid, "Upper 6x U-Notch outer rims", 0.50,
        lambda e, m, bb: near_any_unotch(m, on_outer=True),
    )
    solid = apply_convex_chamfer(
        solid, "Upper 6x U-Notch inner rims", 0.35,
        lambda e, m, bb: near_any_unotch(m, on_outer=False),
    )
    solid = apply_convex_chamfer(
        solid, "Upper 3x deck wire slots", 0.50,
        lambda e, m, bb: bb.ZLength < 0.05 and (abs(m.z - Z_DECK_TOP) < 0.05 or abs(m.z - Z_UPPER_BOT) < 0.05) and (
            (-19.2 <= m.x <= -12.8 and -23.2 <= m.y <= -16.8) or
            (-21.2 <= m.x <= -14.8 and  20.8 <= m.y <=  26.7) or
            (-81.2 <= m.x <= -76.3 and  -9.2 <= m.y <=   9.2)
        ),
    )
    solid = apply_convex_chamfer(
        solid, "Upper front cable tunnel mouths", 0.45,
        lambda e, m, bb: (abs(m.x - 77.40) < 0.15 or abs(m.x - FRONT_DT_X_BASE) < 0.15) and abs(m.y) <= 3.0 and 28.0 <= m.z <= 37.6,
    )
    solid = apply_convex_chamfer(
        solid, "Upper rear cable tunnel mouths", 0.45,
        lambda e, m, bb: (abs(m.x + 82.90) < 0.15 or abs(m.x + 85.50) < 0.15) and abs(m.y) <= 8.2 and 26.8 <= m.z <= 37.2,
    )
    solid = solid.removeSplitter()

    part_obj = doc.addObject("Part::Feature", "Chassis_Core_Upper")
    part_obj.Label = "Chassis Monocoque Core — Level 2 Upper Electronics Tub (v2)"
    part_obj.Shape = solid
    if hasattr(part_obj, "ViewObject") and part_obj.ViewObject is not None:
        part_obj.ViewObject.Visibility = True
        part_obj.ViewObject.ShapeColor = (0.24, 0.26, 0.30)
    doc.recompute()
    doc.saveAs(fcstd_path)

    if "--export" in sys.argv:
        solid.exportStep(f"{export_step_dir}/parts/chassis/chassis_core_upper.step")
        solid.exportStl(f"{export_stl_dir}/parts/chassis/chassis_core_upper.stl")

    vol_cm3 = solid.Volume / 1000.0
    print(f"✔ Saved Upper Core -> {fcstd_path} | Valid={solid.isValid()}, Solids={len(solid.Solids)}, Vol={vol_cm3:.1f} cm^3 ({vol_cm3*1.27:.1f} g solid)")
    App.closeDocument(doc_name)
    return solid, fcstd_path


def run_generation():
    lower_solid, fcstd_lower_path = build_chassis_core_lower()
    upper_solid, fcstd_upper_path = build_chassis_core_upper()

    # Verify direct Lower <-> Upper form-fit clearance (0.0000 mm^3 collision!)
    lu_coll = lower_solid.common(upper_solid).Volume
    print(f"  Lower <-> Upper Form-Fit Collision Check: {lu_coll:.4f} mm^3")
    if lu_coll > 1e-4:
        raise RuntimeError(f"Lower <-> Upper overlap detected: {lu_coll:.4f} mm^3!")

    # Export combined visual mesh for Three.js / Web-Dashboard & URDF compatibility
    combined_visual = Part.makeCompound([lower_solid, upper_solid])
    combined_visual.exportStl(f"{repo_root}/hardware/mechanics/export/urdf/meshes/chassis_core.stl")


    # =============================================================================
    # 3. Build Assembly: chassis_core_assembly.FCStd
    # =============================================================================
    doc_asm_name = "chassis_core_assembly"
    try:
        App.closeDocument(doc_asm_name)
    except Exception:
        pass
    doc_asm = App.newDocument(doc_asm_name)
    fcstd_asm_path = f"{asm_dir}/chassis_core_assembly.FCStd"
    doc_asm.saveAs(fcstd_asm_path)

    doc_lo = App.openDocument(fcstd_lower_path)
    doc_hi = App.openDocument(fcstd_upper_path)
    doc_st = App.openDocument(f"{cots_dir}/standoff_m3x50_round.FCStd")
    doc_pca = App.openDocument(f"{cots_dir}/pca9685_board.FCStd")
    doc_hub = App.openDocument(f"{models_dir}/sensor_hub_board.FCStd")
    doc_tca = App.openDocument(f"{cots_dir}/tca9548a_board.FCStd")
    doc_bat = App.openDocument(f"{cots_dir}/battery_lipo_2s.FCStd")
    doc_s_m2 = App.openDocument(f"{cots_dir}/screw_m2_button_head.FCStd")
    doc_s_m25 = App.openDocument(f"{cots_dir}/screw_m25x5_button_head.FCStd")

    asm_part = doc_asm.addObject("App::Part", "Chassis_Core_Assembly")
    asm_part.Label = "Lasius Segmented Monocoque Central Core Assembly (v2)"
    for o in asm_part.Origin.OutList:
        if hasattr(o, "Visibility"):
            o.Visibility = False
    asm_part.Origin.Visibility = False
    asm_part.Visibility = True


    def make_link(name, label, src_obj, placement, color=None, parent=asm_part):
        link = doc_asm.addObject("App::Link", name)
        link.Label = label
        link.setLink(src_obj)
        link.Placement = placement
        parent.addObject(link)
        link.Visibility = True
        if hasattr(link, "ViewObject") and link.ViewObject is not None:
            link.ViewObject.Visibility = True
            if color:
                link.ViewObject.OverrideMaterial = True
                mat = link.ViewObject.ShapeMaterial
                mat.DiffuseColor = color
                link.ViewObject.ShapeMaterial = mat
        return link


    COLOR_CORE_LO = (0.20, 0.22, 0.25)  # Anthracite Level 1 Lower Tub
    COLOR_CORE_HI = (0.25, 0.28, 0.32)  # Slate Grey Level 2 Upper Tub (subtle bionic contrast!)
    COLOR_METAL   = (0.76, 0.78, 0.82)  # Anodized Aluminum M3x50 Standoff Sleeves
    COLOR_BAT     = (0.85, 0.65, 0.10)  # Gold / Yellow 2S LiPo

    # 1a. Monocoque Core Level 1 (Lower Battery & ToF Tub)
    make_link("Chassis_Core_Lower", "1a. Monocoque Core Level 1 — Lower Battery Tub", doc_lo.Chassis_Core_Lower, App.Placement(), COLOR_CORE_LO)

    # 1b. Monocoque Core Level 2 (Upper Electronics Tub)
    make_link("Chassis_Core_Upper", "1b. Monocoque Core Level 2 — Upper Electronics Tub", doc_hi.Chassis_Core_Upper, App.Placement(), COLOR_CORE_HI)

    # 1c. 4x COTS M3 x 50 mm Round Metal Standoff Sleeves (Z = 2.65 .. 52.65 mm, 0.65 mm CFRP preload margin)
    st_grp = doc_asm.addObject("App::Part", "Core_Standoffs_M3x50")
    st_grp.Label = "1c. 4x M3 x 50 mm Metal Tie-Rod Standoff Sleeves (COTS)"
    for o in st_grp.Origin.OutList:
        if hasattr(o, "Visibility"):
            o.Visibility = False
    st_grp.Origin.Visibility = False
    st_grp.Visibility = True
    asm_part.addObject(st_grp)

    for tag, (sx, sy) in zip(["FL", "FR", "RL", "RR"], STANDOFFS):
        make_link(
            f"Standoff_M3x50_{tag}",
            f"M3x50 Round Standoff Sleeve {tag} (COTS)",
            doc_st.Standoff_M3x50_Round,
            App.Placement(App.Vector(sx, sy, 2.65), App.Rotation()),
            COLOR_METAL,
            parent=st_grp,
        )

    # 2. Front PCA9685 Board at X = +43.25 mm, Y = -7.00 mm, Z = Z_DECK_TOP + 2.00 mm (+4 mm DuPont plug room!)
    z_pcb = Z_DECK_TOP + 2.00
    p_pca_front = App.Placement(App.Vector(43.25, -7.00, z_pcb), App.Rotation(App.Vector(0, 0, 1), 0.0))
    make_link("Board_PCA9685_Left", "2. PCA9685 Front (Horizontal, Pins +Y Left, Clamps UP)", doc_pca.PCA9685_Board, p_pca_front, None)

    # 3. Rear PCA9685 Board at X = -43.25 mm, Y = +7.00 mm, Z = z_pcb (180° point-symmetric around Sensor Hub!)
    p_pca_rear = App.Placement(App.Vector(-43.25, 7.00, z_pcb), App.Rotation(App.Vector(0, 0, 1), 180.0))
    make_link("Board_PCA9685_Right", "3. PCA9685 Rear (Horizontal, Pins -Y Right, Clamps UP)", doc_pca.PCA9685_Board, p_pca_rear, None)

    # 4. Sensor Hub & 3.3V/GND Distribution Carrier Board seated on Intermediate Deck bosses
    p_hub = App.Placement(App.Vector(0.0, 0.0, z_pcb), App.Rotation())
    make_link("Board_Sensor_Hub", "4. Sensor Hub & 3.3V/GND Distribution Carrier Board", doc_hub.Sensor_Hub_Board, p_hub, None)

    # 5. TCA9548A Multiplexer seated in Hub Female Sockets (elevated +7.00 mm above Hub)
    r_tca = App.Rotation(App.Vector(0, 0, 1), 90.0)
    p_tca = App.Placement(App.Vector(0.0, 0.0, z_pcb + 7.00), r_tca)
    make_link("Board_TCA9548A", "5. TCA9548A I2C Multiplexer (Seated in Hub Sockets)", doc_tca.TCA9548A_Board, p_tca, None)

    # 6. 2S LiPo Battery Pack positioned Forward-Center for CoG balance against rear Top-Deck UBECs
    p_bat = App.Placement(App.Vector(36.00, 0.0, 3.75), App.Rotation())
    make_link("Battery_LiPo_2S", "6. 2S 7.4V LiPo Battery Pack (CoG-Balanced Front-Center, Ovonic 72x33x18mm)", doc_bat.Battery_LiPo_2S, p_bat, None)

    # 7. 10x Core Intermediate-Deck PCB Mounting Screws (8x ISO 7380 M2x5 PCA9685 + 2x ISO 7380 M2.5x5 Sensor Hub)
    pcb_scr_grp = doc_asm.addObject("App::Part", "Core_PCB_Screws")
    pcb_scr_grp.Label = "7. 10x Core PCB Screws (8x ISO 7380 M2x5 PCA9685 + 2x M2.5x5 Sensor Hub)"
    for o in pcb_scr_grp.Origin.OutList:
        if hasattr(o, "Visibility"):
            o.Visibility = False
    pcb_scr_grp.Origin.Visibility = False
    pcb_scr_grp.Visibility = True
    asm_part.addObject(pcb_scr_grp)

    z_scr_pcb = z_pcb + 1.62  # 0.02 mm above 1.60 mm PCB top (29.62 mm -> tip at 24.62 mm, clear of Level 1!)
    COLOR_STEEL = (0.78, 0.80, 0.84)
    for side_tag, cx, cy in [("Left", +43.25, -7.00), ("Right", -43.25, +7.00)]:
        for idx, (dx, dy) in enumerate([(+28.0, +9.5), (+28.0, -9.5), (-28.0, +9.5), (-28.0, -9.5)], start=1):
            make_link(
                f"PCA9685_{side_tag}_Screw_M2_{idx}",
                f"PCA9685 {side_tag} Screw #{idx} (ISO 7380 M2x5)",
                doc_s_m2.M2_Linsenkopfschraube,
                App.Placement(App.Vector(cx + dx, cy + dy, z_scr_pcb), App.Rotation()),
                COLOR_STEEL,
                parent=pcb_scr_grp,
            )
    for idx, hy in enumerate((+13.00, -13.00), start=1):
        make_link(
            f"Sensor_Hub_Screw_M25_{idx}",
            f"Sensor Hub Screw #{idx} (ISO 7380 M2.5x5)",
            doc_s_m25.M25x5_Linsenkopfschraube,
            App.Placement(App.Vector(0.0, hy, z_scr_pcb), App.Rotation()),
            COLOR_STEEL,
            parent=pcb_scr_grp,
        )

    doc_asm.recompute()
    doc_asm.save()
    print(f"✔ Saved Segmented Monocoque Assembly -> {fcstd_asm_path}")

    # Verify 0.0000 mm^3 collisions across ALL components (Lower, Upper, 4x Standoffs, PCBs, LiPo, PCB Screws)
    mating_pairs = {
        ("Board_Sensor_Hub", "Board_TCA9548A"),
        ("Board_TCA9548A", "Board_Sensor_Hub"),
        # Intentional self-tapping thread bite into Upper Intermediate Deck PETG pilot bores (still checks ALL PCBs, headers & Lower!)
        ("Core_PCB_Screws", "Chassis_Core_Upper"),
        ("Chassis_Core_Upper", "Core_PCB_Screws"),
    }

    items = [(o.Name, o.Shape) for o in asm_part.Group if hasattr(o, "Shape") and not o.Shape.isNull()]
    max_coll = 0.0
    for i in range(len(items)):
        for j in range(i + 1, len(items)):
            n1, s1 = items[i]
            n2, s2 = items[j]
            if (n1, n2) in mating_pairs:
                continue
            if s1.BoundBox.intersect(s2.BoundBox):
                v = s1.common(s2).Volume
                if v > 1e-4:
                    print(f"  ❌ COLLISION {n1} <-> {n2}: {v:.4f} mm^3")
                    max_coll = max(max_coll, v)
    if max_coll <= 1e-4:
        print("  ✅ ZERO COLLISIONS in chassis_core_assembly.FCStd (0.0000 mm^3)!")


if __name__ == "__main__" or (len(sys.argv) > 1 and os.path.basename(sys.argv[1]) == "generate_chassis_core.py"):
    run_generation()
    os._exit(0)
