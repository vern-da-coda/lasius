#!/usr/bin/env python3
"""
Generate COTS Models for Lasius Head Assembly (FreeCAD 1.1+)
============================================================
Components:
  1. TowerPro MG90S Micro Servo (cots/servo_mg90s.FCStd)              [Legacy]
  2. Raspberry Pi Camera Module 3 (cots/rpi_camera_v3.FCStd)
  3. MG90S Single-Arm Servo Horn R=15 mm (cots/servo_mg90s_horn.FCStd) [Legacy]
  4. M2 RC Ball-Link Pushrod (cots/pushrod_m2_ball_link.FCStd)         [Legacy]
  5. Miuzei MZ996 15 kg*cm Standard Metal-Gear Servo (cots/servo_mz996.FCStd)
  6. MZ996 25T Single-Arm Servo Horn R=20 mm (cots/servo_mz996_horn.FCStd)
  7. MZ996 25T Round Disc Horn Ø20 mm (cots/servo_mz996_disc.FCStd)
  8. Heavy-Duty M3 Uniball Pushrod L=50.00 mm (cots/pushrod_m3_heavy_duty.FCStd)
  9. US-100 / HC-SR04P 3.3V Ultrasonic Distance Sensor (cots/ultrasonic_us100.FCStd)
"""

import math
import os
import sys
import FreeCAD as App
import Part

repo_root = "/home/bjoern/Workspace/Hexapods/lasius"
cots_dir = f"{repo_root}/hardware/mechanics/models/cots"
os.makedirs(cots_dir, exist_ok=True)

# -----------------------------------------------------------------------------
# 1. TowerPro MG90S Micro-Servo (22.8 x 12.2 x 28.5 mm)
# -----------------------------------------------------------------------------
def build_mg90s():
    doc_name = "servo_mg90s"
    try:
        App.closeDocument(doc_name)
    except Exception:
        pass
    doc = App.newDocument(doc_name)
    fcstd_path = f"{cots_dir}/servo_mg90s.FCStd"

    # Main servo body centered in Y, base at Z = 0
    # Length = 22.8 mm (X in [-11.4, 11.4]), Width = 12.2 mm (Y in [-6.1, 6.1]), Height = 22.5 mm (Z in [0, 22.5])
    body = Part.makeBox(22.8, 12.2, 22.5, App.Vector(-11.4, -6.1, 0.0))

    # Mounting Flange Tabs (Z in [16.0, 18.5] mm, Length = 32.5 mm -> X in [-16.25, 16.25])
    flange = Part.makeBox(32.5, 12.2, 2.5, App.Vector(-16.25, -6.1, 16.0))
    # Cut 2x M2 mounting slots at X = ±13.8 mm
    slot_front = Part.makeCylinder(1.1, 4.0, App.Vector(13.8, 0.0, 15.0), App.Vector(0, 0, 1))
    slot_rear = Part.makeCylinder(1.1, 4.0, App.Vector(-13.8, 0.0, 15.0), App.Vector(0, 0, 1))
    flange = flange.cut(slot_front).cut(slot_rear)

    # Top Gearhead Turret (Cylindrical boss, dia 12.0 mm, height 4.5 mm at X = 5.5 mm)
    turret = Part.makeCylinder(6.0, 4.5, App.Vector(5.5, 0.0, 22.5), App.Vector(0, 0, 1))
    # Secondary idler gear boss (dia 6.0 mm, height 2.5 mm at X = -4.5 mm)
    idler = Part.makeCylinder(3.0, 2.5, App.Vector(-4.5, 0.0, 22.5), App.Vector(0, 0, 1))

    # Brass Output Spline (dia 4.8 mm, height 4.0 mm at X = 5.5 mm, Z = 27.0 .. 31.0 mm)
    spline = Part.makeCylinder(2.4, 4.0, App.Vector(5.5, 0.0, 27.0), App.Vector(0, 0, 1))

    # Cable exit boss (lower -X edge)
    cable_collar = Part.makeBox(2.5, 5.0, 4.0, App.Vector(-13.9, -2.5, 2.0))

    servo_solid = body.fuse(flange).fuse(turret).fuse(idler).fuse(spline).fuse(cable_collar)

    obj = doc.addObject("Part::Feature", "Servo_MG90S")
    obj.Label = "TowerPro MG90S Micro Servo (COTS)"
    obj.Shape = servo_solid
    doc.recompute()
    doc.saveAs(fcstd_path)
    App.closeDocument(doc_name)
    print(f"✔ Generated MG90S Micro Servo -> {fcstd_path}")


