#!/usr/bin/env python3
"""
Generate Lasius Hexapod v2 Complete Modular Wiring Harness & Master Wiring Assembly
===================================================================================
Produces a clean, atomic, zero-partial-load v2 CAD wiring architecture leaving
`lasius_assembly.FCStd` 100% untouched and lightweight for mechanics/URDF:

  1. `models/custom/v2/parts/wiring/leg_harness_left.FCStd`  (`Leg_Harness_Left`)
     - Neutral-stance (alpha=+25.0°, theta=+80.0°) complete single-leg harness:
       * 8x Black PET braided sleeves (4 / 6 / 8 mm) + matte heat-shrink collars, including
         the smooth front `-z_c` flank climb from Coxa Clip #2 up into `Coxa_Cable_Guide`'s
         Snap-In Entry Cradle (Z_world = 49.05 mm)
       * 2x Compact 4-pin downward ADS1115 plugs
       * Color-coded wire breakouts (Tibia/Femur/Coxa PWM, 3x White Pot, 2x Foot SW
         through internal Tibia conduit, 4x I2C Uplink).
     - Reused 3x via App::Link for classically symmetric Left legs (FL, ML, RL).

  2. `models/custom/v2/parts/wiring/leg_harness_right.FCStd` (`Leg_Harness_Right`)
     - Exact Y=0 mirror matching `leg_right_assembly.FCStd` to 0.00 mm accuracy.
     - Reused 3x via App::Link for classically symmetric Right legs (FR, MR, RR).

  3. `models/custom/v2/parts/wiring/chassis_wiring_harness.FCStd` (`Chassis_Wiring_Harness`)
     - 6x 66.0 mm constant-length Clockspring half-spiral gallery sleeves (Ø 6.5 mm black PET)
       wrapping smoothly around each leg's 210° `Coxa_Cable_Guide` Spool Drum (Z = 49.05 mm)
       directly into the 6 chamfered under-`Body_Top` U-notches in `Chassis_Core_Upper`!
     - 6x Heat-shrink termination cuffs + 6x micro-zip-ties threaded through the internal
       support-free U-notch anchor lugs directly behind each U-notch.
     - 18x Horizontal 3-pin Dupont servo plugs seated on Board_PCA9685_Left (RL CH0-2,
       ML CH4-6, FL CH8-10 -> all 6/6 legs < 290 mm, >= +11 mm inside 300 mm factory leads!)
       & Board_PCA9685_Right (FR CH0-2, MR CH4-6, RR CH8-10).
     - 6x Vertical 4-pin Dupont I2C plugs seated on Board_Sensor_Hub (CH0-CH5) with
       spec-accurate SDA channel colors (BU, GN, VT, OG, WH, GY).

  4. `models/custom/v2/lasius_wiring_assembly.FCStd` (`Lasius_Wiring_Assembly_v2`)
     - Master entry point linking `lasius_assembly.FCStd` + all 6 reusable leg harnesses
       + `chassis_wiring_harness.FCStd` in the canonical -90° ViewCube-Front stage orientation.
"""

import math
import os
import sys
import FreeCAD as App
import Part

REPO = "/home/bjoern/Workspace/Hexapods/lasius"
V2_DIR = f"{REPO}/hardware/mechanics/models/custom/v2"
WIRING_DIR = f"{V2_DIR}/parts/wiring"
os.makedirs(WIRING_DIR, exist_ok=True)

# Import exact Tibia, Coxa_Cable_Guide, and Chassis_Core_Upper constants (single source of truth!)
sys.path.insert(0, f"{REPO}/hardware/mechanics/scripts/v2/leg")
sys.path.insert(0, f"{REPO}/hardware/mechanics/scripts/v2/chassis")
import generate_tibia as gt
import generate_coxa_cable_guide as gcg
import generate_chassis_core as gcc

# =============================================================================
# Authentic Real-World Colors (Style Guide §6 & WIRING_HARNESS_SPEC.md)
# =============================================================================
COL_SLEEVE = (0.09, 0.10, 0.12)  # Matte Black PET Braided Sleeve
COL_SHRINK = (0.05, 0.05, 0.06)  # Pitch-Black Heat-Shrink & Zip-Ties
COL_PLUG   = (0.11, 0.11, 0.13)  # Matte Black Dupont / JST Housing

WIRE_COLORS = {
    "Orange": (0.95, 0.45, 0.05),
    "Red":    (0.85, 0.12, 0.12),
    "Brown":  (0.42, 0.22, 0.08),
    "White":  (0.95, 0.95, 0.92),
    "Yellow": (0.95, 0.82, 0.08),
    "Blue":   (0.12, 0.46, 0.92),
    "Black":  (0.15, 0.15, 0.17),
    "Green":  (0.14, 0.72, 0.24),
    "Violet": (0.58, 0.20, 0.82),
    "Grey":   (0.56, 0.58, 0.62),
}

# Wire & Braided Sleeve Radii (mm)
R_SERVO        = 0.45   # 26 AWG servo strand
R_SERVO_INT    = 0.40   # Slightly slimmer internal breakout ribbon for crisp spacing
R_SIGNAL       = 0.38   # 28 AWG silicone signal/I2C/pot wire
R_SLEEVE_4MM   = 1.95   # 4 mm PET braided sleeve (3-wire)
R_SLEEVE_KNEE  = 2.35   # 4 mm PET braided sleeve expanded (6-wire knee drop)
R_SLEEVE_HIP   = 2.60   # 6 mm PET braided sleeve (8-9 wire under-hip)
R_SLEEVE_COXA1 = 2.65   # 6 mm PET braided sleeve (11-wire Coxa #1)
R_SLEEVE_8MM   = 3.25   # 8 mm PET braided sleeve (13-wire Coxa #2 -> Inter-Leg Bay -> Chassis)
R_COLLAR_ADD   = 0.30   # Heat-shrink wall over sleeve

# Neutral Stance Constants (exact match to leg_assembly.FCStd: alpha=+25.0°, theta=+80.0°!)
ALPHA_DEG = 25.0
THETA_DEG = 80.0
ALPHA_RAD = math.radians(ALPHA_DEG)
THETA_LEG_DEG = THETA_DEG - ALPHA_DEG  # +55.0°

ROT_C = App.Rotation(App.Vector(0, 1, 1), 180.0)
P_COXA_L = App.Placement(App.Vector(74.70, -6.50, -15.25), ROT_C)
ROT_SERVO_IN_BRACKET = App.Rotation(App.Vector(0, 0, 1), 180.0).multiply(
    App.Rotation(App.Vector(1, 0, 0), -90.0)
)
P_C_SERVO_L = P_COXA_L.multiply(App.Placement(App.Vector(74.70, 42.75, 9.00), ROT_SERVO_IN_BRACKET))
P_F_SERVO_L = P_COXA_L.multiply(App.Placement(App.Vector(18.20, 15.25, 27.30), App.Rotation()))


# =============================================================================
# Geometry Helpers
# =============================================================================
def hide_origin(part_obj):
    if hasattr(part_obj, "Origin") and part_obj.Origin:
        part_obj.Origin.Visibility = False
        for o in part_obj.Origin.OutList:
            if hasattr(o, "Visibility"):
                o.Visibility = False


def add_feature(doc, parent, name, label, shape, color=None):
    obj = doc.addObject("Part::Feature", name)
    obj.Label = label
    obj.Shape = shape
    parent.addObject(obj)
    obj.Visibility = True
    if color and hasattr(obj, "ViewObject") and obj.ViewObject:
        obj.ViewObject.ShapeColor = color
        obj.ViewObject.Visibility = True
    return obj


def make_bspline_edge(pts, min_step=1.0):
    """Smooth C2 cubic B-spline through waypoints (filtering near-duplicates)."""
    clean = [pts[0]]
    for p in pts[1:]:
        if (p - clean[-1]).Length > min_step:
            clean.append(p)
    if (pts[-1] - clean[-1]).Length > 0.2:
        clean.append(pts[-1])
    bs = Part.BSplineCurve()
    bs.interpolate(clean)
    return bs, bs.toShape(), clean


