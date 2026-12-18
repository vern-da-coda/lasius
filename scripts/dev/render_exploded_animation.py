#!/usr/bin/env python3
"""
Automated Exploded-View Animation Pipeline (FreeCAD -> Blender 5.3 EEVEE -> MP4 + WebM).

Generates an editable, keyframed Blender (.blend) exploded-view scene with Stealth-Tech PBR
materials and renders either 3 fast preview keyframes (--preview) or a full seamless-loop
animation encoded to H.264 MP4 and VP9 WebM via ffmpeg.

Usage:
    python3 scripts/dev/render_exploded_animation.py --assembly chassis --preview
    python3 scripts/dev/render_exploded_animation.py --assembly chassis --resolution 1920x1080
    python3 scripts/dev/render_exploded_animation.py --assembly chassis --skip-freecad
"""

import argparse
import os
import shutil
import subprocess
import sys

REPO_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "../.."))
EXPORT_DIR = os.path.join(REPO_ROOT, "hardware/mechanics/export/blender")
BLENDER_BIN = "/snap/bin/blender"
FREECAD_BIN = "/snap/bin/freecad.cmd"

ASSEMBLIES = {
    "chassis": {
        "fc_model": os.path.join(
            REPO_ROOT,
            "hardware/mechanics/models/custom/v2/subassemblies/chassis_assembly.FCStd",
        ),
        "root_name": "Chassis_Assembly",
        "stem": "chassis_exploded",
    },
    "body": {
        "fc_model": os.path.join(
            REPO_ROOT,
            "hardware/mechanics/models/custom/v2/body_assembly.FCStd",
        ),
        "root_name": "Body_Assembly_v2",
        "stem": "body_exploded",
    },
}