def _hide_origin(part_obj):
    if hasattr(part_obj, "Origin") and part_obj.Origin is not None:
        part_obj.Origin.Visibility = False
        for o in part_obj.Origin.OutList:
            if hasattr(o, "Visibility"):
                o.Visibility = False


def _add_colored_feat(doc, part_obj, name, label, shape, color):
    obj = doc.addObject("Part::Feature", name)
    obj.Label = label
    obj.Shape = shape
    if hasattr(obj, "ViewObject") and obj.ViewObject is not None:
        obj.ViewObject.ShapeColor = color
    part_obj.addObject(obj)
    return obj


# -----------------------------------------------------------------------------
# 2. Raspberry Pi Camera Module 3 (25.0 x 24.0 x 11.5 mm)
# -----------------------------------------------------------------------------
def build_rpi_camera_v3():
    doc_name = "rpi_camera_v3"
    try:
        App.closeDocument(doc_name)
    except Exception:
        pass
    doc = App.newDocument(doc_name)
    fcstd_path = f"{cots_dir}/rpi_camera_v3.FCStd"

    # PCB: 25.0 x 24.0 x 1.2 mm (X in [-12.5, 12.5], Y in [-12.0, 12.0], Z in [0, 1.2])
    pcb = Part.makeBox(25.0, 24.0, 1.2, App.Vector(-12.5, -12.0, 0.0))
    for hx in [-10.5, 10.5]:
        for hy in [-6.25, 6.25]:
            hole = Part.makeCylinder(1.1, 3.0, App.Vector(hx, hy, -1.0), App.Vector(0, 0, 1))
            pcb = pcb.cut(hole)
    pcb = pcb.removeSplitter()

    # Sony IMX708 Optical Sensor Module (11.5 x 11.5 x 6.5 mm on +Z face) + Lens Barrel (Ø8.5 x 3.2 mm)
    sensor_box = Part.makeBox(11.5, 11.5, 6.5, App.Vector(-5.75, -5.75, 1.2))
    lens_barrel = Part.makeCylinder(4.25, 3.2, App.Vector(0.0, 0.0, 7.7), App.Vector(0, 0, 1))
    cam_mod = sensor_box.fuse(lens_barrel).removeSplitter()

    # Multi-coated optical lens glass element recessed slightly on front face (Z in [10.9, 11.2])
    lens_glass = Part.makeCylinder(2.60, 0.30, App.Vector(0.0, 0.0, 10.9), App.Vector(0, 0, 1))

    # FFC CSI Cable Connector (18.0 x 3.5 x 1.5 mm on -Y edge)
    ffc_conn = Part.makeBox(18.0, 3.5, 1.5, App.Vector(-9.0, -12.0, 1.2))

    part = doc.addObject("App::Part", "RPi_Camera_v3")
    part.Label = "Raspberry Pi Camera Module 3 (COTS)"
    _hide_origin(part)
    _add_colored_feat(doc, part, "Cam_PCB", "RPi Camera v3 FR4 PCB (Green)", pcb, (0.06, 0.44, 0.18))
    _add_colored_feat(doc, part, "Cam_Module", "Sony IMX708 Module & Lens Barrel (Black)", cam_mod, (0.10, 0.10, 0.12))
    _add_colored_feat(doc, part, "Cam_Lens_Glass", "Optical Lens Element (Coated Glass)", lens_glass, (0.06, 0.10, 0.24))
    _add_colored_feat(doc, part, "Cam_FFC_Connector", "CSI FFC Ribbon Connector (Cream)", ffc_conn, (0.90, 0.88, 0.82))

    doc.recompute()
    doc.saveAs(fcstd_path)
    App.closeDocument(doc_name)
    print(f"✔ Generated RPi Camera Module 3 -> {fcstd_path}")