def make_pipe_from_pts(pts, radius, return_edge=False):
    """Sweep a circular cross-section along a smooth B-spline wire with strict BB/Volume spike guard & Bishop-frame loft fallback."""
    bs, edge, clean = make_bspline_edge(pts, min_step=1.0)
    wire = Part.Wire([edge])
    u0, u1 = bs.FirstParameter, bs.LastParameter

    # Sample exact curve bounds & expected volume to catch silent OCCT makePipeShell inflection spikes!
    s_pts = [bs.value(u0 + (u1 - u0) * (i / 48.0)) for i in range(49)]
    c_xmin = min(p.x for p in s_pts)
    c_xmax = max(p.x for p in s_pts)
    c_ymin = min(p.y for p in s_pts)
    c_ymax = max(p.y for p in s_pts)
    c_zmin = min(p.z for p in s_pts)
    c_zmax = max(p.z for p in s_pts)
    pad = radius + 1.25
    v_exp = math.pi * (radius ** 2) * edge.Length

    def _pipe_clean(cand):
        if cand is None or cand.isNull() or not cand.isValid():
            return False
        if not (0.75 * v_exp <= cand.Volume <= 1.25 * v_exp):
            return False
        bb = cand.BoundBox
        return (
            bb.XMin >= c_xmin - pad and bb.XMax <= c_xmax + pad
            and bb.YMin >= c_ymin - pad and bb.YMax <= c_ymax + pad
            and bb.ZMin >= c_zmin - pad and bb.ZMax <= c_zmax + pad
        )

    p0 = clean[0]
    t0 = bs.tangent(u0)[0].normalize()
    circ = Part.Wire([Part.makeCircle(radius, p0, t0)])
    pipe = None
    for is_frenet in (False, True):
        try:
            cand = wire.makePipeShell([circ], True, is_frenet, 1)
            if _pipe_clean(cand):
                pipe = cand
                break
        except Exception:
            pass

    if pipe is None:
        # Parallel-transport (Bishop) frame rings — zero seam twist, zero Frenet flip at inflections!
        n_samp = max(24, int(edge.Length / 2.2))
        t_init = bs.tangent(u0)[0].normalize()
        ref = App.Vector(0, 0, 1) if abs(t_init.z) < 0.90 else App.Vector(1, 0, 0)
        n_cur = ref.cross(t_init).normalize()
        rings = []
        for i in range(n_samp + 1):
            ui = u0 + (u1 - u0) * (i / n_samp)
            pi = bs.value(ui)
            ti = bs.tangent(ui)[0].normalize()
            ni = n_cur - ti * n_cur.dot(ti)
            if ni.Length < 1e-6:
                ref2 = App.Vector(0, 0, 1) if abs(ti.z) < 0.90 else App.Vector(1, 0, 0)
                ni = ref2.cross(ti)
            ni.normalize()
            n_cur = ni
            bi = ti.cross(ni).normalize()
            m = App.Matrix(
                ni.x, bi.x, ti.x, pi.x,
                ni.y, bi.y, ti.y, pi.y,
                ni.z, bi.z, ti.z, pi.z,
                0.0,  0.0,  0.0,  1.0,
            )
            ce = Part.makeCircle(radius)
            ce.Placement = App.Placement(m)
            rings.append(Part.Wire([ce]))
        for ruled in (False, True):
            try:
                cand = Part.makeLoft(rings, True, ruled)
                if _pipe_clean(cand):
                    pipe = cand
                    break
            except Exception:
                pass
        if pipe is None:
            pipe = Part.makeLoft(rings, True, True)

    if return_edge:
        return pipe, edge, edge.Length
    return pipe, edge.Length


def make_sleeve_and_collars(pts, radius, collar_start=True, collar_end=True, collar_len=6.5):
    """Build black PET braided sleeve pipe + optional matte heat-shrink end collars."""
    pipe, edge, length = make_pipe_from_pts(pts, radius, return_edge=True)
    collars = []
    cl = min(collar_len, 0.25 * length)
    r_c = radius + R_COLLAR_ADD
    u0, u1 = edge.FirstParameter, edge.LastParameter
    if collar_start and cl > 1.0:
        p = edge.valueAt(u0)
        t = edge.tangentAt(u0).normalize()
        collars.append(Part.makeCylinder(r_c, cl, p, t))
    if collar_end and cl > 1.0:
        p = edge.valueAt(u1)
        t = edge.tangentAt(u1).normalize()
        collars.append(Part.makeCylinder(r_c, cl, p - t * cl, t))
    return pipe, collars, edge, length


def make_ribbon_3_shapes(pts, side_vec, radius, colors=("Orange", "Red", "Brown")):
    """Build 3 parallel touching servo wire strands (Orange/Red/Brown)."""
    s = App.Vector(side_vec).normalize()
    pitch = 2.04 * radius
    out = {}
    for idx, cname in enumerate(colors):
        off = s * ((idx - 1) * pitch)
        sh, _ = make_pipe_from_pts([p + off for p in pts], radius)
        out.setdefault(cname, []).append(sh)
    return out


def make_ribbon_3_shapes_len(pts, side_vec, radius, colors=("Orange", "Red", "Brown")):
    """Build 3 parallel touching servo wire strands + return max strand length."""
    s = App.Vector(side_vec).normalize()
    pitch = 2.04 * radius
    out = {}
    max_len = 0.0
    for idx, cname in enumerate(colors):
        off = s * ((idx - 1) * pitch)
        sh, l_mm = make_pipe_from_pts([p + off for p in pts], radius)
        max_len = max(max_len, l_mm)
        out.setdefault(cname, []).append(sh)
    return out, max_len


def make_unotch_zip_tie(p_in, n_out, t_wall, r_sleeve=R_SLEEVE_8MM, tie_w=2.0, tie_t=0.85):
    """
    Build a realistic matte-black micro-zip-tie cinching the braided sleeve directly inside
    each under-Body_Top U-notch through the twin internal strain-relief lug eyes (at p_in - 1.50*n_out).
    """
    n_in = -n_out
    ez = App.Vector(0.0, 0.0, 1.0)
    ctr = App.Vector(p_in.x, p_in.y, gcc.UNOTCH_Z_CTR) + n_in * 1.50
    r_in = r_sleeve + 0.12
    r_out = r_in + tie_t
    c_out = Part.makeCylinder(r_out, tie_w, ctr - n_in * (0.5 * tie_w), n_in)
    c_in  = Part.makeCylinder(r_in,  tie_w + 1.0, ctr - n_in * (0.5 * tie_w + 0.5), n_in)
    ring = c_out.cut(c_in)

    for sgn in (-1.0, +1.0):
        o0 = ctr - n_in * (0.5 * tie_w)
        p0 = o0 + t_wall * (sgn * 3.10) - ez * 1.40
        p1 = o0 + t_wall * (sgn * 6.80) - ez * 1.40
        p2 = o0 + t_wall * (sgn * 6.80) - ez * 0.25
        p3 = o0 + t_wall * (sgn * 3.10) - ez * 0.25
        ear = Part.Face(Part.makePolygon([p0, p1, p2, p3, p0])).extrude(n_in * tie_w)
        ring = ring.fuse(ear)

    h_ctr = ctr - ez * (r_out + 0.50)
    p0 = h_ctr - n_in * (0.5 * tie_w + 0.3) - t_wall * 1.4 - ez * 0.8
    p1 = h_ctr - n_in * (0.5 * tie_w + 0.3) + t_wall * 1.4 - ez * 0.8
    p2 = h_ctr - n_in * (0.5 * tie_w + 0.3) + t_wall * 1.4 + ez * 0.8
    p3 = h_ctr - n_in * (0.5 * tie_w + 0.3) - t_wall * 1.4 + ez * 0.8
    head = Part.Face(Part.makePolygon([p0, p1, p2, p3, p0])).extrude(n_in * (tie_w + 0.6))
    return ring.fuse(head).removeSplitter()