# =============================================================================
# Step 1: FreeCAD Headless Tessellation -> Multi-Object OBJ + MTL
# =============================================================================
def run_freecad_export(fc_model: str, root_name: str, obj_file: str, mtl_file: str) -> None:
    os.makedirs(os.path.dirname(obj_file), exist_ok=True)
    fc_script = f"""
import os
import sys
import FreeCAD as App
import MeshPart

fc_model = {fc_model!r}
root_name = {root_name!r}
obj_file = {obj_file!r}
mtl_file = {mtl_file!r}

doc = App.openDocument(fc_model)

def determine_material(full_name):
    leaf = full_name.split("__")[-1].lower()
    n = full_name.lower()

    if "canopy" in leaf and "magnet" not in leaf and "screw" not in leaf and "insert" not in leaf:
        return "mat_canopy_smoke"
    if "body_bottom" in leaf or "body_top" in leaf or "carbon" in leaf:
        return "mat_carbon_plate"
    if "oled_zone_yellow" in leaf:
        return "mat_oled_yellow"
    if "oled_zone_blue" in leaf:
        return "mat_oled_blue"
    if "oled_glass" in leaf:
        return "mat_oled_glass"
    if "led_status_5v_green" in leaf or ("led" in leaf and "green" in leaf):
        return "mat_led_green"
    if "led_status_6v_red" in leaf or ("led" in leaf and "red" in leaf):
        return "mat_led_red"
    if "fuse" in leaf:
        return "mat_fuse_amber"
    if "magnet" in leaf:
        return "mat_magnet_nickel"
    if "insert" in leaf or "ruthex" in leaf or "pins" in leaf or "solder_pins" in leaf:
        return "mat_hardware_brass"
    if "horn" in leaf and "screw" not in leaf and "m2" not in leaf:
        return "mat_servo_horn_alu"
    if any(k in leaf for k in ("bearing", "washer", "screw", "nut", "spacer", "standoff", "pin", "dowel", "spring", "m2_", "m3_", "m4_", "horn_m2")):
        return "mat_hardware_steel"
    if "shoe" in leaf:
        return "mat_tpu_black"
    if "servo" in leaf or "microswitch" in leaf:
        return "mat_servo_matte"
    if "tca9548" in n and "pcb" in leaf:
        return "mat_pcb_purple"
    if "rpi4_pcb" in leaf:
        return "mat_pcb_green"
    if any(k in n for k in ("pca9685", "bno085", "oled_pcb", "ads1115")) and ("pcb" in leaf or leaf == "ads1115_board"):
        return "mat_pcb_blue"
    if "carrier_pcb" in leaf or "vl53l5cx_pcb" in leaf:
        return "mat_pcb_dark"
    if any(k in leaf for k in ("components", "ic", "collar", "socket_body", "header_body", "optical_package", "switch", "button", "ubec")):
        return "mat_electronics_dark"
    if "battery" in leaf or "lipo" in leaf:
        return "mat_battery_lipo"
    if any(k in leaf for k in ("core_upper", "core_lower", "coxa", "femur_body", "femur_cover", "tibia_body")):
        return "mat_petg_titan_grey"
    if any(k in leaf for k in ("belly", "hatch", "rpi_mount", "tibia_cover", "tarsus", "cover")):
        return "mat_petg_matte_black"
    return "mat_petg_titan_grey"

def get_leaves(obj, parent_plc=None, prefix=""):
    if parent_plc is None:
        parent_plc = App.Placement()
    curr_plc = parent_plc.multiply(getattr(obj, "Placement", App.Placement()))
    out = []
    if obj.isDerivedFrom("App::Link"):
        linked = obj.LinkedObject
        if linked:
            if hasattr(linked, "Group") and len(linked.Group) > 0:
                for c in linked.Group:
                    out.extend(get_leaves(c, curr_plc, f"{{prefix}}{{obj.Name}}__"))
            elif hasattr(linked, "Shape") and not linked.Shape.isNull():
                sh = linked.Shape.copy()
                sv = getattr(obj, "ScaleVector", App.Vector(1.0, 1.0, 1.0))
                if abs(sv.x - 1.0) > 1e-6 or abs(sv.y - 1.0) > 1e-6 or abs(sv.z - 1.0) > 1e-6:
                    mat = App.Matrix()
                    mat.A11, mat.A22, mat.A33 = sv.x, sv.y, sv.z
                    sh = sh.transformGeometry(mat)
                out.append((f"{{prefix}}{{obj.Name}}", sh, curr_plc))
    elif hasattr(obj, "Group") and len(obj.Group) > 0:
        for c in obj.Group:
            out.extend(get_leaves(c, curr_plc, f"{{prefix}}{{obj.Name}}__"))
    elif hasattr(obj, "Shape") and not obj.Shape.isNull():
        out.append((f"{{prefix}}{{obj.Name}}", obj.Shape.copy(), curr_plc))
    return out

root = doc.getObject(root_name)
leaves = []
if root and hasattr(root, "Group"):
    for c in root.Group:
        leaves.extend(get_leaves(c))
else:
    for o in doc.Objects:
        leaves.extend(get_leaves(o))

print(f"Tessellating {{len(leaves)}} leaf parts from {{fc_model}}...")

mat_defs = [
    ("mat_carbon_plate",     "0.14 0.145 0.16", 1.0),
    ("mat_canopy_smoke",     "0.32 0.36 0.41",  0.42),
    ("mat_petg_matte_black", "0.12 0.125 0.135", 1.0),
    ("mat_petg_titan_grey",  "0.36 0.39 0.43",  1.0),
    ("mat_tpu_black",        "0.08 0.08 0.09",  1.0),
    ("mat_servo_matte",      "0.11 0.12 0.13",  1.0),
    ("mat_servo_horn_alu",   "0.70 0.73 0.77",  1.0),
    ("mat_hardware_steel",   "0.75 0.78 0.82",  1.0),
    ("mat_hardware_brass",   "0.80 0.60 0.22",  1.0),
    ("mat_magnet_nickel",    "0.84 0.86 0.90",  1.0),
    ("mat_pcb_green",        "0.05 0.35 0.12",  1.0),
    ("mat_pcb_blue",         "0.04 0.18 0.55",  1.0),
    ("mat_pcb_purple",       "0.30 0.08 0.48",  1.0),
    ("mat_pcb_dark",         "0.08 0.09 0.11",  1.0),
    ("mat_electronics_dark", "0.10 0.11 0.12",  1.0),
    ("mat_battery_lipo",     "0.12 0.14 0.18",  1.0),
    ("mat_oled_glass",       "0.03 0.03 0.04",  1.0),
    ("mat_oled_yellow",      "1.00 0.78 0.10",  1.0),
    ("mat_oled_blue",        "0.15 0.72 1.00",  1.0),
    ("mat_led_green",        "0.10 0.95 0.30",  1.0),
    ("mat_led_red",          "0.95 0.15 0.12",  1.0),
    ("mat_fuse_amber",       "0.92 0.48 0.06",  1.0),
]
with open(mtl_file, "w", encoding="utf-8") as fm:
    for mname, kd, dval in mat_defs:
        fm.write(f"newmtl {{mname}}\\nKd {{kd}}\\nd {{dval}}\\n\\n")

v_offset = 1
total_tris = 0
with open(obj_file, "w", encoding="utf-8") as fo:
    fo.write(f"mtllib {{os.path.basename(mtl_file)}}\\n")
    for name, shape, plc in leaves:
        try:
            s = shape.copy()
            s.Placement = plc.multiply(s.Placement)
            mesh = MeshPart.meshFromShape(s, LinearDeflection=0.06, AngularDeflection=0.30)
            if mesh.CountPoints == 0 or mesh.CountFacets == 0:
                continue
            mat_name = determine_material(name)
            fo.write(f"o {{name}}\\nusemtl {{mat_name}}\\n")
            pts = mesh.Points
            for pt in pts:
                fo.write(f"v {{pt.Vector.x * 0.001:.6f}} {{pt.Vector.y * 0.001:.6f}} {{pt.Vector.z * 0.001:.6f}}\\n")
            for fac in mesh.Facets:
                i1, i2, i3 = fac.PointIndices
                fo.write(f"f {{i1 + v_offset}} {{i2 + v_offset}} {{i3 + v_offset}}\\n")
            v_offset += len(pts)
            total_tris += len(mesh.Facets)
        except Exception as exc:
            print(f"Warning: skipped {{name}}: {{exc}}")

print(f"Exported OBJ: {{obj_file}} ({{total_tris}} triangles, {{v_offset - 1}} vertices)")
sys.stdout.flush()
os._exit(0)
"""
    tmp_fc = os.path.join(EXPORT_DIR, "_tmp_exploded_fc_export.py")
    with open(tmp_fc, "w", encoding="utf-8") as f:
        f.write(fc_script)
    try:
        subprocess.run([FREECAD_BIN, tmp_fc], check=True)
    finally:
        if os.path.exists(tmp_fc):
            os.remove(tmp_fc)