# -----------------------------------------------------------------------------
# 3. MG90S Single-Arm Servo Horn (R_HORN = 15.0 mm along +X, hub base at Z = 0)
# -----------------------------------------------------------------------------
def build_mg90s_horn():
    doc_name = "servo_mg90s_horn"
    try:
        App.closeDocument(doc_name)
    except Exception:
        pass
    doc = App.newDocument(doc_name)
    fcstd_path = f"{cots_dir}/servo_mg90s_horn.FCStd"

    # Spline hub: OD 7.2 mm (R=3.6), Z in [0.0, 4.3], bottom spline bore R=2.45 depth 3.85 (clear of 2.40 spline!)
    hub = Part.makeCylinder(3.60, 4.30, App.Vector(0, 0, 0), App.Vector(0, 0, 1))
    spline_bore = Part.makeCylinder(2.45, 3.95, App.Vector(0, 0, -0.10), App.Vector(0, 0, 1))
    screw_bore = Part.makeCylinder(1.05, 5.50, App.Vector(0, 0, -0.50), App.Vector(0, 0, 1))

    # Tapered lever arm extending along +X from X=0 to X=15.0 mm (Z in [1.80, 3.60])
    r0, r1, L = 3.20, 2.00, 15.00
    # Tangent trapezoid + end circles
    ang = math.asin((r0 - r1) / L)
    p0 = App.Vector(r0 * math.sin(ang), r0 * math.cos(ang), 1.80)
    p1 = App.Vector(L + r1 * math.sin(ang), r1 * math.cos(ang), 1.80)
    p2 = App.Vector(L + r1 * math.sin(ang), -r1 * math.cos(ang), 1.80)
    p3 = App.Vector(r0 * math.sin(ang), -r0 * math.cos(ang), 1.80)
    poly = Part.Face(Part.makePolygon([p0, p1, p2, p3, p0])).extrude(App.Vector(0, 0, 1.80))
    tip = Part.makeCylinder(r1, 1.80, App.Vector(L, 0, 1.80), App.Vector(0, 0, 1))

    horn = hub.fuse(poly).fuse(tip).cut(spline_bore).cut(screw_bore)
    for hx in [9.0, 11.0, 13.0, 15.0]:
        hb = Part.makeCylinder(0.85, 4.00, App.Vector(hx, 0, 0.50), App.Vector(0, 0, 1))
        horn = horn.cut(hb)

    horn = horn.removeSplitter()

    obj = doc.addObject("Part::Feature", "Servo_MG90S_Horn")
    obj.Label = "MG90S Single-Arm Servo Horn R=15 mm (COTS)"
    obj.Shape = horn
    doc.recompute()
    doc.saveAs(fcstd_path)
    App.closeDocument(doc_name)
    print(f"✔ Generated MG90S Servo Horn -> {fcstd_path}")


# -----------------------------------------------------------------------------
# 4. M2 RC Ball-Link Pushrod (Ball centers at (0,0,0) and (L_ROD,0,0), eye axis Y)
# -----------------------------------------------------------------------------
def build_pushrod_m2_ball_link(l_rod=40.9850):
    doc_name = "pushrod_m2_ball_link"
    try:
        App.closeDocument(doc_name)
    except Exception:
        pass
    doc = App.newDocument(doc_name)
    fcstd_path = f"{cots_dir}/pushrod_m2_ball_link.FCStd"

    # Central M2 stainless threaded pushrod shaft (Ø2.0 mm, X in [6.0, l_rod - 6.0])
    shaft = Part.makeCylinder(1.00, l_rod - 12.0, App.Vector(6.00, 0, 0), App.Vector(1, 0, 0))

    # Left & Right Nylon Ball-Link Eye Cups (Ball centers at X=0 and X=l_rod, eye axis along Y)
    # Compact RC Heli M2 ball link: Eye OD = 4.6 mm (R=2.30), thickness Y in [-1.50, +1.50],
    # neck collar Ø3.4 mm tapering into M2 rod from X = 2.0 .. 7.0 mm.
    solids = [shaft]
    for cx, dir_x in [(0.0, +1.0), (l_rod, -1.0)]:
        eye = Part.makeCylinder(2.30, 3.00, App.Vector(cx, -1.50, 0), App.Vector(0, 1, 0))
        neck = Part.makeCylinder(1.70, 5.00, App.Vector(cx + dir_x * 2.00, 0, 0), App.Vector(dir_x, 0, 0))
        # Brass swivel ball inside eye (Ø3.6 mm sphere clipped to Y in [-1.60, +1.60])
        ball = Part.makeSphere(1.80, App.Vector(cx, 0, 0))
        ball_clip = Part.makeBox(6.0, 3.20, 6.0, App.Vector(cx - 3.0, -1.60, -3.0))
        ball = ball.common(ball_clip)
        bore = Part.makeCylinder(1.02, 6.00, App.Vector(cx, -3.00, 0), App.Vector(0, 1, 0))
        cup = eye.fuse(neck).fuse(ball).cut(bore)
        solids.append(cup)

    pushrod = solids[0]
    for s in solids[1:]:
        pushrod = pushrod.fuse(s)
    pushrod = pushrod.removeSplitter()

    obj = doc.addObject("Part::Feature", "Pushrod_M2_Ball_Link")
    obj.Label = f"M2 RC Ball-Link Pushrod L={l_rod:.2f} mm (COTS)"
    obj.Shape = pushrod
    doc.recompute()
    doc.saveAs(fcstd_path)
    App.closeDocument(doc_name)
    print(f"✔ Generated M2 Ball-Link Pushrod (L={l_rod:.4f} mm) -> {fcstd_path}")


