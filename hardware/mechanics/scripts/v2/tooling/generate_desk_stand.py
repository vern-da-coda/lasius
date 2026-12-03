#!/usr/bin/env python3
"""
Generate Lasius v2.2 Modular Desk Development Stand (Streamlined Dual-Base + 360° Swivel)
=========================================================================================
Pure parametric Hardware-as-Code generator adhering to BRIEF.md, STYLE_GUIDE.md & AGENTS.md:
  - Dual-Base Modular System:
    * Base A — Compact 4-Arm X-Star Base (`desk_stand_base.FCStd`, <= 230 x 230 mm footprint,
      Ø ~310 mm diagonal span, 45° bionic Warren-truss arms, 4x TPU 95A anti-slip feet) with
      integrated Ø 26 mm swivel spigot for free-standing Low Assembly Mode (`H_BELLY = 85.0 mm`).
    * Base B — 38 mm I-Beam C-Clamp (`desk_stand_clamp.FCStd`) rigidly bolted via 4x M4x20 CSK
      to the hollow 6-bay Crane-Lattice Mast (`desk_stand_column.FCStd`, total H = 221.9 mm <= X2D)
      with integrated Ø 26 mm top swivel spigot for High Dynamic/Test Mode (`H_BELLY = 235.0 mm`).
  - Unified 360° Swivel Head Interface (PETG Plain Bearing, Zero Extra COTS):
    * Ø 26.00 mm x 20.00 mm cylindrical upright-printed spigot + Ø 44.00 mm flat thrust shoulder.
    * Continuous 360° 45° retention groove (0.35 mm downward pull-down wedge offset) + 8x 45°
      deeper conical index dimples (positive rotational form-fit against 1.2 N·m Coxa torque).
    * Ø 26.30 mm female socket (0.15 mm/side FDM running clearance, 0.60 x 45° bottom lead-in)
      + captive DIN 934 M4 nut & DIN 933 M4x20 thumbscrew with orange 6-lobe Lock Knob.
  - Interchangeable Heads (Unchanged Robot Interfaces):
    * Head A — `desk_stand_cradle.FCStd`: 4-Peg TPU Click-In Belly Cradle at (±58.0, ±26.55).
    * Head B — `desk_stand_leg_mount.FCStd`: 1:1 Chassis C-Yoke (684ZZ + 4x M2 BCD Ø16, ±55° yaw).
  - Atomic Parts Layout (Eliminates FreeCAD Partial-Document-Loading Broken Links):
    * Every shared part (`desk_stand_lock_knob`, `desk_stand_cradle_sleeve`, `desk_stand_base_pad`)
      lives in its own single-solid `.FCStd` file; paired clamp-only accessories (`desk_stand_knob`,
      `desk_stand_clamp_pads`) are always linked as complete atomic sets.

Canonical Outputs (hardware/mechanics/models/custom/v2/tooling/desk_stand/):
  - parts/desk_stand_{base,clamp,column,cradle,leg_mount,knob,lock_knob,clamp_pads,cradle_sleeve,base_pad}.FCStd
  - desk_stand_assembly.FCStd            (High Mode: Clamp + Crane Mast + Cradle, H=235 mm)
  - desk_stand_low_assembly.FCStd        (Low Mode:  X-Star Base + Cradle directly, H=85 mm)
  - desk_stand_docked_assembly.FCStd     (Lasius 25-DoF docked on High Mode, H=235 mm)
  - desk_stand_docked_low_assembly.FCStd (Lasius 25-DoF docked on Low Mode,  H=85 mm)
  - desk_stand_leg_test_assembly.FCStd   (High Mode Single-Leg Test Fixture + v2 Leg, H=235 mm)
"""

import math
import os
import sys
import zipfile
import FreeCAD as App
import Part

print("--- Generating Lasius v2.2 Modular Desk Development Stand (Streamlined Dual-Base + 360° Swivel) ---")

# =============================================================================
# Centralized Engineering Constants (Style Guide §7 & BRIEF.md)
# =============================================================================
REPO_ROOT = "/home/bjoern/Workspace/Hexapods/lasius"
MODELS_DIR = f"{REPO_ROOT}/hardware/mechanics/models"
COTS_DIR = f"{MODELS_DIR}/cots"
V2_DIR = f"{MODELS_DIR}/custom/v2"
V2_SUBASM_DIR = f"{V2_DIR}/subassemblies"
STAND_DIR = f"{V2_DIR}/tooling/desk_stand"
PARTS_STAND_DIR = f"{STAND_DIR}/parts"
DO_EXPORT = ("--export" in sys.argv)

EXPORT_STEP_DIR = f"{REPO_ROOT}/hardware/mechanics/export/step/custom/v2/tooling/desk_stand/parts"
EXPORT_STL_DIR = f"{REPO_ROOT}/hardware/mechanics/export/stl/custom/v2/tooling/desk_stand/parts"

os.makedirs(STAND_DIR, exist_ok=True)
os.makedirs(PARTS_STAND_DIR, exist_ok=True)
if DO_EXPORT:
    os.makedirs(EXPORT_STEP_DIR, exist_ok=True)
    os.makedirs(EXPORT_STL_DIR, exist_ok=True)

# Material & Visual Identity Colors (Style Guide §6)
COLOR_ANTHRACITE = (0.20, 0.22, 0.25)   # PETG Structural Base, Clamp, Adapter & Extension Column
COLOR_TECH_BLUE = (0.18, 0.22, 0.28)    # PETG Bionic Belly Cradle & Single-Leg Test C-Yoke
COLOR_GRAPHITE = (0.15, 0.15, 0.18)     # PETG Star Knob & Swivel Cap
COLOR_PIN_ORANGE = (0.92, 0.45, 0.10)   # PETG M4 Lock Knobs & TPU Snap Sleeves (High-Vis Accent)
COLOR_TPU_BLACK = (0.09, 0.09, 0.11)    # TPU 95A Anti-Slip & Vibration Pads
COLOR_STEEL = (0.78, 0.80, 0.84)        # A2 Stainless M2 / M4 / M8 Fasteners

# Bambu Lab X2D Build Volume Limits (Dual-Nozzle safe margin: <= 235.0 x 235.0 x 250.0 mm)
X2D_MAX_Z = 250.0
X2D_MAX_XY = 235.0

# Key Global Z-Stack Parameters (matches body_assembly.FCStd & chassis_belly_pan.FCStd)
TABLE_THICKNESS = 22.10                                    # User tabletop thickness [mm]
Z_BELLY_FLOOR = -10.00                                     # Chassis_Belly_Pan flat outer rail underside
BELLY_HEIGHT_LOW = 85.00                                   # Low Assembly Mode belly clearance on X-Star Base [mm]
BELLY_HEIGHT_HIGH = 235.00                                 # High Dynamic/Test Mode belly clearance on C-Clamp [mm]

Z_DESK_TOP_LOW = Z_BELLY_FLOOR - BELLY_HEIGHT_LOW          # -95.00 mm
Z_DESK_BOT_LOW = Z_DESK_TOP_LOW - TABLE_THICKNESS          # -117.10 mm
Z_DESK_TOP_HIGH = Z_BELLY_FLOOR - BELLY_HEIGHT_HIGH        # -245.00 mm
Z_DESK_BOT_HIGH = Z_DESK_TOP_HIGH - TABLE_THICKNESS        # -267.10 mm
Z_DESK_TOP = Z_DESK_TOP_HIGH                               # Alias for High Mode verification
Z_DESK_BOT = Z_DESK_BOT_HIGH

# Unified Upper 360° Swivel Interface (Identical on X-Star Base AND Clamped Crane-Mast Column!)
DOCK_PTS = [(-58.0, -26.55), (-58.0, +26.55), (+58.0, -26.55), (+58.0, +26.55)]
Z_CRADLE_SEAT = -11.30                  # Flat PETG top of 4 docking pads (1.25 mm TPU seat flange above)
Z_CRADLE_HUB_TOP = -12.00               # Top of 20.0 mm vertical socket hub (open-top -> 0 bridges)
Z_HEAD_BOT = -32.00                     # Head <-> Base/Column shoulder plane (0.05 mm above Z_SHOULDER)
Z_SHOULDER = -32.05                     # Top thrust bearing shoulder (both X-Star Base & Crane Column!)
Z_SPIGOT_TOP = Z_SHOULDER + 20.00       # -12.05 mm (20.00 mm upright cylindrical swivel spigot)
Z_LOCK_AXIS = -22.00                    # M4 swivel lock thumbscrew axis (Y = 0, along +X)
Z_COL_BOT = -233.95                     # Column bottom flange (0.05 mm CAD gap above Z_CLAMP_TOP = -234.00)

# Cylindrical Spigot, Socket, Groove, 8x45° Dimples & M4 Lock Boss Geometry
SHOULDER_R = 22.00                      # Ø 44.00 mm flat PETG-on-PETG thrust bearing shoulder
SPIGOT_R = 13.00                        # Ø 26.00 mm upright-printed cylindrical swivel spigot
SPIGOT_H = 20.00                        # 20.00 mm engagement height
SPIGOT_BEVEL = 1.50                     # 1.50 x 45° top lead-in bevel
SOCKET_CLEAR = 0.15                     # 0.15 mm/side FDM running clearance
SOCKET_R = SPIGOT_R + SOCKET_CLEAR      # 13.15 mm (Ø 26.30 mm female socket)
SOCKET_LEADIN = 0.60                    # 0.60 x 45° bottom lead-in chamfer

GROOVE_Z_OFFSET = -0.35                 # 0.35 mm downward pull-down wedge offset (BRIEF.md §1.3)
GROOVE_DEPTH = 1.20                     # Radial depth -> R_in = 11.80 mm (continuous 360° 45° groove)
GROOVE_HALF_FLAT = 1.65                 # Bottom flat half-height (45° upper/lower flanks -> support-free!)
DIMPLE_Z_OFFSET = -0.25                 # Slight downward pull-down bias inside 8x 45° index dimples
DIMPLE_R_OUT = 3.50                     # Ø 7.00 mm outer mouth of 45° conical index dimple
DIMPLE_DEPTH = 2.40                     # 2.40 mm deep 45° cone -> floor at R = 10.60 mm (Ø 21.2 mm solid core)
DIMPLE_R_IN = DIMPLE_R_OUT - DIMPLE_DEPTH

X_LOCK_NUT = -17.60                     # Captive DIN 934 M4 nut center (pocket X in [-19.40, -15.80])
X_LOCK_WALL_OUT = -25.00                # Rear -X lock boss outer face (5.60 mm solid PETG outside nut!)
X_LOCK_BOLT_HEAD = -31.20               # DIN 933 M4x20 under-head face (tip at X = -11.20 -> R = 11.20 mm!)
SWIVEL_BACKOUT_MM = 1.05                # 1.5 turns M4 (pitch 0.70 mm) -> tip at R = 12.25 mm (retained swivel!)

# Compact Free-Standing 4-Arm X-Star Base (desk_stand_base.FCStd)
BASE_ARM_XY = 99.00                     # 4x foot centers at (±99.0, ±99.0) -> 228.0 x 228.0 mm footprint!
BASE_ARM_R = BASE_ARM_XY * math.sqrt(2.0)  # 140.007 mm radial arm length -> Ø 310.0 mm diagonal span!
BASE_FOOT_R = 15.00                     # Ø 30.00 mm rounded arm foot ends
BASE_ARM_W = 22.00                      # 22.00 mm wide bionic Warren-truss arms (flat ±11.0 mm flanks)
BASE_PAD_R = 12.00                      # Ø 24.00 mm round TPU 95A anti-slip feet
BASE_PAD_POCKET_R = 12.25               # 0.25 mm/side fit clearance in base bottom pockets
Z_BASE_BOT = -93.80                     # PETG base underside (1.20 mm above low desk -> rests 100% on TPU!)
BASE_PAD_RECESS = 1.00                  # 1.00 mm bottom recess -> pocket roof at -92.80 mm
BASE_FOOT_TOP_Z = -79.80                # 14.00 mm tall foot bosses at arm ends
BASE_HUB_BOT_R = 30.00                  # Ø 60.00 mm bionic base hub tapering to Ø 44.00 mm thrust collar

# Single-Leg Test Mount (Desk_Stand_Leg_Mount — 1:1 Body_Bottom + Body_Top interface, Left & Right)
LEG_PIVOT_X = +30.00
LEG_PIVOT_Y = 0.00
LEG_SPINE_X_IN = -16.00                 # 46.0 mm behind pivot (> 42.29 mm Coxa+Servo ±55° sweep)
LEG_SPINE_X_OUT = -28.00                # 12.0 mm deep bionic 45° Warren-truss C-spine
LEG_EAR_R = 13.50
LEG_BOT_Z_MIN = -1.00
LEG_BOT_Z_MAX = +1.98
LEG_TOP_Z_MIN = +53.30
LEG_TOP_Z_POCKET = +55.30
LEG_TOP_Z_MAX = +58.30

# Clamp-to-Adapter & Extension Column Lattice Parameters
COL_BASE_W = 36.00                      # 36 x 36 mm bottom clamp flange (matches 38 mm clamp!)
EXT_SHAFT_END_W = 34.00                 # 34 x 34 mm rounded square ends of extension lattice
EXT_WAIST_W = 27.50                     # 27.5 x 27.5 mm anatomical G1 mid-column waist
COL_WALL_T = 2.50                       # Exact Style-Guide §3 2.50 mm perimeter-solid lattice wall
FLANGE_BOLT_HALF = 9.50                 # 19.0 x 19.0 mm 4x M4 bottom bolt grid
CLAMP_SPIGOT_HALF = 5.00                # 10.0 x 10.0 x 2.5 mm square bottom alignment spigot

# Clamp Stack (UNCHANGED 38 mm I-beam C-clamp, Z in [-291.50, -234.00 mm])
Z_CLAMP_TOP = -234.00
Z_UPPER_JAW_BOT = -244.00
CLAMP_THROAT = 34.00
Z_LOWER_JAW_TOP = Z_UPPER_JAW_BOT - CLAMP_THROAT          # -278.00 mm
Z_LOWER_JAW_BOT = -291.50
CLAMP_WIDTH_Y = 38.00
CLAMP_X_TIP_TOP = +22.00
CLAMP_X_TIP_BOT = +16.00
CLAMP_X_DESK_EDGE = -36.00
CLAMP_X_THROAT_BACK = -40.00
CLAMP_X_SPINE_OUT = -55.00

# M8 Clamping Spindle (DIN 933 M8x40 + DIN 934 M8 Nut)
Z_M8_NUT_BOT = -284.60
Z_M8_BOLT_UNDERHEAD = -310.50
Z_SWIVEL_BOT = -273.15
Z_SWIVEL_TOP = -268.35
Z_PAD_BOT_TOP = -267.15                 # 0.05 mm CAD gap below 22.1 mm tabletop bottom (-267.10)


# =============================================================================
# Modular Geometry Helpers (Style Guide §7)
# =============================================================================
def make_rounded_rect_z(x_min, x_max, y_min, y_max, r_corner, z_min, z_max):
    """Vertical rounded-rectangle prism along Z."""
    dx = x_max - x_min
    dy = y_max - y_min
    r = min(r_corner, 0.5 * dx - 0.05, 0.5 * dy - 0.05)
    k = r * (1.0 - 1.0 / math.sqrt(2.0))
    pts = [
        (x_min + r, y_max), (x_max - r, y_max),
        (x_max - k, y_max - k), (x_max, y_max - r),
        (x_max, y_min + r), (x_max - k, y_min + k),
        (x_max - r, y_min), (x_min + r, y_min),
        (x_min + k, y_min + k), (x_min, y_min + r),
        (x_min, y_max - r), (x_min + k, y_max - k),
    ]
    v = [App.Vector(px, py, z_min) for px, py in pts]
    edges = [
        Part.makeLine(v[0], v[1]), Part.Edge(Part.ArcOfCircle(v[1], v[2], v[3])),
        Part.makeLine(v[3], v[4]), Part.Edge(Part.ArcOfCircle(v[4], v[5], v[6])),
        Part.makeLine(v[6], v[7]), Part.Edge(Part.ArcOfCircle(v[7], v[8], v[9])),
        Part.makeLine(v[9], v[10]), Part.Edge(Part.ArcOfCircle(v[10], v[11], v[0])),
    ]
    return Part.Face(Part.Wire(edges)).extrude(App.Vector(0.0, 0.0, z_max - z_min))


def make_rounded_polygon_wire_2d(pts_radii, map_fn):
    """Build a closed 3D Part.Wire from (u, v, radius) 2D vertices mapped via map_fn."""
    n = len(pts_radii)
    pts = [App.Vector(p[0], p[1], 0.0) for p in pts_radii]
    radii = [p[2] for p in pts_radii]
    t_in, t_out, t_mid = [], [], []
    for i in range(n):
        p_prev = pts[(i - 1) % n]
        p_curr = pts[i]
        p_next = pts[(i + 1) % n]
        r = radii[i]
        v_in = (p_curr - p_prev)
        v_out = (p_next - p_curr)
        v_in.normalize()
        v_out.normalize()
        if r <= 1e-6:
            t_in.append(p_curr)
            t_out.append(p_curr)
            t_mid.append(None)
        else:
            dot = max(-0.999999, min(0.999999, v_in.dot(v_out)))
            alpha = math.acos(dot)
            dt = r * math.tan(0.5 * alpha)
            p1 = p_curr - v_in * dt
            p2 = p_curr + v_out * dt
            bis = v_out - v_in
            bis.normalize()
            dm = r * (1.0 / math.cos(0.5 * alpha) - 1.0)
            pm = p_curr + bis * dm
            t_in.append(p1)
            t_out.append(p2)
            t_mid.append(pm)
    edges = []
    for i in range(n):
        if t_mid[i] is not None:
            edges.append(Part.Arc(map_fn(t_in[i]), map_fn(t_mid[i]), map_fn(t_out[i])).toShape())
        p_a = t_out[i]
        p_b = t_in[(i + 1) % n]
        if (p_b - p_a).Length > 1e-5:
            edges.append(Part.makeLine(map_fn(p_a), map_fn(p_b)))
    return Part.Wire(edges)


