#!/usr/bin/env python3
"""
Generate Lasius Slim Monolithic Femur Service Cover & Canopy v2.1
(hardware/mechanics/models/custom/v2/parts/femur/femur_cover.FCStd)
===================================================================
Matched 1:1 to the slimmed 28.60 mm central ADS1115 capsule of Femur v2.1:
- Single monolithic translucent Eisblau 55% canopy component fusing cover & dome.
- Convex draped silhouette from flange base (Z = 8.05 mm) to apex (Z = 19.60 mm),
  leaving > 17.5 mm internal clearance above the ADS1115 PCB (Z = -3.20 mm top).
- 3x 45-degree bionic chevron convection louvers along the dorsal spine.
- Integrated Option C hold-down sleeves descending to Z = -3.05 mm to clamp the
  ADS1115 PCB cleanly onto the Femur_Body centering pins.
- Downward dust-sealing / alignment lip ring engaging the 32 x 23 mm chamber.
- 4x DIN 7991 M2 countersunk screw holes at (31.8 / 68.2, Y_mid ± 10.6 mm).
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

# Femur v2.1 reference parameters
Y_mid = 2.50
lid_z_floor = 8.00
cover_z_base = lid_z_floor + 0.05  # 8.05 mm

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


def make_chevron_slot(cx, cy, arm_len, width, angle_deg=45.0, z_min=14.5, z_max=22.0):
    rad = math.radians(angle_deg)
    dx = arm_len * math.cos(rad)
    dy = arm_len * math.sin(rad)
    p_apex = App.Vector(cx, cy, z_min)
    p_top = App.Vector(cx - dx, cy + dy, z_min)
    p_bot = App.Vector(cx - dx, cy - dy, z_min)

    def make_pill(p1, p2, r):
        v = (p2 - p1).normalize()
        n = App.Vector(-v.y, v.x, 0.0) * r
        c1 = Part.makeCylinder(r, z_max - z_min, p1)
        c2 = Part.makeCylinder(r, z_max - z_min, p2)
        pts = [p1 + n, p2 + n, p2 - n, p1 - n, p1 + n]
        box = Part.Face(Part.makePolygon(pts)).extrude(App.Vector(0, 0, z_max - z_min))
        return box.fuse(c1).fuse(c2)

    r = 0.5 * width
    return make_pill(p_apex, p_top, r).fuse(make_pill(p_apex, p_bot, r))


def build_femur_cover():
    # 1. Monolithic Draped Convex Outer Shell (Z = 8.05 .. 19.60 mm)
    w_out = [
        make_filleted_wire(29.35, 70.65, Y_mid - 13.45, Y_mid + 13.45, 3.50, cover_z_base),
        make_filleted_wire(30.40, 69.60, Y_mid - 12.60, Y_mid + 12.60, 3.40, 10.00),
        make_filleted_wire(33.20, 66.80, Y_mid - 10.60, Y_mid + 10.60, 3.00, 12.80),
        make_filleted_wire(37.20, 62.80, Y_mid - 8.20,  Y_mid + 8.20,  2.60, 15.60),
        make_filleted_wire(42.00, 58.00, Y_mid - 5.50,  Y_mid + 5.50,  2.20, 18.00),
        make_filleted_wire(46.00, 54.00, Y_mid - 3.60,  Y_mid + 3.60,  1.80, 19.60),
    ]
    cover_solid = Part.makeLoft(w_out, True)

    # 2. Downward Sealing / Alignment Lip Ring
    lip_outer = make_rounded_rect_z(34.20, 65.80, Y_mid - 11.30, Y_mid + 11.30, 3.00, lid_z_floor - 1.40, cover_z_base + 0.10)
    lip_inner = make_rounded_rect_z(35.80, 64.20, Y_mid - 9.70,  Y_mid + 9.70,  1.80, lid_z_floor - 1.50, cover_z_base + 0.20)
    cover_solid = cover_solid.fuse(lip_outer.cut(lip_inner))

    # 3. Inner Hollow Cavity (> 17.5 mm clearance above ADS1115 PCB)
    w_in = [
        make_filleted_wire(34.80, 65.20, Y_mid - 9.20, Y_mid + 9.20, 2.20, cover_z_base - 0.20),
        make_filleted_wire(36.00, 64.00, Y_mid - 8.40, Y_mid + 8.40, 2.00, 11.20),
        make_filleted_wire(38.40, 61.60, Y_mid - 7.00, Y_mid + 7.00, 1.80, 14.50),
        make_filleted_wire(41.80, 58.20, Y_mid - 4.80, Y_mid + 4.80, 1.50, 17.00),
        make_filleted_wire(44.80, 55.20, Y_mid - 3.00, Y_mid + 3.00, 1.20, 18.10),
    ]
    cover_solid = cover_solid.cut(Part.makeLoft(w_in, True))

    # 4. Option C Hold-Down Sleeves Descending onto ADS1115 PCB
    for px_pin, py_pin in pin_coords:
        hd_outer = Part.makeCylinder(2.10, 14.55, App.Vector(px_pin, py_pin, -3.05))
        hd_rib = Part.makeBox(2.40, 4.60, 4.50, App.Vector(px_pin - 1.20, py_pin, 7.00))
        hd_pin_clear = Part.makeCylinder(1.30, 4.00, App.Vector(px_pin, py_pin, -3.50))
        cover_solid = cover_solid.fuse(hd_outer).fuse(hd_rib).cut(hd_pin_clear)

    # 5. 4x M2 Countersunk Fastening Holes (DIN 7991 M2x6 seated at Z = 10.43 mm)
    for sx, sy in screw_coords:
        sh_through = Part.makeCylinder(1.10, 15.0, App.Vector(sx, sy, cover_z_base - 2.0))
        sh_csink = Part.makeCone(1.10, 2.10, 1.0, App.Vector(sx, sy, cover_z_base + 1.40))
        sh_head = Part.makeCylinder(2.10, 15.0, App.Vector(sx, sy, cover_z_base + 2.40))
        cover_solid = cover_solid.cut(sh_through).cut(sh_csink).cut(sh_head)

    # 6. 3x 45-Degree Chevron Convection Louvers along Spine
    for dx_slot in (-5.5, 0.0, 5.5):
        cover_solid = cover_solid.cut(make_chevron_slot(50.0 + dx_slot, Y_mid, 4.0, 1.6, 45.0, 14.5, 22.0))

    cover_solid = cover_solid.removeSplitter()
    assert cover_solid.isValid() and len(cover_solid.Solids) == 1, "Femur_Cover solid invalid!"
    return cover_solid


_is_main = (__name__ in ("__main__", "generate_femur_cover")) or (
    len(sys.argv) > 1 and os.path.basename(sys.argv[1]) == os.path.basename(__file__)
)
if _is_main and not getattr(sys, "_generate_femur_cover_ran", False):
    sys._generate_femur_cover_ran = True
    print("--- Generating Lasius Slim Monolithic Femur Service Cover v2.1 (femur_cover.FCStd) ---")

    os.makedirs(models_dir, exist_ok=True)
    if DO_EXPORT:
        os.makedirs(export_step_dir, exist_ok=True)
        os.makedirs(export_stl_dir, exist_ok=True)

    femur_cover = build_femur_cover()
    mass_g = (femur_cover.Volume / 1000.0) * 1.27
    print(f"Monolithic Femur_Cover Valid: {femur_cover.isValid()}, Volume: {femur_cover.Volume:.1f} mm^3 ({mass_g:.2f} g PETG solid), BB: {femur_cover.BoundBox}")

    fallback_gui_xml = None
    if os.path.exists(fcstd_cover_path):
        try:
            with zipfile.ZipFile(fcstd_cover_path, "r") as zin:
                if "GuiDocument.xml" in zin.namelist():
                    fallback_gui_xml = zin.read("GuiDocument.xml")
        except Exception:
            pass

    try:
        App.closeDocument("femur_cover")
    except Exception:
        pass

    doc = App.newDocument("femur_cover")
    obj_cover = doc.addObject("Part::Feature", "Femur_Cover")
    obj_cover.Label = "Femur ADC Chamber Service Cover & Canopy v2.1 (Monolithic Transluzent Eisblau 55%)"
    obj_cover.Shape = femur_cover

    if hasattr(obj_cover, "ViewObject") and obj_cover.ViewObject is not None:
        obj_cover.ViewObject.Visibility = True
        obj_cover.ViewObject.ShapeColor = (0.85, 0.92, 0.98)
        obj_cover.ViewObject.Transparency = 55

    doc.recompute()
    doc.saveAs(fcstd_cover_path)
    print(f"✔ Saved FreeCAD Model: {fcstd_cover_path}")

    if DO_EXPORT:
        femur_cover.exportStep(step_cover_path)
        femur_cover.exportStl(stl_cover_path)
        print(f"✔ Exported STEP: {step_cover_path}")
        print(f"✔ Exported STL:  {stl_cover_path}")

    App.closeDocument("femur_cover")

    # Patch GuiDocument.xml for full visibility and 55% Plexiglas transparency
    temp_zip = fcstd_cover_path + ".tmp"
    with zipfile.ZipFile(fcstd_cover_path, "r") as zin:
        has_gui = "GuiDocument.xml" in zin.namelist()
        with zipfile.ZipFile(temp_zip, "w", compression=zipfile.ZIP_DEFLATED) as zout:
            for item in zin.infolist():
                data = zin.read(item.filename)
                if item.filename == "GuiDocument.xml":
                    xml_str = data.decode("utf-8")
                    xml_str = xml_str.replace('<Bool value="false"/>', '<Bool value="true"/>')
                    if 'name="Transparency"' not in xml_str:
                        xml_str = xml_str.replace(
                            "</Properties>",
                            '    <Property name="Transparency" type="App::PropertyPercent"><Integer value="55"/></Property>\n'
                            '    <Property name="ShapeColor" type="App::PropertyColor"><PropertyColor value="4042322175"/></Property>\n'
                            "</Properties>",
                        )
                    data = xml_str.encode("utf-8")
                zout.writestr(item, data)
            if not has_gui and fallback_gui_xml:
                xml_str = fallback_gui_xml.decode("utf-8")
                xml_str = xml_str.replace('<Bool value="false"/>', '<Bool value="true"/>')
                if 'name="Transparency"' not in xml_str:
                    xml_str = xml_str.replace(
                        "</Properties>",
                        '    <Property name="Transparency" type="App::PropertyPercent"><Integer value="55"/></Property>\n'
                        '    <Property name="ShapeColor" type="App::PropertyColor"><PropertyColor value="4042322175"/></Property>\n'
                        "</Properties>",
                    )
                zout.writestr("GuiDocument.xml", xml_str.encode("utf-8"))
    os.replace(temp_zip, fcstd_cover_path)

    print("--- Slim Monolithic Femur Cover v2.1 Generated Successfully ---")