# -----------------------------------------------------------------------------
# 5. Miuzei MZ996 15 kg*cm 180° Metal-Gear Standard Servo (40.7 x 20.2 x 43.0 mm)
#    Local frame:
#      - Body centered in X/Y: X in [-20.35, +20.35] (L=40.7), Y in [-10.1, +10.1] (W=20.2)
#      - Bottom at Z = 0.0, Flange bottom at Z = 28.0 (thickness 2.5 -> Z in [28.0, 30.5])
#      - Main upper case top at Z = 38.0, gear turret Z in [38.0, 39.0],
#      - 25T Brass Output Spline (Ø5.9 mm) at X = +10.0, Y = 0.0, Z in [39.0, 43.0]
#      - Flange-to-flange length = 54.0 mm (X in [-27.0, +27.0]), 4x holes at X=±24.5, Y=±5.0
# -----------------------------------------------------------------------------
def build_mz996():
    doc_name = "servo_mz996"
    try:
        App.closeDocument(doc_name)
    except Exception:
        pass
    doc = App.newDocument(doc_name)
    fcstd_path = f"{cots_dir}/servo_mz996.FCStd"

    # Main servo housing (40.7 x 20.2 x 38.0 mm)
    body = Part.makeBox(40.7, 20.2, 38.0, App.Vector(-20.35, -10.1, 0.0))

    # Mounting flange tabs (54.0 x 20.2 x 2.5 mm at Z in [28.0, 30.5])
    flange = Part.makeBox(54.0, 20.2, 2.5, App.Vector(-27.0, -10.1, 28.0))
    for hx in (-24.5, +24.5):
        for hy in (-5.0, +5.0):
            hole = Part.makeCylinder(2.1, 4.0, App.Vector(hx, hy, 27.2), App.Vector(0, 0, 1))
            flange = flange.cut(hole)

    # Top bearing collar / gear boss around 25T spline (X = +10.0, Y = 0.0)
    turret = Part.makeCylinder(6.2, 1.0, App.Vector(10.0, 0.0, 38.0), App.Vector(0, 0, 1))
    # 25T Brass Output Spline (Ø5.9 mm, h = 4.0 mm -> Z in [39.0, 43.0])
    spline = Part.makeCylinder(2.95, 4.0, App.Vector(10.0, 0.0, 39.0), App.Vector(0, 0, 1))
    # Strain-relief cable exit boot on lower -X wall
    cable_boot = Part.makeBox(3.5, 6.0, 5.0, App.Vector(-23.85, -3.0, 2.5))

    servo_solid = body.fuse(flange).fuse(turret).fuse(spline).fuse(cable_boot).removeSplitter()

    obj = doc.addObject("Part::Feature", "Servo_MZ996")
    obj.Label = "Miuzei MZ996 15kg Metal-Gear Servo 25T (COTS)"
    obj.Shape = servo_solid
    doc.recompute()
    doc.saveAs(fcstd_path)
    App.closeDocument(doc_name)
    print(f"✔ Generated Miuzei MZ996 Servo (Valid={servo_solid.isValid()}) -> {fcstd_path}")