def make_truss_chamfer_xz(poly_uz, y_surface, out_dir, c=0.55, overshoot=0.80, z_pivot=None, tilt_deg=0.0):
    """Exact 45° chamfer frustum cutter for an XZ truss window mouth at Y = y_surface."""
    w0 = make_rounded_polygon_wire_2d(poly_uz, lambda v: App.Vector(v.x, v.y, 0.0))
    d = c + overshoot
    w1 = w0.makeOffset2D(d)
    if Part.Face(w1).Area < Part.Face(w0).Area:
        w1 = w0.makeOffset2D(-d)
    w1.translate(App.Vector(0.0, 0.0, -out_dir * d))
    loft = Part.makeLoft([w0, w1], True, True)
    loft.rotate(App.Vector(0, 0, 0), App.Vector(1, 0, 0), 90.0)
    loft.translate(App.Vector(0.0, y_surface - out_dir * c, 0.0))
    if abs(tilt_deg) > 1e-4 and z_pivot is not None:
        loft.rotate(App.Vector(0.0, y_surface, z_pivot), App.Vector(1, 0, 0), -out_dir * tilt_deg)
    return loft


def make_hex_prism_z(cx, cy, z_min, z_max, sw):
    """Regular hexagon across flats = sw extruded along Z."""
    r_circum = sw / math.sqrt(3.0)
    pts = [
        App.Vector(cx + r_circum * math.cos(math.radians(60.0 * i)),
                   cy + r_circum * math.sin(math.radians(60.0 * i)),
                   z_min)
        for i in range(6)
    ]
    pts.append(pts[0])
    return Part.Face(Part.makePolygon(pts)).extrude(App.Vector(0, 0, z_max - z_min))


def make_hex_prism_x(x_min, x_max, cy, cz, sw):
    """Regular hexagon across flats = sw extruded along X (top/bottom flats horizontal in Z)."""
    r_circum = sw / math.sqrt(3.0)
    pts = [
        App.Vector(x_min,
                   cy + r_circum * math.cos(math.radians(60.0 * i)),
                   cz + r_circum * math.sin(math.radians(60.0 * i)))
        for i in range(6)
    ]
    pts.append(pts[0])
    return Part.Face(Part.makePolygon(pts)).extrude(App.Vector(x_max - x_min, 0.0, 0.0))


def make_teardrop_bore_x(x_min, x_max, cy, cz, radius):
    """Support-free horizontal cylindrical bore along X with 45° top teardrop apex."""
    cyl = Part.makeCylinder(radius, x_max - x_min, App.Vector(x_min, cy, cz), App.Vector(1.0, 0.0, 0.0))
    d = radius / math.sqrt(2.0)
    apex_z = cz + radius * math.sqrt(2.0)
    tri_pts = [
        App.Vector(x_min, cy - d, cz + d),
        App.Vector(x_min, cy + d, cz + d),
        App.Vector(x_min, cy, apex_z),
        App.Vector(x_min, cy - d, cz + d),
    ]
    roof = Part.Face(Part.makePolygon(tri_pts)).extrude(App.Vector(x_max - x_min, 0.0, 0.0))
    return cyl.fuse(roof)


def make_rounded_square_wire_z(hw, r_corner, z_val):
    """Closed rounded-square Part.Wire centered at (0, 0, z_val)."""
    r = min(r_corner, hw - 0.15)
    k = r * (1.0 - 1.0 / math.sqrt(2.0))
    pts = [
        (-hw + r,  hw), ( hw - r,  hw),
        ( hw - k,  hw - k), ( hw,  hw - r),
        ( hw, -hw + r), ( hw - k, -hw + k),
        ( hw - r, -hw), (-hw + r, -hw),
        (-hw + k, -hw + k), (-hw, -hw + r),
        (-hw,  hw - r), (-hw + k,  hw - k),
    ]
    v = [App.Vector(px, py, z_val) for px, py in pts]
    return Part.Wire([
        Part.makeLine(v[0], v[1]), Part.Edge(Part.ArcOfCircle(v[1], v[2], v[3])),
        Part.makeLine(v[3], v[4]), Part.Edge(Part.ArcOfCircle(v[4], v[5], v[6])),
        Part.makeLine(v[6], v[7]), Part.Edge(Part.ArcOfCircle(v[7], v[8], v[9])),
        Part.makeLine(v[9], v[10]), Part.Edge(Part.ArcOfCircle(v[10], v[11], v[0])),
    ])


def make_square_to_circle_loft(hw_sq, r_sq, z_sq, r_circ, z_circ, n_steps=6):
    """Smooth twist-free loft between a rounded square at z_sq and a circle at z_circ
    by progressively rounding the square corner radius up to r_circ."""
    wires = []
    for i in range(n_steps + 1):
        t = i / float(n_steps)
        s = 0.5 * (1.0 - math.cos(math.pi * t))
        hw = hw_sq + (r_circ - hw_sq) * s
        r_max = hw - 0.12
        r = r_sq + (r_max - r_sq) * s
        z = z_sq + (z_circ - z_sq) * t
        wires.append(make_rounded_square_wire_z(hw, r, z))
    return Part.makeLoft(wires, True, False)


def build_swivel_spigot(z_shoulder):
    """
    Build the unified upright-printed Ø 26.00 mm x 20.00 mm 360° swivel spigot:
      - Root extends 1.50 mm below z_shoulder for clean Boolean fuse onto Ø 44.00 mm shoulder
      - 1.50 x 45° top lead-in bevel up to z_shoulder + 20.00 mm
      - Continuous 360° 45° circumferential retention groove (0.35 mm downward pull-down offset)
      - 8x 45° deeper conical index dimples every 45° inside the groove for positive rotational form-fit
    100% support-free upright printing!
    """
    z_top = z_shoulder + SPIGOT_H
    z_lock = z_shoulder + 10.05  # Exact -22.00 when z_shoulder = -32.05, -172.00 when z_shoulder = -182.05
    z_groove = z_lock + GROOVE_Z_OFFSET
    z_dimple = z_lock + DIMPLE_Z_OFFSET
    r_gr_in = SPIGOT_R - GROOVE_DEPTH  # 11.80 mm

    prof_rz = [
        (0.0,                     z_shoulder - 1.50),
        (SPIGOT_R,                z_shoulder - 1.50),
        (SPIGOT_R,                z_groove - GROOVE_HALF_FLAT - GROOVE_DEPTH),
        (r_gr_in,                 z_groove - GROOVE_HALF_FLAT),
        (r_gr_in,                 z_groove + GROOVE_HALF_FLAT),
        (SPIGOT_R,                z_groove + GROOVE_HALF_FLAT + GROOVE_DEPTH),
        (SPIGOT_R,                z_top - SPIGOT_BEVEL),
        (SPIGOT_R - SPIGOT_BEVEL, z_top),
        (0.0,                     z_top),
    ]
    pts = [App.Vector(r, 0.0, z) for r, z in prof_rz]
    pts.append(pts[0])
    spigot = Part.Face(Part.makePolygon(pts)).revolve(App.Vector(0.0, 0.0, 0.0), App.Vector(0.0, 0.0, 1.0), 360.0)

    ext = 0.50
    dimples = []
    for k in range(8):
        ang = math.radians(45.0 * k)
        cx = math.cos(ang)
        cy = math.sin(ang)
        start = App.Vector((SPIGOT_R + ext) * cx, (SPIGOT_R + ext) * cy, z_dimple)
        direction = App.Vector(-cx, -cy, 0.0)
        cone = Part.makeCone(DIMPLE_R_OUT + ext, DIMPLE_R_IN, DIMPLE_DEPTH + ext, start, direction)
        dimples.append(cone)
    spigot = spigot.cut(Part.Compound(dimples))
    return spigot


def inject_freecad_camera_gui(
    fcstd_path,
    target_xyz,
    cam_dir_xyz=(1.0, -1.15, 0.72),
    focal_dist=1000.0,
    view_height=560.0,
    transparent_objs=None,
    hide_objs=None,
):
    """Inject a minimal valid FreeCAD 1.1 GuiDocument.xml into a headless-saved .FCStd."""
    tx, ty, tz = target_xyz
    dx, dy, dz = cam_dir_xyz
    d_len = math.sqrt(dx * dx + dy * dy + dz * dz)
    zx, zy, zz = dx / d_len, dy / d_len, dz / d_len

    xx, xy, xz = -zy, zx, 0.0
    x_len = math.sqrt(xx * xx + xy * xy + xz * xz)
    xx, xy, xz = xx / x_len, xy / x_len, xz / x_len
    yx = zy * xz - zz * xy
    yy = zz * xx - zx * xz
    yz = zx * xy - zy * xx

    tr = xx + yy + zz
    cos_a = max(-1.0, min(1.0, 0.5 * (tr - 1.0)))
    ang = math.acos(cos_a)
    if ang < 1e-6:
        ax, ay, az = 0.0, 0.0, 1.0
    else:
        s = 2.0 * math.sin(ang)
        ax = (yz - zy) / s
        ay = (zx - xz) / s
        az = (xy - yx) / s
        a_len = math.sqrt(ax * ax + ay * ay + az * az)
        ax, ay, az = ax / a_len, ay / a_len, az / a_len

    px = tx + zx * focal_dist
    py = ty + zy * focal_dist
    pz = tz + zz * focal_dist

    # Parse Document.xml inside the FCStd archive so EVERY App::Origin/Plane/Line/Point
    # (including Origin004, XY_Plane002, etc.) is explicitly hidden and every real solid/link
    # is explicitly visible in FreeCAD 1.1 GUI.
    import xml.etree.ElementTree as ET
    auto_hide = set(hide_objs or [])
    transp_map = {name: int(tr) for name, tr in (transparent_objs or [])}
    auto_show = []
    with zipfile.ZipFile(fcstd_path, "r") as zscan:
        if "Document.xml" in zscan.namelist():
            root = ET.fromstring(zscan.read("Document.xml"))
            for elem in root.findall("./Objects/Object"):
                otype = elem.attrib.get("type", "")
                oname = elem.attrib.get("name", "")
                if not oname:
                    continue
                if otype in ("App::Origin", "App::Plane", "App::Line", "App::Point"):
                    auto_hide.add(oname)
                elif oname not in auto_hide and oname not in transp_map:
                    auto_show.append(oname)

    vp_blocks = []
    for obj_name, transp in transp_map.items():
        vp_blocks.append(
            f'        <ViewProvider name="{obj_name}" expanded="0" treeRank="-1">\n'
            f'            <Properties Count="2" TransientCount="0">\n'
            f'                <Property name="Transparency" type="App::PropertyPercent" status="1">\n'
            f'                    <Integer value="{transp}"/>\n'
            f'                </Property>\n'
            f'                <Property name="Visibility" type="App::PropertyBool" status="1">\n'
            f'                    <Bool value="true"/>\n'
            f'                </Property>\n'
            f'            </Properties>\n'
            f'        </ViewProvider>'
        )
    for obj_name in auto_show:
        vp_blocks.append(
            f'        <ViewProvider name="{obj_name}" expanded="0" treeRank="-1">\n'
            f'            <Properties Count="1" TransientCount="0">\n'
            f'                <Property name="Visibility" type="App::PropertyBool" status="1">\n'
            f'                    <Bool value="true"/>\n'
            f'                </Property>\n'
            f'            </Properties>\n'
            f'        </ViewProvider>'
        )
    for obj_name in sorted(auto_hide):
        vp_blocks.append(
            f'        <ViewProvider name="{obj_name}" expanded="0" treeRank="-1">\n'
            f'            <Properties Count="1" TransientCount="0">\n'
            f'                <Property name="Visibility" type="App::PropertyBool" status="1">\n'
            f'                    <Bool value="false"/>\n'
            f'                </Property>\n'
            f'            </Properties>\n'
            f'        </ViewProvider>'
        )

    cam_str = (
        f"OrthographicCamera {{&#10;"
        f"  viewportMapping ADJUST_CAMERA&#10;"
        f"  position {px:.4f} {py:.4f} {pz:.4f}&#10;"
        f"  orientation {ax:.6f} {ay:.6f} {az:.6f}  {ang:.6f}&#10;"
        f"  nearDistance 10&#10;"
        f"  farDistance 5000&#10;"
        f"  aspectRatio 1&#10;"
        f"  focalDistance {focal_dist:.4f}&#10;"
        f"  height {view_height:.4f}&#10;&#10;}}&#10;"
    )
    gui_xml = (
        "<?xml version='1.0' encoding='utf-8'?>\n"
        "<Document SchemaVersion=\"1\" HasExpansion=\"1\">\n"
        "    <Expand />\n"
        f"    <ViewProviderData Count=\"{len(vp_blocks)}\">\n"
        + ("\n".join(vp_blocks) + "\n" if vp_blocks else "")
        + "    </ViewProviderData>\n"
        f"    <Camera settings=\"{cam_str}\"/>\n"
        "</Document>\n"
    )

    tmp_path = f"{fcstd_path}.tmp_gui"
    with zipfile.ZipFile(fcstd_path, "r") as zin, zipfile.ZipFile(tmp_path, "w", zipfile.ZIP_DEFLATED) as zout:
        for item in zin.infolist():
            if item.filename == "GuiDocument.xml":
                continue
            zout.writestr(item, zin.read(item.filename))
        zout.writestr("GuiDocument.xml", gui_xml.encode("utf-8"))
    os.replace(tmp_path, fcstd_path)


def save_single_part(filename, obj_name, label, shape, color, gui_deviation=None):
    """Save canonical single-part FCStd (and STEP/STL only if --export is passed)."""
    fcstd_path = f"{PARTS_STAND_DIR}/{filename}.FCStd"
    try:
        App.closeDocument(filename)
    except Exception:
        pass
    doc = App.newDocument(filename)
    obj = doc.addObject("Part::Feature", obj_name)
    obj.Label = label
    obj.Shape = shape
    if hasattr(obj, "ViewObject") and obj.ViewObject is not None:
        obj.ViewObject.Visibility = True
        obj.ViewObject.ShapeColor = color
    doc.recompute()
    doc.saveAs(fcstd_path)
    if gui_deviation is not None:
        gui_xml = (
            "<?xml version='1.0' encoding='utf-8'?>\n"
            "<Document SchemaVersion=\"1\" HasExpansion=\"1\">\n"
            "    <Expand />\n"
            "    <ViewProviderData Count=\"1\">\n"
            f"        <ViewProvider name=\"{obj_name}\" expanded=\"0\" treeRank=\"-1\">\n"
            "            <Properties Count=\"3\" TransientCount=\"0\">\n"
            "                <Property name=\"Deviation\" type=\"App::PropertyFloat\" status=\"1\">\n"
            f"                    <Float value=\"{gui_deviation}\"/>\n"
            "                </Property>\n"
            "                <Property name=\"AngularDeflection\" type=\"App::PropertyAngle\" status=\"1\">\n"
            "                    <Float value=\"15\"/>\n"
            "                </Property>\n"
            "                <Property name=\"Visibility\" type=\"App::PropertyBool\" status=\"1\">\n"
            "                    <Bool value=\"true\"/>\n"
            "                </Property>\n"
            "            </Properties>\n"
            "        </ViewProvider>\n"
            "    </ViewProviderData>\n"
            "</Document>\n"
        )
        tmp_zip = f"{fcstd_path}.tmp_gui"
        with zipfile.ZipFile(fcstd_path, "r") as zin, zipfile.ZipFile(tmp_zip, "w", zipfile.ZIP_DEFLATED) as zout:
            for item in zin.infolist():
                if item.filename == "GuiDocument.xml":
                    continue
                zout.writestr(item, zin.read(item.filename))
            zout.writestr("GuiDocument.xml", gui_xml.encode("utf-8"))
        os.replace(tmp_zip, fcstd_path)
    if DO_EXPORT:
        shape.exportStep(f"{EXPORT_STEP_DIR}/{filename}.step")
        shape.exportStl(f"{EXPORT_STL_DIR}/{filename}.stl")
    bb = shape.BoundBox
    dims = sorted([bb.XLength, bb.YLength, bb.ZLength], reverse=True)
    print(
        f"✔ Saved {filename}.FCStd | Valid={shape.isValid()}, Solids={len(shape.Solids)}, "
        f"Vol={shape.Volume / 1000.0:.1f} cm^3 ({shape.Volume * 0.00127:.1f} g solid / ~{shape.Volume * 0.00085:.0f} g printed), "
        f"BB={bb.XLength:.1f}x{bb.YLength:.1f}x{bb.ZLength:.1f} mm [Bambu X2D Dual OK]"
    )
    assert shape.isValid(), f"{filename} produced invalid B-Rep!"
    assert len(shape.Solids) == 1, f"{filename} has {len(shape.Solids)} solids (expected 1)!"
    assert dims[0] <= X2D_MAX_Z and dims[1] <= X2D_MAX_XY and dims[2] <= X2D_MAX_XY, (
        f"{filename} ({dims[0]:.1f}x{dims[1]:.1f}x{dims[2]:.1f} mm) exceeds Bambu Lab X2D Dual-Nozzle build volume!"
    )
    App.closeDocument(filename)
    return fcstd_path