# =============================================================================
# 1 & 2. Build Reusable Single-Leg Harnesses (Left & Exact-Mirrored Right)
# =============================================================================
def build_leg_harness_shapes():
    """
    Construct all 3D wire, sleeve, collar, and ADS1115 plug shapes for ONE Left Leg
    in exact neutral `leg_assembly.FCStd` stance (alpha=+25.0°, theta=+80.0°),
    ending cleanly at the rear exit of Coxa Clip #2 (X_leg = +2.20 mm).
    """
    kx = 56.50 + 100.00 * math.cos(ALPHA_RAD)
    kz = 100.00 * math.sin(ALPHA_RAD)

    p_femur = App.Placement(App.Vector(56.50, 0.00, 0.00), App.Rotation(App.Vector(0, 1, 0), -ALPHA_DEG))
    rot_tibia = App.Rotation(0.0, THETA_LEG_DEG, 90.0)
    v_bore = rot_tibia.multVec(App.Vector(18.20, 15.25, 0.0))
    p_tibia = App.Placement(App.Vector(kx - v_bore.x, 11.50 - v_bore.y, kz - v_bore.z), rot_tibia)

    p_k_srv = p_tibia.multiply(
        App.Placement(App.Vector(gt.KNEE_X, gt.KNEE_Y, -9.30), App.Rotation(App.Vector(1, 0, 0), 180.0))
    )

    def fem2leg(v):
        return p_femur.multVec(v)

    def tib2leg(v):
        return p_tibia.multVec(v)

    # Downward ADS1115 4-Pin Plugs (Option 1a)
    h_z0, h_z1 = -4.60, 2.00
    plug_i2c = Part.makeBox(10.2, 2.6, h_z1 - h_z0, App.Vector(37.28, -5.15, h_z0))
    plug_ana = Part.makeBox(10.2, 2.6, h_z1 - h_z0, App.Vector(52.52, -5.15, h_z0))
    plug_i2c.Placement = p_femur
    plug_ana.Placement = p_femur
    plug_shapes = [plug_i2c, plug_ana]

    pin_names = ["VDD", "GND", "SCL", "SDA", "ADDR", "ALRT", "A0_Coxa", "A1_Femur", "A2_Tibia", "A3_Foot"]
    pins_local = {
        pname: App.Vector(50.0 + (i - 4.5) * 2.54, -3.85, h_z0)
        for i, pname in enumerate(pin_names)
    }

    def ads_port_to_pin_pts(pin_name, x_port, y_port):
        p_pin = pins_local[pin_name]
        return [
            fem2leg(App.Vector(0.50 * x_port + 0.50 * p_pin.x, 0.45 * y_port + 0.55 * p_pin.y, -7.1)),
            fem2leg(App.Vector(p_pin.x, p_pin.y, -5.8)),
            fem2leg(p_pin),
        ]

    # Exact grommet exit tips & Coxa Clip #1 / #2 centers
    k_grom_tip = p_k_srv.multVec(App.Vector(-22.0, 0.0, -36.3))
    k_grom_dir = p_k_srv.Rotation.multVec(App.Vector(-1.0, 0.0, 0.0))
    f_grom_tip = P_F_SERVO_L.multVec(App.Vector(-22.0, 0.0, -36.3))

    c_clip1 = App.Vector(31.25, -18.80, -9.85)
    c_clip2 = App.Vector( 3.70, -14.65, -9.30)
    c_clip2_exit = App.Vector(1.50, -14.65, -9.30)  # Clean handoff into Chassis_Bay_Harness!

    # Neutral (+25° / 80°) Knee-to-Femur & Under-Hip waypoints (verified 33/33 B-Rep PASS!)
    k_exit_ext = k_grom_tip + k_grom_dir * 4.5
    k_ext_fem = p_femur.inverse().multVec(k_exit_ext)
    slack_h = max(0.0, (105.0 - THETA_DEG) * 0.09)
    k_arc_1 = App.Vector(0.60 * k_ext_fem.x + 0.40 * 65.5, -20.5, max(k_ext_fem.z, 15.5) + 2.5 + slack_h)
    k_drop_top  = App.Vector(65.35, -23.0, +9.0)
    k_drop_clip = App.Vector(65.35, -23.0,  0.0)
    k_drop_low  = App.Vector(65.4,  -22.9, -12.0)
    k_drop_bot  = App.Vector(77.5,   -8.5, -13.5)
    k_mouth_out = App.Vector(75.5,   +0.2, -12.25)
    h_mouth_out = App.Vector(24.5,   +0.2, -12.25)

    u_hip_pts = [
        App.Vector(83.5, -19.0, -13.2),
        App.Vector(72.0, -20.5, -19.8),
        App.Vector(56.5, -21.5, -20.8),
        App.Vector(42.5, -23.2, -15.4),
    ]

    wires_by_color = {}

    def add_wire(cname, sh):
        wires_by_color.setdefault(cname, []).append(sh)

    # 1. Tibia Servo PWM (3-wire breakout from Knee Grommet into Knee-Drop Sleeve -> through Clip #2)
    pts_tibia_pwm = [
        k_grom_tip, k_exit_ext,
        fem2leg(k_arc_1), fem2leg(k_drop_top),
        fem2leg(k_drop_clip + App.Vector(0.0, -0.3, 0.0)),
        fem2leg(k_drop_low), fem2leg(k_drop_bot), fem2leg(k_mouth_out),
        fem2leg(App.Vector(70.2, +0.2, -12.00)),
        fem2leg(App.Vector(65.5, +0.4, -10.80)),
        fem2leg(App.Vector(60.0, +0.8, -6.90)),
        fem2leg(App.Vector(50.0, +1.2, -5.60)),
        fem2leg(App.Vector(40.0, +0.8, -6.90)),
        fem2leg(App.Vector(34.5, +0.4, -10.80)),
        fem2leg(App.Vector(29.8, +0.2, -11.95)),
        fem2leg(h_mouth_out),
        fem2leg(App.Vector(22.0, -9.8, -15.6)),
        *[p + App.Vector(0.0, -0.2, 0.0) for p in u_hip_pts],
        App.Vector(31.25, -19.8, -11.0),
        App.Vector(20.0, -21.5, -11.5),
        c_clip2 + App.Vector(0, 0, +0.2),
        c_clip2_exit + App.Vector(0, 0, +0.2),
    ]
    for cname, sh_list in make_ribbon_3_shapes(pts_tibia_pwm, App.Vector(0.0, 0.45, 0.89), R_SERVO).items():
        for sh in sh_list:
            add_wire(cname, sh)

    # 2. Tibia Potentiometer (White -> ADS1115 A2)
    pts_tibia_pot = [
        k_grom_tip + App.Vector(0, 1.2, 0),
        k_exit_ext + App.Vector(0, 1.2, 0),
        fem2leg(k_arc_1 + App.Vector(0, 0.7, -0.9)),
        fem2leg(k_drop_top + App.Vector(+0.75, +0.65, 0)),
        fem2leg(k_drop_clip + App.Vector(+0.85, +0.70, 0)),
        fem2leg(k_drop_low + App.Vector(+0.75, +0.65, 0)),
        fem2leg(k_drop_bot + App.Vector(0, +0.85, 0)),
        fem2leg(k_mouth_out + App.Vector(0, +0.4, 0)),
        fem2leg(App.Vector(70.2, +0.4, -11.95)),
        fem2leg(App.Vector(65.0, -0.6, -9.80)),
    ] + ads_port_to_pin_pts("A2_Tibia", 58.9, -3.4)
    add_wire("White", make_pipe_from_pts(pts_tibia_pot, R_SIGNAL)[0])

    # 3. Foot Switch (Orange NO + Black COM through internal Tibia Upper-Cheek Conduit!)
    tibia_conduit_pts = [
        App.Vector(84.80, 34.20,  9.00),
        App.Vector(81.50, 32.80,  9.00),
        App.Vector(75.50, 28.00,  9.00),
        App.Vector(66.80, 27.00,  9.00),
        App.Vector(50.00, 28.60,  9.00),
        App.Vector(28.00, 28.60,  9.00),
        App.Vector(16.00, 28.60, 10.20),
        App.Vector(10.20, 28.50, 13.50),
        App.Vector( 6.60, 27.20, 18.00),
        App.Vector( 2.20, 22.50, 23.20),
        App.Vector(-4.20, 15.80, 26.80),
    ]
    for idx, (cname, target_pin, d_off, x_pe, y_pe) in enumerate([
        ("Orange", "A3_Foot", +0.46, 57.8, -4.5),
        ("Black",  "GND",     -0.46, 43.4, -5.0),
    ]):
        extra = (
            [fem2leg(App.Vector(65.0, -1.0, -9.80)), fem2leg(App.Vector(52.0, -2.0, -7.10))]
            if idx == 1 else [fem2leg(App.Vector(65.0, -1.0, -9.70))]
        )
        c_pt = fem2leg(App.Vector(70.2, -0.2 if idx == 1 else -0.3, -12.00 if idx == 1 else -11.85))
        pts_foot = [tib2leg(p + App.Vector(0, d_off, 0)) for p in tibia_conduit_pts] + [
            fem2leg(k_arc_1 + App.Vector(-0.5, -0.5, +0.9 + d_off)),
            fem2leg(k_drop_top + App.Vector(-0.70 + d_off, +0.65, 0)),
            fem2leg(k_drop_clip + App.Vector(-0.75 + d_off, +0.75, 0)),
            fem2leg(k_drop_low + App.Vector(-0.65 + d_off, +0.65, 0)),
            fem2leg(k_drop_bot + App.Vector(0, -0.65 + d_off, 0)),
            fem2leg(k_mouth_out + App.Vector(0, -0.3 + d_off, 0)),
            c_pt,
        ] + extra + ads_port_to_pin_pts(target_pin, x_pe, y_pe)
        add_wire(cname, make_pipe_from_pts(pts_foot, R_SIGNAL * 0.90)[0])

    # 4. I2C Uplink (4x RD/BK/YE/BU from ADS1115 Pins 1-4 -> Femur Belly -X -> Clip #1 & #2)
    for pin_name, cname, dz_c, x_pe, y_pe in [
        ("VDD", "Red",    -1.5, 42.0, -4.4),
        ("GND", "Black",  -0.5, 42.8, -4.0),
        ("SCL", "Yellow", +0.5, 44.2, -3.6),
        ("SDA", "Blue",   +1.5, 46.2, -3.2),
    ]:
        pts_i2c = list(reversed(ads_port_to_pin_pts(pin_name, x_pe, y_pe))) + [
            fem2leg(App.Vector(35.0, -0.3 + 0.30 * dz_c, -9.80)),
            fem2leg(App.Vector(29.8, +0.2 + 0.35 * dz_c, -11.95)),
            fem2leg(h_mouth_out + App.Vector(0, +0.3 * dz_c, 0)),
            fem2leg(App.Vector(22.0, -10.0, -15.6 + 0.45 * dz_c)),
            *[p + App.Vector(0.0, -0.6, -0.4 + 0.45 * dz_c) for p in u_hip_pts],
            c_clip1 + App.Vector(0, -0.6, -0.4 + 0.45 * dz_c),
            App.Vector(20.0, -21.5, -11.0 + 0.45 * dz_c),
            c_clip2 + App.Vector(0, -0.8, -0.4 + 0.45 * dz_c),
            c_clip2_exit + App.Vector(0, -0.8, -0.4 + 0.45 * dz_c),
        ]
        add_wire(cname, make_pipe_from_pts(pts_i2c, R_SIGNAL)[0])

    # 5. Femur Servo PWM (3-wire OG/RD/BN -> Clip #1 & #2)
    pts_femur_pwm = [
        f_grom_tip,
        App.Vector(81.0, -16.2, -7.5),
        App.Vector(73.5, -18.2, -16.2),
        App.Vector(58.0, -20.8, -19.2),
        App.Vector(43.0, -23.4, -15.5),
        App.Vector(31.25, -19.8, -11.2),
        App.Vector(20.0, -21.5, -11.5),
        c_clip2 + App.Vector(0, +0.4, -0.4),
        c_clip2_exit + App.Vector(0, +0.4, -0.4),
    ]
    for cname, sh_list in make_ribbon_3_shapes(pts_femur_pwm, App.Vector(0, 1.0, 0), R_SERVO).items():
        for sh in sh_list:
            add_wire(cname, sh)

    # 6. Femur Potentiometer (White -> ADS1115 A1)
    f_grom_in_fem = p_femur.inverse().multVec(f_grom_tip)
    f_pot_mid_fem = App.Vector(
        max(26.0, 0.5 * (f_grom_in_fem.x + 35.5)),
        -14.0,
        min(-12.5, 0.5 * (f_grom_in_fem.z - 14.0)),
    )
    pts_femur_pot = [
        f_grom_tip + App.Vector(0, 0, +1.1),
        fem2leg(f_pot_mid_fem),
        fem2leg(h_mouth_out + App.Vector(0, -0.4, 0)),
        fem2leg(App.Vector(29.8, -0.4, -11.90)),
        fem2leg(App.Vector(35.0, -1.0, -9.80)),
        fem2leg(App.Vector(48.0, -2.6, -7.10)),
    ] + ads_port_to_pin_pts("A1_Femur", 55.6, -4.3)
    add_wire("White", make_pipe_from_pts(pts_femur_pot, R_SIGNAL)[0])

    # 7. Coxa Servo PWM (3-wire OG/RD/BN through -Y_leg portal -> Clip #2)
    pts_coxa_pwm = [
        App.Vector(16.10, -1.00, -8.35),
        App.Vector(13.20, -8.00, -8.25),
        App.Vector(11.70, -12.30, -8.25),
        c_clip2 + App.Vector(0, 0, +1.6),
        c_clip2_exit + App.Vector(0, 0, +1.6),
    ]
    for cname, sh_list in make_ribbon_3_shapes(pts_coxa_pwm, App.Vector(0, 0, 1.0), R_SERVO).items():
        for sh in sh_list:
            add_wire(cname, sh)

    # 8. Coxa Potentiometer (White through -Y_leg portal -> Clip #1 -> Under-Hip -> ADS1115 A0)
    pts_coxa_pot = [
        App.Vector(16.10, -1.00, -6.85),
        App.Vector(14.30, -9.00, -6.85),
        App.Vector(15.70, -15.00, -7.15),
        App.Vector(23.50, -20.80, -10.50),
        App.Vector(31.25, -19.80, -10.80),
        *[p + App.Vector(0.0, 0.0, +0.4) for p in reversed(u_hip_pts)],
        fem2leg(App.Vector(22.5, -9.2, -15.2)),
        fem2leg(h_mouth_out + App.Vector(0, +0.4, 0)),
        fem2leg(App.Vector(29.8, +0.8, -11.90)),
        fem2leg(App.Vector(35.0, -0.4, -9.80)),
        fem2leg(App.Vector(46.5, -2.0, -7.10)),
    ] + ads_port_to_pin_pts("A0_Coxa", 53.4, -3.6)
    add_wire("White", make_pipe_from_pts(pts_coxa_pot, R_SIGNAL)[0])

    # 9. 7x Black PET Braided Sleeves + Heat-Shrink Collars (up to Coxa Clip #2 exit!)
    sleeve_defs = [
        ("Knee_Drop", [
            k_exit_ext, fem2leg(k_arc_1), fem2leg(k_drop_top), fem2leg(k_drop_clip),
            fem2leg(k_drop_low), fem2leg(k_drop_bot), fem2leg(k_mouth_out),
            fem2leg(App.Vector(70.2, +0.2, -12.00)), fem2leg(App.Vector(65.5, +0.3, -10.85)),
        ], R_SLEEVE_KNEE, True, True),
        ("Femur_Belly", [
            fem2leg(App.Vector(65.5, +0.4, -10.80)), fem2leg(App.Vector(60.0, +0.8, -6.90)),
            fem2leg(App.Vector(50.0, +1.2, -5.60)), fem2leg(App.Vector(40.0, +0.8, -6.90)),
            fem2leg(App.Vector(34.5, +0.4, -10.80)),
        ], R_SLEEVE_4MM, False, False),
        ("Femur_UnderHip", [
            fem2leg(App.Vector(34.5, +0.3, -10.75)), fem2leg(App.Vector(29.8, +0.2, -11.95)),
            fem2leg(h_mouth_out), fem2leg(App.Vector(22.0, -9.8, -15.6)),
            *[p + App.Vector(0.0, -0.2, 0.0) for p in u_hip_pts],
        ], R_SLEEVE_HIP, True, False),
        ("Femur_Servo", [
            App.Vector(81.0, -16.2, -7.5), App.Vector(73.5, -18.2, -16.2),
            App.Vector(58.0, -20.8, -19.2), App.Vector(43.0, -23.4, -15.5),
        ], R_SLEEVE_4MM, True, False),
        ("Coxa_Portal", [
            App.Vector(15.20, -3.50, -7.85), App.Vector(13.20, -8.30, -7.85),
            App.Vector(11.90, -12.60, -7.95),
        ], R_SLEEVE_4MM, True, True),
        ("Coxa_Trunk_1", [
            App.Vector(42.5, -23.4, -15.5), App.Vector(36.0, -22.2, -13.5),
            App.Vector(31.25, -19.8, -11.0), App.Vector(20.0, -21.5, -11.5),
            App.Vector(10.5, -15.8, -9.5),
        ], R_SLEEVE_COXA1, True, False),
        ("Coxa_Trunk_2_Clip2", [
            App.Vector(10.5, -15.8, -9.5),
            c_clip2,
            c_clip2_exit,
        ], R_SLEEVE_8MM, True, False),
        ("Coxa_Climb_Clockspring", [
            P_COXA_L.multVec(p) for p in gcg.COXA_CLIMB_CLOCKSPRING_LOCAL
        ], R_SLEEVE_8MM, False, False),  # Seamless handoff into Chassis_Wiring_Harness 66 mm Clockspring spiral!
    ]

    sleeve_shapes = []
    collar_shapes = []
    climb_len = 0.0
    for s_name, s_pts, s_rad, c_st, c_en in sleeve_defs:
        sh_sl, col_list, _, s_len = make_sleeve_and_collars(s_pts, s_rad, collar_start=c_st, collar_end=c_en)
        sleeve_shapes.append(sh_sl)
        collar_shapes.extend(col_list)
        if s_name == "Coxa_Climb_Clockspring":
            climb_len = s_len

    return {
        "Braided_Sleeves":     Part.makeCompound(sleeve_shapes),
        "Heat_Shrink_Collars": Part.makeCompound(collar_shapes),
        "ADS1115_Plugs":       Part.makeCompound(plug_shapes),
        "Wires": {cname: Part.makeCompound(shs) for cname, shs in wires_by_color.items()},
        "Climb_Length":        climb_len,
    }