# =============================================================================
# Step 2: Blender 5.3 Stealth-Tech PBR Scene + Keyframed Exploded Animation
# =============================================================================
def run_blender_animation(
    assembly_mode: str,
    obj_file: str,
    blend_out: str,
    frames_dir: str,
    width: int,
    height: int,
    samples: int,
    preview_only: bool,
) -> None:
    os.makedirs(frames_dir, exist_ok=True)
    blender_py = f"""
import bpy
import math
import os
from mathutils import Vector

assembly_mode = {assembly_mode!r}
obj_path = {obj_file!r}
blend_out = {blend_out!r}
frames_dir = {frames_dir!r}
res_x = {width}
res_y = {height}
taa_samples = {samples}
preview_only = {preview_only!r}

bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.wm.obj_import(filepath=obj_path, up_axis="Z", forward_axis="Y")

scene = bpy.context.scene
root_coll = scene.collection

# Render Engine: Blender 5.3 EEVEE (fast & crisp product studio look!)
scene.render.engine = "BLENDER_EEVEE"
scene.eevee.taa_render_samples = taa_samples
if hasattr(scene.eevee, "use_raytracing"):
    scene.eevee.use_raytracing = False
scene.render.resolution_x = res_x
scene.render.resolution_y = res_y
scene.render.resolution_percentage = 100
scene.render.fps = 30
scene.render.image_settings.file_format = "PNG"
scene.render.image_settings.color_mode = "RGB"

scene.view_settings.view_transform = "AgX"
scene.view_settings.look = "AgX - Medium High Contrast"
scene.view_settings.exposure = -0.35

# Smooth shading with sharp-edge preservation
mesh_objs = [o for o in scene.objects if o.type == "MESH"]
for obj in mesh_objs:
    bpy.context.view_layer.objects.active = obj
    obj.select_set(True)
    bpy.ops.object.shade_auto_smooth(angle=math.radians(38.0))
    obj.select_set(False)

# =========================================================================
# Stealth-Tech PBR Material Library
# =========================================================================
def build_carbon_shader(mat):
    mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    texcoord = nt.nodes.new("ShaderNodeTexCoord")
    checker = nt.nodes.new("ShaderNodeTexChecker")
    checker.inputs["Scale"].default_value = 900.0
    checker.inputs["Color1"].default_value = (0.010, 0.011, 0.014, 1.0)
    checker.inputs["Color2"].default_value = (0.028, 0.031, 0.038, 1.0)
    ramp_r = nt.nodes.new("ShaderNodeMapRange")
    ramp_r.inputs["To Min"].default_value = 0.34
    ramp_r.inputs["To Max"].default_value = 0.48
    bsdf.inputs["Metallic"].default_value = 0.18
    bsdf.inputs["Specular IOR Level"].default_value = 0.42
    bsdf.inputs["Coat Weight"].default_value = 0.22
    bsdf.inputs["Coat Roughness"].default_value = 0.28
    nt.links.new(texcoord.outputs["Object"], checker.inputs["Vector"])
    nt.links.new(checker.outputs["Color"], bsdf.inputs["Base Color"])
    nt.links.new(checker.outputs["Fac"], ramp_r.inputs["Value"])
    nt.links.new(ramp_r.outputs["Result"], bsdf.inputs["Roughness"])
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])

def build_titan_cf_shader(mat):
    mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    texcoord = nt.nodes.new("ShaderNodeTexCoord")
    noise = nt.nodes.new("ShaderNodeTexNoise")
    noise.inputs["Scale"].default_value = 1800.0
    noise.inputs["Detail"].default_value = 5.0
    mix = nt.nodes.new("ShaderNodeMix")
    mix.data_type = "RGBA"
    mix.inputs["A"].default_value = (0.042, 0.047, 0.056, 1.0)
    mix.inputs["B"].default_value = (0.066, 0.073, 0.085, 1.0)
    bump = nt.nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.035
    bump.inputs["Distance"].default_value = 0.0004
    bsdf.inputs["Metallic"].default_value = 0.18
    bsdf.inputs["Roughness"].default_value = 0.46
    bsdf.inputs["Specular IOR Level"].default_value = 0.45
    nt.links.new(texcoord.outputs["Object"], noise.inputs["Vector"])
    nt.links.new(noise.outputs["Fac"], mix.inputs["Factor"])
    nt.links.new(mix.outputs["Result"], bsdf.inputs["Base Color"])
    nt.links.new(noise.outputs["Fac"], bump.inputs["Height"])
    nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])

def set_simple_pbr(mat, color, roughness, metallic=0.0, alpha=1.0, transmission=0.0, coat=0.0, spec=0.45, emission=None, emission_strength=0.0):
    mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Base Color"].default_value = (*color, 1.0)
    bsdf.inputs["Roughness"].default_value = roughness
    bsdf.inputs["Metallic"].default_value = metallic
    bsdf.inputs["Alpha"].default_value = alpha
    bsdf.inputs["Specular IOR Level"].default_value = spec
    if "Transmission Weight" in bsdf.inputs:
        bsdf.inputs["Transmission Weight"].default_value = transmission
    if "Coat Weight" in bsdf.inputs:
        bsdf.inputs["Coat Weight"].default_value = coat
        bsdf.inputs["Coat Roughness"].default_value = 0.14
    if emission is not None and "Emission Color" in bsdf.inputs:
        bsdf.inputs["Emission Color"].default_value = (*emission, 1.0)
        bsdf.inputs["Emission Strength"].default_value = emission_strength
    if alpha < 0.99 and hasattr(mat, "surface_render_method"):
        mat.surface_render_method = "BLENDED"
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])

for mat in bpy.data.materials:
    mn = mat.name.lower()
    if "carbon" in mn:
        build_carbon_shader(mat)
    elif "titan_grey" in mn:
        build_titan_cf_shader(mat)
    elif "matte_black" in mn:
        set_simple_pbr(mat, (0.015, 0.017, 0.021), roughness=0.58, metallic=0.04, spec=0.32)
    elif "canopy_smoke" in mn:
        set_simple_pbr(mat, (0.04, 0.06, 0.09), roughness=0.16, metallic=0.0, alpha=0.38, transmission=0.40, coat=0.38, spec=0.48)
    elif "tpu_black" in mn:
        set_simple_pbr(mat, (0.010, 0.011, 0.013), roughness=0.76, metallic=0.0, spec=0.22)
    elif "servo_matte" in mn:
        set_simple_pbr(mat, (0.018, 0.020, 0.024), roughness=0.48, metallic=0.05, spec=0.38)
    elif "servo_horn_alu" in mn:
        set_simple_pbr(mat, (0.64, 0.67, 0.72), roughness=0.22, metallic=0.92, spec=0.60)
    elif "hardware_steel" in mn:
        set_simple_pbr(mat, (0.72, 0.75, 0.80), roughness=0.22, metallic=0.94, spec=0.60)
    elif "magnet_nickel" in mn:
        set_simple_pbr(mat, (0.80, 0.82, 0.86), roughness=0.16, metallic=0.96, spec=0.68)
    elif "hardware_brass" in mn:
        set_simple_pbr(mat, (0.82, 0.56, 0.14), roughness=0.25, metallic=0.94, spec=0.60)
    elif "pcb_green" in mn:
        set_simple_pbr(mat, (0.018, 0.16, 0.045), roughness=0.34, metallic=0.04, coat=0.25)
    elif "pcb_blue" in mn:
        set_simple_pbr(mat, (0.014, 0.09, 0.38), roughness=0.34, metallic=0.04, coat=0.25)
    elif "pcb_purple" in mn:
        set_simple_pbr(mat, (0.16, 0.035, 0.32), roughness=0.36, metallic=0.04, coat=0.22)
    elif "pcb_dark" in mn or "electronics_dark" in mn:
        set_simple_pbr(mat, (0.022, 0.025, 0.030), roughness=0.44, metallic=0.06, coat=0.15)
    elif "battery_lipo" in mn:
        set_simple_pbr(mat, (0.026, 0.036, 0.058), roughness=0.38, metallic=0.06, coat=0.20)
    elif "oled_glass" in mn:
        set_simple_pbr(mat, (0.008, 0.010, 0.014), roughness=0.08, metallic=0.04, coat=0.70)
    elif "oled_yellow" in mn:
        set_simple_pbr(mat, (1.0, 0.75, 0.08), roughness=0.15, emission=(1.0, 0.75, 0.08), emission_strength=3.6)
    elif "oled_blue" in mn:
        set_simple_pbr(mat, (0.12, 0.72, 1.0), roughness=0.15, emission=(0.12, 0.72, 1.0), emission_strength=3.2)
    elif "led_green" in mn:
        set_simple_pbr(mat, (0.08, 0.95, 0.25), roughness=0.15, emission=(0.08, 0.95, 0.25), emission_strength=3.4)
    elif "led_red" in mn:
        set_simple_pbr(mat, (0.95, 0.12, 0.08), roughness=0.15, emission=(0.95, 0.12, 0.08), emission_strength=3.4)
    elif "fuse_amber" in mn:
        set_simple_pbr(mat, (0.85, 0.36, 0.02), roughness=0.25, coat=0.35)

# =========================================================================
# Hierarchical Explosion Rig: 3D Vector Specs (dx, dy, dz, t_start, t_end)
# =========================================================================
CHASSIS_Z_SCALE = 0.90 if assembly_mode == "body" else 1.00
LAYER_SPEC = {{
    "L12_Canopy":         (0.0, 0.0, +0.136 * CHASSIS_Z_SCALE, 0.00, 0.52),
    "L11_Fuse":           (0.0, 0.0, +0.120 * CHASSIS_Z_SCALE, 0.07, 0.60),
    "L10_TopElectronics": (0.0, 0.0, +0.104 * CHASSIS_Z_SCALE, 0.13, 0.66),
    "L09_RPiMount":       (0.0, 0.0, +0.076 * CHASSIS_Z_SCALE, 0.19, 0.74),
    "L08_CoxaScrews":     (0.0, 0.0, +0.062 * CHASSIS_Z_SCALE, 0.22, 0.78),
    "L07_BodyTop":        (0.0, 0.0, +0.048 * CHASSIS_Z_SCALE, 0.26, 0.82),
    "L06_TCA9548A":       (0.0, 0.0, +0.032 * CHASSIS_Z_SCALE, 0.28, 0.85),
    "L05_MidPCBs":        (0.0, 0.0, +0.018 * CHASSIS_Z_SCALE, 0.30, 0.88),
    "L04_CoreUpper":      (0.0, 0.0,  0.000,                   0.35, 0.95),
    "L03_CoreLower":      (0.0, 0.0, -0.034 * CHASSIS_Z_SCALE, 0.26, 0.82),
    "L02_BatteryLiPo":    (0.0, 0.0, -0.064 * CHASSIS_Z_SCALE, 0.20, 0.76),
    "L01_BodyBottom":     (0.0, 0.0, -0.088 * CHASSIS_Z_SCALE, 0.16, 0.72),
    "L00b_ToF":           (0.0, 0.0, -0.106 * CHASSIS_Z_SCALE, 0.12, 0.66),
    "L00a_BellyPan":      (0.0, 0.0, -0.122 * CHASSIS_Z_SCALE, 0.07, 0.60),
    "L00_BatteryHatch":   (0.0, 0.0, -0.144 * CHASSIS_Z_SCALE, 0.00, 0.52),
}}

LEG_ANGLES_DEG = {{
    "Leg_Front_Left":    45.0,
    "Leg_Middle_Left":   90.0,
    "Leg_Rear_Left":    135.0,
    "Leg_Front_Right":  -45.0,
    "Leg_Middle_Right": -90.0,
    "Leg_Rear_Right":  -135.0,
}}

# 2-Stage Per-Leg Segment Explosion: (dr_meters, dz_meters, t_start, t_end)
LEG_STAGES = {{
    "ChassisHW":      (0.036,  0.000, 0.10, 0.56),
    "Coxa":           (0.068,  0.000, 0.14, 0.62),
    "HipHW":          (0.102,  0.000, 0.18, 0.70),
    "FemurBody":      (0.132,  0.000, 0.22, 0.76),
    "ADS1115":        (0.132, +0.034, 0.30, 0.84),
    "FemurCover":     (0.132, +0.066, 0.35, 0.92),
    "KneeHW":         (0.168,  0.000, 0.26, 0.80),
    "TibiaBody":      (0.200,  0.000, 0.30, 0.86),
    "TibiaInternals": (0.218, -0.016, 0.36, 0.92),
    "TibiaCover":     (0.200, +0.044, 0.35, 0.92),
    "Tarsus":         (0.240, -0.028, 0.38, 0.95),
    "TarsusShoe":     (0.266, -0.048, 0.42, 1.00),
}}

if assembly_mode == "body":
    for leg_name, ang_deg in LEG_ANGLES_DEG.items():
        rad_a = math.radians(ang_deg)
        ux, uy = math.cos(rad_a), math.sin(rad_a)
        for st_name, (dr, dz, t0, t1) in LEG_STAGES.items():
            LAYER_SPEC[f"{{leg_name}}__{{st_name}}"] = (ux * dr, uy * dr, dz, t0, t1)

def classify_layer(obj_name):
    n = obj_name.lower()
    # Check 6 legs FIRST so leg Chassis_Bearing/Screw don't match chassis layers!
    if assembly_mode == "body":
        for leg_name in LEG_ANGLES_DEG:
            lk = leg_name.lower()
            if lk in n:
                if "tarsus_shoe" in n:
                    return f"{{leg_name}}__TarsusShoe"
                if "tarsus" in n:
                    return f"{{leg_name}}__Tarsus"
                if "tibia_cover" in n or ("tibia_assembly" in n and "cover_screw" in n):
                    return f"{{leg_name}}__TibiaCover"
                if any(k in n for k in ("microswitch", "compression_spring", "pivot_pin_dowel")):
                    return f"{{leg_name}}__TibiaInternals"
                if "tibia_body" in n or ("tibia_assembly" in n and "cover_insert" in n):
                    return f"{{leg_name}}__TibiaBody"
                if any(k in n for k in ("knee_servo", "knee_horn", "knee_bearing", "knee_washer", "knee_nut", "knee_screw")):
                    return f"{{leg_name}}__KneeHW"
                if "femur_cover" in n or ("femur_assembly" in n and "cover_screw" in n):
                    return f"{{leg_name}}__FemurCover"
                if "ads1115" in n:
                    return f"{{leg_name}}__ADS1115"
                if "femur_body" in n or ("femur_assembly" in n and "cover_insert" in n):
                    return f"{{leg_name}}__FemurBody"
                if any(k in n for k in ("femur_servo", "hip_horn", "femur_bearing", "femur_washer", "femur_nut", "femur_screw")):
                    return f"{{leg_name}}__HipHW"
                if any(k in n for k in ("chassis_bearing", "chassis_washer", "chassis_nut", "chassis_screw")):
                    return f"{{leg_name}}__ChassisHW"
                return f"{{leg_name}}__Coxa"

    if "chassis_canopy" in n or "magnet_canopy" in n:
        return "L12_Canopy"
    if "fuse_mini" in n:
        return "L11_Fuse"
    if any(k in n for k in ("board_rpi4", "ubec_", "bno085", "display_oled", "switch_master", "button_safe", "led_status")):
        return "L10_TopElectronics"
    if "chassis_rpi_mount" in n or "magnet_pillar" in n:
        return "L09_RPiMount"
    if "coxa_horn" in n:
        return "L08_CoxaScrews"
    if "body_top" in n:
        return "L07_BodyTop"
    if "tca9548" in n:
        return "L06_TCA9548A"
    if any(k in n for k in ("pca9685", "sensor_hub")):
        return "L05_MidPCBs"
    if "core_upper" in n or "standoff_m3x50" in n:
        return "L04_CoreUpper"
    if "core_lower" in n:
        return "L03_CoreLower"
    if "battery_lipo" in n:
        return "L02_BatteryLiPo"
    if "body_bottom" in n:
        return "L01_BodyBottom"
    if "vl53l5cx" in n:
        return "L00b_ToF"
    if "belly_pan" in n:
        return "L00a_BellyPan"
    if "battery_hatch" in n:
        return "L00_BatteryHatch"
    return "L04_CoreUpper"

# Compute assembled bounding box center before parenting
bpy.context.view_layer.update()
pts = [o.matrix_world @ Vector(c) for o in mesh_objs for c in o.bound_box]
mn_v = Vector((min(p.x for p in pts), min(p.y for p in pts), min(p.z for p in pts)))
mx_v = Vector((max(p.x for p in pts), max(p.y for p in pts), max(p.z for p in pts)))
ctr = 0.5 * (mn_v + mx_v)

# Create clean Collections & Parent Empties for each layer (fully editable in Blender GUI!)
rig_coll = bpy.data.collections.new("Explode_Rig")
root_coll.children.link(rig_coll)
layer_empties = {{}}
layer_colls = {{}}
for lid in LAYER_SPEC:
    coll_key = lid.split("__")[0] if "__" in lid else lid
    if coll_key not in layer_colls:
        coll = bpy.data.collections.new(coll_key)
        root_coll.children.link(coll)
        layer_colls[coll_key] = coll
    emp = bpy.data.objects.new(f"CTRL_{{lid}}", None)
    emp.empty_display_type = "PLAIN_AXES"
    emp.empty_display_size = 0.02
    emp.location = (0.0, 0.0, 0.0)
    rig_coll.objects.link(emp)
    layer_empties[lid] = emp

for obj in mesh_objs:
    lid = classify_layer(obj.name)
    coll_key = lid.split("__")[0] if "__" in lid else lid
    obj.parent = layer_empties[lid]
    layer_colls[coll_key].objects.link(obj)
    if obj.name in root_coll.objects:
        root_coll.objects.unlink(obj)

# =========================================================================
# Seamless Loop Choreography (120 Frames @ 24 fps = 5.0 s)
#   F1..F10   : Assembled hold (0%)
#   F10..F52  : Staggered smooth explode (0% -> 100%)
#   F52..F78  : Fully exploded hold (100%)
#   F78..F114 : Staggered smooth reassembly (100% -> 0%)
#   F114..F120: Assembled settle (0%) -> Seamless loop back to F1!
# =========================================================================
F_START = 1
F_END = 120
scene.render.fps = 24
scene.frame_start = F_START
scene.frame_end = F_END

def smoothstep(x):
    x = max(0.0, min(1.0, x))
    return x * x * (3.0 - 2.0 * x)

def explode_envelope(frame):
    if frame <= 10:
        return 0.0
    if frame <= 52:
        return (frame - 10.0) / (52.0 - 10.0)
    if frame <= 78:
        return 1.0
    if frame <= 114:
        return 1.0 - (frame - 78.0) / (114.0 - 78.0)
    return 0.0

for lid, (dx_max, dy_max, dz_max, t0, t1) in LAYER_SPEC.items():
    emp = layer_empties[lid]
    if abs(dx_max) + abs(dy_max) + abs(dz_max) < 1e-6:
        continue
    for f in range(F_START, F_END + 1):
        env = explode_envelope(f)
        local_t = (env - t0) / max(1e-6, (t1 - t0))
        s = smoothstep(local_t)
        emp.location = (dx_max * s, dy_max * s, dz_max * s)
        emp.keyframe_insert(data_path="location", frame=f)

# =========================================================================
# Clean Dark-Studio / Product Lighting & Seamless Orbit Camera
# =========================================================================
world = bpy.data.worlds.new("StudioWorld")
scene.world = world
world.use_nodes = True
wn = world.node_tree
wn.nodes.clear()
w_out = wn.nodes.new("ShaderNodeOutputWorld")
w_bg = wn.nodes.new("ShaderNodeBackground")
w_bg.inputs["Color"].default_value = (0.085, 0.100, 0.125, 1.0)
w_bg.inputs["Strength"].default_value = 0.72
wn.links.new(w_bg.outputs["Background"], w_out.inputs["Surface"])

def add_area_light(name, loc, target, energy, size, color=(1.0, 1.0, 1.0)):
    ld = bpy.data.lights.new(name=name, type="AREA")
    ld.energy = energy
    ld.size = size
    ld.color = color
    lo = bpy.data.objects.new(name=name, object_data=ld)
    root_coll.objects.link(lo)
    lo.location = loc
    lo.rotation_euler = (Vector(target) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
    return lo

l_scale = 1.65 if assembly_mode == "body" else 1.0
e_scale = 2.40 if assembly_mode == "body" else 1.0
add_area_light("KeyLight",    (ctr.x + 0.90 * l_scale, ctr.y + 0.35 * l_scale, ctr.z + 0.65 * l_scale), ctr, energy=32.0 * e_scale, size=0.95 * l_scale, color=(1.00, 0.98, 0.95))
add_area_light("FillLight",   (ctr.x - 0.80 * l_scale, ctr.y - 0.55 * l_scale, ctr.z + 0.25 * l_scale), ctr, energy=18.0 * e_scale, size=1.00 * l_scale, color=(0.84, 0.92, 1.00))
add_area_light("RimLight",    (ctr.x - 0.55 * l_scale, ctr.y + 0.85 * l_scale, ctr.z + 0.55 * l_scale), ctr, energy=36.0 * e_scale, size=0.70 * l_scale, color=(0.90, 0.96, 1.00))
add_area_light("BottomFill",  (ctr.x + 0.35 * l_scale, ctr.y - 0.65 * l_scale, ctr.z - 0.60 * l_scale), ctr, energy=16.0 * e_scale, size=0.80 * l_scale, color=(0.88, 0.93, 1.00))

cam_data = bpy.data.cameras.new("MainCamera")
cam_data.lens = 42.0 if assembly_mode == "body" else 45.0
cam_data.clip_start = 0.01
cam_data.clip_end = 25.0
cam_obj = bpy.data.objects.new("MainCamera", cam_data)
root_coll.objects.link(cam_obj)
scene.camera = cam_obj

if assembly_mode == "body":
    base_az = math.radians(-22.0)
    base_el = math.radians(26.0)
    r_closed = 1.16
    r_open = 2.08
    zoom_div = 0.72
    target_pt = Vector((ctr.x, ctr.y, ctr.z - 0.036))
else:
    base_az = math.radians(-50.0)
    base_el = math.radians(19.0)
    r_closed = 0.48
    r_open = 1.12
    zoom_div = 0.58
    target_pt = Vector((ctr.x, ctr.y, ctr.z - 0.002))

for f in range(F_START, F_END + 1):
    phase = 2.0 * math.pi * (f - F_START) / float(F_END - F_START)
    env_raw = explode_envelope(f)
    env_s = smoothstep(env_raw)
    cam_zoom = smoothstep(env_raw / zoom_div)
    az_amp = 16.0 if assembly_mode == "body" else 22.0
    az = base_az + math.radians(az_amp) * math.sin(phase)
    el = base_el + math.radians(2.5) * env_s
    rad = r_closed + (r_open - r_closed) * cam_zoom
    loc = Vector((
        target_pt.x + rad * math.cos(el) * math.cos(az),
        target_pt.y + rad * math.cos(el) * math.sin(az),
        target_pt.z + rad * math.sin(el),
    ))
    cam_obj.location = loc
    cam_obj.rotation_euler = (target_pt - loc).to_track_quat("-Z", "Y").to_euler()
    cam_obj.keyframe_insert(data_path="location", frame=f)
    cam_obj.keyframe_insert(data_path="rotation_euler", frame=f)

# Save clean editable .blend file BEFORE rendering!
bpy.ops.wm.save_as_mainfile(filepath=blend_out)
print(f"✔ Saved editable Blender scene: {{blend_out}}")

if preview_only:
    for f_idx, tag in [(1, "preview_00_assembled"), (32, "preview_50_mid"), (65, "preview_100_exploded")]:
        scene.frame_set(f_idx)
        out_png = os.path.join(frames_dir, f"{{tag}}.png")
        scene.render.filepath = out_png
        bpy.ops.render.render(write_still=True)
        print(f"✔ Rendered preview frame {{f_idx}} -> {{out_png}}")
else:
    scene.render.filepath = os.path.join(frames_dir, "frame_")
    bpy.ops.render.render(animation=True)
    print(f"✔ Rendered full animation ({{F_START}}..{{F_END}}) -> {{frames_dir}}")
"""
    tmp_bl = os.path.join(EXPORT_DIR, "_tmp_exploded_blender.py")
    with open(tmp_bl, "w", encoding="utf-8") as f:
        f.write(blender_py)
    try:
        subprocess.run([BLENDER_BIN, "--background", "--python", tmp_bl], check=True)
    finally:
        if os.path.exists(tmp_bl):
            os.remove(tmp_bl)