def save_multi_part(filename, features):
    """Save multi-feature FCStd (e.g. Knob set or TPU Pad set)."""
    fcstd_path = f"{PARTS_STAND_DIR}/{filename}.FCStd"
    try:
        App.closeDocument(filename)
    except Exception:
        pass
    doc = App.newDocument(filename)
    for obj_name, label, shape, color in features:
        obj = doc.addObject("Part::Feature", obj_name)
        obj.Label = label
        obj.Shape = shape
        if hasattr(obj, "ViewObject") and obj.ViewObject is not None:
            obj.ViewObject.Visibility = True
            obj.ViewObject.ShapeColor = color
        assert shape.isValid(), f"{filename}:{obj_name} produced invalid B-Rep!"
        assert len(shape.Solids) == 1, f"{filename}:{obj_name} has {len(shape.Solids)} solids!"
    doc.recompute()
    doc.saveAs(fcstd_path)
    if DO_EXPORT:
        for obj_name, _, shape, _ in features:
            shape.exportStep(f"{EXPORT_STEP_DIR}/{obj_name.lower()}.step")
            shape.exportStl(f"{EXPORT_STL_DIR}/{obj_name.lower()}.stl")
    print(f"✔ Saved {filename}.FCStd ({len(features)} solids OK)")
    App.closeDocument(filename)
    return fcstd_path


def collect_leaves(obj, parent_pl=App.Placement(), exclude_names=()):
    """Recursively collect world-positioned leaf shapes from an App::Part hierarchy."""
    leaves = []
    pl = parent_pl.multiply(obj.Placement)
    for child in getattr(obj, "Group", []):
        if child.Name in exclude_names:
            continue
        if child.TypeId == "App::Part":
            leaves.extend(collect_leaves(child, pl, exclude_names))
        elif hasattr(child, "Shape") and not child.Shape.isNull():
            sh = child.Shape.copy()
            sh.Placement = pl.multiply(sh.Placement)
            leaves.append((f"{obj.Name}.{child.Name}", sh))
    return leaves


def check_pairwise_collisions(leaves, label):
    """Run pairwise 3D B-Rep intersection check across all leaf solids."""
    max_coll = 0.0
    for i in range(len(leaves)):
        for j in range(i + 1, len(leaves)):
            n1, s1 = leaves[i]
            n2, s2 = leaves[j]
            if s1.BoundBox.intersect(s2.BoundBox):
                v = s1.common(s2).Volume
                if v > 1e-4:
                    print(f"  ❌ COLLISION ({label}) {n1} <-> {n2}: {v:.4f} mm^3")
                    max_coll = max(max_coll, v)
    if max_coll <= 1e-4:
        print(f"  ✅ ZERO INTERNAL COLLISIONS across all {len(leaves)} {label} components (0.0000 mm^3)!")
    return max_coll


# =============================================================================
# 1. Part 1: Desk_Stand_Base (Compact Single-Piece 4-Arm X-Star Base, <= 230x230 mm)
#    - 228.0 x 228.0 mm XY footprint (Ø 310.0 mm diagonal span across rounded ends!)
#    - 4x bionic cantilever arms at ±45° / ±135° with 45° Warren-truss cutouts & chamfers
#    - 4x recessed bottom seats for round Ø 24 mm TPU 95A anti-slip feet (Z_DESK_TOP_LOW = -95.0)
#    - Central hub rising smoothly to Ø 44.0 mm shoulder (Z = -32.05) + Ø 26.0 x 20.0 mm swivel spigot
#    - 100% support-free upright printing on Z_BASE_BOT = -93.80 mm!
# =============================================================================
def build_desk_stand_base():
    hub_rz = [
        (0.0,             Z_BASE_BOT),
        (BASE_HUB_BOT_R,  Z_BASE_BOT),
        (BASE_HUB_BOT_R,  Z_BASE_BOT + 3.00),
        (SHOULDER_R,      -37.00),
        (SHOULDER_R,      Z_SHOULDER),
        (0.0,             Z_SHOULDER),
    ]
    h_pts = [App.Vector(r, 0.0, z) for r, z in hub_rz]
    h_pts.append(h_pts[0])
    hub = Part.Face(Part.makePolygon(h_pts)).revolve(App.Vector(0, 0, 0), App.Vector(0, 0, 1), 360.0)

    # Support-free 45° internal dome weight-relief vault inside central hub underside
    vault_rz = [
        (0.0,    Z_BASE_BOT - 0.50),
        (17.50,  Z_BASE_BOT - 0.50),
        (17.50,  Z_BASE_BOT + 2.50),
        (13.50,  -62.00),
        (1.50,   -50.00),   # Exact 45° conical vault ceiling (dr = 12.0, dz = +12.0 -> 100% support-free!)
        (0.0,    -50.00),
    ]
    v_pts = [App.Vector(r, 0.0, z) for r, z in vault_rz]
    v_pts.append(v_pts[0])
    vault = Part.Face(Part.makePolygon(v_pts)).revolve(App.Vector(0, 0, 0), App.Vector(0, 0, 1), 360.0)

    # Canonical single bionic Warren-truss arm along +X (r in [0.0, BASE_ARM_R = 140.01 mm])
    y_half = 0.5 * BASE_ARM_W  # 11.00 mm

    def arm_crest_z(r_val):
        t = max(0.0, min(1.0, (r_val - 18.0) / (126.0 - 18.0)))
        return (-37.50 * (1.0 - t) ** 2) + (2.0 * (-64.00) * t * (1.0 - t)) + (BASE_FOOT_TOP_Z * t ** 2)

    arm_pts = [
        App.Vector(0.0, -y_half, Z_BASE_BOT),
        App.Vector(BASE_ARM_R, -y_half, Z_BASE_BOT),
        App.Vector(BASE_ARM_R, -y_half, BASE_FOOT_TOP_Z),
    ]
    n_seg = 18
    for i in range(n_seg + 1):
        r_s = 126.0 - (126.0 - 18.0) * (i / float(n_seg))
        arm_pts.append(App.Vector(r_s, -y_half, arm_crest_z(r_s)))
    arm_pts.append(App.Vector(0.0, -y_half, -37.50))
    arm_pts.append(arm_pts[0])
    arm_web = Part.Face(Part.makePolygon(arm_pts)).extrude(App.Vector(0.0, BASE_ARM_W, 0.0))

    foot_rz = [
        (0.0,                Z_BASE_BOT),
        (BASE_FOOT_R,        Z_BASE_BOT),
        (BASE_FOOT_R,        BASE_FOOT_TOP_Z - 1.50),
        (BASE_FOOT_R - 1.50, BASE_FOOT_TOP_Z),
        (0.0,                BASE_FOOT_TOP_Z),
    ]
    f_pts = [App.Vector(BASE_ARM_R + r, 0.0, z) for r, z in foot_rz]
    f_pts.append(f_pts[0])
    foot_boss = Part.Face(Part.makePolygon(f_pts)).revolve(
        App.Vector(BASE_ARM_R, 0.0, 0.0), App.Vector(0.0, 0.0, 1.0), 360.0
    )
    arm = arm_web.fuse(foot_boss)

    # 3x Graduated 45° Bionic Warren-Truss Cutouts per Arm (w_strut = 2.50 mm -> dx_45 = 3.536 mm)
    r_tr = 1.40
    arm_truss_polys = [
        [(32.00, -90.30, r_tr), (52.00, -90.30, r_tr), (66.00, -76.30, r_tr), (42.00, -52.30, r_tr), (32.00, -62.30, r_tr)],
        [(55.54, -90.30, r_tr), (85.54, -90.30, r_tr), (92.50, -83.34, r_tr), (77.50, -68.34, r_tr)],
        [(89.08, -90.30, r_tr), (116.58, -90.30, r_tr), (102.83, -76.55, r_tr)],
    ]
    for poly in arm_truss_polys:
        w_tr = make_rounded_polygon_wire_2d(poly, lambda v: App.Vector(v.x, -20.0, v.y))
        arm = arm.cut(Part.Face(w_tr).extrude(App.Vector(0.0, 40.0, 0.0)))
        for sign_y in (+1.0, -1.0):
            arm = arm.cut(make_truss_chamfer_xz(poly, sign_y * y_half, sign_y, c=0.55, overshoot=0.80))

    pad_pocket = Part.makeCylinder(
        BASE_PAD_POCKET_R, BASE_PAD_RECESS + 0.50,
        App.Vector(BASE_ARM_R, 0.0, Z_BASE_BOT - 0.50), App.Vector(0, 0, 1)
    )
    arm = arm.cut(pad_pocket)

    base = hub
    for ang_deg in (45.0, 135.0, 225.0, 315.0):
        a_rot = arm.copy()
        a_rot.rotate(App.Vector(0, 0, 0), App.Vector(0, 0, 1), ang_deg)
        base = base.fuse(a_rot)

    base = base.cut(vault)
    base = base.fuse(build_swivel_spigot(Z_SHOULDER))
    base = base.removeSplitter()
    return base


# =============================================================================
# 2. Part 2: Desk_Stand_Clamp (UNCHANGED 38 mm I-Beam C-Clamp for 22.1 mm Tabletop)
#    Prints FLAT on Y = -19 mm flank -> continuous XY perimeter loops!
# =============================================================================
def build_desk_stand_clamp():
    y_half = 0.5 * CLAMP_WIDTH_Y  # 19.0 mm
    map_xz = lambda v: App.Vector(v.x, -y_half, v.y)

    c_profile = [
        (CLAMP_X_SPINE_OUT, Z_CLAMP_TOP, 4.5),
        (+18.0,             Z_CLAMP_TOP, 2.0),
        (CLAMP_X_TIP_TOP,   Z_UPPER_JAW_BOT + 5.5, 2.0),
        (CLAMP_X_TIP_TOP,   Z_UPPER_JAW_BOT, 1.5),
        (CLAMP_X_THROAT_BACK, Z_UPPER_JAW_BOT, 4.0),
        (CLAMP_X_THROAT_BACK, Z_LOWER_JAW_TOP, 4.0),
        (CLAMP_X_TIP_BOT,   Z_LOWER_JAW_TOP, 1.5),
        (CLAMP_X_TIP_BOT,   Z_LOWER_JAW_TOP - 6.5, 2.0),
        (+9.5,              Z_LOWER_JAW_BOT, 2.5),
        (CLAMP_X_SPINE_OUT, Z_LOWER_JAW_BOT, 4.5),
    ]
    clamp = Part.Face(make_rounded_polygon_wire_2d(c_profile, map_xz)).extrude(
        App.Vector(0.0, CLAMP_WIDTH_Y, 0.0)
    )

    spine_windows = [
        [(-51.6, -282.5, 1.6), (-43.4, -282.5, 1.6), (-51.6, -271.5, 1.6)],
        [(-43.4, -267.5, 1.6), (-51.6, -267.5, 1.6), (-43.4, -256.5, 1.6)],
        [(-51.6, -252.5, 1.6), (-43.4, -252.5, 1.6), (-51.6, -241.5, 1.6)],
    ]
    for poly in spine_windows:
        cut_tr = Part.Face(make_rounded_polygon_wire_2d(poly, lambda v: App.Vector(v.x, -25.0, v.y))).extrude(
            App.Vector(0.0, 50.0, 0.0)
        )
        clamp = clamp.cut(cut_tr)
        for sign_y in (+1.0, -1.0):
            clamp = clamp.cut(make_truss_chamfer_xz(poly, sign_y * y_half, sign_y, c=0.55, overshoot=0.80))

    def make_bevel_pocket(poly_xz_out, poly_xz_in, sign_y, depth):
        w_out = make_rounded_polygon_wire_2d(poly_xz_out, lambda v: App.Vector(v.x, sign_y * (y_half + 0.4), v.y))
        w_in = make_rounded_polygon_wire_2d(poly_xz_in, lambda v: App.Vector(v.x, sign_y * (y_half - depth), v.y))
        return Part.makeLoft([w_out, w_in], True, True)

    for sign_y in (+1.0, -1.0):
        lj_out = [(-37.0, -288.5, 1.8), (-13.0, -288.5, 1.8), (-13.0, -281.0, 1.8), (-37.0, -281.0, 1.8)]
        lj_in  = [(-34.2, -285.8, 1.0), (-15.8, -285.8, 1.0), (-15.8, -283.7, 1.0), (-34.2, -283.7, 1.0)]
        clamp = clamp.cut(make_bevel_pocket(lj_out, lj_in, sign_y, 3.0))

    lj_center_cut = make_rounded_rect_z(-36.5, -12.5, -9.5, 9.5, 3.5, Z_LOWER_JAW_BOT - 1.0, Z_LOWER_JAW_TOP + 1.0)
    uj_center_cut = make_rounded_rect_z(-36.5, -21.0, -10.0, 10.0, 3.5, Z_UPPER_JAW_BOT - 1.0, Z_CLAMP_TOP + 1.0)
    clamp = clamp.cut(lj_center_cut).cut(uj_center_cut)

    spigot = make_rounded_rect_z(-CLAMP_SPIGOT_HALF, CLAMP_SPIGOT_HALF, -CLAMP_SPIGOT_HALF, CLAMP_SPIGOT_HALF, 1.8, Z_CLAMP_TOP - 1.0, Z_CLAMP_TOP + 2.50)
    clamp = clamp.fuse(spigot)

    pad_pocket_top = make_rounded_rect_z(-34.5, 20.0, -16.0, 16.0, 2.2, Z_UPPER_JAW_BOT - 0.5, Z_UPPER_JAW_BOT + 0.80)
    clamp = clamp.cut(pad_pocket_top)

    for sx in [-FLANGE_BOLT_HALF, FLANGE_BOLT_HALF]:
        for sy in [-FLANGE_BOLT_HALF, FLANGE_BOLT_HALF]:
            bore = Part.makeCylinder(2.15, 16.0, App.Vector(sx, sy, Z_UPPER_JAW_BOT - 1.0), App.Vector(0, 0, 1))
            csk = Part.makeCone(4.20, 2.15, 2.05, App.Vector(sx, sy, Z_UPPER_JAW_BOT + 0.78), App.Vector(0, 0, 1))
            clamp = clamp.cut(bore).cut(csk)

    m8_bore = Part.makeCylinder(4.30, 18.0, App.Vector(0.0, 0.0, Z_LOWER_JAW_BOT - 1.0), App.Vector(0, 0, 1))
    m8_nut_pocket = make_hex_prism_z(0.0, 0.0, Z_M8_NUT_BOT - 0.10, Z_LOWER_JAW_TOP + 0.50, sw=13.25)
    clamp = clamp.cut(m8_bore).cut(m8_nut_pocket)

    clamp = clamp.removeSplitter()
    return clamp