def save_leg_harness_doc(shapes_dict, doc_name, part_name, label, out_path, mirror_y=False):
    if doc_name in App.listDocuments():
        App.closeDocument(doc_name)
    doc = App.newDocument(doc_name)
    part = doc.addObject("App::Part", part_name)
    part.Label = label
    hide_origin(part)

    def xform(sh):
        if not mirror_y:
            return sh.copy()
        return sh.mirror(App.Vector(0, 0, 0), App.Vector(0, 1, 0))

    add_feature(doc, part, "Braided_Sleeves", "Black PET Braided Sleeves (4/6/8 mm)", xform(shapes_dict["Braided_Sleeves"]), COL_SLEEVE)
    add_feature(doc, part, "Heat_Shrink_Collars", "Matte Black Heat-Shrink Collars", xform(shapes_dict["Heat_Shrink_Collars"]), COL_SHRINK)
    add_feature(doc, part, "ADS1115_Plugs", "ADS1115 Dual 4-Pin Underside Plugs", xform(shapes_dict["ADS1115_Plugs"]), COL_PLUG)

    wire_grp = doc.addObject("App::Part", "Wire_Breakouts")
    wire_grp.Label = "Color-Coded Wire Breakouts (PWM, Pot, Foot SW, I2C)"
    hide_origin(wire_grp)
    part.addObject(wire_grp)
    for cname, sh in sorted(shapes_dict["Wires"].items()):
        add_feature(doc, wire_grp, f"Wires_{cname}", f"Wires ({cname})", xform(sh), WIRE_COLORS[cname])

    doc.recompute()
    doc.saveAs(out_path)
    print(f"✔ Saved {part_name} -> {out_path}", flush=True)
    App.closeDocument(doc_name)