# -----------------------------------------------------------------------------
# 6. MZ996 25T Single-Arm Servo Horn (R_HORN = 20.0 mm along +X, hub base Z = 0)
# -----------------------------------------------------------------------------
def build_mz996_horn(r_horn=20.0):
    doc_name = "servo_mz996_horn"
    try:
        App.closeDocument(doc_name)
    except Exception:
        pass
    doc = App.newDocument(doc_name)
    fcstd_path = f"{cots_dir}/servo_mz996_horn.FCStd"

    # Spline hub: OD 9.4 mm (R=4.7), Z in [0.0, 5.2], bottom spline bore R=3.02 depth 4.10
    hub = Part.makeCylinder(4.70, 5.20, App.Vector(0, 0, 0), App.Vector(0, 0, 1))
    spline_bore = Part.makeCylinder(3.02, 4.20, App.Vector(0, 0, -0.10), App.Vector(0, 0, 1))
    screw_bore = Part.makeCylinder(1.55, 6.50, App.Vector(0, 0, -0.50), App.Vector(0, 0, 1))

    # Tapered reinforced lever arm along +X to X = r_horn + 3.0 (Z in [2.20, 4.80], t = 2.60 mm)
    r0, r1, L = 4.40, 3.00, r_horn
    ang = math.asin((r0 - r1) / L)
    p0 = App.Vector(r0 * math.sin(ang),  r0 * math.cos(ang), 2.20)
    p1 = App.Vector(L + r1 * math.sin(ang),  r1 * math.cos(ang), 2.20)
    p2 = App.Vector(L + r1 * math.sin(ang), -r1 * math.cos(ang), 2.20)
    p3 = App.Vector(r0 * math.sin(ang), -r0 * math.cos(ang), 2.20)
    poly = Part.Face(Part.makePolygon([p0, p1, p2, p3, p0])).extrude(App.Vector(0, 0, 2.60))
    tip = Part.makeCylinder(r1, 2.60, App.Vector(L, 0, 2.20), App.Vector(0, 0, 1))

    horn = hub.fuse(poly).fuse(tip).cut(spline_bore).cut(screw_bore)
    for hx, hr in [(12.0, 1.0), (16.0, 1.0), (r_horn, 1.55)]:
        horn = horn.cut(Part.makeCylinder(hr, 5.00, App.Vector(hx, 0, 1.00), App.Vector(0, 0, 1)))
    horn = horn.removeSplitter()

    obj = doc.addObject("Part::Feature", "Servo_MZ996_Horn")
    obj.Label = f"MZ996 25T Heavy-Duty Servo Horn R={r_horn:.0f} mm (COTS)"
    obj.Shape = horn
    doc.recompute()
    doc.saveAs(fcstd_path)
    App.closeDocument(doc_name)
    print(f"✔ Generated MZ996 25T Horn R={r_horn:.0f} mm (Valid={horn.isValid()}) -> {fcstd_path}")


# -----------------------------------------------------------------------------
# 7. MZ996 Included 25T Round Disc Horn (Ø20.0 mm, Z in [0.0, 5.0], 4x M2 @ Ø14 mm)
# -----------------------------------------------------------------------------
def build_mz996_disc():
    doc_name = "servo_mz996_disc"
    try:
        App.closeDocument(doc_name)
    except Exception:
        pass
    doc = App.newDocument(doc_name)
    fcstd_path = f"{cots_dir}/servo_mz996_disc.FCStd"

    # Spline hub (Z in [0.0, 5.0], R=4.6) + Ø20.0 mm round flange plate (Z in [2.6, 5.0])
    hub = Part.makeCylinder(4.60, 5.00, App.Vector(0, 0, 0), App.Vector(0, 0, 1))
    disc = Part.makeCylinder(10.00, 2.40, App.Vector(0, 0, 2.60), App.Vector(0, 0, 1))
    spline_bore = Part.makeCylinder(3.02, 4.10, App.Vector(0, 0, -0.10), App.Vector(0, 0, 1))
    screw_bore = Part.makeCylinder(1.60, 6.00, App.Vector(0, 0, -0.50), App.Vector(0, 0, 1))

    solid = hub.fuse(disc).cut(spline_bore).cut(screw_bore)
    for k in range(4):
        a = math.radians(k * 90.0 + 45.0)
        hb = Part.makeCylinder(1.05, 4.00, App.Vector(7.0 * math.cos(a), 7.0 * math.sin(a), 2.0), App.Vector(0, 0, 1))
        solid = solid.cut(hb)
    solid = solid.removeSplitter()

    obj = doc.addObject("Part::Feature", "Servo_MZ996_Disc")
    obj.Label = "MZ996 25T Round Disc Horn Ø20 mm (COTS)"
    obj.Shape = solid
    doc.recompute()
    doc.saveAs(fcstd_path)
    App.closeDocument(doc_name)
    print(f"✔ Generated MZ996 25T Round Disc Ø20 mm (Valid={solid.isValid()}) -> {fcstd_path}")