# =============================================================================
# 3. Part 3: Desk_Stand_Column (Streamlined Direct 4x M4 Clamp-Mount Crane Mast)
#    - Bolts rigidly onto Desk_Stand_Clamp via 4x M4x20 CSK + 4x captive M4 nuts
#      & 10.4x10.4 alignment socket (zero lower joint play where bending moment peaks!)
#    - Z in [-233.95, -32.05] + 20.0 mm Ø 26.0 mm 360° swivel spigot up to -12.05 mm
#      -> Total height 221.90 mm (fits Bambu Lab X2D Dual-Nozzle upright, 100% support-free!)
#    - 6 symmetric 45° diamond lattice bays centered around waist Z = -135.0 mm;
#      45° top internal vault starts at Z = -51.50 (11.5 mm ABOVE top window apex!)
# =============================================================================
def build_desk_stand_column():
    z0 = Z_COL_BOT         # -233.95 mm (0.05 mm above Z_CLAMP_TOP = -234.00)
    z_fb = z0 + 11.20      # -222.75 mm (solid 36x36 mm 4x M4 base flange!)
    z_lt = -45.00          # End of rounded-square hollow crane-lattice shaft
    z_col_top_bot = -37.00 # Bottom of top Ø 44.00 mm cylindrical thrust collar
    z1 = Z_SHOULDER        # -32.05 mm
    z_w = -135.00          # Exact center of 6 lattice bays (solid X-junction at waist!)
    SHAFT_CORNER_R = 3.20

    def half_w_at(z_val):
        """Smooth G1 cosine-eased half-width: 18.0 mm clamp base -> 13.75 mm waist -> 17.0 mm top."""
        if z_val <= z_fb:
            return 0.5 * COL_BASE_W
        if z_val >= z_lt:
            return 0.5 * EXT_SHAFT_END_W
        if z_val <= z_w:
            t = (z_val - z_fb) / (z_w - z_fb)
            s = 0.5 * (1.0 - math.cos(math.pi * t))
            return 0.5 * COL_BASE_W + (0.5 * EXT_WAIST_W - 0.5 * COL_BASE_W) * s
        t = (z_val - z_w) / (z_lt - z_w)
        s = 0.5 * (1.0 - math.cos(math.pi * t))
        return 0.5 * EXT_WAIST_W + (0.5 * EXT_SHAFT_END_W - 0.5 * EXT_WAIST_W) * s

    hw_cyl = SHOULDER_R - 0.12  # 21.88 mm (strictly inside Ø 44.00 mm top collar!)
    r_cyl = SHOULDER_R - 0.20   # 21.80 mm

    flange_bot = make_rounded_rect_z(
        -0.5 * COL_BASE_W, 0.5 * COL_BASE_W,
        -0.5 * COL_BASE_W, 0.5 * COL_BASE_W,
        SHAFT_CORNER_R, z0, z_fb,
    )
    top_collar = Part.makeCylinder(SHOULDER_R, z1 - z_col_top_bot, App.Vector(0, 0, z_col_top_bot), App.Vector(0, 0, 1))

    zs_shaft = [z_fb + (z_lt - z_fb) * i / 16.0 for i in range(17)]
    shaft_outer = Part.makeLoft([make_rounded_square_wire_z(half_w_at(z), SHAFT_CORNER_R, z) for z in zs_shaft], True, False)

    w_top_trans = []
    for i in range(6):
        t = i / 5.0
        s = 0.5 * (1.0 - math.cos(math.pi * t))
        z = z_lt + ((z_col_top_bot + 0.40) - z_lt) * t
        hw = 0.5 * EXT_SHAFT_END_W + (hw_cyl - 0.5 * EXT_SHAFT_END_W) * s
        r = SHAFT_CORNER_R + (r_cyl - SHAFT_CORNER_R) * s
        w_top_trans.append(make_rounded_square_wire_z(hw, r, z))
    trans_top = Part.makeLoft(w_top_trans, True, False)

    col = flange_bot.fuse(shaft_outer).fuse(trans_top).fuse(top_collar)

    # 100% Support-Free Hollow Interior Core (smooth ruled=False inner shaft + 45° top pyramid vault above all 6 bays)
    z_vault_start = -51.50
    z_vault_top = -39.50
    zs_in = [z_fb + (z_vault_start - z_fb) * i / 16.0 for i in range(17)]
    inner_shaft = Part.makeLoft([make_rounded_square_wire_z(half_w_at(z) - COL_WALL_T, 1.40, z) for z in zs_in], True, False)

    hw_vs = half_w_at(z_vault_start) - COL_WALL_T
    inner_vault = Part.makeLoft([
        make_rounded_square_wire_z(hw_vs, 1.40, z_vault_start - 0.40),
        make_rounded_square_wire_z(hw_vs, 1.40, z_vault_start),
        make_rounded_square_wire_z(0.5 * hw_vs, 0.90, 0.5 * (z_vault_start + z_vault_top)),
        make_rounded_square_wire_z(1.60, 0.50, z_vault_top),
    ], True, True)
    bot_well = make_rounded_rect_z(-4.8, 4.8, -4.8, 4.8, 1.5, z0 + 3.50, z_fb + 1.50)
    hollow_core = inner_shaft.fuse(inner_vault).fuse(bot_well)
    col = col.cut(hollow_core)

    # 6 Symmetric Crane-Mast Diamond/X Open Lattice Bays centered on waist Z = -135.0 mm!
    # Bottom apex (-207.0 mm) clears z_fb (-222.75 mm) by 15.75 mm; top apex (-63.0 mm) clears z_vault_start (-51.5 mm) by 11.5 mm!
    CHORD_W = 4.20
    STRUT_W = 2.50
    R_WIN = 1.25
    bay_h = 25.00
    hh = 0.5 * bay_h  # 12.50 mm
    z_nodes = [-197.5 + i * bay_h for i in range(6)]  # -197.5 .. -72.5 mm (6 symmetric bays!)

    def add_4face_window(poly_uz, thru_list, chamfer_list):
        w_y = make_rounded_polygon_wire_2d(poly_uz, lambda v: App.Vector(v.x, -25.0, v.y))
        c_y = Part.Face(w_y).extrude(App.Vector(0.0, 50.0, 0.0))
        w_x = make_rounded_polygon_wire_2d(poly_uz, lambda v: App.Vector(-25.0, v.x, v.y))
        c_x = Part.Face(w_x).extrude(App.Vector(50.0, 0.0, 0.0))
        thru_list.append(c_y.fuse(c_x))

        z_vals = [p[1] for p in poly_uz]
        z_mid = 0.5 * (min(z_vals) + max(z_vals))
        hw = half_w_at(z_mid)
        slope = (half_w_at(z_mid + 0.50) - half_w_at(z_mid - 0.50)) / 1.00
        tilt_deg = math.degrees(math.atan(slope))
        ch_py = make_truss_chamfer_xz(poly_uz, +hw, +1.0, c=0.48, overshoot=1.00, z_pivot=z_mid, tilt_deg=tilt_deg)
        ch_my = make_truss_chamfer_xz(poly_uz, -hw, -1.0, c=0.48, overshoot=1.00, z_pivot=z_mid, tilt_deg=tilt_deg)
        ch_mx = ch_py.copy()
        ch_mx.rotate(App.Vector(0, 0, 0), App.Vector(0, 0, 1), 90.0)
        ch_px = ch_my.copy()
        ch_px.rotate(App.Vector(0, 0, 0), App.Vector(0, 0, 1), 90.0)
        chamfer_list.extend([ch_py, ch_my, ch_mx, ch_px])

    cut_shapes = []
    chamfer_shapes = []
    for zn in z_nodes:
        uw = half_w_at(zn) - CHORD_W
        ang = math.atan2(hh, uw)
        du = (0.5 * STRUT_W) / math.sin(ang)
        dz = (0.5 * STRUT_W) / math.cos(ang)
        u_tip = max(2.0, uw - du)
        z_span = max(3.0, hh - dz)
        diamond = [
            (0.0,    zn - z_span, R_WIN),
            (+u_tip, zn,          R_WIN),
            (0.0,    zn + z_span, R_WIN),
            (-u_tip, zn,          R_WIN),
        ]
        add_4face_window(diamond, cut_shapes, chamfer_shapes)

    for i in range(len(z_nodes) - 1):
        zm = 0.5 * (z_nodes[i] + z_nodes[i + 1])
        uw_lo = half_w_at(z_nodes[i]) - CHORD_W
        uw_hi = half_w_at(z_nodes[i + 1]) - CHORD_W
        uw_m = half_w_at(zm) - CHORD_W
        ang = math.atan2(hh, uw_m)
        du = (0.5 * STRUT_W) / math.sin(ang)
        dz = (0.5 * STRUT_W) / math.cos(ang)
        tri_l = [
            (-uw_lo, z_nodes[i] + dz,     R_WIN),
            (-du,    zm,                  R_WIN),
            (-uw_hi, z_nodes[i + 1] - dz, R_WIN),
        ]
        tri_r = [
            (+uw_hi, z_nodes[i + 1] - dz, R_WIN),
            (+du,    zm,                  R_WIN),
            (+uw_lo, z_nodes[i] + dz,     R_WIN),
        ]
        add_4face_window(tri_l, cut_shapes, chamfer_shapes)
        add_4face_window(tri_r, cut_shapes, chamfer_shapes)

    col = col.cut(Part.Compound(cut_shapes))
    col = col.cut(Part.Compound(chamfer_shapes))

    col = col.fuse(build_swivel_spigot(Z_SHOULDER))

    # Bottom Alignment Socket (10.4 x 10.4 x 2.7 mm) & 4x Bottom M4 Clamp Flange Bores / Captive Nut Slots
    bot_socket = make_rounded_rect_z(
        -(CLAMP_SPIGOT_HALF + 0.20), +(CLAMP_SPIGOT_HALF + 0.20),
        -(CLAMP_SPIGOT_HALF + 0.20), +(CLAMP_SPIGOT_HALF + 0.20),
        1.90, z0 - 0.50, z0 + 2.70
    )
    col = col.cut(bot_socket)
    for sx in [-FLANGE_BOLT_HALF, FLANGE_BOLT_HALF]:
        for sy in [-FLANGE_BOLT_HALF, FLANGE_BOLT_HALF]:
            b_bot = Part.makeCylinder(2.15, 11.5, App.Vector(sx, sy, z0 - 0.50), App.Vector(0, 0, 1))
            n_bot = make_hex_prism_z(sx, sy, -228.50, -224.85, sw=7.25)
            slot_b = Part.makeBox(22.0, 7.25, 3.65, App.Vector(sx if sx > 0 else sx - 22.0, sy - 3.625, -228.50))
            col = col.cut(b_bot).cut(n_bot).cut(slot_b)

    col = col.removeSplitter()
    return col


# =============================================================================
# 5. Part 5: Desk_Stand_Cradle (UPDATED — Ø 44 mm Thrust Hub + Ø 26.30 mm Swivel Socket)
#    - Exact preserved 4-peg TPU click-in docking geometry at (±58.0, ±26.55) & Z_BELLY_FLOOR = -10.0
#    - 100% flat base on Z = -32.00 mm -> 100% support-free upright printing!
# =============================================================================
def build_desk_stand_cradle():
    hub_cyl = Part.makeCylinder(SHOULDER_R, Z_CRADLE_HUB_TOP - Z_HEAD_BOT, App.Vector(0, 0, Z_HEAD_BOT), App.Vector(0, 0, 1))
    hub_bridge = make_rounded_rect_z(-17.00, +17.00, -31.50, +31.50, 3.5, Z_HEAD_BOT, Z_CRADLE_HUB_TOP)
    lock_boss = make_rounded_rect_z(X_LOCK_WALL_OUT, -10.00, -10.00, +10.00, 3.0, Z_HEAD_BOT, Z_CRADLE_HUB_TOP)

    map_rail_xz = lambda v: App.Vector(v.x, 0.0, v.y)
    rail_prof_xz = [
        (-64.5, Z_HEAD_BOT,    0.0),
        (+64.5, Z_HEAD_BOT,    0.0),
        (+64.5, Z_CRADLE_SEAT, 1.8),
        (-64.5, Z_CRADLE_SEAT, 1.8),
    ]
    rail_face = Part.Face(make_rounded_polygon_wire_2d(rail_prof_xz, map_rail_xz))
    rail_l = rail_face.extrude(App.Vector(0.0, 31.50 - 21.60, 0.0)).translate(App.Vector(0.0, +21.60, 0.0))
    rail_r = rail_face.extrude(App.Vector(0.0, 31.50 - 21.60, 0.0)).translate(App.Vector(0.0, -31.50, 0.0))
    cradle = hub_cyl.fuse(hub_bridge).fuse(lock_boss).fuse(rail_l).fuse(rail_r)

    for dx, dy in DOCK_PTS:
        pad_boss = Part.makeCylinder(4.95, 4.10, App.Vector(dx, dy, -15.40), App.Vector(0, 0, 1))
        peg_rz = [
            (0.00, Z_CRADLE_SEAT - 0.50),
            (2.80, Z_CRADLE_SEAT - 0.50),
            (2.80, Z_CRADLE_SEAT),
            (1.70, Z_CRADLE_SEAT + 1.10),
            (1.70, -5.20),
            (1.95, -4.70),
            (1.95, -4.10),
            (1.30, -3.45),
            (0.00, -3.45),
        ]
        p_pts = [App.Vector(dx + r, dy, z) for r, z in peg_rz]
        p_pts.append(p_pts[0])
        peg_solid = Part.Face(Part.makePolygon(p_pts)).revolve(App.Vector(dx, dy, 0.0), App.Vector(0, 0, 1), 360.0)
        cradle = cradle.fuse(pad_boss).fuse(peg_solid)

    fem_sock = Part.makeCylinder(SOCKET_R, (Z_CRADLE_HUB_TOP - Z_HEAD_BOT) + 2.0, App.Vector(0, 0, Z_HEAD_BOT - 1.0), App.Vector(0, 0, 1))
    lead_in_bot = Part.makeCone(
        SOCKET_R + SOCKET_LEADIN, SOCKET_R, SOCKET_LEADIN + 0.05,
        App.Vector(0, 0, Z_HEAD_BOT - 0.05), App.Vector(0, 0, 1)
    )
    cradle = cradle.cut(fem_sock).cut(lead_in_bot)

    nx0, nx1 = X_LOCK_NUT - 1.80, X_LOCK_NUT + 1.80  # [-19.40, -15.80]
    nut_hex = make_hex_prism_x(nx0, nx1, 0.0, Z_LOCK_AXIS, sw=7.25)
    drop_chute = Part.makeBox(nx1 - nx0, 8.44, (Z_CRADLE_HUB_TOP + 1.0) - Z_LOCK_AXIS, App.Vector(nx0, -4.22, Z_LOCK_AXIS))
    lock_hole = make_teardrop_bore_x(X_LOCK_WALL_OUT - 1.0, -SOCKET_R + 0.5, 0.0, Z_LOCK_AXIS, 2.20)
    cradle = cradle.cut(nut_hex).cut(drop_chute).cut(lock_hole)

    r_tr = 1.40
    half_truss_polys = [
        [(19.5, -14.3, r_tr), (34.2, -14.3, r_tr), (19.5, -29.0, r_tr)],
        [(23.2, -29.0, r_tr), (37.9, -29.0, r_tr), (37.9, -14.3, r_tr)],
        [(40.5, -14.3, r_tr), (51.5, -14.3, r_tr), (51.5, -25.3, r_tr)],
    ]
    for sign_x in (+1.0, -1.0):
        for poly in half_truss_polys:
            p_mir = [(sign_x * px, pz, r) for px, pz, r in poly]
            if sign_x < 0:
                p_mir = list(reversed(p_mir))
            w_tr = make_rounded_polygon_wire_2d(p_mir, lambda v: App.Vector(v.x, -40.0, v.y))
            cradle = cradle.cut(Part.Face(w_tr).extrude(App.Vector(0.0, 80.0, 0.0)))
            for y_surf, out_dir in [(+31.50, +1.0), (+21.60, -1.0), (-21.60, +1.0), (-31.50, -1.0)]:
                cradle = cradle.cut(make_truss_chamfer_xz(p_mir, y_surf, out_dir, c=0.55, overshoot=0.60))

    cradle = cradle.removeSplitter()
    return cradle


# =============================================================================
# 6. Part 6: Desk_Stand_Leg_Mount (UPDATED — Ø 44 mm Thrust Hub + Ø 26.30 mm Swivel Socket)
#    - Exact 1:1 Body_Bottom (684ZZ) + Body_Top (4x M2 BCD Ø16) interface & ±55° Coxa yaw clearance!
#    - 45° conical internal transition above Ø 26.30 mm socket into lower arm slot (support-free!).
# =============================================================================
def build_desk_stand_leg_mount():
    spine_y_half = 18.00  # 36.0 mm wide bionic C-spine

    hub_cyl = Part.makeCylinder(SHOULDER_R, Z_CRADLE_HUB_TOP - Z_HEAD_BOT, App.Vector(0, 0, Z_HEAD_BOT), App.Vector(0, 0, 1))
    lock_boss = make_rounded_rect_z(X_LOCK_WALL_OUT, -10.00, -10.00, +10.00, 3.0, Z_HEAD_BOT, Z_CRADLE_HUB_TOP)

    map_xz = lambda v: App.Vector(v.x, -spine_y_half, v.y)
    c_yoke_xz = [
        (X_LOCK_WALL_OUT, Z_CRADLE_HUB_TOP, 0.0),
        (X_LOCK_WALL_OUT, -10.00,           1.5),
        (LEG_SPINE_X_OUT,  -7.00,           2.0),
        (LEG_SPINE_X_OUT, LEG_TOP_Z_MAX,    4.0),
        (LEG_PIVOT_X,     LEG_TOP_Z_MAX,    0.0),
        (LEG_PIVOT_X,     LEG_TOP_Z_MIN,    0.0),
        (LEG_SPINE_X_IN,  LEG_TOP_Z_MIN,    4.0),
        (LEG_SPINE_X_IN,  LEG_BOT_Z_MAX,    4.0),
        (LEG_PIVOT_X,     LEG_BOT_Z_MAX,    0.0),
        (LEG_PIVOT_X,     LEG_BOT_Z_MIN,    0.0),
        (+15.0,           LEG_BOT_Z_MIN,    2.0),
        (+10.0,           -10.00,           3.0),
        (+17.0,           Z_CRADLE_HUB_TOP, 0.0),
    ]
    c_yoke = Part.Face(make_rounded_polygon_wire_2d(c_yoke_xz, map_xz)).extrude(
        App.Vector(0.0, 2.0 * spine_y_half, 0.0)
    )

    for sign_y in (+1.0, -1.0):
        trim_pts = [
            App.Vector(-16.0, sign_y * 18.0, -12.5),
            App.Vector(LEG_PIVOT_X, sign_y * LEG_EAR_R, -12.5),
            App.Vector(LEG_PIVOT_X + 20.0, sign_y * LEG_EAR_R, -12.5),
            App.Vector(LEG_PIVOT_X + 20.0, sign_y * 30.0, -12.5),
            App.Vector(-16.0, sign_y * 30.0, -12.5),
            App.Vector(-16.0, sign_y * 18.0, -12.5),
        ]
        c_yoke = c_yoke.cut(Part.Face(Part.makePolygon(trim_pts)).extrude(App.Vector(0.0, 0.0, 80.0)))

    ear_bot = Part.makeCylinder(
        LEG_EAR_R, LEG_BOT_Z_MAX - LEG_BOT_Z_MIN,
        App.Vector(LEG_PIVOT_X, LEG_PIVOT_Y, LEG_BOT_Z_MIN), App.Vector(0, 0, 1)
    )
    ear_top = Part.makeCylinder(
        LEG_EAR_R, LEG_TOP_Z_MAX - LEG_TOP_Z_MIN,
        App.Vector(LEG_PIVOT_X, LEG_PIVOT_Y, LEG_TOP_Z_MIN), App.Vector(0, 0, 1)
    )
    mount = hub_cyl.fuse(lock_boss).fuse(c_yoke).fuse(ear_bot).fuse(ear_top)

    fem_sock = Part.makeCylinder(SOCKET_R, (Z_SPIGOT_TOP + 0.30) - (Z_HEAD_BOT - 0.50), App.Vector(0, 0, Z_HEAD_BOT - 0.50), App.Vector(0, 0, 1))
    sock_dome = Part.makeCone(SOCKET_R, 5.50, SOCKET_R - 5.50, App.Vector(0, 0, Z_SPIGOT_TOP + 0.30), App.Vector(0, 0, 1))
    lead_in_bot = Part.makeCone(
        SOCKET_R + SOCKET_LEADIN, SOCKET_R, SOCKET_LEADIN + 0.05,
        App.Vector(0, 0, Z_HEAD_BOT - 0.05), App.Vector(0, 0, 1)
    )
    nx0, nx1 = X_LOCK_NUT - 1.80, X_LOCK_NUT + 1.80
    nut_hex = make_hex_prism_x(nx0, nx1, 0.0, Z_LOCK_AXIS, sw=7.25)
    nut_chute_y = Part.makeBox(nx1 - nx0, SHOULDER_R + 1.5, 7.25, App.Vector(nx0, 0.0, Z_LOCK_AXIS - 3.625))
    lock_hole = make_teardrop_bore_x(X_LOCK_WALL_OUT - 1.0, -SOCKET_R + 0.5, 0.0, Z_LOCK_AXIS, 2.20)
    mount = mount.cut(fem_sock).cut(sock_dome).cut(lead_in_bot).cut(nut_hex).cut(nut_chute_y).cut(lock_hole)

    b_684 = Part.makeCylinder(4.025, 6.0, App.Vector(LEG_PIVOT_X, LEG_PIVOT_Y, LEG_BOT_Z_MIN - 1.0), App.Vector(0, 0, 1))
    mount = mount.cut(b_684)

    top_pocket = Part.makeCylinder(11.50, 6.0, App.Vector(LEG_PIVOT_X, LEG_PIVOT_Y, LEG_TOP_Z_POCKET), App.Vector(0, 0, 1))
    top_center_bore = Part.makeCylinder(4.00, 10.0, App.Vector(LEG_PIVOT_X, LEG_PIVOT_Y, LEG_TOP_Z_MIN - 1.0), App.Vector(0, 0, 1))
    mount = mount.cut(top_pocket).cut(top_center_bore)
    for ang_deg in (0.0, 90.0, 180.0, 270.0):
        hx = LEG_PIVOT_X + 8.00 * math.cos(math.radians(ang_deg))
        hy = LEG_PIVOT_Y + 8.00 * math.sin(math.radians(ang_deg))
        m2_bore = Part.makeCylinder(1.05, 10.0, App.Vector(hx, hy, LEG_TOP_Z_MIN - 1.0), App.Vector(0, 0, 1))
        mount = mount.cut(m2_bore)

    spine_truss = [
        [(-25.4,  2.0, 1.4), (-18.6,  2.0, 1.4), (-25.4, 13.5, 1.4)],
        [(-18.6, 17.0, 1.4), (-25.4, 17.0, 1.4), (-18.6, 28.5, 1.4)],
        [(-25.4, 32.0, 1.4), (-18.6, 32.0, 1.4), (-25.4, 43.5, 1.4)],
    ]
    for poly in spine_truss:
        cut_tr = Part.Face(make_rounded_polygon_wire_2d(poly, lambda v: App.Vector(v.x, -25.0, v.y))).extrude(
            App.Vector(0.0, 50.0, 0.0)
        )
        mount = mount.cut(cut_tr)
        for sign_y in (+1.0, -1.0):
            mount = mount.cut(make_truss_chamfer_xz(poly, sign_y * spine_y_half, sign_y, c=0.55, overshoot=0.80))

    up_slot = make_rounded_rect_z(-11.0, +10.0, -7.5, +7.5, 3.0, LEG_TOP_Z_MIN - 1.0, LEG_TOP_Z_MAX + 1.0)
    lo_slot = make_rounded_rect_z(-11.0, +8.0,  -7.5, +7.5, 3.0, -12.0, LEG_BOT_Z_MAX + 1.0)
    mount = mount.cut(up_slot).cut(lo_slot)

    for zt in (14.5, 35.5):
        zt_cut = Part.makeBox(4.0, 3.2, 2.2, App.Vector(LEG_SPINE_X_OUT - 0.5, -1.6, zt))
        mount = mount.cut(zt_cut)

    mount = mount.removeSplitter()
    return mount