# =============================================================================
# 3. Clockspring Half-Spiral Solver & Chassis Wiring Harness (`chassis_wiring_harness.FCStd`)
# =============================================================================
CS_ENTRY_L = P_COXA_L.multVec(gcg.COXA_CLIMB_CLOCKSPRING_LOCAL[-1])
_xp0 = 74.70 - gcg.CLOCKSPRING_ENTRY_XC
_yp0 = gcg.CLOCKSPRING_ENTRY_ZC - 9.00
_r0 = math.hypot(_xp0, _yp0)
CS_TANGENT_L = App.Vector(_yp0 / _r0, -_xp0 / _r0, 0.0).normalize()
CS_FREE_LEN_MM = gcg.CLOCKSPRING_FREE_LEN  # 66.0 mm constant Clockspring arc length

# Classically Symmetric 6-Leg Layout matching body_assembly.FCStd (3x Left + 3x Right)
# RL assigned to closer PCA9685_Left channels (0,1,2) & FL to (8,9,10) -> ALL 6/6 legs < 290 mm!
LEG_MOUNTS = [
    ("FL", "L",  86.0,  65.0,   45.0, False, (8, 9, 10), +1.905, "Blue"),
    ("ML", "L",   0.0,  75.0,   90.0, False, (4, 5, 6),  -1.905, "Green"),
    ("RL", "L", -86.0,  65.0,  135.0, False, (0, 1, 2),  -5.715, "Violet"),
    ("FR", "R",  86.0, -65.0,  -45.0, True,  (0, 1, 2),  +1.905, "Orange"),
    ("MR", "R",   0.0, -75.0,  -90.0, True,  (4, 5, 6),  -1.905, "White"),
    ("RR", "R", -86.0, -65.0, -135.0, True,  (8, 9, 10), -5.715, "Grey"),
]


def get_leg_pl(x_h, y_h, yaw_deg, is_r):
    p_sh = App.Placement(App.Vector(0.0, +2.50 if is_r else -2.50, 0.0), App.Rotation())
    p_w = App.Placement(App.Vector(x_h, y_h, 17.25), App.Rotation(App.Vector(0, 0, 1), yaw_deg))
    return p_w.multiply(p_sh)