# -----------------------------------------------------------------------------
# 8. Heavy-Duty M3 Metal Uniball Pushrod (L = 42.00 mm, Ø5.5 mm sleeve, Ø9 mm eyes)
#    Ball centers at (0, 0, 0) and (L_ROD, 0, 0); eye axis along Y (width Y in [-3.0, +3.0])
# -----------------------------------------------------------------------------
def build_pushrod_m3_heavy_duty(l_rod=42.00):
    doc_name = "pushrod_m3_heavy_duty"
    try:
        App.closeDocument(doc_name)
    except Exception:
        pass
    doc = App.newDocument(doc_name)
    fcstd_path = f"{cots_dir}/pushrod_m3_heavy_duty.FCStd"

    # Central reinforced Ø5.5 mm stainless/aluminum sleeve + M3 exposed adjustment collars
    sleeve = Part.makeCylinder(2.75, l_rod - 24.0, App.Vector(12.0, 0, 0), App.Vector(1, 0, 0))
    rod_core = Part.makeCylinder(1.50, l_rod - 14.0, App.Vector(7.0, 0, 0), App.Vector(1, 0, 0))

    solids = [sleeve, rod_core]
    for cx, dir_x in [(0.0, +1.0), (l_rod, -1.0)]:
        # Heavy-Duty M3 Uniball Rod-End housing (OD Ø9.0 mm, thickness 4.5 mm, swivel ball width 6.0 mm)
        eye_outer = Part.makeCylinder(4.50, 4.40, App.Vector(cx, -2.20, 0), App.Vector(0, 1, 0))
        shank = Part.makeCylinder(2.90, 6.50, App.Vector(cx + dir_x * 3.80, 0, 0), App.Vector(dir_x, 0, 0))
        # Steel swivel ball (Ø6.8 mm sphere clipped to Y in [-3.00, +3.00] -> 6.00 mm standard M3 rod-end ball width!)
        ball = Part.makeSphere(3.40, App.Vector(cx, 0, 0))
        ball_clip = Part.makeBox(10.0, 6.00, 10.0, App.Vector(cx - 5.0, -3.00, -5.0))
        ball = ball.common(ball_clip)
        bore = Part.makeCylinder(1.53, 8.00, App.Vector(cx, -4.00, 0), App.Vector(0, 1, 0))
        solids.append(eye_outer.fuse(shank).fuse(ball).cut(bore))

    pushrod = solids[0]
    for s in solids[1:]:
        pushrod = pushrod.fuse(s)
    pushrod = pushrod.removeSplitter()

    obj = doc.addObject("Part::Feature", "Pushrod_M3_Heavy_Duty")
    obj.Label = f"Heavy-Duty M3 Uniball Pushrod L={l_rod:.2f} mm (COTS)"
    obj.Shape = pushrod
    doc.recompute()
    doc.saveAs(fcstd_path)
    App.closeDocument(doc_name)
    print(f"✔ Generated Heavy-Duty M3 Pushrod L={l_rod:.2f} mm (Valid={pushrod.isValid()}) -> {fcstd_path}")