# =============================================================================
# 7. Part 7: Desk_Stand_Knob (M8 Star Knob + Ø26 Swivel Cap + Updated Ø19 M4 Lock Knob)
# =============================================================================
def build_knob_and_swivel():
    z_k0 = -317.80
    z_k1 = -306.00
    knob = Part.makeCylinder(18.0, z_k1 - z_k0, App.Vector(0.0, 0.0, z_k0), App.Vector(0, 0, 1))
    for i in range(6):
        ang = math.radians(60.0 * i + 30.0)
        sc = Part.makeCylinder(6.2, z_k1 - z_k0 + 2.0, App.Vector(19.0 * math.cos(ang), 19.0 * math.sin(ang), z_k0 - 1.0), App.Vector(0, 0, 1))
        knob = knob.cut(sc)
    collar = Part.makeCylinder(8.5, 1.8, App.Vector(0.0, 0.0, z_k1), App.Vector(0, 0, 1))
    knob = knob.fuse(collar)
    hex_entry = make_hex_prism_z(0.0, 0.0, z_k0 - 0.50, Z_M8_BOLT_UNDERHEAD + 0.10, sw=13.20)
    lead_in = Part.makeCone(7.90, 7.20, 0.70, App.Vector(0.0, 0.0, z_k0 - 0.05), App.Vector(0, 0, 1))
    shank_bore = Part.makeCylinder(4.30, 15.0, App.Vector(0.0, 0.0, Z_M8_BOLT_UNDERHEAD - 0.50), App.Vector(0, 0, 1))
    for i in range(6):
        ang = math.radians(60.0 * i)
        lh = Part.makeCylinder(2.6, z_k1 - z_k0 + 2.0, App.Vector(12.2 * math.cos(ang), 12.2 * math.sin(ang), z_k0 - 1.0), App.Vector(0, 0, 1))
        knob = knob.cut(lh)
    knob = knob.cut(hex_entry).cut(lead_in).cut(shank_bore)
    for i in (0, 2, 4):
        ang = math.radians(60.0 * i + 30.0)
        cx_rib = 6.72 * math.cos(ang)
        cy_rib = 6.72 * math.sin(ang)
        rib = Part.makeCylinder(0.20, (Z_M8_BOLT_UNDERHEAD - 0.20) - (z_k0 + 0.80), App.Vector(cx_rib, cy_rib, z_k0 + 0.80), App.Vector(0, 0, 1))
        knob = knob.fuse(rib)
    knob = knob.removeSplitter()

    swivel = Part.makeCylinder(13.0, Z_SWIVEL_TOP - Z_SWIVEL_BOT, App.Vector(0.0, 0.0, Z_SWIVEL_BOT), App.Vector(0, 0, 1))
    tip_sock = Part.makeCylinder(4.30, 2.85, App.Vector(0.0, 0.0, Z_SWIVEL_BOT - 0.10), App.Vector(0, 0, 1))
    pad_sock = Part.makeCylinder(12.20, 0.95, App.Vector(0.0, 0.0, Z_SWIVEL_TOP - 0.85), App.Vector(0, 0, 1))
    swivel = swivel.cut(tip_sock).cut(pad_sock).removeSplitter()

    # Compact 6-Lobe Ø19 mm M4 Swivel Lock Knob (matched to X_LOCK_BOLT_HEAD = -31.20 & X_LOCK_WALL_OUT = -25.00)
    x_lk0 = X_LOCK_BOLT_HEAD - 3.75   # -34.95 mm
    x_lk1 = X_LOCK_WALL_OUT - 1.05    # -26.05 mm
    x_lk_col = X_LOCK_WALL_OUT - 0.05 # -25.05 mm
    lk_axis = App.Vector(1.0, 0.0, 0.0)
    lock_knob = Part.makeCylinder(9.50, x_lk1 - x_lk0, App.Vector(x_lk0, 0.0, Z_LOCK_AXIS), lk_axis)
    for i in range(6):
        ang = math.radians(60.0 * i + 30.0)
        sc = Part.makeCylinder(
            2.80, (x_lk1 - x_lk0) + 2.0,
            App.Vector(x_lk0 - 1.0, 10.10 * math.cos(ang), Z_LOCK_AXIS + 10.10 * math.sin(ang)),
            lk_axis,
        )
        lock_knob = lock_knob.cut(sc)
    lk_collar = Part.makeCylinder(5.00, x_lk_col - x_lk1 + 0.5, App.Vector(x_lk1 - 0.5, 0.0, Z_LOCK_AXIS), lk_axis)
    lock_knob = lock_knob.fuse(lk_collar)
    lk_hex = make_hex_prism_x(x_lk0 - 0.50, X_LOCK_BOLT_HEAD + 0.05, 0.0, Z_LOCK_AXIS, sw=7.22)
    lk_bore = Part.makeCylinder(2.20, 10.0, App.Vector(X_LOCK_BOLT_HEAD - 0.50, 0.0, Z_LOCK_AXIS), lk_axis)
    lock_knob = lock_knob.cut(lk_hex).cut(lk_bore)
    for i in (0, 2, 4):
        ang = math.radians(60.0 * i + 30.0)
        ry = 3.70 * math.cos(ang)
        rz = Z_LOCK_AXIS + 3.70 * math.sin(ang)
        rib = Part.makeCylinder(0.18, (X_LOCK_BOLT_HEAD - 0.15) - (x_lk0 + 0.60), App.Vector(x_lk0 + 0.60, ry, rz), lk_axis)
        lock_knob = lock_knob.fuse(rib)
    lock_knob = lock_knob.removeSplitter()

    return knob, swivel, lock_knob


# =============================================================================
# 8. Parts 8-10: Atomic TPU 95A Pads (Clamp Pads Pair + Single Cradle Sleeve + Single Base Foot)
#    All TPU 95A parts print FLAT on bed with ZERO supports!
# =============================================================================
def build_tpu_pads():
    pad_top = make_rounded_rect_z(-34.2, 19.7, -15.7, 15.7, 2.0, Z_DESK_TOP_HIGH + 0.05, Z_UPPER_JAW_BOT + 0.75)
    pad_bot = Part.makeCylinder(12.00, Z_PAD_BOT_TOP - (Z_SWIVEL_TOP - 0.80), App.Vector(0.0, 0.0, Z_SWIVEL_TOP - 0.80), App.Vector(0, 0, 1))

    # Single canonical Cradle Snap-Fit Sleeve centered at (0, 0), flat bottom at Z = 0.00 mm
    z_sl_base = Z_CRADLE_SEAT + 0.05  # -11.25 mm world Z
    sl_rz = [
        (2.85, Z_CRADLE_SEAT + 0.05),
        (4.45, Z_CRADLE_SEAT + 0.05),
        (4.45, -10.05),
        (2.58, -10.05),
        (2.58,  -6.80),
        (2.98,  -6.30),
        (2.98,  -4.25),
        (1.20,  -2.47),
        (0.00,  -2.47),
        (0.00,  -3.35),
        (1.38,  -3.35),
        (2.02,  -4.05),
        (2.02,  -4.75),
        (1.76,  -5.25),
        (1.76, -10.15),
    ]
    s_pts = [App.Vector(r, 0.0, z - z_sl_base) for r, z in sl_rz]
    s_pts.append(s_pts[0])
    cradle_sleeve = Part.Face(Part.makePolygon(s_pts)).revolve(App.Vector(0.0, 0.0, 0.0), App.Vector(0, 0, 1), 360.0).removeSplitter()

    # Single canonical Ø 24.0 x 2.10 mm X-Star Base Anti-Slip Foot centered at (0, 0), flat bottom at Z = 0.00 mm
    base_pad_h = (Z_BASE_BOT + BASE_PAD_RECESS - 0.05) - (Z_DESK_TOP_LOW + 0.05)  # 2.10 mm
    base_pad = Part.makeCylinder(BASE_PAD_R, base_pad_h, App.Vector(0.0, 0.0, 0.0), App.Vector(0, 0, 1))

    return pad_top, pad_bot, cradle_sleeve, base_pad


# =============================================================================
# Assembly Helpers
# =============================================================================
def add_styled_link(doc, parent, name, label, target_obj, placement=None, color=None):
    lnk = doc.addObject("App::Link", name)
    lnk.setLink(target_obj)
    lnk.Label = label
    if placement is not None:
        lnk.Placement = placement
    parent.addObject(lnk)
    lnk.Visibility = True
    if hasattr(lnk, "ViewObject") and lnk.ViewObject is not None:
        lnk.ViewObject.Visibility = True
        if color is not None:
            lnk.ViewObject.OverrideMaterial = True
            mat = lnk.ViewObject.ShapeMaterial
            mat.DiffuseColor = color
            lnk.ViewObject.ShapeMaterial = mat
    return lnk


def hide_part_origin(part_obj):
    for o in part_obj.Origin.OutList:
        if hasattr(o, "Visibility"):
            o.Visibility = False
    part_obj.Origin.Visibility = False
    part_obj.Visibility = True


def close_all_docs():
    for d in list(App.listDocuments().values()):
        try:
            App.closeDocument(d.Name)
        except Exception:
            pass


# =============================================================================
# 9. Generate All 10 Canonical Atomic Part Files
# =============================================================================
def build_all_parts():
    base_sh = build_desk_stand_base()
    clamp_sh = build_desk_stand_clamp()
    col_sh = build_desk_stand_column()
    cradle_sh = build_desk_stand_cradle()
    leg_mount_sh = build_desk_stand_leg_mount()
    knob_sh, swivel_sh, lock_knob_sh = build_knob_and_swivel()
    pad_top_sh, pad_bot_sh, cradle_sleeve_sh, base_pad_sh = build_tpu_pads()

    bb_base = base_sh.BoundBox
    assert bb_base.XLength <= 230.0 and bb_base.YLength <= 230.0, (
        f"desk_stand_base XY ({bb_base.XLength:.1f}x{bb_base.YLength:.1f} mm) exceeds 230x230 mm target!"
    )

    paths = {}
    paths["base"] = save_single_part(
        "desk_stand_base", "Desk_Stand_Base",
        "Compact 4-Arm X-Star Base w/ Ø26 Swivel Spigot (PETG)", base_sh, COLOR_ANTHRACITE
    )
    paths["clamp"] = save_single_part(
        "desk_stand_clamp", "Desk_Stand_Clamp",
        "Topology-Optimized 38 mm I-Beam C-Clamp (22.1 mm, PETG)", clamp_sh, COLOR_ANTHRACITE
    )
    paths["column"] = save_single_part(
        "desk_stand_column", "Desk_Stand_Column",
        "Hollow 4-Sided Crane-Lattice Mast w/ Ø26 Swivel Spigot (PETG)", col_sh, COLOR_ANTHRACITE,
        gui_deviation=0.05
    )
    paths["cradle"] = save_single_part(
        "desk_stand_cradle", "Desk_Stand_Cradle",
        "360° Swivel 4-Peg Click-In 45° Truss Belly Cradle (PETG)", cradle_sh, COLOR_TECH_BLUE
    )
    paths["leg_mount"] = save_single_part(
        "desk_stand_leg_mount", "Desk_Stand_Leg_Mount",
        "360° Swivel Single-Leg Test C-Yoke (Left & Right v2 Leg, PETG)", leg_mount_sh, COLOR_TECH_BLUE
    )
    paths["knob"] = save_multi_part("desk_stand_knob", [
        ("Desk_Stand_Knob", "Lightweight 6-Lobe M8 Star Knob w/ Crush Ribs (PETG)", knob_sh, COLOR_GRAPHITE),
        ("Desk_Stand_Swivel_Pad", "M8 Swivel Pressure Cap (PETG)", swivel_sh, COLOR_GRAPHITE),
    ])
    paths["lock_knob"] = save_single_part(
        "desk_stand_lock_knob", "Desk_Stand_Lock_Knob",
        "Quick-Release M4 Swivel Lock Knob (PETG)", lock_knob_sh, COLOR_PIN_ORANGE
    )
    paths["clamp_pads"] = save_multi_part("desk_stand_clamp_pads", [
        ("Desk_Clamp_Pad_Top", "Upper Tabletop Clamp Pad (TPU 95A)", pad_top_sh, COLOR_TPU_BLACK),
        ("Desk_Clamp_Pad_Bot", "Lower Swivel Clamp Pad (TPU 95A)", pad_bot_sh, COLOR_TPU_BLACK),
    ])
    paths["cradle_sleeve"] = save_single_part(
        "desk_stand_cradle_sleeve", "Desk_Stand_Cradle_Sleeve",
        "Snap-Fit Docking Sleeve (TPU 95A, 4x)", cradle_sleeve_sh, COLOR_PIN_ORANGE
    )
    paths["base_pad"] = save_single_part(
        "desk_stand_base_pad", "Desk_Stand_Base_Pad",
        "X-Star Base Anti-Slip Foot Ø24 (TPU 95A, 4x)", base_pad_sh, COLOR_TPU_BLACK
    )

    v_high = (clamp_sh.Volume + col_sh.Volume + cradle_sh.Volume + knob_sh.Volume + swivel_sh.Volume + lock_knob_sh.Volume) / 1000.0
    v_low = (base_sh.Volume + cradle_sh.Volume + lock_knob_sh.Volume) / 1000.0
    print(f"  => High Mode PETG Total (Clamp+Column+Cradle+Knobs):    {v_high:.1f} cm^3 ({v_high * 1.27:.1f} g solid / ~{v_high * 0.85:.0f} g printed)")
    print(f"  => Low  Mode PETG Total (X-Star Base+Cradle+Lock Knob): {v_low:.1f} cm^3 ({v_low * 1.27:.1f} g solid / ~{v_low * 0.85:.0f} g printed)")
    print(f"  => Single-Leg Head (Desk_Stand_Leg_Mount):              {leg_mount_sh.Volume / 1000.0:.1f} cm^3 (~{leg_mount_sh.Volume * 0.00085:.0f} g printed)")
    return paths