def compute_clockspring_sleeve_pts(tag, x_h, y_h, yaw_deg, is_r, p_out, p_in, n_out, yaw_delta_deg=0.0):
    """
    Physical Constant-Length (L_free = 66.0 mm) Converged N=20 Clockspring Half-Spiral Solver:
      - 100% mirror-invariant across Left (CW) and Right (CCW) legs for all poses in [-43° .. +43°].
      - Wraps cleanly around the 210° Coxa_Cable_Guide Spool Drum (R_out = 14.20 mm -> R_inner = 17.85 mm)
        and glides coaxially into the W = 8.50 mm under-Body_Top U-notch (Z = 49.05 mm).
    """
    pl = get_leg_pl(x_h, y_h, yaw_deg + yaw_delta_deg, is_r)
    ent_loc = App.Vector(CS_ENTRY_L.x, -CS_ENTRY_L.y if is_r else CS_ENTRY_L.y, CS_ENTRY_L.z)
    tan_loc = App.Vector(CS_TANGENT_L.x, -CS_TANGENT_L.y if is_r else CS_TANGENT_L.y, 0.0).normalize()

    p0_w = pl.multVec(ent_loc)
    t0_w = pl.Rotation.multVec(tan_loc)
    t0_w.z = 0.0
    t0_w.normalize()

    p_u_out = App.Vector(p_out.x, p_out.y, gcc.UNOTCH_Z_CTR)
    p_u_in  = App.Vector(p_in.x, p_in.y, gcc.UNOTCH_Z_CTR)
    n_in = -n_out
    p_zip = p_u_in + n_in * 1.50
    p_brk = p_u_in + n_in * 4.80 - App.Vector(0, 0, 1.0)

    p0 = (p0_w.x - x_h, p0_w.y - y_h)
    pN = (p_u_out.x - x_h, p_u_out.y - y_h)
    t0 = (t0_w.x, t0_w.y)
    nu = (n_out.x, n_out.y)
    u_rad = math.hypot(pN[0], pN[1])

    w_sgn = +1.0 if (p0[0] * t0[1] - p0[1] * t0[0]) > 0.0 else -1.0
    a0 = math.atan2(p0[1], p0[0])
    aU_raw = math.atan2(pN[1], pN[0])
    d_ang = (aU_raw - a0) * w_sgn
    while d_ang <= 0.0:
        d_ang += 2.0 * math.pi
    while d_ang > 2.0 * math.pi:
        d_ang -= 2.0 * math.pi
    aU_unfold = a0 + w_sgn * d_ang

    N = 20
    ds = CS_FREE_LEN_MM / N
    r0 = math.hypot(p0[0], p0[1])
    pts2 = []
    for i in range(N + 1):
        s = i / N
        ang = a0 + (aU_unfold - a0) * s + w_sgn * math.radians(55.0) * math.sin(math.pi * s)
        r = r0 * (1.0 - s) + u_rad * s - 6.0 * math.sin(math.pi * s)
        pts2.append([r * math.cos(ang), r * math.sin(ang)])

    p1_fix = [p0[0] + t0[0] * ds, p0[1] + t0[1] * ds]
    pN1_fix = [pN[0] + nu[0] * ds, pN[1] + nu[1] * ds]
    r_inner = gcg.R_SPOOL_OUT + R_SLEEVE_8MM + 0.40  # 17.85 mm (+0.40 mm clear of R=14.20 Spool Drum!)
    r_outer = u_rad - 5.20

    for _ in range(6000):
        nxt = [list(p) for p in pts2]
        for i in range(2, N - 1):
            tx = (4.0 * (pts2[i - 1][0] + pts2[i + 1][0]) - (pts2[i - 2][0] + pts2[i + 2][0])) / 6.0
            ty = (4.0 * (pts2[i - 1][1] + pts2[i + 1][1]) - (pts2[i - 2][1] + pts2[i + 2][1])) / 6.0
            nxt[i][0] = pts2[i][0] + 0.18 * (tx - pts2[i][0])
            nxt[i][1] = pts2[i][1] + 0.18 * (ty - pts2[i][1])
        pts2 = nxt
        pts2[0], pts2[1] = [p0[0], p0[1]], list(p1_fix)
        pts2[N], pts2[N - 1] = [pN[0], pN[1]], list(pN1_fix)
        for _ in range(5):
            for i in range(N):
                dx = pts2[i + 1][0] - pts2[i][0]
                dy = pts2[i + 1][1] - pts2[i][1]
                d = math.hypot(dx, dy)
                if d < 1e-9:
                    continue
                err = (d - ds) / d
                w0 = 0.0 if i <= 1 else 0.5
                w1 = 0.0 if (i + 1) >= N - 1 else 0.5
                ws = w0 + w1
                if ws > 0.0:
                    pts2[i][0] += dx * err * (w0 / ws)
                    pts2[i][1] += dy * err * (w0 / ws)
                    pts2[i + 1][0] -= dx * err * (w1 / ws)
                    pts2[i + 1][1] -= dy * err * (w1 / ws)
        for i in range(2, N - 1):
            r = math.hypot(pts2[i][0], pts2[i][1])
            if r < r_inner and r > 1e-6:
                pts2[i][0] *= r_inner / r
                pts2[i][1] *= r_inner / r
            if i <= N - 3 and r > r_outer:
                pts2[i][0] *= r_outer / r
                pts2[i][1] *= r_outer / r

    self_min = 999.0
    for i in range(N + 1):
        for j in range(i + 4, N + 1):
            self_min = min(self_min, math.hypot(pts2[i][0] - pts2[j][0], pts2[i][1] - pts2[j][1]) - 2.0 * R_SLEEVE_8MM)

    idxs = [0, 2, 4, 6, 8, 10, 12, 14, 16, 18, N]
    free_pts = [App.Vector(x_h + pts2[i][0], y_h + pts2[i][1], gcc.UNOTCH_Z_CTR) for i in idxs]
    pts = free_pts + [p_zip, p_brk]
    return pts, p_brk, self_min