# =============================================================================
# Step 3: Encode Seamless-Loop MP4 (H.264) & WebM (VP9) via ffmpeg
# =============================================================================
def encode_videos(frames_dir: str, mp4_out: str, webm_out: str, fps: int = 30) -> None:
    pattern = os.path.join(frames_dir, "frame_%04d.png")
    # High-compatibility web MP4 (H.264 yuv420p + faststart)
    subprocess.run(
        [
            "ffmpeg", "-y", "-framerate", str(fps), "-i", pattern,
            "-c:v", "libx264", "-preset", "slow", "-crf", "18",
            "-pix_fmt", "yuv420p", "-movflags", "+faststart",
            mp4_out,
        ],
        check=True,
    )
    # Compact modern web WebM (VP9)
    subprocess.run(
        [
            "ffmpeg", "-y", "-framerate", str(fps), "-i", pattern,
            "-c:v", "libvpx-vp9", "-crf", "28", "-b:v", "0",
            "-pix_fmt", "yuv420p", "-row-mt", "1",
            webm_out,
        ],
        check=True,
    )
    print(f"✔ Encoded MP4:  {mp4_out} ({os.path.getsize(mp4_out) / 1024:.0f} KB)")
    print(f"✔ Encoded WebM: {webm_out} ({os.path.getsize(webm_out) / 1024:.0f} KB)")