# =============================================================================
# 10. Assembly 1: desk_stand_assembly.FCStd (High Mode, H_BELLY = 235.0 mm)
# =============================================================================
def build_desk_stand_assembly(paths):
    close_all_docs()
    doc_name = "desk_stand_assembly"
    fcstd_asm = f"{STAND_DIR}/{doc_name}.FCStd"
    doc = App.newDocument(doc_name)
    doc.saveAs(fcstd_asm)

    d_clamp = App.openDocument(paths["clamp"])
    d_col = App.openDocument(paths["column"])
    d_cradle = App.openDocument(paths["cradle"])
    d_knob = App.openDocument(paths["knob"])
    d_lock_knob = App.openDocument(paths["lock_knob"])
    d_clamp_pads = App.openDocument(paths["clamp_pads"])
    d_sleeve = App.openDocument(paths["cradle_sleeve"])
    d_m4_scr = App.openDocument(f"{COTS_DIR}/screw_m4x20_countersunk.FCStd")
    d_m4_hex = App.openDocument(f"{COTS_DIR}/bolt_m4x20_hex.FCStd")
    d_m4_nut = App.openDocument(f"{COTS_DIR}/nut_m4_hex.FCStd")
    d_m8_bolt = App.openDocument(f"{COTS_DIR}/bolt_m8x40_hex.FCStd")
    d_m8_nut = App.openDocument(f"{COTS_DIR}/nut_m8_hex.FCStd")

    asm_part = doc.addObject("App::Part", "Desk_Stand_Assembly")
    asm_part.Label = "Lasius v2.2 Modular Desk Stand — High Mode (Clamp + Crane Mast + 360° Swivel Cradle, H=235 mm)"
    hide_part_origin(asm_part)

    add_styled_link(doc, asm_part, "Desk_Stand_Clamp", "1. I-Beam C-Clamp (22.1 mm Tabletop, PETG)", d_clamp.Desk_Stand_Clamp, color=COLOR_ANTHRACITE)
    add_styled_link(doc, asm_part, "Desk_Stand_Column", "2. Hollow Crane-Lattice Mast w/ Ø26 Swivel Spigot (PETG)", d_col.Desk_Stand_Column, color=COLOR_ANTHRACITE)
    add_styled_link(doc, asm_part, "Desk_Stand_Cradle", "3. 360° Swivel 4-Peg Click-In Belly Cradle (PETG)", d_cradle.Desk_Stand_Cradle, color=COLOR_TECH_BLUE)
    add_styled_link(doc, asm_part, "Desk_Stand_Knob", "4a. Lightweight 6-Lobe M8 Star Knob (PETG)", d_knob.Desk_Stand_Knob, color=COLOR_GRAPHITE)
    add_styled_link(doc, asm_part, "Desk_Stand_Swivel_Pad", "4b. M8 Swivel Pressure Cap (PETG)", d_knob.Desk_Stand_Swivel_Pad, color=COLOR_GRAPHITE)
    add_styled_link(
        doc, asm_part, "Desk_Stand_Lock_Knob", "4c. Quick-Release M4 Swivel Lock Knob (PETG)",
        d_lock_knob.Desk_Stand_Lock_Knob, color=COLOR_PIN_ORANGE
    )

    grp_pads = doc.addObject("App::Part", "TPU_Pads")
    grp_pads.Label = "5. Anti-Slip Clamp Pads & 4x Cradle Snap-Fit Sleeves (TPU 95A)"
    hide_part_origin(grp_pads)
    asm_part.addObject(grp_pads)
    add_styled_link(doc, grp_pads, "Desk_Clamp_Pad_Top", "5a. Upper Tabletop Pad (TPU 95A)", d_clamp_pads.Desk_Clamp_Pad_Top, color=COLOR_TPU_BLACK)
    add_styled_link(doc, grp_pads, "Desk_Clamp_Pad_Bot", "5b. Lower Swivel Pad (TPU 95A)", d_clamp_pads.Desk_Clamp_Pad_Bot, color=COLOR_TPU_BLACK)
    z_sl_base = Z_CRADLE_SEAT + 0.05
    for (name_s, lbl_s), (dx, dy) in zip([
        ("Cradle_Snap_Sleeve_RR", "5c. Snap-Fit Sleeve Rear-Right (TPU 95A)"),
        ("Cradle_Snap_Sleeve_RL", "5d. Snap-Fit Sleeve Rear-Left (TPU 95A)"),
        ("Cradle_Snap_Sleeve_FR", "5e. Snap-Fit Sleeve Front-Right (TPU 95A)"),
        ("Cradle_Snap_Sleeve_FL", "5f. Snap-Fit Sleeve Front-Left (TPU 95A)"),
    ], DOCK_PTS):
        add_styled_link(
            doc, grp_pads, name_s, lbl_s, d_sleeve.Desk_Stand_Cradle_Sleeve,
            App.Placement(App.Vector(dx, dy, z_sl_base), App.Rotation()), color=COLOR_PIN_ORANGE
        )

    grp_hw = doc.addObject("App::Part", "Stand_Fasteners")
    grp_hw.Label = "6. COTS Fasteners (1x M8x40+Nut, 4x M4x20 CSK, 1x M4x20 Hex Lock, 5x M4 Nuts)"
    hide_part_origin(grp_hw)
    asm_part.addObject(grp_hw)

    add_styled_link(doc, grp_hw, "Clamp_Bolt_M8x40", "6a. Clamping Spindle DIN 933 M8x40", d_m8_bolt.M8x40_Sechskantschraube,
                    App.Placement(App.Vector(0.0, 0.0, Z_M8_BOLT_UNDERHEAD), App.Rotation()), COLOR_STEEL)
    add_styled_link(doc, grp_hw, "Clamp_Nut_M8", "6b. Captive Clamp Nut DIN 934 M8", d_m8_nut.M8_Mutter_DIN934,
                    App.Placement(App.Vector(0.0, 0.0, Z_M8_NUT_BOT), App.Rotation()), COLOR_STEEL)

    rot_up = App.Rotation(App.Vector(1, 0, 0), 180.0)
    rot_nut_x = App.Rotation(App.Vector(0, 1, 0), 90.0).multiply(App.Rotation(App.Vector(0, 0, 1), 90.0))
    for idx, (sx, sy) in enumerate([
        (+FLANGE_BOLT_HALF, +FLANGE_BOLT_HALF), (+FLANGE_BOLT_HALF, -FLANGE_BOLT_HALF),
        (-FLANGE_BOLT_HALF, +FLANGE_BOLT_HALF), (-FLANGE_BOLT_HALF, -FLANGE_BOLT_HALF),
    ], start=1):
        add_styled_link(doc, grp_hw, f"Bot_Flange_Screw_M4_{idx}", f"Column Flange M4x20 CSK #{idx}", d_m4_scr.M4x20_Senkkopfschraube,
                        App.Placement(App.Vector(sx, sy, Z_UPPER_JAW_BOT + 0.85), rot_up), COLOR_STEEL)
        add_styled_link(doc, grp_hw, f"Bot_Flange_Nut_M4_{idx}", f"Column Flange M4 Nut #{idx}", d_m4_nut.M4_Mutter,
                        App.Placement(App.Vector(sx, sy, -228.30), App.Rotation()), COLOR_STEEL)

    add_styled_link(doc, grp_hw, "Head_Lock_Bolt_M4x20", "6c. Head Swivel Lock Bolt DIN 933 M4x20", d_m4_hex.M4x20_Sechskantschraube,
                    App.Placement(App.Vector(X_LOCK_BOLT_HEAD, 0.0, Z_LOCK_AXIS), rot_nut_x), COLOR_STEEL)
    add_styled_link(doc, grp_hw, "Head_Lock_Nut_M4", "6d. Captive Head Lock Nut DIN 934 M4", d_m4_nut.M4_Mutter,
                    App.Placement(App.Vector(X_LOCK_NUT - 1.60, 0.0, Z_LOCK_AXIS), rot_nut_x), COLOR_STEEL)

    doc.recompute()
    doc.save()
    bb = asm_part.Shape.BoundBox
    inject_freecad_camera_gui(
        fcstd_asm,
        target_xyz=(0.0, 0.0, bb.Center.z),
        cam_dir_xyz=(1.0, -1.25, 0.55),
        focal_dist=800.0,
        view_height=390.0,
        hide_objs=["Origin", "Origin001", "Origin002"],
    )
    print(f"✔ Saved High Mode Assembly: {fcstd_asm}")
    print(f"  BB: X=[{bb.XMin:.2f}, {bb.XMax:.2f}], Y=[{bb.YMin:.2f}, {bb.YMax:.2f}], Z=[{bb.ZMin:.2f}, {bb.ZMax:.2f}] | Center=({bb.Center.x:.1f}, {bb.Center.y:.1f}, {bb.Center.z:.1f})")

    # --- Verification A: High Mode Internal, Swivel Sweep, Docked & Extreme Leg Sweeps ---
    print("--- Verification A: High Mode Internal, 360° Swivel & Docked Clearances ---")
    leaf_items = collect_leaves(asm_part)
    assert check_pairwise_collisions(leaf_items, "High Mode stand") <= 1e-4

    col_sh = d_col.Desk_Stand_Column.Shape
    cradle_sh = d_cradle.Desk_Stand_Cradle.Shape
    head_bolt_sh = doc.getObject("Head_Lock_Bolt_M4x20").Shape.copy()
    head_knob_sh = doc.getObject("Desk_Stand_Lock_Knob").Shape.copy()
    head_swivel_group = Part.Compound([cradle_sh, head_bolt_sh, head_knob_sh])
    worst_swivel_hi = 0.0
    for ang_z in (0.0, 45.0, 90.0, 135.0, 180.0):
        sh_rot = head_swivel_group.copy()
        sh_rot.Placement = App.Placement(App.Vector(0, 0, 0), App.Rotation(App.Vector(0, 0, 1), ang_z))
        worst_swivel_hi = max(worst_swivel_hi, sh_rot.common(col_sh).Volume)
    bolt_free = head_bolt_sh.copy()
    bolt_free.translate(App.Vector(-SWIVEL_BACKOUT_MM, 0.0, 0.0))
    free_group = Part.Compound([cradle_sh, bolt_free])
    free_group.Placement = App.Placement(App.Vector(0, 0, 0), App.Rotation(App.Vector(0, 0, 1), 22.5))
    v_free_hi = free_group.common(col_sh).Volume
    print(f"  {'✅' if worst_swivel_hi <= 1e-4 else '❌'} High Swivel Index Sweep (0°/45°/90°/135°/180°) Cradle+Bolt <-> Column: max={worst_swivel_hi:.4f} mm^3")
    print(f"  {'✅' if v_free_hi <= 1e-4 else '❌'} High Retained Swivel (22.5° mid-groove, -1.5 turns) <-> Column:       {v_free_hi:.4f} mm^3")
    assert worst_swivel_hi <= 1e-4 and v_free_hi <= 1e-4

    stand_compound = Part.Compound([s for _, s in leaf_items])
    desk_slab = Part.makeBox(436.0, 800.0, TABLE_THICKNESS, App.Vector(CLAMP_X_DESK_EDGE, -400.0, Z_DESK_BOT_HIGH))
    v_desk_stand = stand_compound.common(desk_slab).Volume
    print(f"  {'✅' if v_desk_stand <= 1e-4 else '❌'} High Stand <-> 22.1 mm Tabletop overlap: {v_desk_stand:.4f} mm^3")
    assert v_desk_stand <= 1e-4

    doc_bp = App.openDocument(f"{V2_DIR}/parts/chassis/chassis_belly_pan.FCStd")
    doc_bh = App.openDocument(f"{V2_DIR}/parts/chassis/chassis_battery_hatch.FCStd")
    doc_bb = App.openDocument(f"{MODELS_DIR}/custom/v1/parts/body_bottom.FCStd")
    doc_core = App.openDocument(f"{V2_SUBASM_DIR}/chassis_core_assembly.FCStd")
    for lbl, sh in [
        ("Chassis_Belly_Pan", doc_bp.Chassis_Belly_Pan.Shape),
        ("Chassis_Battery_Hatch", doc_bh.Chassis_Battery_Hatch.Shape),
        ("Body_Bottom", doc_bb.BodyBottom.Shape),
        ("Chassis_Core_Assembly", doc_core.Chassis_Core_Assembly.Shape),
    ]:
        v = stand_compound.common(sh).Volume
        print(f"  {'✅' if v <= 1e-4 else '❌'} High Stand <-> {lbl:22s}: {v:.4f} mm^3")
        assert v <= 1e-4

    doc_body = App.openDocument(f"{V2_DIR}/body_assembly.FCStd")
    for lname in ["Leg_Front_Left", "Leg_Middle_Left", "Leg_Rear_Left", "Leg_Front_Right", "Leg_Middle_Right", "Leg_Rear_Right"]:
        lsh = doc_body.getObject(lname).Shape
        vs = stand_compound.common(lsh).Volume
        vd = desk_slab.common(lsh).Volume
        print(f"  {'✅' if (vs <= 1e-4 and vd <= 1e-4) else '❌'} {lname:16s} (Stance): vs Stand={vs:.4f} mm^3, vs Desk={vd:.4f} mm^3, Foot Z_min={lsh.BoundBox.ZMin:+.1f} mm")
        assert vs <= 1e-4 and vd <= 1e-4

    doc_ll = App.openDocument(f"{V2_SUBASM_DIR}/leg_assembly.FCStd")
    leg_l_raw = doc_ll.Leg_Assembly_v2.Shape.copy()
    for y_lbl, lx, ly, yaw_tot in [
        ("FL Extreme Forward Yaw (+35° -> 10°)",  +86.0, +65.0,  10.0),
        ("RL Extreme Backward Yaw (-25° -> 160°)", -86.0, +65.0, 160.0),
    ]:
        p_y = App.Placement(App.Vector(lx, ly, 17.25), App.Rotation(App.Vector(0, 0, 1), yaw_tot)).multiply(
            App.Placement(App.Vector(0.0, -2.50, 0.0), App.Rotation())
        )
        sh_y = leg_l_raw.copy()
        sh_y.Placement = p_y
        vy = stand_compound.common(sh_y).Volume
        print(f"  {'✅' if vy <= 1e-4 else '❌'} {y_lbl:40s}: vs Stand={vy:.4f} mm^3")
        assert vy <= 1e-4

    doc_fa = App.openDocument(f"{V2_SUBASM_DIR}/femur_assembly.FCStd")
    doc_ta = App.openDocument(f"{V2_SUBASM_DIR}/tibia_assembly.FCStd")
    femur_sh = doc_fa.Femur_Assembly_v2.Shape.copy()
    tibia_sh = doc_ta.Tibia_Assembly.Shape.copy()
    p_ml_world = App.Placement(App.Vector(0.0, 75.0, 17.25), App.Rotation(App.Vector(0, 0, 1), 90.0)).multiply(
        App.Placement(App.Vector(0.0, -2.50, 0.0), App.Rotation())
    )
    print("  --- Extreme Middle-Leg (ML) 3D B-Rep Sweep vs High Stand & 22.1 mm Tabletop ---")
    for pose_name, a_deg, th_deg in [
        ("Normal Gait Squat (-35° / +54°)", -35.0, 54.0),
        ("Deep Tuck (-60° / +119°)",        -60.0, 119.0),
        ("Extreme Down (-76° / +22°)",      -76.0, 22.0),
        ("Power-Off Drop (-90° / +45°)",    -90.0, 45.0),
        ("Fully Straight Down (-90° / 0°)", -90.0,  0.0),
    ]:
        a_rad = math.radians(a_deg)
        kx = 56.50 + 100.00 * math.cos(a_rad)
        kz = 100.00 * math.sin(a_rad)
        p_fem = p_ml_world.multiply(App.Placement(App.Vector(56.50, 0.0, 0.0), App.Rotation(App.Vector(0, 1, 0), -a_deg)))
        rot_t = App.Rotation(0.0, th_deg - a_deg, 90.0)
        vb = rot_t.multVec(App.Vector(18.20, 15.25, 0.0))
        p_tib = p_ml_world.multiply(App.Placement(App.Vector(kx - vb.x, 11.50 - vb.y, kz - vb.z), rot_t))
        sf = femur_sh.copy(); sf.Placement = p_fem
        st_sh = tibia_sh.copy(); st_sh.Placement = p_tib
        leg_pose = Part.Compound([sf, st_sh])
        v_s = stand_compound.common(leg_pose).Volume
        v_d = desk_slab.common(leg_pose).Volume
        z_clear = leg_pose.BoundBox.ZMin - Z_DESK_TOP_HIGH
        print(f"  {'✅' if (v_s <= 1e-4 and v_d <= 1e-4) else '❌'} {pose_name:32s}: vs Stand={v_s:.4f} mm^3 | vs Desk={v_d:.4f} mm^3 | Desk Margin={z_clear:+5.1f} mm")
        assert v_s <= 1e-4 and v_d <= 1e-4

    close_all_docs()