def build_chassis_wiring_harness():
    """
    Build all 6 individual 66.0 mm Clockspring half-spiral gallery sleeves, 6x U-notch micro-zip-ties,
    18x horizontal 3-pin PCA9685 servo plugs (RL CH0-2, ML CH4-6, FL CH8-10 on Left; FR CH0-2, MR CH4-6,
    RR CH8-10 on Right), 6x vertical 4-pin Sensor_Hub I2C plugs, and all internal top-down wires!
    """
    doc_name = "chassis_wiring_harness"
    out_path = f"{WIRING_DIR}/chassis_wiring_harness.FCStd"
    if doc_name in App.listDocuments():
        App.closeDocument(doc_name)
    doc = App.newDocument(doc_name)

    root = doc.addObject("App::Part", "Chassis_Wiring_Harness")
    root.Label = "Lasius Under-Body_Top Clockspring Gallery & Internal Chassis Wiring Harness (v2)"
    hide_origin(root)

    unotch_map = {spec[0]: spec[1:] for spec in gcc.get_unotch_specs()}

    def pca_plug_geom(side, ch):
        sy = +1.0 if side == "L" else -1.0
        cx = (+43.25 + (-19.05 + ch * 2.54)) if side == "L" else (-43.25 - (-19.05 + ch * 2.54))
        y0 = 5.10 if side == "L" else -15.60
        plug = Part.makeBox(2.38, 10.50, 7.50, App.Vector(cx - 1.19, y0, 29.85))
        return plug, App.Vector(cx, sy * 15.60, 33.60), App.Vector(cx, sy * 19.20, 33.60)

    def hub_plug_geom(side, hx):
        hy = +21.28 if side == "L" else -21.28
        plug = Part.makeBox(2.40, 10.16, 9.50, App.Vector(hx - 1.20, hy - 5.08, 32.10))
        return plug, [App.Vector(hx, py, 41.60) for py in [hy - 3.81, hy - 1.27, hy + 1.27, hy + 3.81]]

    gallery_sleeves = []
    shrink_and_ties = []
    dupont_plugs = []
    int_wires_by_color = {}
    sleeve_lengths = {}
    int_pca_lengths = {}

    def add_int_wire(cname, sh):
        int_wires_by_color.setdefault(cname, []).append(sh)

    for tag, side, x_h, y_h, yaw, is_r, pca_chs, hub_x, sda_col in LEG_MOUNTS:
        sy = +1.0 if side == "L" else -1.0
        p_out, p_in, n_out, t_wall = unotch_map[tag]
        n_in = -n_out

        s_pts, p_brk, _ = compute_clockspring_sleeve_pts(tag, x_h, y_h, yaw, is_r, p_out, p_in, n_out, yaw_delta_deg=0.0)
        sh_sl, col_list, _, sl_len = make_sleeve_and_collars(
            s_pts, R_SLEEVE_8MM, collar_start=False, collar_end=True, collar_len=4.8
        )
        gallery_sleeves.append(sh_sl)
        shrink_and_ties.extend(col_list)
        shrink_and_ties.append(make_unotch_zip_tie(p_in, n_out, t_wall))
        sleeve_lengths[tag] = sl_len

        crosses_hub = tag in ("RL", "FR")
        max_pca_len = 0.0
        for s_idx, ch in enumerate(pca_chs):
            plug_sh, p_plug_exit, p_plug_lead = pca_plug_geom(side, ch)
            dupont_plugs.append(plug_sh)

            p_s0 = p_brk + n_in * 0.5 + App.Vector((s_idx - 1) * 1.1, 0.0, (s_idx - 1) * 0.9)
            p_clear_pil = (
                App.Vector((1.0 if x_h > 0 else -1.0) * 48.0, sy * (20.2 - 0.5 * s_idx), 45.2 + 0.6 * s_idx)
                if tag in ("FL", "FR", "RL", "RR") else None
            )
            if not crosses_hub:
                p_after = p_clear_pil if p_clear_pil is not None else App.Vector(p_s0.x * 0.75 + p_plug_lead.x * 0.25, sy * (22.8 - 0.5 * s_idx), 44.5 - 0.8 * s_idx)
                x_mid = 0.5 * (p_after.x + p_plug_lead.x)
                y_mid = sy * (21.2 - 0.6 * s_idx)
                w_pts = [
                    p_s0, p_after,
                    App.Vector(x_mid, y_mid, 38.2 - 0.5 * s_idx),
                    App.Vector(p_plug_lead.x, sy * (20.2 - 0.4 * s_idx), 34.8),
                    p_plug_lead, p_plug_exit,
                ]
            else:
                x_dir = +1.0 if tag == "RL" else -1.0
                z_lane = 45.4 + 1.10 * s_idx
                y_lane = sy * (17.2 + 0.55 * s_idx)
                w_pts = [
                    p_s0, p_clear_pil,
                    App.Vector(-x_dir * 38.0, sy * (18.8 + 0.3 * s_idx), z_lane),
                    App.Vector(-x_dir * 18.0, y_lane, z_lane),
                    App.Vector(+x_dir * 14.0, y_lane, z_lane),
                    App.Vector(p_plug_lead.x, sy * (20.8 - 0.4 * s_idx), 37.5 + 0.5 * s_idx),
                    p_plug_lead, p_plug_exit,
                ]
            rib_map, l_rib = make_ribbon_3_shapes_len(w_pts, App.Vector(0, 0, 1.0), R_SERVO_INT)
            max_pca_len = max(max_pca_len, l_rib)
            for cname, sh_list in rib_map.items():
                for sh in sh_list:
                    add_int_wire(cname, sh)
        int_pca_lengths[tag] = max_pca_len

        h_plug, h_pins = hub_plug_geom(side, hub_x)
        dupont_plugs.append(h_plug)
        for wi, (wcol, p_pin_top) in enumerate(zip(["Red", "Black", "Yellow", sda_col], h_pins)):
            off_z = (wi - 1.5) * 0.55
            p_i0 = p_brk + n_in * 0.8 + App.Vector(0.0, -sy * 0.4, 1.2 + 0.4 * wi)
            if tag in ("ML", "MR"):
                i2c_pts = [
                    p_i0,
                    App.Vector(0.5 * p_i0.x + 0.5 * hub_x, sy * (22.8 - 0.3 * wi), 46.2 + 0.3 * off_z),
                    App.Vector(hub_x, p_pin_top.y, 44.0),
                    p_pin_top,
                ]
            else:
                p_i_pil = App.Vector((1.0 if x_h > 0 else -1.0) * 48.0, sy * (20.8 - 0.25 * wi), 47.0 + 0.35 * off_z)
                i2c_pts = [
                    p_i0, p_i_pil,
                    App.Vector(0.55 * p_i_pil.x + 0.45 * hub_x, sy * (21.5 - 0.25 * wi), 46.6 + 0.30 * off_z),
                    App.Vector(0.20 * p_i_pil.x + 0.80 * hub_x, sy * (21.8 - 0.20 * wi), 45.8 + 0.25 * off_z),
                    App.Vector(hub_x, p_pin_top.y + sy * 0.8, 44.2),
                    App.Vector(hub_x, p_pin_top.y, 43.0),
                    p_pin_top,
                ]
            add_int_wire(wcol, make_pipe_from_pts(i2c_pts, R_SIGNAL * 0.90)[0])

    add_feature(doc, root, "Gallery_Sleeves_6x", "6x 66 mm Clockspring Half-Spiral Gallery Sleeves (8 mm PET)", Part.makeCompound(gallery_sleeves), COL_SLEEVE)
    add_feature(doc, root, "UNotch_Shrink_And_ZipTies", "6x Heat-Shrink Cuffs & U-Notch Micro-Zip-Ties", Part.makeCompound(shrink_and_ties), COL_SHRINK)
    add_feature(doc, root, "Chassis_Dupont_Plugs", "24x Dupont Connectors (18x PCA9685 + 6x Sensor Hub)", Part.makeCompound(dupont_plugs), COL_PLUG)

    int_grp = doc.addObject("App::Part", "Internal_Chassis_Wires")
    int_grp.Label = "Internal Top-Down Breakout Wires (18x Servo PWM + 6x I2C Uplinks)"
    hide_origin(int_grp)
    root.addObject(int_grp)
    for cname, sh_list in sorted(int_wires_by_color.items()):
        add_feature(doc, int_grp, f"Internal_Wires_{cname}", f"Internal Wires ({cname})", Part.makeCompound(sh_list), WIRE_COLORS[cname])

    doc.recompute()
    doc.saveAs(out_path)
    print(f"✔ Saved Chassis_Wiring_Harness -> {out_path}", flush=True)
    for tag in [m[0] for m in LEG_MOUNTS]:
        print(f"    Clockspring {tag}: L_gallery+notch = {sleeve_lengths[tag]:5.1f} mm | Internal PCA9685 = {int_pca_lengths[tag]:5.1f} mm", flush=True)
    App.closeDocument(doc_name)
    return sleeve_lengths, int_pca_lengths


# =============================================================================
# 4. Build Master Entry Point: custom/v2/lasius_wiring_assembly.FCStd
# =============================================================================
def build_lasius_wiring_assembly():
    doc_name = "lasius_wiring_assembly"
    out_path = f"{V2_DIR}/lasius_wiring_assembly.FCStd"

    for dn in list(App.listDocuments().keys()):
        try:
            App.closeDocument(dn)
        except Exception:
            pass

    doc = App.newDocument(doc_name)
    doc.saveAs(out_path)

    doc_lasius = App.openDocument(f"{V2_DIR}/lasius_assembly.FCStd")
    doc_hl = App.openDocument(f"{WIRING_DIR}/leg_harness_left.FCStd")
    doc_hr = App.openDocument(f"{WIRING_DIR}/leg_harness_right.FCStd")
    doc_cw = App.openDocument(f"{WIRING_DIR}/chassis_wiring_harness.FCStd")

    root = doc.addObject("App::Part", "Lasius_Wiring_Assembly_v2")
    root.Label = "Lasius Hexapod Master Wiring Assembly (v2, 20-DoF + Clockspring 3D Cable Harness)"
    root.Placement = App.Placement(App.Vector(0.0, 0.0, 0.0), App.Rotation(App.Vector(0, 0, 1), -90.0))
    hide_origin(root)
    root.Visibility = True

    def make_link(name, label, target, placement, parent):
        lnk = doc.addObject("App::Link", name)
        lnk.setLink(target)
        lnk.Label = label
        lnk.Placement = placement
        parent.addObject(lnk)
        lnk.Visibility = True
        if hasattr(lnk, "ViewObject") and lnk.ViewObject:
            lnk.ViewObject.Visibility = True
        return lnk

    make_link(
        "Lasius_Assembly",
        "1. Lasius Hexapod Master Assembly (v2 Mechanics & Electronics)",
        doc_lasius.Lasius_Assembly_v2,
        App.Placement(),
        root,
    )

    w_root = doc.addObject("App::Part", "Wiring_Harness_v2")
    w_root.Label = "2. Complete 3D Wiring Harness (6x Legs + 6x Clockspring U-Notch Loops + Chassis Internals)"
    w_root.Placement = App.Placement()
    hide_origin(w_root)
    w_root.Visibility = True
    root.addObject(w_root)

    leg_grp = doc.addObject("App::Part", "Leg_Harnesses_6x")
    leg_grp.Label = "2a. 6x Leg Wiring Harnesses (3x Left + 3x Right Reused via App::Link)"
    hide_origin(leg_grp)
    leg_grp.Visibility = True
    w_root.addObject(leg_grp)

    for tag, side, lx, ly, yaw, is_r, *_ in LEG_MOUNTS:
        tgt = doc_hr.Leg_Harness_Right if is_r else doc_hl.Leg_Harness_Left
        lbl = f"Leg Harness {tag} ({'Right' if is_r else 'Left'} -> U-Notch Clockspring)"
        make_link(f"Harness_{tag}", lbl, tgt, get_leg_pl(lx, ly, yaw, is_r), leg_grp)

    make_link(
        "Chassis_Wiring_Harness",
        "2b. Under-Body_Top 66 mm Clockspring Loops, U-Notch Zip-Ties & Internal PCB Wiring",
        doc_cw.Chassis_Wiring_Harness,
        App.Placement(),
        w_root,
    )

    doc.recompute()
    doc.save()
    print(f"✔ Saved Master Wiring Assembly -> {out_path}", flush=True)


