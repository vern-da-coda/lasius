#!/usr/bin/env python3
"""
Generate Lasius Stealth-Faceted Twin-Hutzen Femur Belly Cover v2.5 (femur_belly_cover.FCStd)
============================================================================================
Design-consistent armored stealth-faceted ventral carapace matching Lasius's faceted
exoskeleton DNA (Femur_Cover deck, cheek 45° chevrons, head carapace, 45°-chamfered claws):
  - 100% FLUSH Curved Hourglass Waist (`X in [44.2, 55.8]`, `Z_bot = -10.60 mm`, `0.00 mm` bulge!):
      * Preserves Femur's slender R_vz = 227.18 mm anatomical waist completely unbroken in side view.
      * Opens the entire underside of the ADS1115 lower service bay (`Z_seat = -8.10 mm`) for
        direct bottom access to both downward 4-pin plugs (`Plug_I2C`, `Plug_Analog`).
      * Middle-spanning wires arch smoothly up inside the open ADS1115 bay (`Z = -5.60 mm`,
        `Y = +1.20 mm`), backed by `>= 1.65 mm` solid dust-tight Class-1 PETG wall in the center.
  - Dual Stealth-Faceted & 45°-Chamfered Chevron Cable Scoops ("Twin-Hutzen"):
      * Crisp polygonal stealth-armored scoops at Hip (`X = 29.35..44.6`) & Knee (`X = 55.4..70.65`)
        composed exclusively of clean planar facets & 45° bevels (NO blobby domes, NO FDM stair-step
        rings, 100% visual coherence with Femur's 45° cheek chevrons & top carapace deck!).
      * Each scoop features:
          - `0.55 mm x 45°` outer mouth chamfer frame at the cable exit
          - Flat armored landing deck (`4.0 mm` under Femur's solid rebate walls -> full `5.40 mm`
            clear opening, zero sleeve pinch!)
          - Crisp `45°` longitudinal side chamfers (`0.90 mm`) & collar-to-ramp highlight crease
          - Sharp triangular chevron prow ramping cleanly at ~28° into the flush hourglass waist
      * Open-top variable-depth 45°-gothic U-channel (`W = 6.20 mm`, `Z_in = -14.70 mm` at exits)
        with `0.75 mm x 45°` inner chafe-prevention mouth flares: drop pre-sleeved harness straight
        in, then bolt on 4x flush DIN 7991 M2x6 screws!
  - Prints 100% support-free with its dead-flat `Z = -8.15 mm` inner face on the build plate!

Usage:
  freecad -c hardware/mechanics/scripts/v2/leg/generate_femur_belly_cover.py < /dev/null
  freecad -c hardware/mechanics/scripts/v2/leg/generate_femur_belly_cover.py -- --export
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

fcstd_path = f"{models_dir}/femur_belly_cover.FCStd"
step_path = f"{export_step_dir}/femur_belly_cover.step"
stl_path = f"{export_stl_dir}/femur_belly_cover.stl"

# =============================================================================
# Parametric Constants (v2.5: Stealth-Faceted & 45°-Chamfered Twin-Hutzen)
# =============================================================================
COLOR_NAVY = (0.18, 0.22, 0.28)     # Opaque Navy PETG (canopy/limb family)

L_FEMUR = 100.00
R_END = 15.80
Z_WAIST = 10.60
R_VZ = (50.0**2 + Z_WAIST**2 - R_END**2) / (2.0 * (R_END - Z_WAIST))  # 227.18 mm
Z_C = R_VZ + Z_WAIST                                                   # 237.78 mm

Y_MID = 2.50
BELLY_Z_SEAT = -8.10                # Recessed ventral cover seat in Femur_Body
COVER_Z_TOP = BELLY_Z_SEAT - 0.05   # -8.15 mm (dead-flat print-bed mating plane!)
EXIT_BOT_Z = -16.25                 # Full armored exit scoop keel height at Hip & Knee mouths
WALL_T_MIN = 1.55                   # Minimum Class-1 PETG dust-tight shell thickness everywhere
PAN_DEPTH = 0.80                    # Internal wire-transition pan depth (Z=-8.95 -> 1.65 mm floor at X=50!)

# Stealth-Faceted Twin-Hutzen Dimensions (centered cleanly between 4x M2x6 screws at Y = -8.1 / +13.1!)
X_MIN, X_MAX = 29.35, 70.65
SPINE_Y_CTR = 0.20                  # Base Y in [-4.55, +4.95] -> +1.45 mm clear of -Y M2 screw heads!
SCOOP_Z_TOP = -9.45                 # Anchor plane buried cleanly inside curved hourglass baseplate
MOUTH_CHAMF = 0.55                  # Crisp 45° outer mouth lip bevel (Style Guide §4.2)
SIDE_CHAMF = 0.90                   # Crisp 45° longitudinal keel bevel (armored stealth highlight!)
SCOOP_W_BASE = 9.50                 # Base width at curved belly plate
SCOOP_W_SHOULDER = 7.00             # Outer shoulder width above 45° keel bevel
SCOOP_W_KEEL = SCOOP_W_SHOULDER - 2.0 * SIDE_CHAMF  # 5.20 mm flat armored keel width!
TUNNEL_W_EXIT = 6.20                # Open-top 45°-gothic U-channel width at exits (6 mm Hip & 4 mm Knee sleeves)
TUNNEL_W_MID = 5.40                 # Open-top transition trough width in flush middle

SCREW_COORDS = [
    (31.8, Y_MID - 10.6),
    (31.8, Y_MID + 10.6),
    (68.2, Y_MID - 10.6),
    (68.2, Y_MID + 10.6),
]

# Exact 5-station Hip stealth-chevron profile: (x, z_bot, w_base, w_shoulder, w_keel)
# Knee nacelle is exact mirror across X = 50.00 mm!
# - St 0 -> St 1: 0.55 mm x 45° outer mouth chamfer frame
# - St 1 -> St 2: 4.00 mm flat armored landing deck under Femur's solid X=[29.2..34.0] rebate wall (zero pinch!)
# - St 2 -> St 3: crisp 0.80 mm collar-to-ramp highlight transition facet
# - St 3 -> St 4: clean planar triangular stealth chevron prow diving into the flush hourglass waist!
def z_femur_bot(x):
    """Exact Femur_Body lower hourglass underside Z at longitudinal position x."""
    return -(Z_C - math.sqrt(R_VZ**2 - (x - 50.0) ** 2))


HIP_STATIONS = [
    (X_MIN,                 EXIT_BOT_Z + MOUTH_CHAMF, SCOOP_W_BASE - 0.60, SCOOP_W_SHOULDER - 2.0 * MOUTH_CHAMF, SCOOP_W_KEEL - 1.20),
    (X_MIN + MOUTH_CHAMF,   EXIT_BOT_Z,               SCOOP_W_BASE,        SCOOP_W_SHOULDER,                     SCOOP_W_KEEL),
    (33.90,                 EXIT_BOT_Z,               SCOOP_W_BASE,        SCOOP_W_SHOULDER,                     SCOOP_W_KEEL),
    (34.70,                 EXIT_BOT_Z + 0.35,        SCOOP_W_BASE - 0.45, SCOOP_W_SHOULDER - 0.55,              SCOOP_W_KEEL - 0.45),
    (44.60,                 z_femur_bot(44.60) + 0.35, 2.40,               1.50,                                 0.70),
]
KNEE_STATIONS = [(100.0 - x, zb, wb, ws, wk) for (x, zb, wb, ws, wk) in reversed(HIP_STATIONS)]


# =============================================================================
# Modular Geometry Helpers
# =============================================================================
def interp_piecewise(x, pts_xy):
    if x <= pts_xy[0][0]:
        return pts_xy[0][1]
    if x >= pts_xy[-1][0]:
        return pts_xy[-1][1]
    for i in range(len(pts_xy) - 1):
        x0, y0 = pts_xy[i]
        x1, y1 = pts_xy[i + 1]
        if x0 <= x <= x1:
            t = (x - x0) / max(1e-9, x1 - x0)
            return y0 + t * (y1 - y0)
    return pts_xy[-1][1]


def z_outer_exact(x):
    """Exact centerline outer surface Z of the faceted Twin-Hutzen cover at position x."""
    zb = z_femur_bot(x)
    if x <= HIP_STATIONS[-1][0]:
        zh = interp_piecewise(x, [(s[0], s[1]) for s in HIP_STATIONS])
        zb = min(zb, zh)
    if x >= KNEE_STATIONS[0][0]:
        zk = interp_piecewise(x, [(s[0], s[1]) for s in KNEE_STATIONS])
        zb = min(zb, zk)
    return zb


def w_tunnel_at(x):
    """Smooth tunnel width transitioning from 6.20 mm at both exits to 5.40 mm in the flush center."""
    if x <= 33.90 or x >= 66.10:
        return TUNNEL_W_EXIT
    if 44.60 <= x <= 55.40:
        return TUNNEL_W_MID
    if x < 44.60:
        t = (44.60 - x) / (44.60 - 33.90)
    else:
        t = (x - 55.40) / (66.10 - 55.40)
    return TUNNEL_W_MID + t * (TUNNEL_W_EXIT - TUNNEL_W_MID)


def make_filleted_wire(x_min, x_max, y_min, y_max, r, z):
    """Constructs a smooth 8-edge G1-continuous filleted rectangular wire at height Z."""
    dx, dy = x_max - x_min, y_max - y_min
    r = min(r, dx / 2.0 - 0.05, dy / 2.0 - 0.05)
    k = r * (1.0 - 1.0 / math.sqrt(2.0))
    pts = [
        (x_min + r, y_max), (x_max - r, y_max), (x_max - k, y_max - k),
        (x_max, y_max - r), (x_max, y_min + r), (x_max - k, y_min + k),
        (x_max - r, y_min), (x_min + r, y_min), (x_min + k, y_min + k),
        (x_min, y_min + r), (x_min, y_max - r), (x_min + k, y_max - k),
    ]
    v = [App.Vector(px, py, z) for px, py in pts]
    return Part.Wire([
        Part.makeLine(v[0], v[1]), Part.Edge(Part.ArcOfCircle(v[1], v[2], v[3])),
        Part.makeLine(v[3], v[4]), Part.Edge(Part.ArcOfCircle(v[4], v[5], v[6])),
        Part.makeLine(v[6], v[7]), Part.Edge(Part.ArcOfCircle(v[7], v[8], v[9])),
        Part.makeLine(v[9], v[10]), Part.Edge(Part.ArcOfCircle(v[10], v[11], v[0])),
    ])


def make_rounded_rect_z(x_min, x_max, y_min, y_max, r, z_min, z_max):
    return Part.Face(make_filleted_wire(x_min, x_max, y_min, y_max, r, z_min)).extrude(
        App.Vector(0.0, 0.0, z_max - z_min)
    )


def make_femur_belly_envelope_xz():
    """Exact Femur_Body lower hourglass envelope (R_VZ = 227.18 mm, Z_bot = -10.60 mm at X = 50)."""
    xt = R_END * (50.0 / (R_VZ + R_END))
    zt = R_END * (Z_C / (R_VZ + R_END))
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
    env = Part.Face(Part.Wire(e_xz)).extrude(App.Vector(0.0, 72.0, 0.0))
    env.translate(App.Vector(0.0, -32.0, 0.0))
    return env


def make_stealth_yz_wire(x, z_bot, w_base, w_sh, w_keel, y_ctr=SPINE_Y_CTR, z_top=SCOOP_Z_TOP):
    """
    Crisp 6-vertex stealth-armored YZ polygon:
      - Flat top closure at z_top (buried cleanly inside curved hourglass baseplate)
      - Steep armored side flanks (w_base -> w_sh)
      - Exact 45° crisp chamfer facets (w_sh -> w_keel) meeting a flat keel bottom at z_bot!
    """
    hb = 0.5 * w_base
    hs = 0.5 * w_sh
    hk = 0.5 * w_keel
    # Exact 45° lower bevel height = (hs - hk), capped safely below z_top
    dz_bevel = min(max(0.18, hs - hk), max(0.20, 0.45 * (z_top - z_bot)))
    z_sh = z_bot + dz_bevel

    pts = [
        App.Vector(x, y_ctr - hb, z_top),
        App.Vector(x, y_ctr - hs, z_sh),
        App.Vector(x, y_ctr - hk, z_bot),
        App.Vector(x, y_ctr + hk, z_bot),
        App.Vector(x, y_ctr + hs, z_sh),
        App.Vector(x, y_ctr + hb, z_top),
    ]
    return Part.makePolygon(pts + [pts[0]])


def make_stealth_nacelle_solid(stations):
    """Ruled planar loft across the 5 intentional stealth stations -> razor-crisp flat facets & 45° bevels!"""
    wires = [make_stealth_yz_wire(x, zb, wb, ws, wk) for (x, zb, wb, ws, wk) in stations]
    sol = Part.makeLoft(wires, True, True)
    assert sol.isValid() and sol.Volume > 1.0, f"Stealth nacelle invalid! vol={sol.Volume}"
    return sol


def make_gothic_yz_wire(x, y_ctr, w_chan, z_open, z_floor, expand=0.0):
    """Open-top 45°-gothic cable channel YZ section (100% support-free flat on Z = z_open)."""
    hw = 0.5 * w_chan + expand
    crown_half = min(0.85 + 0.45 * expand, hw - 0.25)
    zf = z_floor - expand
    z_knee = min(zf + (hw - crown_half), z_open + 0.40)
    z_top = max(z_open + 1.50, z_knee + 0.50)

    p = [
        App.Vector(x, y_ctr - hw, z_top),
        App.Vector(x, y_ctr + hw, z_top),
        App.Vector(x, y_ctr + hw, z_knee),
        App.Vector(x, y_ctr + crown_half, zf),
        App.Vector(x, y_ctr - crown_half, zf),
        App.Vector(x, y_ctr - hw, z_knee),
    ]
    return Part.makePolygon(p + [p[0]])


def make_variable_gothic_tunnel_cut():
    """
    Constructs a variable-depth open-top 45°-gothic cable tunnel matched exactly to the
    faceted Twin-Hutzen outer contour (guaranteed >= WALL_T_MIN = 1.55 mm solid PETG wall
    everywhere!), with 0.75 mm x 45° inner chafe-prevention mouth flares at both exits.
    """
    def z_floor_fn(x):
        # At the very outer 0.55 mm lip chamfer (X_MIN..X_MIN+0.55 & X_MAX-0.55..X_MAX),
        # keep tunnel floor flat at EXIT_BOT_Z + WALL_T_MIN (-14.70) so the inner 0.75 mm mouth
        # flare meets the outer 0.55 mm mouth chamfer cleanly with >= 1.0 mm lip edge!
        if x <= X_MIN + MOUTH_CHAMF:
            z_out = EXIT_BOT_Z
        elif x >= X_MAX - MOUTH_CHAMF:
            z_out = EXIT_BOT_Z
        else:
            z_out = z_outer_exact(x)
        return min(COVER_Z_TOP - PAN_DEPTH, z_out + WALL_T_MIN)

    # Align tunnel stations exactly to stealth facet breaks for crisp internal geometry!
    xs_tun = [
        X_MIN, X_MIN + MOUTH_CHAMF, 33.90, 34.70, 38.00, 41.30, 44.60,
        50.00,
        55.40, 58.70, 62.00, 65.30, 66.10, X_MAX - MOUTH_CHAMF, X_MAX,
    ]
    all_x = [X_MIN - 1.5] + xs_tun + [X_MAX + 1.5]
    wires = []
    for x in all_x:
        xc = max(X_MIN, min(X_MAX, x))
        wires.append(make_gothic_yz_wire(x, SPINE_Y_CTR, w_tunnel_at(xc), COVER_Z_TOP, z_floor_fn(xc), expand=0.0))
    cut_sol = Part.makeLoft(wires, True, True)

    # 0.75 mm x 45° inner chafe-free mouth flares at BOTH Hip (X_MIN) & Knee (X_MAX)
    c, ov = 0.75, 1.20
    d = c + ov
    for x_m, m_dir in [(X_MIN, -1.0), (X_MAX, +1.0)]:
        xm_in = max(X_MIN, min(X_MAX, x_m - m_dir * c))
        w0 = make_gothic_yz_wire(x_m - m_dir * c, SPINE_Y_CTR, w_tunnel_at(xm_in), COVER_Z_TOP, z_floor_fn(xm_in), expand=0.0)
        w1 = make_gothic_yz_wire(x_m + m_dir * ov, SPINE_Y_CTR, w_tunnel_at(x_m), COVER_Z_TOP, z_floor_fn(x_m), expand=d)
        cut_sol = cut_sol.fuse(Part.makeLoft([w0, w1], True, True))
    return cut_sol, z_floor_fn


def build_femur_belly_cover():
    # 1. 100% Flush Curved Hourglass Baseplate (0.00 mm bulge on flanks, screw corners & waist center!)
    env_xz = make_femur_belly_envelope_xz()
    base_raw = make_rounded_rect_z(
        X_MIN, X_MAX, Y_MID - 13.45, Y_MID + 13.45, 3.50, -15.0, COVER_Z_TOP
    )
    cover_solid = base_raw.common(env_xz)

    # 2. Dual Stealth-Faceted & 45°-Chamfered Chevron Cable Scoops ("Twin-Hutzen")
    clip_box = Part.makeBox(X_MAX - X_MIN, 40.0, COVER_Z_TOP - (-25.0), App.Vector(X_MIN, -18.0, -25.0))
    hip_scoop = make_stealth_nacelle_solid(HIP_STATIONS).common(clip_box)
    knee_scoop = make_stealth_nacelle_solid(KNEE_STATIONS).common(clip_box)
    cover_solid = cover_solid.fuse(hip_scoop).fuse(knee_scoop)

    # 3. Variable-Depth Open-Top 45°-Gothic Cable Tunnel (matched to faceted stealth scoops!)
    tunnel_cut, z_floor_fn = make_variable_gothic_tunnel_cut()
    cover_solid = cover_solid.cut(tunnel_cut)

    # 4. Shallow Internal Wire-Transition Pan below ADS1115 Downward Plugs (X in [36.0, 64.0], Y in [-6.6, +3.2])
    #    Leaves >= 1.65 mm unbroken dust-tight floor at X = 50.0 (Z_bot = -10.60, Z_pan = -8.95)!
    wire_pan = make_rounded_rect_z(
        36.00, 64.00, -6.60, +3.20, 1.80, COVER_Z_TOP - PAN_DEPTH, COVER_Z_TOP + 1.00
    )
    cover_solid = cover_solid.cut(wire_pan)

    # 5. 4x Flush DIN 7991 M2x6 Countersunk Fastening Holes (seated flush on curved hourglass flank Z = -11.33 mm!)
    for sx, sy in SCREW_COORDS:
        z_local_bot = z_femur_bot(sx)
        sh_through = Part.makeCylinder(1.10, 15.0, App.Vector(sx, sy, z_local_bot - 2.0))
        sh_csink = Part.makeCone(2.10, 1.10, 1.00, App.Vector(sx, sy, z_local_bot + 0.12))
        sh_head = Part.makeCylinder(2.10, 10.0, App.Vector(sx, sy, z_local_bot - 9.88))
        cover_solid = cover_solid.cut(sh_through).cut(sh_csink).cut(sh_head)

    cover_solid = cover_solid.removeSplitter()
    assert cover_solid.isValid() and len(cover_solid.Solids) == 1, "Femur_Belly_Cover (v2.5 Stealth Faceted) invalid!"

    # Deterministic Wall-Thickness & Flatness Gate (exclude outer 0.55 mm mouth chamfer lip)
    check_xs = [X_MIN + MOUTH_CHAMF + (X_MAX - X_MIN - 2 * MOUTH_CHAMF) * i / 40.0 for i in range(41)]
    min_wall = min(z_floor_fn(x) - z_outer_exact(x) for x in check_xs)
    pts_m, _ = cover_solid.tessellate(0.05)
    z_min_m = min(p.z for p in pts_m)
    z_max_m = max(p.z for p in pts_m)
    print(
        f"  [Gate] Centerline min wall = {min_wall:.2f} mm (>= {WALL_T_MIN:.2f} mm), "
        f"Exact surface Z in [{z_min_m:.2f}, {z_max_m:.2f}] mm, Faces = {len(cover_solid.Faces)}"
    )
    assert min_wall >= WALL_T_MIN - 0.02, f"Wall thickness violation: {min_wall:.2f} mm!"
    assert abs(z_max_m - COVER_Z_TOP) < 0.02, f"Print-bed top face not flat at {COVER_Z_TOP}: got {z_max_m:.3f}!"
    assert abs(z_min_m - EXIT_BOT_Z) < 0.03, f"Exit scoop Z_min mismatch: expected {EXIT_BOT_Z}, got {z_min_m:.3f}!"

    return cover_solid


_is_main = (__name__ in ("__main__", "generate_femur_belly_cover")) or (
    len(sys.argv) > 1 and os.path.basename(sys.argv[1]) == os.path.basename(__file__)
)
if _is_main and not getattr(sys, "_generate_femur_belly_cover_ran", False):
    sys._generate_femur_belly_cover_ran = True
    print("--- Generating Lasius Stealth-Faceted Twin-Hutzen Femur Belly Cover v2.5 (femur_belly_cover.FCStd) ---")

    os.makedirs(models_dir, exist_ok=True)
    if DO_EXPORT:
        os.makedirs(export_step_dir, exist_ok=True)
        os.makedirs(export_stl_dir, exist_ok=True)

    belly_cover = build_femur_belly_cover()
    mass_g = (belly_cover.Volume / 1000.0) * 1.27
    print(
        f"Stealth-Faceted Twin-Hutzen Valid: {belly_cover.isValid()}, Solids: {len(belly_cover.Solids)}, "
        f"Volume: {belly_cover.Volume:.1f} mm^3 ({mass_g:.2f} g PETG solid)"
    )

    was_open = "femur_belly_cover" in App.listDocuments()
    if was_open:
        doc = App.getDocument("femur_belly_cover")
        obj_belly = doc.getObject("Femur_Belly_Cover")
        if obj_belly is None:
            obj_belly = doc.addObject("Part::Feature", "Femur_Belly_Cover")
    else:
        doc = App.newDocument("femur_belly_cover")
        obj_belly = doc.addObject("Part::Feature", "Femur_Belly_Cover")

    obj_belly.Label = "Femur Belly Cover v2.5 (Stealth-Faceted Twin-Hutzen, Flush Waist, Navy PETG)"
    obj_belly.Shape = belly_cover

    if hasattr(obj_belly, "ViewObject") and obj_belly.ViewObject is not None:
        vo = obj_belly.ViewObject
        vo.Visibility = True
        m = App.Material()
        m.DiffuseColor = (*COLOR_NAVY, 1.0)
        m.Transparency = 0.0
        vo.ShapeAppearance = [m]
        vo.Transparency = 0
        vo.Deviation = 0.05
        vo.AngularDeflection = 15.0

    doc.recompute()
    doc.saveAs(fcstd_path)
    print(f"✔ Saved FreeCAD Model: {fcstd_path}")

    if DO_EXPORT:
        belly_cover.exportStep(step_path)
        belly_cover.exportStl(stl_path)
        print(f"✔ Exported STEP: {step_path}")
        print(f"✔ Exported STL:  {stl_path}")

    if not was_open:
        App.closeDocument("femur_belly_cover")

    print("--- Stealth-Faceted Twin-Hutzen Femur Belly Cover v2.5 Generated Successfully ---")
    if __name__ == "__main__":
        sys.exit(0)