def main() -> None:
    parser = argparse.ArgumentParser(description="Render Lasius Exploded-View Animation in Blender.")
    parser.add_argument("--assembly", choices=sorted(ASSEMBLIES.keys()), default="chassis")
    parser.add_argument("--resolution", default="1280x720", help="WxH, e.g. 1280x720 or 1920x1080")
    parser.add_argument("--samples", type=int, default=16, help="EEVEE TAA render samples")
    parser.add_argument("--preview", action="store_true", help="Render 3 keyframe stills only (0%%, 50%%, 100%%)")
    parser.add_argument("--skip-freecad", action="store_true", help="Reuse cached OBJ/MTL from previous run")
    parser.add_argument("--keep-frames", action="store_true", help="Keep individual PNG frames after encoding")
    args = parser.parse_args()

    width, height = (int(x) for x in args.resolution.lower().split("x"))
    cfg = ASSEMBLIES[args.assembly]
    stem = cfg["stem"]

    obj_file = os.path.join(EXPORT_DIR, f"{stem}.obj")
    mtl_file = os.path.join(EXPORT_DIR, f"{stem}.mtl")
    blend_out = os.path.join(EXPORT_DIR, f"{stem}.blend")
    work_dir = os.path.join(EXPORT_DIR, stem)
    frames_dir = os.path.join(work_dir, "frames")
    mp4_out = os.path.join(work_dir, f"{stem}.mp4")
    webm_out = os.path.join(work_dir, f"{stem}.webm")

    if not args.skip_freecad or not os.path.exists(obj_file):
        print(f"=== Step 1: Extracting {args.assembly} assembly meshes via FreeCAD ===")
        run_freecad_export(cfg["fc_model"], cfg["root_name"], obj_file, mtl_file)

    print(f"=== Step 2: Building & rendering Blender scene ({width}x{height}, preview={args.preview}) ===")
    if not args.preview and os.path.exists(frames_dir):
        shutil.rmtree(frames_dir)
    run_blender_animation(args.assembly, obj_file, blend_out, frames_dir, width, height, args.samples, args.preview)

    if not args.preview:
        print("=== Step 3: Encoding MP4 + WebM via ffmpeg ===")
        encode_videos(frames_dir, mp4_out, webm_out, fps=24)
        if not args.keep_frames:
            shutil.rmtree(frames_dir)

    print("\n=== DONE ===")


if __name__ == "__main__":
    main()