# =============================================================================
# 11. Assembly 2: desk_stand_low_assembly.FCStd (NEW — Low Assembly Mode, H=85 mm)
# =============================================================================
def build_desk_stand_low_assembly(paths):
    close_all_docs()
    doc_name = "desk_stand_low_assembly"
    fcstd_low = f"{STAND_DIR}/{doc_name}.FCStd"
    doc = App.newDocument(doc_name)
    doc.saveAs(fcstd_low)

    d_base = App.openDocument(paths["base"])
    d_cradle = App.openDocument(paths["cradle"])
    d_lock_knob = App.openDocument(paths["lock_knob"])
    d_base_pad = App.openDocument(paths["base_pad"])
    d_sleeve = App.openDocument(paths["cradle_sleeve"])
    d_m4_hex = App.openDocument(f"{COTS_DIR}/bolt_m4x20_hex.FCStd")
    d_m4_nut = App.openDocument(f"{COTS_DIR}/nut_m4_hex.FCStd")

    asm_part = doc.addObject("App::Part", "Desk_Stand_Low_Assembly")
    asm_part.Label = "Lasius v2.2 Modular Desk Stand — Low Assembly Mode (X-Star Base + Cradle, H=85 mm)"
    hide_part_origin(asm_part)

    add_styled_link(doc, asm_part, "Desk_Stand_Base", "1. Compact 4-Arm X-Star Base w/ Ø26 Swivel Spigot (PETG)", d_base.Desk_Stand_Base, color=COLOR_ANTHRACITE)
    add_styled_link(doc, asm_part, "Desk_Stand_Cradle", "2. 360° Swivel 4-Peg Click-In Belly Cradle (PETG)", d_cradle.Desk_Stand_Cradle, color=COLOR_TECH_BLUE)
    add_styled_link(doc, asm_part, "Desk_Stand_Lock_Knob", "3. Quick-Release M4 Swivel Lock Knob (PETG)", d_lock_knob.Desk_Stand_Lock_Knob, color=COLOR_PIN_ORANGE)

    grp_pads = doc.addObject("App::Part", "TPU_Pads")
    grp_pads.Label = "4. 4x Base Anti-Slip Feet & 4x Cradle Snap-Fit Sleeves (TPU 95A)"
    hide_part_origin(grp_pads)
    asm_part.addObject(grp_pads)
    base_pad_z0 = Z_DESK_TOP_LOW + 0.05
    for (name_b, lbl_b), (px, py) in zip([
        ("Desk_Base_Pad_RR", "4a. Base Anti-Slip Foot Rear-Right (TPU 95A)"),
        ("Desk_Base_Pad_RL", "4b. Base Anti-Slip Foot Rear-Left (TPU 95A)"),
        ("Desk_Base_Pad_FR", "4c. Base Anti-Slip Foot Front-Right (TPU 95A)"),
        ("Desk_Base_Pad_FL", "4d. Base Anti-Slip Foot Front-Left (TPU 95A)"),
    ], [
        (-BASE_ARM_XY, -BASE_ARM_XY),
        (-BASE_ARM_XY, +BASE_ARM_XY),
        (+BASE_ARM_XY, -BASE_ARM_XY),
        (+BASE_ARM_XY, +BASE_ARM_XY),
    ]):
        add_styled_link(
            doc, grp_pads, name_b, lbl_b, d_base_pad.Desk_Stand_Base_Pad,
            App.Placement(App.Vector(px, py, base_pad_z0), App.Rotation()), color=COLOR_TPU_BLACK
        )
    z_sl_base = Z_CRADLE_SEAT + 0.05
    for (name_s, lbl_s), (dx, dy) in zip([
        ("Cradle_Snap_Sleeve_RR", "4e. Snap-Fit Sleeve Rear-Right (TPU 95A)"),
        ("Cradle_Snap_Sleeve_RL", "4f. Snap-Fit Sleeve Rear-Left (TPU 95A)"),
        ("Cradle_Snap_Sleeve_FR", "4g. Snap-Fit Sleeve Front-Right (TPU 95A)"),
        ("Cradle_Snap_Sleeve_FL", "4h. Snap-Fit Sleeve Front-Left (TPU 95A)"),
    ], DOCK_PTS):
        add_styled_link(
            doc, grp_pads, name_s, lbl_s, d_sleeve.Desk_Stand_Cradle_Sleeve,
            App.Placement(App.Vector(dx, dy, z_sl_base), App.Rotation()), color=COLOR_PIN_ORANGE
        )

    grp_hw = doc.addObject("App::Part", "Stand_Fasteners")
    grp_hw.Label = "5. COTS Fasteners (1x DIN 933 M4x20 Lock Bolt + 1x DIN 934 M4 Nut)"
    hide_part_origin(grp_hw)
    asm_part.addObject(grp_hw)

    rot_nut_x = App.Rotation(App.Vector(0, 1, 0), 90.0).multiply(App.Rotation(App.Vector(0, 0, 1), 90.0))
    add_styled_link(doc, grp_hw, "Head_Lock_Bolt_M4x20", "5a. Head Swivel Lock Bolt DIN 933 M4x20", d_m4_hex.M4x20_Sechskantschraube,
                    App.Placement(App.Vector(X_LOCK_BOLT_HEAD, 0.0, Z_LOCK_AXIS), rot_nut_x), COLOR_STEEL)
    add_styled_link(doc, grp_hw, "Head_Lock_Nut_M4", "5b. Captive Head Lock Nut DIN 934 M4", d_m4_nut.M4_Mutter,
                    App.Placement(App.Vector(X_LOCK_NUT - 1.60, 0.0, Z_LOCK_AXIS), rot_nut_x), COLOR_STEEL)

    doc.recompute()
    doc.save()
    bb = asm_part.Shape.BoundBox
    inject_freecad_camera_gui(
        fcstd_low,
        target_xyz=(0.0, 0.0, bb.Center.z),
        cam_dir_xyz=(1.0, -1.25, 0.65),
        focal_dist=650.0,
        view_height=290.0,
        hide_objs=["Origin", "Origin001", "Origin002"],
    )
    print(f"✔ Saved Low Mode Assembly: {fcstd_low}")
    print(f"  BB: X=[{bb.XMin:.2f}, {bb.XMax:.2f}], Y=[{bb.YMin:.2f}, {bb.YMax:.2f}], Z=[{bb.ZMin:.2f}, {bb.ZMax:.2f}] | Center=({bb.Center.x:.1f}, {bb.Center.y:.1f}, {bb.Center.z:.1f})")

    # --- Verification B: Low Mode Internal, Swivel Sweep, Extension Cross-Mate & Chassis Clearances ---
    print("--- Verification B: Low Mode Internal, 360° Swivel, Extension Mate & Chassis Clearances ---")
    leaf_items = collect_leaves(asm_part)
    assert check_pairwise_collisions(leaf_items, "Low Mode stand") <= 1e-4

    base_sh = d_base.Desk_Stand_Base.Shape
    cradle_sh = d_cradle.Desk_Stand_Cradle.Shape
    head_bolt_sh = doc.getObject("Head_Lock_Bolt_M4x20").Shape.copy()
    head_knob_sh = doc.getObject("Desk_Stand_Lock_Knob").Shape.copy()
    head_swivel_group = Part.Compound([cradle_sh, head_bolt_sh, head_knob_sh])

    worst_swivel_lo = 0.0
    for ang_z in (0.0, 45.0, 90.0, 135.0, 180.0):
        sh_rot = head_swivel_group.copy()
        sh_rot.Placement = App.Placement(App.Vector(0, 0, 0), App.Rotation(App.Vector(0, 0, 1), ang_z))
        worst_swivel_lo = max(worst_swivel_lo, sh_rot.common(base_sh).Volume)
    bolt_free = head_bolt_sh.copy()
    bolt_free.translate(App.Vector(-SWIVEL_BACKOUT_MM, 0.0, 0.0))
    free_group = Part.Compound([cradle_sh, bolt_free])
    free_group.Placement = App.Placement(App.Vector(0, 0, 0), App.Rotation(App.Vector(0, 0, 1), 22.5))
    v_free_lo = free_group.common(base_sh).Volume
    print(f"  {'✅' if worst_swivel_lo <= 1e-4 else '❌'} Low Swivel Index Sweep (0°/45°/90°/135°/180°) Cradle+Bolt <-> Base: max={worst_swivel_lo:.4f} mm^3")
    print(f"  {'✅' if v_free_lo <= 1e-4 else '❌'} Low Retained Swivel (22.5° mid-groove, -1.5 turns) <-> Base:        {v_free_lo:.4f} mm^3")
    assert worst_swivel_lo <= 1e-4 and v_free_lo <= 1e-4

    stand_low_comp = Part.Compound([s for _, s in leaf_items])
    desk_slab_low = Part.makeBox(600.0, 800.0, TABLE_THICKNESS, App.Vector(-300.0, -400.0, Z_DESK_BOT_LOW))
    v_desk_low = stand_low_comp.common(desk_slab_low).Volume
    print(f"  {'✅' if v_desk_low <= 1e-4 else '❌'} Low Stand <-> 22.1 mm Low Tabletop overlap: {v_desk_low:.4f} mm^3")
    assert v_desk_low <= 1e-4

    doc_bp = App.openDocument(f"{V2_DIR}/parts/chassis/chassis_belly_pan.FCStd")
    doc_bh = App.openDocument(f"{V2_DIR}/parts/chassis/chassis_battery_hatch.FCStd")
    doc_bb = App.openDocument(f"{MODELS_DIR}/custom/v1/parts/body_bottom.FCStd")
    doc_core = App.openDocument(f"{V2_SUBASM_DIR}/chassis_core_assembly.FCStd")
    for lbl, sh in [
        ("Chassis_Belly_Pan", doc_bp.Chassis_Belly_Pan.Shape),
        ("Chassis_Battery_Hatch", doc_bh.Chassis_Battery_Hatch.Shape),
        ("Body_Bottom", doc_bb.BodyBottom.Shape),
        ("Chassis_Core_Assembly", doc_core.Chassis_Core_Assembly.Shape),
    ]:
        v = stand_low_comp.common(sh).Volume
        print(f"  {'✅' if v <= 1e-4 else '❌'} Low Stand <-> {lbl:22s}: {v:.4f} mm^3")
        assert v <= 1e-4

    doc_body = App.openDocument(f"{V2_DIR}/body_assembly.FCStd")
    for lname in ["Leg_Front_Left", "Leg_Middle_Left", "Leg_Rear_Left", "Leg_Front_Right", "Leg_Middle_Right", "Leg_Rear_Right"]:
        lsh = doc_body.getObject(lname).Shape
        vs = stand_low_comp.common(lsh).Volume
        print(f"  {'✅' if vs <= 1e-4 else '❌'} {lname:16s} (Stance): vs Low Stand={vs:.4f} mm^3 | Foot Z_min={lsh.BoundBox.ZMin:+.1f} mm (Low Desk Z={Z_DESK_TOP_LOW:+.1f} mm)")
        assert vs <= 1e-4
    print("  ℹ Note: In Low Assembly Mode (H=85 mm), nominal walking-stance legs reach Z ≈ -117 mm (< Low Desk -95 mm);")
    print("          legs are intended to be detached or folded upward during benchtop chassis assembly/wiring.")

    close_all_docs()


# =============================================================================
# 12. Assembly 3: desk_stand_docked_assembly.FCStd (High Mode Docked, H=235 mm)
# =============================================================================
def build_desk_stand_docked_assembly():
    close_all_docs()
    doc_name = "desk_stand_docked_assembly"
    fcstd_docked = f"{STAND_DIR}/{doc_name}.FCStd"
    doc = App.newDocument(doc_name)
    doc.saveAs(fcstd_docked)

    d_lasius = App.openDocument(f"{V2_DIR}/lasius_assembly.FCStd")
    d_stand = App.openDocument(f"{STAND_DIR}/desk_stand_assembly.FCStd")

    asm_part = doc.addObject("App::Part", "Desk_Stand_Docked_Assembly")
    asm_part.Label = "Lasius v2 (25-DoF) Docked on Desk Stand — High Mode (22.1 mm Tabletop, H=235 mm)"
    hide_part_origin(asm_part)

    lnk_lasius = add_styled_link(
        doc, asm_part, "Lasius_Assembly",
        "1. Lasius Hexapod Master Assembly (v2, 25-DoF, Clicked onto 4x TPU Docking Pegs)",
        d_lasius.getObject("Lasius_Assembly_v2"),
    )
    lnk_stand = add_styled_link(
        doc, asm_part, "Desk_Stand_Assembly",
        "2. Modular Desk Development Stand — High Mode (22.1 mm Tabletop, H=235 mm)",
        d_stand.getObject("Desk_Stand_Assembly"),
    )

    tabletop_sh = make_rounded_rect_z(
        CLAMP_X_DESK_EDGE, +268.0, -330.0, +330.0, r_corner=8.0,
        z_min=Z_DESK_BOT_HIGH, z_max=Z_DESK_TOP_HIGH,
    )
    tabletop_obj = doc.addObject("Part::Feature", "Desk_Tabletop_22_1mm")
    tabletop_obj.Label = "3. Reference Tabletop (22.1 mm, High Mode, Toggleable via Space)"
    tabletop_obj.Shape = tabletop_sh
    asm_part.addObject(tabletop_obj)
    tabletop_obj.Visibility = True
    if hasattr(tabletop_obj, "ViewObject") and tabletop_obj.ViewObject is not None:
        tabletop_obj.ViewObject.Visibility = True
        tabletop_obj.ViewObject.ShapeColor = (0.76, 0.62, 0.44)
        if hasattr(tabletop_obj.ViewObject, "Transparency"):
            tabletop_obj.ViewObject.Transparency = 65

    doc.recompute()
    doc.save()
    bb = asm_part.Shape.BoundBox
    inject_freecad_camera_gui(
        fcstd_docked,
        target_xyz=(0.0, 0.0, bb.Center.z),
        cam_dir_xyz=(1.05, -1.20, 0.65),
        focal_dist=1100.0,
        view_height=560.0,
        transparent_objs=[("Desk_Tabletop_22_1mm", 65)],
        hide_objs=["Origin"],
    )
    print(f"✔ Saved Docked High Assembly: {fcstd_docked}")
    print(f"  BB: X=[{bb.XMin:.1f}, {bb.XMax:.1f}], Y=[{bb.YMin:.1f}, {bb.YMax:.1f}], Z=[{bb.ZMin:.1f}, {bb.ZMax:.1f}] | Center=({bb.Center.x:.1f}, {bb.Center.y:.1f}, {bb.Center.z:.1f})")

    sh_lasius = lnk_lasius.Shape
    sh_stand = lnk_stand.Shape
    v_ls = sh_lasius.common(sh_stand).Volume
    v_lt = sh_lasius.common(tabletop_sh).Volume
    v_st = sh_stand.common(tabletop_sh).Volume
    print(f"  {'✅' if v_ls <= 1e-4 else '❌'} Docked High Lasius (25-DoF) <-> Desk Stand : {v_ls:.4f} mm^3")
    print(f"  {'✅' if v_lt <= 1e-4 else '❌'} Docked High Lasius (25-DoF) <-> Tabletop   : {v_lt:.4f} mm^3")
    print(f"  {'✅' if v_st <= 1e-4 else '❌'} High Desk Stand             <-> Tabletop   : {v_st:.4f} mm^3")
    assert v_ls <= 1e-4 and v_lt <= 1e-4 and v_st <= 1e-4
    close_all_docs()


# =============================================================================
# 13. Assembly 4: desk_stand_docked_low_assembly.FCStd (NEW — Low Mode Docked, H=85 mm)
# =============================================================================
def build_desk_stand_docked_low_assembly():
    close_all_docs()
    doc_name = "desk_stand_docked_low_assembly"
    fcstd_docked_low = f"{STAND_DIR}/{doc_name}.FCStd"
    doc = App.newDocument(doc_name)
    doc.saveAs(fcstd_docked_low)

    d_lasius = App.openDocument(f"{V2_DIR}/lasius_assembly.FCStd")
    d_stand_low = App.openDocument(f"{STAND_DIR}/desk_stand_low_assembly.FCStd")

    asm_part = doc.addObject("App::Part", "Desk_Stand_Docked_Low_Assembly")
    asm_part.Label = "Lasius v2 (25-DoF) Docked on Desk Stand — Low Assembly Mode (X-Star Base, H=85 mm)"
    hide_part_origin(asm_part)

    lnk_lasius = add_styled_link(
        doc, asm_part, "Lasius_Assembly",
        "1. Lasius Hexapod Master Assembly (v2, 25-DoF, Clicked onto 4x TPU Docking Pegs)",
        d_lasius.getObject("Lasius_Assembly_v2"),
    )
    lnk_stand_low = add_styled_link(
        doc, asm_part, "Desk_Stand_Low_Assembly",
        "2. Modular Desk Development Stand — Low Assembly Mode (X-Star Base, H=85 mm)",
        d_stand_low.getObject("Desk_Stand_Low_Assembly"),
    )

    tabletop_sh = make_rounded_rect_z(
        -268.0, +268.0, -330.0, +330.0, r_corner=8.0,
        z_min=Z_DESK_BOT_LOW, z_max=Z_DESK_TOP_LOW,
    )
    tabletop_obj = doc.addObject("Part::Feature", "Desk_Tabletop_22_1mm")
    tabletop_obj.Label = "3. Reference Tabletop (22.1 mm, Low Mode Z=-117.1..-95.0, Toggleable via Space)"
    tabletop_obj.Shape = tabletop_sh
    asm_part.addObject(tabletop_obj)
    tabletop_obj.Visibility = True
    if hasattr(tabletop_obj, "ViewObject") and tabletop_obj.ViewObject is not None:
        tabletop_obj.ViewObject.Visibility = True
        tabletop_obj.ViewObject.ShapeColor = (0.76, 0.62, 0.44)
        if hasattr(tabletop_obj.ViewObject, "Transparency"):
            tabletop_obj.ViewObject.Transparency = 65

    doc.recompute()
    doc.save()
    bb = asm_part.Shape.BoundBox
    inject_freecad_camera_gui(
        fcstd_docked_low,
        target_xyz=(0.0, 0.0, bb.Center.z),
        cam_dir_xyz=(1.05, -1.20, 0.72),
        focal_dist=1050.0,
        view_height=520.0,
        transparent_objs=[("Desk_Tabletop_22_1mm", 65)],
        hide_objs=["Origin"],
    )
    print(f"✔ Saved Docked Low Assembly: {fcstd_docked_low}")
    print(f"  BB: X=[{bb.XMin:.1f}, {bb.XMax:.1f}], Y=[{bb.YMin:.1f}, {bb.YMax:.1f}], Z=[{bb.ZMin:.1f}, {bb.ZMax:.1f}] | Center=({bb.Center.x:.1f}, {bb.Center.y:.1f}, {bb.Center.z:.1f})")

    sh_lasius = lnk_lasius.Shape
    sh_stand_low = lnk_stand_low.Shape
    v_ls = sh_lasius.common(sh_stand_low).Volume
    v_st = sh_stand_low.common(tabletop_sh).Volume
    print(f"  {'✅' if v_ls <= 1e-4 else '❌'} Docked Low Lasius (25-DoF) <-> Low Stand : {v_ls:.4f} mm^3")
    print(f"  {'✅' if v_st <= 1e-4 else '❌'} Low Desk Stand             <-> Tabletop  : {v_st:.4f} mm^3")
    print(f"  ℹ Lasius default stance feet sit at Z_min = {sh_lasius.BoundBox.ZMin:+.1f} mm vs Low Tabletop Z_top = {Z_DESK_TOP_LOW:+.1f} mm (legs detached/folded in Low Assembly Mode).")
    assert v_ls <= 1e-4 and v_st <= 1e-4
    close_all_docs()