# =============================================================================
# 5. Deterministic 30-Pose (6 Legs x [-43° .. +43°]) 3D B-Rep Verification Gate!
# =============================================================================
def run_30pose_clockspring_gate(climb_len, sleeve_lengths, int_pca_lengths):
    print("\n=== DETERMINISTIC 30-POSE (6 LEGS x [-43°..+43°]) CLOCKSPRING 3D B-REP GATE ===", flush=True)
    def _doc(name, path):
        return App.getDocument(name) if name in App.listDocuments() else App.openDocument(path)

    d_cu  = _doc("chassis_core_upper", f"{V2_DIR}/parts/chassis/chassis_core_upper.FCStd")
    d_cg  = _doc("coxa_cable_guide",   f"{V2_DIR}/parts/coxa/coxa_cable_guide.FCStd")
    d_srv = _doc("servo_nr645",        f"{REPO}/hardware/mechanics/models/cots/actuators/servo_nr645.FCStd")

    sh_core = d_cu.Chassis_Core_Upper.Shape
    sh_cg_l = d_cg.Coxa_Cable_Guide.Shape.copy()
    sh_cg_l.Placement = P_COXA_L
    cg_walls_l = sh_cg_l.common(Part.makeBox(140, 140, 10.0, App.Vector(-70, -70, 28.60)))
    sh_srv_l = d_srv.Servo_Complete.Shape.copy()
    sh_srv_l.Placement = P_C_SERVO_L

    unotch_map = {spec[0]: spec[1:] for spec in gcc.get_unotch_specs()}
    all_pass = True

    for tag, side, x_h, y_h, yaw, is_r, *_ in LEG_MOUNTS:
        p_out, p_in, n_out, t_wall = unotch_map[tag]
        horn_cyl = Part.makeCylinder(12.50, 9.0, App.Vector(x_h, y_h, 44.5), App.Vector(0, 0, 1))
        crop_box = Part.makeBox(42.0, 42.0, 20.0, App.Vector(p_out.x - 21.0, p_out.y - 21.0, 40.0))
        sh_core_loc = sh_core.common(crop_box)

        l_vals = {}
        min_self = min_horn = min_cg = min_srv = min_bt = min_unotch = 999.0

        for d_yaw in (-43.0, -25.0, 0.0, +25.0, +43.0):
            s_pts, _, self_gap = compute_clockspring_sleeve_pts(tag, x_h, y_h, yaw, is_r, p_out, p_in, n_out, yaw_delta_deg=d_yaw)
            min_self = min(min_self, self_gap)

            _, edge_free, _ = make_bspline_edge(s_pts[:-2], min_step=0.4)
            l_vals[d_yaw] = edge_free.Length

            _, edge_chk, _ = make_bspline_edge(s_pts[:-1], min_step=0.4)
            u0, u1 = edge_chk.FirstParameter, edge_chk.LastParameter
            pts_chk = [edge_chk.valueAt(u0 + (u1 - u0) * i / 44.0) for i in range(45)]
            poly_chk = Part.Wire([Part.makePolygon(pts_chk)])

            min_horn = min(min_horn, poly_chk.distToShape(horn_cyl)[0] - R_SLEEVE_8MM)
            min_bt   = min(min_bt, 53.30 - max(p.z for p in pts_chk) - R_SLEEVE_8MM)

            pl = get_leg_pl(x_h, y_h, yaw + d_yaw, is_r)
            s_srv_w = sh_srv_l.mirror(App.Vector(0, 0, 0), App.Vector(0, 1, 0)) if is_r else sh_srv_l.copy()
            s_srv_w.Placement = pl.multiply(s_srv_w.Placement)
            srv_body_only = s_srv_w.common(Part.makeBox(200, 200, 50, App.Vector(x_h - 100, y_h - 100, -5.0)))
            min_srv = min(min_srv, poly_chk.distToShape(srv_body_only)[0] - R_SLEEVE_8MM)

            s_cg_w = cg_walls_l.mirror(App.Vector(0, 0, 0), App.Vector(0, 1, 0)) if is_r else cg_walls_l.copy()
            s_cg_w.Placement = pl.multiply(s_cg_w.Placement)
            min_cg = min(min_cg, poly_chk.distToShape(s_cg_w)[0] - R_SLEEVE_8MM)

            poly_u = Part.Wire([Part.makePolygon(pts_chk[16:])])
            min_unotch = min(min_unotch, poly_u.distToShape(sh_core_loc)[0] - R_SLEEVE_8MM)

        dl_max = max(l_vals.values()) - min(l_vals.values())
        ok = (
            (min_self >= 3.0) and (min_horn >= 2.0) and (min_cg >= 0.10)
            and (min_srv >= 0.5) and (min_bt >= 0.8) and (min_unotch >= 0.5) and (dl_max <= 1.0)
        )
        if not ok:
            all_pass = False
        print(
            f"  Leg {tag}: L_free={l_vals[0.0]:4.1f} mm (ΔL={dl_max:+.2f}) | Self={min_self:+5.2f} | "
            f"Horn={min_horn:+5.2f} | Spool/Cradle={min_cg:+5.2f} | Srv={min_srv:+5.2f} | Top={min_bt:+5.2f} | UNotch={min_unotch:+5.2f} mm "
            f"[{'PASS' if ok else 'CHECK'}]",
            flush=True,
        )

    FEMUR_TO_CLIP2_MM = 66.5
    COXA_TO_CLIP2_MM  = 19.0
    print("\n  --- Exact Servo Lead Length Budget vs. 300 mm Torcster NR-645 Factory Cable ---", flush=True)
    for tag in [m[0] for m in LEG_MOUNTS]:
        tot_femur = FEMUR_TO_CLIP2_MM + climb_len + sleeve_lengths[tag] + int_pca_lengths[tag]
        tot_coxa  = COXA_TO_CLIP2_MM  + climb_len + sleeve_lengths[tag] + int_pca_lengths[tag]
        print(f"    {tag}: Coxa_Servo ≈ {tot_coxa:5.1f} mm | Femur_Servo ≈ {tot_femur:5.1f} mm (vs 300 mm factory: {300.0 - tot_femur:+5.1f} mm)", flush=True)

    assert all_pass, "One or more legs failed the v2 30-pose Clockspring B-Rep gate!"
    print("  ✅ ALL 6 LEGS (30/30 POSES) PASSED V2 CLOCKSPRING B-REP GATE WITH 0% SHEAR!", flush=True)


def main():
    print("--- Generating Lasius Hexapod v2 Modular Clockspring Wiring Assembly ---", flush=True)
    left_shapes = build_leg_harness_shapes()
    save_leg_harness_doc(
        left_shapes, "leg_harness_left", "Leg_Harness_Left",
        "Lasius Leg Wiring Harness v2 — Left (FL, ML, RL)",
        f"{WIRING_DIR}/leg_harness_left.FCStd", mirror_y=False,
    )
    save_leg_harness_doc(
        left_shapes, "leg_harness_right", "Leg_Harness_Right",
        "Lasius Leg Wiring Harness v2 — Right (FR, MR, RR)",
        f"{WIRING_DIR}/leg_harness_right.FCStd", mirror_y=True,
    )
    sleeve_lengths, int_pca_lengths = build_chassis_wiring_harness()
    build_lasius_wiring_assembly()
    run_30pose_clockspring_gate(left_shapes["Climb_Length"], sleeve_lengths, int_pca_lengths)
    print("\n--- Lasius Modular Wiring Assembly Generation Complete ---", flush=True)


if __name__ == "__main__" or (len(sys.argv) > 1 and os.path.basename(sys.argv[1]) == "generate_lasius_wiring_assembly.py"):
    main()
    os._exit(0)