# -----------------------------------------------------------------------------
# 9. US-100 / HC-SR04P 3.3V Ultrasonic Distance Sensor (45.0 x 20.0 x 15.0 mm)
#    Local frame:
#      - PCB centered in X/Y: X in [-22.5, +22.5], Y in [-10.0, +10.0], Z in [0.0, 1.6]
#      - Twin Ø16.0 x 12.0 mm aluminum transducers at X = ±13.0, Y = 0.0, Z in [1.6, 13.6]
#      - 4x Ø1.8 mm corner mounting holes at X = ±20.5, Y = ±8.0
#      - Rear 4-pin header protruding on -Z (Z in [-3.0, 0.0], Y = -7.5)
# -----------------------------------------------------------------------------
def build_ultrasonic_us100():
    doc_name = "ultrasonic_us100"
    try:
        App.closeDocument(doc_name)
    except Exception:
        pass
    doc = App.newDocument(doc_name)
    fcstd_path = f"{cots_dir}/ultrasonic_us100.FCStd"

    pcb = Part.makeBox(45.0, 20.0, 1.6, App.Vector(-22.5, -10.0, 0.0))
    for hx in (-20.5, +20.5):
        for hy in (-8.0, +8.0):
            pcb = pcb.cut(Part.makeCylinder(0.90, 3.0, App.Vector(hx, hy, -0.5), App.Vector(0, 0, 1)))
    pcb = pcb.removeSplitter()

    # Twin Ø16.0 x 11.7 mm brushed aluminum ultrasonic transducer cans + dark metallic acoustic mesh faces
    tx_l = Part.makeCylinder(8.00, 11.7, App.Vector(-13.0, 0.0, 1.6), App.Vector(0, 0, 1))
    tx_r = Part.makeCylinder(8.00, 11.7, App.Vector(+13.0, 0.0, 1.6), App.Vector(0, 0, 1))
    transducers = Part.makeCompound([tx_l, tx_r])

    mesh_l = Part.makeCylinder(6.60, 0.30, App.Vector(-13.0, 0.0, 13.3), App.Vector(0, 0, 1))
    mesh_r = Part.makeCylinder(6.60, 0.30, App.Vector(+13.0, 0.0, 13.3), App.Vector(0, 0, 1))
    meshes = Part.makeCompound([mesh_l, mesh_r])

    # Central silver crystal oscillator can (between transducers)
    xtal = Part.makeBox(10.0, 4.0, 3.5, App.Vector(-5.0, 4.5, 1.6))
    # Rear 4-pin header block on -Z face
    hdr = Part.makeBox(10.5, 2.6, 3.0, App.Vector(-5.25, -9.2, -3.0))

    part = doc.addObject("App::Part", "Ultrasonic_US100")
    part.Label = "US-100 / HC-SR04P 3.3V Ultrasonic Distance Sensor (COTS)"
    _hide_origin(part)
    _add_colored_feat(doc, part, "US100_PCB", "US-100 FR4 PCB (Blue)", pcb, (0.06, 0.38, 0.78))
    _add_colored_feat(doc, part, "US100_Transducers", "Twin Ø16 mm Aluminum Transducers (Silver)", transducers, (0.82, 0.84, 0.87))
    _add_colored_feat(doc, part, "US100_Mesh", "Acoustic Transducer Grilles (Dark Steel)", meshes, (0.24, 0.26, 0.30))
    _add_colored_feat(doc, part, "US100_Crystal", "Metal Crystal Oscillator Can (Silver)", xtal, (0.84, 0.86, 0.88))
    _add_colored_feat(doc, part, "US100_Header", "Rear 4-Pin Header Shroud (Black)", hdr, (0.10, 0.10, 0.12))

    doc.recompute()
    doc.saveAs(fcstd_path)
    App.closeDocument(doc_name)
    print(f"✔ Generated US-100 Ultrasonic Sensor -> {fcstd_path}")


if __name__ in ("__main__", "generate_head_cots"):
    build_mg90s()
    build_rpi_camera_v3()
    build_mg90s_horn()
    build_pushrod_m2_ball_link()
    build_mz996()
    build_mz996_horn(r_horn=20.0)
    build_mz996_disc()
    build_pushrod_m3_heavy_duty(l_rod=42.00)
    build_ultrasonic_us100()
    if __name__ == "__main__":
        sys.exit(0)