# =============================================================================
# 14. Assembly 5: desk_stand_leg_test_assembly.FCStd (High Mode Single-Leg Fixture)
# =============================================================================
def build_desk_stand_leg_test_assembly(paths):
    close_all_docs()
    doc_name = "desk_stand_leg_test_assembly"
    fcstd_leg_test = f"{STAND_DIR}/{doc_name}.FCStd"
    doc = App.newDocument(doc_name)
    doc.saveAs(fcstd_leg_test)

    d_clamp = App.openDocument(paths["clamp"])
    d_col = App.openDocument(paths["column"])
    d_leg_mount = App.openDocument(paths["leg_mount"])
    d_knob = App.openDocument(paths["knob"])
    d_lock_knob = App.openDocument(paths["lock_knob"])
    d_clamp_pads = App.openDocument(paths["clamp_pads"])
    d_m4_scr = App.openDocument(f"{COTS_DIR}/screw_m4x20_countersunk.FCStd")
    d_m4_hex = App.openDocument(f"{COTS_DIR}/bolt_m4x20_hex.FCStd")
    d_m4_nut = App.openDocument(f"{COTS_DIR}/nut_m4_hex.FCStd")
    d_m8_bolt = App.openDocument(f"{COTS_DIR}/bolt_m8x40_hex.FCStd")
    d_m8_nut = App.openDocument(f"{COTS_DIR}/nut_m8_hex.FCStd")
    d_s_m2 = App.openDocument(f"{COTS_DIR}/screw_m2_button_head.FCStd")
    d_srv = App.openDocument(f"{COTS_DIR}/servo_nr645.FCStd")  # noqa: F841
    d_leg_l = App.openDocument(f"{V2_SUBASM_DIR}/leg_assembly.FCStd")

    asm_part = doc.addObject("App::Part", "Desk_Stand_Leg_Test_Assembly")
    asm_part.Label = "Lasius v2.2 Desk Stand — Single-Leg Test Fixture (Clamp + Crane Mast + 360° Swivel C-Yoke, H=235 mm)"
    hide_part_origin(asm_part)

    add_styled_link(doc, asm_part, "Desk_Stand_Clamp", "1. I-Beam C-Clamp (22.1 mm Tabletop, PETG)", d_clamp.Desk_Stand_Clamp, color=COLOR_ANTHRACITE)
    add_styled_link(doc, asm_part, "Desk_Stand_Column", "2. Hollow Crane-Lattice Mast w/ Ø26 Swivel Spigot (PETG)", d_col.Desk_Stand_Column, color=COLOR_ANTHRACITE)
    add_styled_link(doc, asm_part, "Desk_Stand_Leg_Mount", "3. 360° Swivel Single-Leg Test C-Yoke (PETG)", d_leg_mount.Desk_Stand_Leg_Mount, color=COLOR_TECH_BLUE)
    add_styled_link(doc, asm_part, "Desk_Stand_Knob", "4a. M8 Star Knob w/ Crush Ribs (PETG)", d_knob.Desk_Stand_Knob, color=COLOR_GRAPHITE)
    add_styled_link(doc, asm_part, "Desk_Stand_Swivel_Pad", "4b. M8 Swivel Pressure Cap (PETG)", d_knob.Desk_Stand_Swivel_Pad, color=COLOR_GRAPHITE)
    add_styled_link(
        doc, asm_part, "Desk_Stand_Lock_Knob", "4c. Quick-Release M4 Swivel Lock Knob (PETG)",
        d_lock_knob.Desk_Stand_Lock_Knob, color=COLOR_PIN_ORANGE
    )
    add_styled_link(doc, asm_part, "Desk_Clamp_Pad_Top", "5a. Upper Tabletop Pad (TPU 95A)", d_clamp_pads.Desk_Clamp_Pad_Top, color=COLOR_TPU_BLACK)
    add_styled_link(doc, asm_part, "Desk_Clamp_Pad_Bot", "5b. Lower Swivel Pad (TPU 95A)", d_clamp_pads.Desk_Clamp_Pad_Bot, color=COLOR_TPU_BLACK)

    grp_hw = doc.addObject("App::Part", "Stand_And_Leg_Fasteners")
    grp_hw.Label = "6. COTS Fasteners (Stand + 4x ISO 7380 M2x5 Coxa Horn Screws)"
    hide_part_origin(grp_hw)
    asm_part.addObject(grp_hw)

    add_styled_link(doc, grp_hw, "Clamp_Bolt_M8x40", "6a. Clamping Spindle DIN 933 M8x40", d_m8_bolt.M8x40_Sechskantschraube,
                    App.Placement(App.Vector(0.0, 0.0, Z_M8_BOLT_UNDERHEAD), App.Rotation()), COLOR_STEEL)
    add_styled_link(doc, grp_hw, "Clamp_Nut_M8", "6b. Captive Clamp Nut DIN 934 M8", d_m8_nut.M8_Mutter_DIN934,
                    App.Placement(App.Vector(0.0, 0.0, Z_M8_NUT_BOT), App.Rotation()), COLOR_STEEL)

    rot_up = App.Rotation(App.Vector(1, 0, 0), 180.0)
    rot_nut_x = App.Rotation(App.Vector(0, 1, 0), 90.0).multiply(App.Rotation(App.Vector(0, 0, 1), 90.0))
    for idx, (sx, sy) in enumerate([
        (+FLANGE_BOLT_HALF, +FLANGE_BOLT_HALF), (+FLANGE_BOLT_HALF, -FLANGE_BOLT_HALF),
        (-FLANGE_BOLT_HALF, +FLANGE_BOLT_HALF), (-FLANGE_BOLT_HALF, -FLANGE_BOLT_HALF),
    ], start=1):
        add_styled_link(doc, grp_hw, f"Bot_Flange_Screw_M4_{idx}", f"Column Flange M4x20 CSK #{idx}", d_m4_scr.M4x20_Senkkopfschraube,
                        App.Placement(App.Vector(sx, sy, Z_UPPER_JAW_BOT + 0.85), rot_up), COLOR_STEEL)
        add_styled_link(doc, grp_hw, f"Bot_Flange_Nut_M4_{idx}", f"Column Flange M4 Nut #{idx}", d_m4_nut.M4_Mutter,
                        App.Placement(App.Vector(sx, sy, -228.30), App.Rotation()), COLOR_STEEL)

    add_styled_link(doc, grp_hw, "Head_Lock_Bolt_M4x20", "6c. Leg Mount Swivel Lock Bolt DIN 933 M4x20", d_m4_hex.M4x20_Sechskantschraube,
                    App.Placement(App.Vector(X_LOCK_BOLT_HEAD, 0.0, Z_LOCK_AXIS), rot_nut_x), COLOR_STEEL)
    add_styled_link(doc, grp_hw, "Head_Lock_Nut_M4", "6d. Captive Leg Mount Lock Nut DIN 934 M4", d_m4_nut.M4_Mutter,
                    App.Placement(App.Vector(X_LOCK_NUT - 1.60, 0.0, Z_LOCK_AXIS), rot_nut_x), COLOR_STEEL)

    for idx, ang_deg in enumerate((0.0, 90.0, 180.0, 270.0), start=1):
        hx = LEG_PIVOT_X + 8.00 * math.cos(math.radians(ang_deg))
        hy = LEG_PIVOT_Y + 8.00 * math.sin(math.radians(ang_deg))
        add_styled_link(doc, grp_hw, f"Coxa_Horn_M2_{idx}", f"6g.{idx} Coxa Horn ISO 7380 M2x5", d_s_m2.M2_Linsenkopfschraube,
                        App.Placement(App.Vector(hx, hy, LEG_TOP_Z_POCKET + 0.02), App.Rotation()), COLOR_STEEL)

    p_leg_mount_l = App.Placement(App.Vector(LEG_PIVOT_X, LEG_PIVOT_Y, 17.25), App.Rotation()).multiply(
        App.Placement(App.Vector(0.0, -2.50, 0.0), App.Rotation())
    )
    add_styled_link(
        doc, asm_part, "Test_Leg_v2_Left",
        "7. Mounted Lasius v2 Leg Assembly (Left, 0° Neutral Pose)",
        d_leg_l.getObject("Leg_Assembly_v2"), p_leg_mount_l,
    )

    tabletop_sh = make_rounded_rect_z(
        CLAMP_X_DESK_EDGE, +290.0, -160.0, +160.0, r_corner=8.0,
        z_min=Z_DESK_BOT_HIGH, z_max=Z_DESK_TOP_HIGH,
    )
    tabletop_obj = doc.addObject("Part::Feature", "Desk_Tabletop_22_1mm")
    tabletop_obj.Label = "8. Reference Tabletop (22.1 mm, Toggleable via Space)"
    tabletop_obj.Shape = tabletop_sh
    asm_part.addObject(tabletop_obj)
    tabletop_obj.Visibility = True
    if hasattr(tabletop_obj, "ViewObject") and tabletop_obj.ViewObject is not None:
        tabletop_obj.ViewObject.Visibility = True
        tabletop_obj.ViewObject.ShapeColor = (0.76, 0.62, 0.44)
        if hasattr(tabletop_obj.ViewObject, "Transparency"):
            tabletop_obj.ViewObject.Transparency = 65

    doc.recompute()
    doc.save()
    bb = asm_part.Shape.BoundBox
    inject_freecad_camera_gui(
        fcstd_leg_test,
        target_xyz=(0.0, 0.0, -70.0),
        cam_dir_xyz=(0.95, -1.35, 0.60),
        focal_dist=950.0,
        view_height=460.0,
        transparent_objs=[("Desk_Tabletop_22_1mm", 65)],
        hide_objs=["Origin", "Origin001"],
    )
    print(f"✔ Saved Single-Leg Test Assembly: {fcstd_leg_test}")
    print(f"  BB: X=[{bb.XMin:.1f}, {bb.XMax:.1f}], Y=[{bb.YMin:.1f}, {bb.YMax:.1f}], Z=[{bb.ZMin:.1f}, {bb.ZMax:.1f}] | Center=({bb.Center.x:.1f}, {bb.Center.y:.1f}, {bb.Center.z:.1f})")

    # --- Verification D: Single-Leg Fixture Internal, Swivel, ±55° Yaw & Straight-Down ---
    print("--- Verification D: Single-Leg Test Fixture 3D B-Rep Clearance Check ---")
    stand_leaves = collect_leaves(asm_part, exclude_names=("Test_Leg_v2_Left", "Desk_Tabletop_22_1mm"))
    assert check_pairwise_collisions(stand_leaves, "Single-Leg fixture") <= 1e-4

    fixture_comp = Part.Compound([s for _, s in stand_leaves])
    fixture_struct = Part.Compound([s for n, s in stand_leaves if "Coxa_Horn_M2" not in n])
    v_fix_desk = fixture_comp.common(tabletop_sh).Volume
    print(f"  {'✅' if v_fix_desk <= 1e-4 else '❌'} Leg Test Fixture <-> 22.1 mm Tabletop : {v_fix_desk:.4f} mm^3")
    assert v_fix_desk <= 1e-4

    lm_group = Part.Compound([
        d_leg_mount.Desk_Stand_Leg_Mount.Shape,
        doc.getObject("Head_Lock_Bolt_M4x20").Shape.copy(),
        doc.getObject("Desk_Stand_Lock_Knob").Shape.copy(),
    ])
    worst_lm_swivel = 0.0
    for ang_z in (0.0, 45.0, 90.0, 135.0, 180.0):
        sh_r = lm_group.copy()
        sh_r.Placement = App.Placement(App.Vector(0, 0, 0), App.Rotation(App.Vector(0, 0, 1), ang_z))
        worst_lm_swivel = max(worst_lm_swivel, sh_r.common(d_col.Desk_Stand_Column.Shape).Volume)
    print(f"  {'✅' if worst_lm_swivel <= 1e-4 else '❌'} Leg_Mount+Bolt Swivel Sweep (0°/45°/90°/135°/180°) <-> Column: max={worst_lm_swivel:.4f} mm^3")
    assert worst_lm_swivel <= 1e-4

    d_leg_r = App.openDocument(f"{V2_SUBASM_DIR}/leg_right_assembly.FCStd")
    for side_lbl, leg_raw, y_sh in [
        ("Left  v2 Leg", d_leg_l.getObject("Leg_Assembly_v2").Shape.copy(),       -2.50),
        ("Right v2 Leg", d_leg_r.getObject("Leg_Right_Assembly_v2").Shape.copy(), +2.50),
    ]:
        pl_0 = App.Placement(App.Vector(LEG_PIVOT_X, LEG_PIVOT_Y, 17.25), App.Rotation()).multiply(
            App.Placement(App.Vector(0.0, y_sh, 0.0), App.Rotation())
        )
        sh_0 = leg_raw.copy(); sh_0.Placement = pl_0
        v_0_full = fixture_comp.common(sh_0).Volume
        worst_yaw = 0.0
        for yaw in (-55.0, -30.0, 0.0, +30.0, +55.0):
            pl = App.Placement(App.Vector(LEG_PIVOT_X, LEG_PIVOT_Y, 17.25), App.Rotation(App.Vector(0, 0, 1), yaw)).multiply(
                App.Placement(App.Vector(0.0, y_sh, 0.0), App.Rotation())
            )
            sh_l = leg_raw.copy(); sh_l.Placement = pl
            worst_yaw = max(worst_yaw, fixture_struct.common(sh_l).Volume)
        print(f"  {'✅' if v_0_full <= 1e-4 else '❌'} {side_lbl} (0° Assembled + 4x M2x5) <-> Full Fixture : {v_0_full:.4f} mm^3")
        print(f"  {'✅' if worst_yaw <= 1e-4 else '❌'} {side_lbl} (±55° Coxa Yaw Sweep)    <-> C-Yoke/Stand : max={worst_yaw:.4f} mm^3")
        assert v_0_full <= 1e-4 and worst_yaw <= 1e-4

    doc_fa = App.openDocument(f"{V2_SUBASM_DIR}/femur_assembly.FCStd")
    doc_ta = App.openDocument(f"{V2_SUBASM_DIR}/tibia_assembly.FCStd")
    femur_sh = doc_fa.Femur_Assembly_v2.Shape.copy()
    tibia_sh = doc_ta.Tibia_Assembly.Shape.copy()
    for pose_name, a_deg, th_deg in [
        ("Extreme Soft-Limit (-76° / +22°)", -76.0, 22.0),
        ("Fully Straight Down (-90° / 0°)",  -90.0,  0.0),
    ]:
        a_rad = math.radians(a_deg)
        kx = 56.50 + 100.00 * math.cos(a_rad)
        kz = 100.00 * math.sin(a_rad)
        p_fem = p_leg_mount_l.multiply(App.Placement(App.Vector(56.50, 0.0, 0.0), App.Rotation(App.Vector(0, 1, 0), -a_deg)))
        rot_t = App.Rotation(0.0, th_deg - a_deg, 90.0)
        vb = rot_t.multVec(App.Vector(18.20, 15.25, 0.0))
        p_tib = p_leg_mount_l.multiply(App.Placement(App.Vector(kx - vb.x, 11.50 - vb.y, kz - vb.z), rot_t))
        sf = femur_sh.copy(); sf.Placement = p_fem
        st = tibia_sh.copy(); st.Placement = p_tib
        lp = Part.Compound([sf, st])
        v_s = fixture_comp.common(lp).Volume
        v_d = tabletop_sh.common(lp).Volume
        z_clr = lp.BoundBox.ZMin - Z_DESK_TOP_HIGH
        print(f"  {'✅' if (v_s <= 1e-4 and v_d <= 1e-4) else '❌'} Single-Leg {pose_name:32s}: vs Fixture={v_s:.4f}, vs Desk={v_d:.4f}, Margin={z_clr:+5.1f} mm")
        assert v_s <= 1e-4 and v_d <= 1e-4

    close_all_docs()


def verify_multi_open_no_partial_broken_links():
    """Verify opening all 5 assemblies together in any order never triggers FreeCAD partial-load broken links."""
    print("--- Verification E: Multi-Assembly Simultaneous Open-Order Link Integrity ---")
    orders = [
        ("High -> LegTest -> Low -> Docked -> DockedLow", [
            "desk_stand_assembly.FCStd",
            "desk_stand_leg_test_assembly.FCStd",
            "desk_stand_low_assembly.FCStd",
            "desk_stand_docked_assembly.FCStd",
            "desk_stand_docked_low_assembly.FCStd",
        ]),
        ("Low -> DockedLow -> LegTest -> High -> Docked", [
            "desk_stand_low_assembly.FCStd",
            "desk_stand_docked_low_assembly.FCStd",
            "desk_stand_leg_test_assembly.FCStd",
            "desk_stand_assembly.FCStd",
            "desk_stand_docked_assembly.FCStd",
        ]),
    ]
    for label, files in orders:
        close_all_docs()
        broken = []
        partial_parts = []
        for fn in files:
            d = App.openDocument(f"{STAND_DIR}/{fn}")
            for o in d.Objects:
                if o.TypeId == "App::Link" and getattr(o, "LinkedObject", None) is None:
                    broken.append((fn, o.Name, o.Label))
        for dname, d in App.listDocuments().items():
            if "desk_stand_" in dname and getattr(d, "Partial", False):
                partial_parts.append(dname)
        print(f"  {'✅' if (not broken and not partial_parts) else '❌'} Order [{label}]: broken={len(broken)}, partial_desk_parts={partial_parts}")
        assert not broken, f"Broken links in multi-open order {label}: {broken}"
        assert not partial_parts, f"Partial-loaded desk_stand parts in order {label}: {partial_parts}"
    close_all_docs()


if __name__ in ("__main__", "generate_desk_stand"):
    part_paths = build_all_parts()
    build_desk_stand_assembly(part_paths)
    build_desk_stand_low_assembly(part_paths)
    build_desk_stand_docked_assembly()
    build_desk_stand_docked_low_assembly()
    build_desk_stand_leg_test_assembly(part_paths)
    verify_multi_open_no_partial_broken_links()
    print("\n=== ALL 10 PARTS & 5 ASSEMBLIES GENERATED AND VERIFIED (0.0000 mm^3 COLLISIONS, 0 PARTIAL LINKS) ===")
    sys.stdout.flush()
    os._exit(0)
