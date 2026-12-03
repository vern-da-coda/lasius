#!/usr/bin/env python3
"""
Automated Walking, Slow 360-Degree Orbit & 4 Mechanical Close-Ups Pipeline for Lasius v2 (25-DoF).
FreeCAD (lasius_assembly.FCStd) -> Blender 5.3 EEVEE -> Seamless Loop MP4 + WebM + 4x 1080p Close-Ups + .blend

Features:
- Real 3-DoF analytical Inverse Kinematics (L1=56.5, L2=100.0, L3=154.39 mm) matching Lasius v2
- Zero-slip Tripod Gait (22 full strides, 72 mm stroke, 28 mm lift) locked to a scrolling dark
  engineering studio floor grid (exact 11.0 major tiles -> 100% seamless loop!)
- Subtle organic body heave/pitch/roll + 2-DoF Head scanning (PIV_X=150.0 mm) + Mandible breathing
- Technical Navy (Canopy/Coxa/Femur/Femur_Cover v2.2/Tarsus/Cardan/Gears) + Anthracite (Tibia/Core)
  + 3K Carbon + authentic multi-color real-world PCBs (RPi4, ADS1115, PCA9685, TCA9548A, VL53L5CX, OLED)
- Cinematic multi-shot showcase edit (660 frames @ 24 fps = 27.5 s):
    * Orbit A (f 1..240, 10.0 s): Slow 20 deg/s camera orbit (-38 deg -> +162 deg)
    * Close-Up 1 (f 241..300, 2.5 s): Bionic claw wave & Femur_Cover v2.2 + royal-blue ADS1115
    * Close-Up 2 (f 301..360, 2.5 s): Head gimbal, dual M3 pushrods & Fin-Ray mandibles
    * Close-Up 3 (f 361..420, 2.5 s): Hip/Knee 45-deg A-truss, servo horns & chassis electronics
    * Close-Up 4 (f 421..480, 2.5 s): Low-angle ground-level Tarsus & Tibia claw stride contact
    * Orbit B (f 481..660, 7.5 s): Slow 21.3 deg/s orbit completion (+162 deg -> +322 deg = -38 deg)
- Also exports 4 standalone Full-HD (1920x1080) mechanical close-up hero PNG stills.

Usage:
    python3 scripts/dev/render_walking_animation.py --skip-freecad --preview
    python3 scripts/dev/render_walking_animation.py --skip-freecad --resolution 1280x720 --samples 10
"""

import argparse
import os
import shutil
import subprocess

REPO_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "../.."))
FC_MODEL = os.path.join(REPO_ROOT, "hardware/mechanics/models/custom/v2/lasius_assembly.FCStd")
EXPORT_DIR = os.path.join(REPO_ROOT, "hardware/mechanics/export/blender")
BLENDER_BIN = "/snap/bin/blender"
FREECAD_BIN = "/snap/bin/freecad.cmd"


# =============================================================================
# Step 1: FreeCAD Headless Fallback Export (for non-GUI runs; GUI export keeps per-face PCB colors)
# =============================================================================
def run_freecad_export(obj_file: str, mtl_file: str) -> None:
    os.makedirs(os.path.dirname(obj_file), exist_ok=True)
    fc_script = f"""
import os
import sys
import FreeCAD as App
import MeshPart

fc_model = {FC_MODEL!r}
obj_file = {obj_file!r}
mtl_file = {mtl_file!r}

doc = App.openDocument(fc_model)

LEG_NAMES = (
    "Leg_Front_Left",
    "Leg_Middle_Left",
    "Leg_Rear_Left",
    "Leg_Front_Right",
    "Leg_Middle_Right",
    "Leg_Rear_Right",
)

def classify_link(full_name):
    n = full_name.lower()
    for leg in LEG_NAMES:
        if leg.lower() in n:
            if any(k in n for k in ("tibia_", "tarsus", "microswitch", "compression_spring", "pivot_pin_dowel", "knee_bearing", "knee_washer", "knee_nut", "knee_screw", "knee_horn", "knee_servo")):
                if "knee_servo_horn" in n or "knee_horn" in n:
                    return f"{{leg}}__Femur"
                return f"{{leg}}__Tibia"
            if any(k in n for k in ("femur_", "ads1115", "hip_horn")):
                if "femur_servo_body" in n or "femur_servo_screw" in n:
                    return f"{{leg}}__Coxa"
                return f"{{leg}}__Femur"
            if any(k in n for k in ("chassis_bearing", "chassis_washer", "chassis_nut", "chassis_screw")):
                return "Body_Chassis"
            if "coxa_servo__servo_horn" in n:
                return "Body_Chassis"
            return f"{{leg}}__Coxa"

    if "head_assembly" in n:
        if any(k in n for k in (
            "head_mount", "servo_head_left", "servo_head_right",
            "neck_servo_screw", "cardan_bearing_yaw", "cardan_bolt_yaw", "cardan_nut_yaw"
        )):
            return "Body_Chassis"
        if any(k in n for k in ("servo_horn_left", "neck_horn_center_m3_l", "pushrod_bolt_horn_l", "pushrod_nut_horn_l")):
            return "Neck_Horn_L"
        if any(k in n for k in ("servo_horn_right", "neck_horn_center_m3_r", "pushrod_bolt_horn_r", "pushrod_nut_horn_r")):
            return "Neck_Horn_R"
        if "pushrod_left" in n:
            return "Neck_Pushrod_L"
        if "pushrod_right" in n:
            return "Neck_Pushrod_R"
        if any(k in n for k in ("head_cardan", "cardan_nut_pitch")):
            return "Head_Cardan"
        if any(k in n for k in (
            "mandible_left", "mandible_gear_left", "mandible_fin_lock_m2_l",
            "mandible_servo_disc", "mandible_disc_center", "mandible_disc_screw"
        )):
            return "Head_Mandible_L"
        if any(k in n for k in ("mandible_right", "mandible_gear_right", "mandible_fin_lock_m2_r")):
            return "Head_Mandible_R"
        return "Head_Platform"

    if "gaster_assembly" in n:
        if "tail_mount" in n or "pan_servo" in n:
            return "Body_Chassis"
        return "Gaster_Joint"

    return "Body_Chassis"

def determine_material(full_name):
    leaf = full_name.split("__")[-1].lower()
    n = full_name.lower()

    if "chassis_canopy" in leaf:
        return "mat_petg_navy"
    if "body_bottom" in leaf or "body_top" in leaf or "carbon" in leaf:
        return "mat_carbon_plate"
    if "oled_zone_yellow" in leaf:
        return "mat_oled_yellow"
    if "oled_zone_blue" in leaf:
        return "mat_oled_blue"
    if "oled_glass" in leaf or "display_oled" in leaf:
        return "mat_oled_glass"
    if "led_status_5v_green" in leaf or ("led" in leaf and "green" in leaf):
        return "mat_led_green"
    if "led_status_6v_red" in leaf or ("led" in leaf and "red" in leaf):
        return "mat_led_red"
    if "fuse" in leaf:
        return "mat_fuse_amber"
    if "switch_master" in leaf:
        return "mat_pcb_red"
    if "magnet" in leaf:
        return "mat_magnet_nickel"
    if "insert" in leaf or "ruthex" in leaf or "pins" in leaf or "solder_pins" in leaf:
        return "mat_hardware_brass"
    if "horn" in leaf and "screw" not in leaf and "m2" not in leaf:
        return "mat_servo_horn_alu"
    if any(k in leaf for k in ("bearing", "washer", "screw", "nut", "spacer", "standoff", "pin", "dowel", "spring", "m2_", "m3_", "m4_", "horn_m2", "pushrod", "bolt", "disc")):
        return "mat_hardware_steel"
    if "shoe" in leaf or "mandible_left" in leaf or "mandible_right" in leaf:
        return "mat_tpu_black"
    if "servo" in leaf or "microswitch" in leaf:
        return "mat_servo_matte"
    if "tca9548" in n:
        return "mat_pcb_purple"
    if "rpi4" in n or "rpi_camera" in n or "ubec_3a" in n:
        return "mat_pcb_green"
    if "sensor_hub" in n:
        return "mat_pcb_forest"
    if "vl53l5cx" in n:
        return "mat_pcb_red"
    if any(k in n for k in ("pca9685", "ads1115", "us100")):
        return "mat_pcb_blue"
    if "bno085" in n or "ubec_hobbywing" in n:
        return "mat_electronics_dark"
    if "battery" in leaf or "lipo" in leaf:
        return "mat_battery_gold"
    if any(k in leaf for k in ("coxa", "femur_body", "femur_cover", "tarsus", "head_cardan", "mandible_gear")):
        return "mat_petg_navy"
    if any(k in leaf for k in ("tibia_body", "core_upper", "core_lower", "head_mount", "head_platform", "mandible_base", "mandible_cap", "apod_gaster", "tail_mount", "tail_bracket")):
        return "mat_petg_anthracite"
    if any(k in leaf for k in ("belly", "hatch", "rpi_mount", "tibia_cover", "head_cover", "cover")):
        return "mat_petg_graphite"
    return "mat_petg_anthracite"

def get_leaves(obj, parent_plc=None, prefix="", mirrored=False):
    if parent_plc is None:
        parent_plc = App.Placement()
    curr_plc = parent_plc.multiply(getattr(obj, "Placement", App.Placement()))
    out = []
    if obj.isDerivedFrom("App::Link"):
        linked = obj.LinkedObject
        if linked:
            sv = getattr(obj, "ScaleVector", App.Vector(1.0, 1.0, 1.0))
            child_mir = mirrored ^ ((sv.x * sv.y * sv.z) < 0.0)
            if hasattr(linked, "Group") and len(linked.Group) > 0:
                for c in linked.Group:
                    out.extend(get_leaves(c, curr_plc, f"{{prefix}}{{obj.Name}}__", child_mir))
            elif hasattr(linked, "Shape") and not linked.Shape.isNull():
                sh = linked.Shape.copy()
                if abs(sv.x - 1.0) > 1e-6 or abs(sv.y - 1.0) > 1e-6 or abs(sv.z - 1.0) > 1e-6:
                    mat = App.Matrix()
                    mat.A11, mat.A22, mat.A33 = sv.x, sv.y, sv.z
                    sh = sh.transformGeometry(mat)
                out.append((f"{{prefix}}{{obj.Name}}", sh, curr_plc, child_mir))
    elif hasattr(obj, "Group") and len(obj.Group) > 0:
        for c in obj.Group:
            out.extend(get_leaves(c, curr_plc, f"{{prefix}}{{obj.Name}}__", mirrored))
    elif hasattr(obj, "Shape") and not obj.Shape.isNull():
        out.append((f"{{prefix}}{{obj.Name}}", obj.Shape.copy(), curr_plc, mirrored))
    return out

root = doc.getObject("Lasius_Assembly_v2")
leaves = []
for c in root.Group:
    leaves.extend(get_leaves(c))

buckets = {{}}
for name, shape, plc, mirrored in leaves:
    ln = name.lower()
    if "chassis_canopy" in ln or "head_cover" in ln or "head_assembly__cover_fasteners__cover_screw_m2_" in ln:
        continue
    buckets.setdefault(classify_link(name), {{}}).setdefault(determine_material(name), []).append((name, shape, plc, mirrored))

mat_defs = [
    ("mat_carbon_plate",     "0.14 0.145 0.16", 1.0),
    ("mat_petg_navy",        "0.18 0.22 0.28",  1.0),
    ("mat_petg_anthracite",  "0.21 0.22 0.25",  1.0),
    ("mat_petg_graphite",    "0.14 0.145 0.17", 1.0),
    ("mat_tpu_black",        "0.09 0.10 0.11",  1.0),
    ("mat_servo_matte",      "0.11 0.12 0.13",  1.0),
    ("mat_servo_horn_alu",   "0.72 0.74 0.78",  1.0),
    ("mat_hardware_steel",   "0.78 0.80 0.84",  1.0),
    ("mat_hardware_brass",   "0.85 0.68 0.20",  1.0),
    ("mat_magnet_nickel",    "0.84 0.86 0.90",  1.0),
    ("mat_connector_cream",  "0.92 0.90 0.84",  1.0),
    ("mat_pcb_green",        "0.06 0.44 0.18",  1.0),
    ("mat_pcb_green_bright", "0.10 0.62 0.26",  1.0),
    ("mat_pcb_forest",       "0.04 0.34 0.22",  1.0),
    ("mat_pcb_blue",         "0.06 0.38 0.86",  1.0),
    ("mat_pcb_red",          "0.76 0.10 0.12",  1.0),
    ("mat_pcb_purple",       "0.42 0.14 0.68",  1.0),
    ("mat_pcb_dark",         "0.08 0.09 0.11",  1.0),
    ("mat_lens_indigo",      "0.06 0.10 0.28",  1.0),
    ("mat_electronics_dark", "0.10 0.11 0.12",  1.0),
    ("mat_battery_gold",     "0.88 0.66 0.10",  1.0),
    ("mat_oled_glass",       "0.03 0.03 0.04",  1.0),
    ("mat_oled_yellow",      "1.00 0.80 0.10",  1.0),
    ("mat_oled_blue",        "0.12 0.76 1.00",  1.0),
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
    for link_id in sorted(buckets.keys()):
        fo.write(f"o {{link_id}}\\n")
        for mat_id, items in sorted(buckets[link_id].items()):
            fo.write(f"usemtl {{mat_id}}\\n")
            for name, shape, plc, mirrored in items:
                try:
                    s = shape.copy()
                    s.Placement = plc.multiply(s.Placement)
                    mesh = MeshPart.meshFromShape(s, LinearDeflection=0.10, AngularDeflection=0.35)
                    if mesh.CountPoints == 0 or mesh.CountFacets == 0:
                        continue
                    pts = mesh.Points
                    for pt in pts:
                        fo.write(f"v {{pt.Vector.x * 0.001:.6f}} {{pt.Vector.y * 0.001:.6f}} {{pt.Vector.z * 0.001:.6f}}\\n")
                    for fac in mesh.Facets:
                        i1, i2, i3 = fac.PointIndices
                        if mirrored:
                            i2, i3 = i3, i2
                        fo.write(f"f {{i1 + v_offset}} {{i2 + v_offset}} {{i3 + v_offset}}\\n")
                    v_offset += len(pts)
                    total_tris += len(mesh.Facets)
                except Exception as exc:
                    print(f"Warning: skipped {{name}}: {{exc}}")

print(f"Exported OBJ: {{obj_file}} ({{len(buckets)}} links, {{total_tris}} tris, {{v_offset - 1}} verts)")
sys.stdout.flush()
os._exit(0)
"""
    tmp_fc = os.path.join(EXPORT_DIR, "_tmp_walk_fc_export.py")
    with open(tmp_fc, "w", encoding="utf-8") as f:
        f.write(fc_script)
    try:
        subprocess.run([FREECAD_BIN, tmp_fc], check=True)
    finally:
        if os.path.exists(tmp_fc):
            os.remove(tmp_fc)


# =============================================================================
# Step 2: Blender 5.3 Articulated Rig + Slow 360° Orbit + 4 Mechanical Close-Ups
# =============================================================================
def run_blender_walking(
    obj_file: str,
    blend_out: str,
    work_dir: str,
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
import time
from mathutils import Vector, Euler

obj_path = {obj_file!r}
blend_out = {blend_out!r}
work_dir = {work_dir!r}
frames_dir = {frames_dir!r}
res_x = {width}
res_y = {height}
taa_samples = {samples}
preview_only = {preview_only!r}

bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.wm.obj_import(filepath=obj_path, up_axis="Z", forward_axis="Y")

scene = bpy.context.scene
root_coll = scene.collection

scene.render.engine = "BLENDER_EEVEE"
scene.eevee.taa_render_samples = taa_samples
if hasattr(scene.eevee, "use_raytracing"):
    scene.eevee.use_raytracing = False
scene.render.resolution_x = res_x
scene.render.resolution_y = res_y
scene.render.resolution_percentage = 100
scene.render.fps = 24
scene.render.image_settings.file_format = "PNG"
scene.render.image_settings.color_mode = "RGB"

scene.view_settings.view_transform = "AgX"
scene.view_settings.look = "AgX - Medium High Contrast"
scene.view_settings.exposure = -0.15

mesh_objs = [o for o in scene.objects if o.type == "MESH"]
for obj in mesh_objs:
    bpy.context.view_layer.objects.active = obj
    obj.select_set(True)
    bpy.ops.object.shade_auto_smooth(angle=math.radians(36.0))
    obj.select_set(False)

# =========================================================================
# Technical Navy + Anthracite + Carbon + Authentic Multi-Color PCB PBR Library
# =========================================================================
def build_carbon_shader(mat):
    mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    texcoord = nt.nodes.new("ShaderNodeTexCoord")
    checker = nt.nodes.new("ShaderNodeTexChecker")
    checker.inputs["Scale"].default_value = 920.0
    checker.inputs["Color1"].default_value = (0.010, 0.011, 0.014, 1.0)
    checker.inputs["Color2"].default_value = (0.028, 0.031, 0.038, 1.0)
    ramp_r = nt.nodes.new("ShaderNodeMapRange")
    ramp_r.inputs["To Min"].default_value = 0.32
    ramp_r.inputs["To Max"].default_value = 0.46
    bsdf.inputs["Metallic"].default_value = 0.18
    bsdf.inputs["Specular IOR Level"].default_value = 0.44
    bsdf.inputs["Coat Weight"].default_value = 0.24
    bsdf.inputs["Coat Roughness"].default_value = 0.26
    nt.links.new(texcoord.outputs["Object"], checker.inputs["Vector"])
    nt.links.new(checker.outputs["Color"], bsdf.inputs["Base Color"])
    nt.links.new(checker.outputs["Fac"], ramp_r.inputs["Value"])
    nt.links.new(ramp_r.outputs["Result"], bsdf.inputs["Roughness"])
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])

def build_textured_petg_shader(mat, col_a, col_b, roughness=0.40, metallic=0.14, coat=0.22, bump_str=0.030):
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
    mix.inputs["A"].default_value = (*col_a, 1.0)
    mix.inputs["B"].default_value = (*col_b, 1.0)
    bump = nt.nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = bump_str
    bump.inputs["Distance"].default_value = 0.00035
    bsdf.inputs["Metallic"].default_value = metallic
    bsdf.inputs["Roughness"].default_value = roughness
    bsdf.inputs["Specular IOR Level"].default_value = 0.48
    if "Coat Weight" in bsdf.inputs:
        bsdf.inputs["Coat Weight"].default_value = coat
        bsdf.inputs["Coat Roughness"].default_value = 0.22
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
    elif "petg_navy" in mn or "canopy_opaque" in mn or "tech_blue" in mn:
        # Technical Deep Navy PETG-CF (Canopy, Coxa, Femur, Femur_Cover v2.2, Tarsus, Cardan, Gears)
        build_textured_petg_shader(
            mat,
            col_a=(0.020, 0.034, 0.062),
            col_b=(0.034, 0.054, 0.094),
            roughness=0.40,
            metallic=0.14,
            coat=0.22,
            bump_str=0.028,
        )
    elif "petg_anthracite" in mn or "titan_grey" in mn:
        # Sober Technical Anthracite / Slate Grey PETG-CF (Tibia, Chassis Core, Head Structural)
        build_textured_petg_shader(
            mat,
            col_a=(0.038, 0.042, 0.048),
            col_b=(0.060, 0.066, 0.074),
            roughness=0.45,
            metallic=0.16,
            coat=0.14,
            bump_str=0.032,
        )
    elif "petg_graphite" in mn or "matte_black" in mn:
        # Fine-texture Graphite Charcoal PETG (Tibia Cover, Belly Pan, Hatch, Head Visor Cover)
        set_simple_pbr(mat, (0.017, 0.019, 0.023), roughness=0.48, metallic=0.06, coat=0.14, spec=0.36)
    elif "tpu_black" in mn:
        set_simple_pbr(mat, (0.010, 0.011, 0.013), roughness=0.76, metallic=0.0, spec=0.22)
    elif "servo_matte" in mn:
        set_simple_pbr(mat, (0.018, 0.020, 0.024), roughness=0.46, metallic=0.05, spec=0.38)
    elif "servo_horn_alu" in mn:
        set_simple_pbr(mat, (0.64, 0.67, 0.72), roughness=0.22, metallic=0.92, spec=0.60)
    elif "hardware_steel" in mn:
        set_simple_pbr(mat, (0.74, 0.77, 0.82), roughness=0.21, metallic=0.94, spec=0.62)
    elif "magnet_nickel" in mn:
        set_simple_pbr(mat, (0.80, 0.82, 0.86), roughness=0.16, metallic=0.96, spec=0.68)
    elif "hardware_brass" in mn:
        set_simple_pbr(mat, (0.84, 0.58, 0.14), roughness=0.24, metallic=0.94, spec=0.62)
    elif "connector_cream" in mn:
        set_simple_pbr(mat, (0.74, 0.70, 0.60), roughness=0.46, metallic=0.0, spec=0.35)
    elif "pcb_green_bright" in mn:
        set_simple_pbr(mat, (0.025, 0.36, 0.08), roughness=0.30, metallic=0.04, coat=0.30)
    elif "pcb_forest" in mn:
        set_simple_pbr(mat, (0.010, 0.14, 0.070), roughness=0.30, metallic=0.04, coat=0.32)
    elif "pcb_green" in mn:
        set_simple_pbr(mat, (0.010, 0.145, 0.036), roughness=0.26, metallic=0.04, coat=0.38)
    elif "pcb_blue" in mn:
        set_simple_pbr(mat, (0.012, 0.145, 0.62), roughness=0.26, metallic=0.04, coat=0.38, emission=(0.018, 0.18, 0.78), emission_strength=0.16)
    elif "pcb_red" in mn:
        set_simple_pbr(mat, (0.34, 0.012, 0.015), roughness=0.26, metallic=0.04, coat=0.36)
    elif "pcb_purple" in mn:
        set_simple_pbr(mat, (0.22, 0.032, 0.44), roughness=0.30, metallic=0.04, coat=0.30)
    elif "lens_indigo" in mn:
        set_simple_pbr(mat, (0.010, 0.030, 0.18), roughness=0.06, metallic=0.08, coat=0.90, spec=0.75)
    elif "pcb_dark" in mn or "electronics_dark" in mn:
        set_simple_pbr(mat, (0.020, 0.022, 0.026), roughness=0.42, metallic=0.06, coat=0.16)
    elif "battery_gold" in mn or "battery_lipo" in mn:
        set_simple_pbr(mat, (0.64, 0.38, 0.022), roughness=0.30, metallic=0.08, coat=0.28)
    elif "oled_glass" in mn:
        set_simple_pbr(mat, (0.008, 0.010, 0.014), roughness=0.07, metallic=0.04, coat=0.75)
    elif "oled_yellow" in mn:
        set_simple_pbr(mat, (1.0, 0.78, 0.08), roughness=0.14, emission=(1.0, 0.78, 0.08), emission_strength=3.8)
    elif "oled_blue" in mn:
        set_simple_pbr(mat, (0.12, 0.74, 1.0), roughness=0.14, emission=(0.12, 0.74, 1.0), emission_strength=3.4)
    elif "led_green" in mn:
        set_simple_pbr(mat, (0.08, 0.95, 0.25), roughness=0.14, emission=(0.08, 0.95, 0.25), emission_strength=3.6)
    elif "led_red" in mn:
        set_simple_pbr(mat, (0.95, 0.12, 0.08), roughness=0.14, emission=(0.95, 0.12, 0.08), emission_strength=3.6)
    elif "fuse_amber" in mn:
        set_simple_pbr(mat, (0.85, 0.36, 0.02), roughness=0.25, coat=0.35)

# =========================================================================
# Exact 25-DoF Kinematic Joint Rig (Matching Lasius v2 CAD to 0.01 mm!)
# =========================================================================
rig_coll = bpy.data.collections.new("Lasius_Rig")
root_coll.children.link(rig_coll)

def make_joint(name, loc, rot=(0.0, 0.0, 0.0), parent=None):
    emp = bpy.data.objects.new(name, None)
    emp.empty_display_type = "PLAIN_AXES"
    emp.empty_display_size = 0.015
    rig_coll.objects.link(emp)
    if parent is not None:
        emp.parent = parent
    emp.location = loc
    emp.rotation_euler = rot
    return emp

def attach_mesh(mesh_name, joint_emp):
    obj = bpy.data.objects.get(mesh_name)
    if obj is None:
        return
    bpy.context.view_layer.update()
    inv = joint_emp.matrix_world.inverted()
    obj.parent = joint_emp
    obj.matrix_parent_inverse = inv

# Auto-measure exact world Z_FLOOR from all 6 neutral Tibia/Tarsus_Shoe meshes!
tibia_min_z = min(
    min((o.matrix_world @ v.co).z for v in o.data.vertices)
    for o in mesh_objs if "__Tibia" in o.name
)
Z_FLOOR = tibia_min_z
print(f"Auto-measured exact neutral sole Z_FLOOR = {{Z_FLOOR * 1000:.2f}} mm")

J_Body = make_joint("J_Body", (0.0, 0.0, 0.0))

LEG_PARAMS = [
    ("Leg_Front_Left",    +0.086, +0.065,   45.0, -0.0025, 0),
    ("Leg_Middle_Left",    0.000, +0.075,   90.0, -0.0025, 1),
    ("Leg_Rear_Left",     -0.086, +0.065,  135.0, -0.0025, 0),
    ("Leg_Front_Right",   +0.086, -0.065,  -45.0, +0.0025, 1),
    ("Leg_Middle_Right",   0.000, -0.075,  -90.0, +0.0025, 0),
    ("Leg_Rear_Right",    -0.086, -0.065, -135.0, +0.0025, 1),
]
Z_HIP = 0.01725
L1 = 0.05650
L2 = 0.10000
ALPHA0_RAD = math.radians(25.0)
R_SOLE0 = 0.24200
Z_SOLE0 = Z_FLOOR - Z_HIP
DX_T0 = R_SOLE0 - (L1 + L2 * math.cos(ALPHA0_RAD))
DZ_T0 = Z_SOLE0 - (L2 * math.sin(ALPHA0_RAD))
L3 = math.hypot(DX_T0, DZ_T0)
THETA_EFF0 = ALPHA0_RAD + math.atan2(-DZ_T0, DX_T0)

leg_joints = {{}}
leg_neutral_world = {{}}
for leg_name, hx, hy, psi0_deg, sy_loc, tripod in LEG_PARAMS:
    psi0 = math.radians(psi0_deg)
    j_coxa = make_joint(f"J_{{leg_name}}_Coxa", (hx, hy, Z_HIP), (0.0, 0.0, psi0), parent=J_Body)
    j_femur = make_joint(f"J_{{leg_name}}_Femur", (L1, sy_loc, 0.0), (0.0, 0.0, 0.0), parent=j_coxa)
    j_tibia = make_joint(
        f"J_{{leg_name}}_Tibia",
        (L2 * math.cos(ALPHA0_RAD), 0.0, L2 * math.sin(ALPHA0_RAD)),
        (0.0, 0.0, 0.0),
        parent=j_femur,
    )
    leg_joints[leg_name] = (j_coxa, j_femur, j_tibia, hx, hy, psi0, sy_loc, tripod)
    fx0 = hx + R_SOLE0 * math.cos(psi0) - sy_loc * math.sin(psi0)
    fy0 = hy + R_SOLE0 * math.sin(psi0) + sy_loc * math.cos(psi0)
    leg_neutral_world[leg_name] = (fx0, fy0, Z_FLOOR)

# =========================================================================
# Exact 2-Stage Cardan Gimbal + Differential Parallel-Pushrod Neck Rig!
#   Matches generate_head_assembly.py (PIV_X=150.00, PIV_Z=27.65, L_ROD=42.00 mm)
#   Head_Mount + Servo_Head_Left + Servo_Head_Right stay 100% FIXED in Body_Chassis!
# =========================================================================
PIV_X = 0.1500
PIV_Z = 0.02765
P_PIV = Vector((PIV_X, 0.0, PIV_Z))
SRV_X_SPLINE = 0.1180
SRV_Z_L = 0.0391
SRV_Z_R = 0.0162
BALL_HORN_Y = 0.0295
R_HORN = 0.0200
L_ROD = 0.0420
H_L_LOC = Vector((+0.0080, +0.0270, +0.0155))
H_R_LOC = Vector((+0.0080, -0.0270, +0.0155))

def solve_neck_parallel_ik(pan_rad, tilt_rad):
    # Matches generate_head_assembly.py: R_head = Rz(pan) * Ry(tilt)
    r_head = Euler((0.0, 0.0, pan_rad), "XYZ").to_matrix() @ Euler((0.0, tilt_rad, 0.0), "XYZ").to_matrix()
    hl = P_PIV + (r_head @ H_L_LOC)
    hr = P_PIV + (r_head @ H_R_LOC)

    def _solve_one(c_vec, h_vec, sign_z):
        d = h_vec - c_vec
        rhs = (d.length_squared + R_HORN**2 - L_ROD**2) / (2.0 * R_HORN)
        A, B = d.x, sign_z * d.z
        amp = math.hypot(A, B)
        ratio = max(-1.0, min(1.0, rhs / max(1e-9, amp)))
        phi = math.atan2(A, B)
        da = math.acos(ratio)
        best = None
        for cand in (phi - da, phi + da):
            cand = (cand + math.pi) % (2.0 * math.pi) - math.pi
            if best is None or abs(cand) < abs(best):
                best = cand
        s_vec = Vector((c_vec.x + R_HORN * math.sin(best), c_vec.y, c_vec.z + sign_z * R_HORN * math.cos(best)))
        return best, s_vec

    c_l = Vector((SRV_X_SPLINE, +BALL_HORN_Y, SRV_Z_L))
    c_r = Vector((SRV_X_SPLINE, -BALL_HORN_Y, SRV_Z_R))
    a_l, sl = _solve_one(c_l, hl, -1.0)
    a_r, sr = _solve_one(c_r, hr, +1.0)
    return a_l, a_r, hl, hr, sl, sr

a_l0, a_r0, hl0, hr0, sl0, sr0 = solve_neck_parallel_ik(0.0, 0.0)

# 2-stage Cardan Gimbal: J_Head_Yaw (Z only -> Head_Cardan) -> J_Head_Pitch (Y only -> Head_Platform)
J_Head_Yaw = make_joint("J_Head_Yaw", P_PIV, (0.0, 0.0, 0.0), parent=J_Body)
J_Head_Pitch = make_joint("J_Head_Pitch", (0.0, 0.0, 0.0), (0.0, 0.0, 0.0), parent=J_Head_Yaw)
J_Mand_L = make_joint("J_Mandible_L", (0.0251, +0.0135, 0.0), (0.0, 0.0, 0.0), parent=J_Head_Pitch)
J_Mand_R = make_joint("J_Mandible_R", (0.0251, -0.0135, 0.0), (0.0, 0.0, 0.0), parent=J_Head_Pitch)

# Stationary-body differential neck servo horns & articulated 3D pushrods!
J_Neck_Horn_L = make_joint("J_Neck_Horn_L", (SRV_X_SPLINE, +0.0209, SRV_Z_L), (0.0, 0.0, 0.0), parent=J_Body)
J_Neck_Horn_R = make_joint("J_Neck_Horn_R", (SRV_X_SPLINE, -0.0209, SRV_Z_R), (0.0, 0.0, 0.0), parent=J_Body)
J_Pushrod_L = make_joint("J_Pushrod_L", sl0, (hl0 - sl0).to_track_quat("X", "Z").to_euler(), parent=J_Body)
J_Pushrod_R = make_joint("J_Pushrod_R", sr0, (hr0 - sr0).to_track_quat("X", "Z").to_euler(), parent=J_Body)
J_Gaster = make_joint("J_Gaster", (-0.1340, 0.0, 0.02765), (0.0, 0.0, 0.0), parent=J_Body)

# Programmatic kinematic verification (< 0.05 mm ball-joint accuracy!)
_tl, _tr, _hl, _hr, _sl, _sr = solve_neck_parallel_ik(math.radians(15.0), math.radians(-8.0))
_c_l = Vector((SRV_X_SPLINE, +BALL_HORN_Y, SRV_Z_L))
_c_r = Vector((SRV_X_SPLINE, -BALL_HORN_Y, SRV_Z_R))
_sl_rot = _c_l + Euler((0.0, -(_tl - a_l0), 0.0), "XYZ").to_matrix() @ (sl0 - _c_l)
_sr_rot = _c_r + Euler((0.0, +(_tr - a_r0), 0.0), "XYZ").to_matrix() @ (sr0 - _c_r)
_err_l = (_sl_rot - _sl).length * 1000.0
_err_r = (_sr_rot - _sr).length * 1000.0
print(f"✔ Verified 2-DoF Parallel Neck IK accuracy: horn_L err={{_err_l:.4f}} mm, horn_R err={{_err_r:.4f}} mm, rod_L={{(_hl-_sl).length*1000:.2f}} mm")
assert _err_l < 0.05 and _err_r < 0.05, f"Neck horn rotation sign mismatch! L={{_err_l}}, R={{_err_r}}"

attach_mesh("Body_Chassis", J_Body)
attach_mesh("Head_Cardan", J_Head_Yaw)
attach_mesh("Head_Platform", J_Head_Pitch)
attach_mesh("Head_Mandible_L", J_Mand_L)
attach_mesh("Head_Mandible_R", J_Mand_R)
attach_mesh("Neck_Horn_L", J_Neck_Horn_L)
attach_mesh("Neck_Horn_R", J_Neck_Horn_R)
attach_mesh("Neck_Pushrod_L", J_Pushrod_L)
attach_mesh("Neck_Pushrod_R", J_Pushrod_R)
attach_mesh("Gaster_Joint", J_Gaster)
for leg_name in leg_joints:
    j_coxa, j_femur, j_tibia = leg_joints[leg_name][:3]
    attach_mesh(f"{{leg_name}}__Coxa", j_coxa)
    attach_mesh(f"{{leg_name}}__Femur", j_femur)
    attach_mesh(f"{{leg_name}}__Tibia", j_tibia)

# =========================================================================
# Exact 3-DoF Analytical IK Solver (Zero Foot Slip!)
# =========================================================================
def solve_leg_ik(target_body_xyz, hx, hy, psi0, sy_loc):
    vx = target_body_xyz.x - hx
    vy = target_body_xyz.y - hy
    vz = target_body_xyz.z - Z_HIP
    r_tot = math.hypot(vx, vy)
    psi = math.atan2(vy, vx) - math.asin(max(-0.99, min(0.99, sy_loc / max(1e-6, r_tot))))
    d_psi = math.atan2(math.sin(psi - psi0), math.cos(psi - psi0))
    r_xy = math.sqrt(max(0.0, r_tot * r_tot - sy_loc * sy_loc))
    u = r_xy - L1
    w = vz
    d = math.hypot(u, w)
    d = max(abs(L3 - L2) + 0.005, min(L2 + L3 - 0.005, d))
    cos_knee = max(-0.999, min(0.999, (d * d - L2 * L2 - L3 * L3) / (2.0 * L2 * L3)))
    theta_eff = math.acos(cos_knee)
    gamma = math.atan2(w, u)
    cos_beta = max(-0.999, min(0.999, (L2 * L2 + d * d - L3 * L3) / (2.0 * L2 * d)))
    alpha = gamma + math.acos(cos_beta)
    return d_psi, (alpha - ALPHA0_RAD), (theta_eff - THETA_EFF0)

# =========================================================================
# Seamless 27.5-Second Walking Showcase (660 Frames @ 24 fps, 22 Stride Cycles!)
#   - 22 tripod gait cycles (30 frames = 1.25 s per cycle)
#   - Stride = 72 mm -> 144 mm/cycle -> 22 cycles = 3.168 m = 11.0 exact major tiles (0.288 m)!
#   - Shot structure:
#       * f   1..240 (10.0 s): Slow Orbit Part A (-38° -> +162°, 20.0 deg/s!)
#       * f 241..300 ( 2.5 s): Close-Up 1 — Bionic Claw Wave & Femur Cover v2.2 + ADS1115
#       * f 301..360 ( 2.5 s): Close-Up 2 — Head Gimbal, Dual Pushrods & Fin-Ray Mandibles
#       * f 361..420 ( 2.5 s): Close-Up 3 — Hip/Knee 45-deg A-Truss, Servo Horns & Chassis Core
#       * f 421..480 ( 2.5 s): Close-Up 4 — Low-Angle Ground Contact (Tarsus + Tibia Claw)
#       * f 481..660 ( 7.5 s): Slow Orbit Part B (+162° -> +322° = -38°, 21.3 deg/s!)
# =========================================================================
F_START = 1
F_END = 600
N_CYCLES = 20
STRIDE_LEN = 0.072
STEP_HEIGHT = 0.028
TOTAL_DIST = N_CYCLES * 2.0 * STRIDE_LEN  # 2.880 m = 10.0 exact major tiles!

scene.frame_start = F_START
scene.frame_end = F_END

for f in range(F_START, F_END + 1):
    u_loop = (f - F_START) / float(F_END)
    gait_phase_global = (u_loop * N_CYCLES) % 1.0

    body_z = 0.0022 * math.sin(4.0 * math.pi * gait_phase_global)
    body_y = 0.0018 * math.sin(2.0 * math.pi * gait_phase_global)
    body_roll = math.radians(1.1) * math.sin(2.0 * math.pi * gait_phase_global)
    body_pitch = math.radians(0.8) * math.cos(4.0 * math.pi * gait_phase_global)

    J_Body.location = (0.0, body_y, body_z)
    J_Body.rotation_euler = (body_roll, body_pitch, 0.0)
    J_Body.keyframe_insert(data_path="location", frame=f)
    J_Body.keyframe_insert(data_path="rotation_euler", frame=f)

    body_rot_inv = Euler((body_roll, body_pitch, 0.0), "XYZ").to_matrix().transposed()
    body_pos = Vector((0.0, body_y, body_z))

    for leg_name, (j_coxa, j_femur, j_tibia, hx, hy, psi0, sy_loc, tripod) in leg_joints.items():
        ph = (gait_phase_global + 0.5 * tripod) % 1.0
        fx0, fy0, fz0 = leg_neutral_world[leg_name]
        if ph < 0.5:
            s = ph / 0.5
            fx = fx0 + (0.5 - s) * STRIDE_LEN
            fz = fz0
        else:
            s = (ph - 0.5) / 0.5
            s_smooth = s - math.sin(2.0 * math.pi * s) / (2.0 * math.pi)
            fx = fx0 + (-0.5 + s_smooth) * STRIDE_LEN
            fz = fz0 + STEP_HEIGHT * (math.sin(math.pi * s) ** 1.35)

        p_world = Vector((fx, fy0, fz))
        p_body = body_rot_inv @ (p_world - body_pos)
        d_psi, d_alpha, d_theta = solve_leg_ik(p_body, hx, hy, psi0, sy_loc)

        j_coxa.rotation_euler = (0.0, 0.0, psi0 + d_psi)
        j_femur.rotation_euler = (0.0, -d_alpha, 0.0)
        j_tibia.rotation_euler = (0.0, +d_theta, 0.0)
        j_coxa.keyframe_insert(data_path="rotation_euler", index=2, frame=f)
        j_femur.keyframe_insert(data_path="rotation_euler", index=1, frame=f)
        j_tibia.keyframe_insert(data_path="rotation_euler", index=1, frame=f)

    # True 2-Stage Cardan Gimbal + Differential Pushrod Neck Animation!
    # Head scans smoothly in Yaw (+-16 deg) & Pitch (-7..+5 deg) purely inside the Cardan joint
    # while Head_Mount & both MZ996 neck servos remain 100% rigid on Body_Chassis!
    head_yaw = math.radians(16.0) * math.sin(10.0 * math.pi * u_loop)
    head_pitch = math.radians(-1.5) + math.radians(6.0) * math.sin(20.0 * math.pi * u_loop)
    a_l, a_r, hl, hr, sl, sr = solve_neck_parallel_ik(head_yaw, head_pitch)

    J_Head_Yaw.rotation_euler = (0.0, 0.0, head_yaw)
    J_Head_Yaw.keyframe_insert(data_path="rotation_euler", index=2, frame=f)

    J_Head_Pitch.rotation_euler = (0.0, head_pitch, 0.0)
    J_Head_Pitch.keyframe_insert(data_path="rotation_euler", index=1, frame=f)

    J_Neck_Horn_L.rotation_euler = (0.0, -(a_l - a_l0), 0.0)
    J_Neck_Horn_L.keyframe_insert(data_path="rotation_euler", index=1, frame=f)

    J_Neck_Horn_R.rotation_euler = (0.0, +(a_r - a_r0), 0.0)
    J_Neck_Horn_R.keyframe_insert(data_path="rotation_euler", index=1, frame=f)

    J_Pushrod_L.location = sl
    J_Pushrod_L.rotation_euler = (hl - sl).to_track_quat("X", "Z").to_euler()
    J_Pushrod_L.keyframe_insert(data_path="location", frame=f)
    J_Pushrod_L.keyframe_insert(data_path="rotation_euler", frame=f)

    J_Pushrod_R.location = sr
    J_Pushrod_R.rotation_euler = (hr - sr).to_track_quat("X", "Z").to_euler()
    J_Pushrod_R.keyframe_insert(data_path="location", frame=f)
    J_Pushrod_R.keyframe_insert(data_path="rotation_euler", frame=f)

    mand_open = math.radians(9.0) * (0.5 - 0.5 * math.cos(22.0 * math.pi * u_loop))
    J_Mand_L.rotation_euler = (0.0, 0.0, +mand_open)
    J_Mand_R.rotation_euler = (0.0, 0.0, -mand_open)
    J_Mand_L.keyframe_insert(data_path="rotation_euler", index=2, frame=f)
    J_Mand_R.keyframe_insert(data_path="rotation_euler", index=2, frame=f)

    gaster_yaw = -math.radians(5.0) * math.sin(2.0 * math.pi * gait_phase_global)
    gaster_pitch = math.radians(2.5) * math.sin(4.0 * math.pi * gait_phase_global)
    J_Gaster.rotation_euler = (0.0, gaster_pitch, gaster_yaw)
    J_Gaster.keyframe_insert(data_path="rotation_euler", frame=f)

# =========================================================================
# Seamless Scrolling Dark Engineering Studio Floor (Exact Zero-Slip Grid!)
# =========================================================================
bpy.ops.mesh.primitive_plane_add(size=36.0, location=(0.0, 0.0, Z_FLOOR))
floor = bpy.context.active_object
floor.name = "Studio_Floor"
fmat = bpy.data.materials.new("StudioFloorGrid")
fmat.use_nodes = True
fnt = fmat.node_tree
fnt.nodes.clear()

f_out = fnt.nodes.new("ShaderNodeOutputMaterial")
f_bsdf = fnt.nodes.new("ShaderNodeBsdfPrincipled")
f_tc = fnt.nodes.new("ShaderNodeTexCoord")
f_map = fnt.nodes.new("ShaderNodeMapping")
f_map.vector_type = "POINT"

brick_min = fnt.nodes.new("ShaderNodeTexBrick")
brick_min.offset = 0.0
brick_min.inputs["Scale"].default_value = 1.0
brick_min.inputs["Mortar Size"].default_value = 0.0022
brick_min.inputs["Mortar Smooth"].default_value = 0.15
brick_min.inputs["Brick Width"].default_value = 0.072
brick_min.inputs["Row Height"].default_value = 0.072
brick_min.inputs["Color1"].default_value = (0.026, 0.030, 0.037, 1.0)
brick_min.inputs["Color2"].default_value = (0.029, 0.034, 0.041, 1.0)
brick_min.inputs["Mortar"].default_value = (0.075, 0.095, 0.125, 1.0)

brick_maj = fnt.nodes.new("ShaderNodeTexBrick")
brick_maj.offset = 0.0
brick_maj.inputs["Scale"].default_value = 1.0
brick_maj.inputs["Mortar Size"].default_value = 0.0038
brick_maj.inputs["Mortar Smooth"].default_value = 0.10
brick_maj.inputs["Brick Width"].default_value = 0.288
brick_maj.inputs["Row Height"].default_value = 0.288
brick_maj.inputs["Color1"].default_value = (0.0, 0.0, 0.0, 1.0)
brick_maj.inputs["Color2"].default_value = (0.0, 0.0, 0.0, 1.0)
brick_maj.inputs["Mortar"].default_value = (1.0, 1.0, 1.0, 1.0)

mix_grid = fnt.nodes.new("ShaderNodeMix")
mix_grid.data_type = "RGBA"
mix_grid.inputs["B"].default_value = (0.14, 0.20, 0.28, 1.0)

f_len = fnt.nodes.new("ShaderNodeVectorMath")
f_len.operation = "LENGTH"
f_fade = fnt.nodes.new("ShaderNodeMapRange")
f_fade.clamp = True
f_fade.inputs["From Min"].default_value = 0.85
f_fade.inputs["From Max"].default_value = 3.20
f_fade.inputs["To Min"].default_value = 0.0
f_fade.inputs["To Max"].default_value = 1.0

mix_bg = fnt.nodes.new("ShaderNodeMix")
mix_bg.data_type = "RGBA"
mix_bg.inputs["B"].default_value = (0.044, 0.052, 0.066, 1.0)

f_bsdf.inputs["Roughness"].default_value = 0.56
f_bsdf.inputs["Specular IOR Level"].default_value = 0.22

f_em = fnt.nodes.new("ShaderNodeEmission")
f_em.inputs["Color"].default_value = (0.052, 0.061, 0.078, 1.0)
f_em.inputs["Strength"].default_value = 0.78
f_mix_sh = fnt.nodes.new("ShaderNodeMixShader")

fnt.links.new(f_tc.outputs["Object"], f_map.inputs["Vector"])
fnt.links.new(f_map.outputs["Vector"], brick_min.inputs["Vector"])
fnt.links.new(f_map.outputs["Vector"], brick_maj.inputs["Vector"])
fnt.links.new(brick_min.outputs["Color"], mix_grid.inputs["A"])
fnt.links.new(brick_maj.outputs["Fac"], mix_grid.inputs["Factor"])
fnt.links.new(f_tc.outputs["Object"], f_len.inputs[0])
fnt.links.new(f_len.outputs["Value"], f_fade.inputs["Value"])
fnt.links.new(mix_grid.outputs["Result"], mix_bg.inputs["A"])
fnt.links.new(f_fade.outputs["Result"], mix_bg.inputs["Factor"])
fnt.links.new(mix_bg.outputs["Result"], f_bsdf.inputs["Base Color"])
fnt.links.new(f_fade.outputs["Result"], f_mix_sh.inputs["Fac"])
fnt.links.new(f_bsdf.outputs["BSDF"], f_mix_sh.inputs[1])
fnt.links.new(f_em.outputs["Emission"], f_mix_sh.inputs[2])
fnt.links.new(f_mix_sh.outputs["Shader"], f_out.inputs["Surface"])
floor.data.materials.append(fmat)

for f in range(F_START, F_END + 1):
    u_loop = (f - F_START) / float(F_END)
    f_map.inputs["Location"].default_value = (TOTAL_DIST * u_loop, 0.0, 0.0)
    f_map.inputs["Location"].keyframe_insert(data_path="default_value", index=0, frame=f)

# =========================================================================
# Studio World, 4-Point Product Lighting & Slow Orbit + 4 Mechanical Close-Ups
# =========================================================================
world = bpy.data.worlds.new("StudioWorld")
scene.world = world
world.use_nodes = True
wn = world.node_tree
wn.nodes.clear()
w_out = wn.nodes.new("ShaderNodeOutputWorld")
w_bg = wn.nodes.new("ShaderNodeBackground")
w_bg.inputs["Color"].default_value = (0.052, 0.061, 0.078, 1.0)
w_bg.inputs["Strength"].default_value = 0.82
wn.links.new(w_bg.outputs["Background"], w_out.inputs["Surface"])

def add_area_light(name, loc, target, energy, size, color=(1.0, 1.0, 1.0), shadow=True):
    ld = bpy.data.lights.new(name=name, type="AREA")
    ld.shape = "DISK"
    ld.energy = energy
    ld.size = size
    ld.color = color
    if hasattr(ld, "use_shadow"):
        ld.use_shadow = shadow
    lo = bpy.data.objects.new(name=name, object_data=ld)
    root_coll.objects.link(lo)
    lo.location = loc
    lo.rotation_euler = (Vector(target) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
    return lo

ctr = Vector((0.0, 0.0, 0.02))
add_area_light("KeyLight",     (+1.15, -1.00, 1.25), ctr, energy=82.0, size=1.50, color=(1.00, 0.98, 0.95), shadow=True)
add_area_light("FillLight",    (-1.15, -0.90, 0.95), ctr, energy=48.0, size=1.60, color=(0.86, 0.93, 1.00), shadow=False)
add_area_light("RimLight",     (-0.80, +1.25, 1.15), ctr, energy=74.0, size=1.30, color=(0.90, 0.96, 1.00), shadow=False)
add_area_light("TopSoftbox",   ( 0.05,  0.00, 1.55), ctr, energy=40.0, size=2.10, color=(0.96, 0.98, 1.00), shadow=True)
add_area_light("FrontLowFill", (+0.78, +0.25, 0.22), Vector((0.18, 0.0, 0.01)), energy=9.0, size=0.80, color=(0.94, 0.97, 1.00), shadow=False)

cam_data = bpy.data.cameras.new("MainCamera")
cam_data.lens = 42.0
cam_data.clip_start = 0.008
cam_data.clip_end = 45.0
cam_obj = bpy.data.objects.new("MainCamera", cam_data)
root_coll.objects.link(cam_obj)
scene.camera = cam_obj

def lerp_vec(a, b, t):
    return a.lerp(b, t)

def smoothstep(t):
    return t * t * (3.0 - 2.0 * t)

def eval_camera(f):
    # Returns (cam_loc, target_pt, lens_mm)
    target_orbit = Vector((0.0, 0.0, 0.002))
    az0 = math.radians(-38.0)

    if f <= 204:
        # Shot 1: Slow Orbit Part A (-38° -> +142°, 180° in 8.5 s = 21.2 deg/s!)
        u = (f - 1) / 204.0
        az = az0 + math.radians(180.0) * u
        el = math.radians(21.5) + math.radians(5.0) * math.sin(2.0 * math.pi * (0.5 * u))
        rad = 1.12 + 0.04 * math.cos(2.0 * math.pi * (0.5 * u))
        loc = Vector((
            target_orbit.x + rad * math.cos(el) * math.cos(az),
            target_orbit.y + rad * math.cos(el) * math.sin(az),
            target_orbit.z + rad * math.sin(el),
        ))
        return loc, target_orbit, 42.0

    elif f <= 258:
        # Shot 2 — Close-Up 1: Elevated Front-Left Side-3/4 on Coxa -> Femur_Cover v2.2 (Proximal Claw + Blue ADS1115!) -> Tibia
        t = smoothstep((f - 205) / 53.0)
        loc = lerp_vec(Vector((0.08, 0.30, 0.31)), Vector((0.22, 0.28, 0.32)), t)
        tgt = lerp_vec(Vector((0.148, 0.132, 0.044)), Vector((0.156, 0.138, 0.045)), t)
        return loc, tgt, 56.0

    elif f <= 312:
        # Shot 3 — Close-Up 2: Exposed Head Gimbal (Cardan + Stationary Neck Servos + Moving Horns/Pushrods + ToF/Cam + Mandibles!)
        t = smoothstep((f - 259) / 53.0)
        loc = lerp_vec(Vector((0.40, -0.24, 0.145)), Vector((0.36, +0.26, 0.155)), t)
        tgt = lerp_vec(Vector((0.165, -0.005, 0.016)), Vector((0.165, +0.005, 0.016)), t)
        return loc, tgt, 43.0

    elif f <= 366:
        # Shot 4 — Close-Up 3: Open Chassis Electronics (RPi 4, OLED, UBECs) + 45-deg A-Truss Coxa/Femur & Servo Horns!
        t = smoothstep((f - 313) / 53.0)
        loc = lerp_vec(Vector((0.23, -0.35, 0.225)), Vector((0.05, -0.37, 0.255)), t)
        tgt = lerp_vec(Vector((0.030, -0.055, 0.044)), Vector((-0.015, -0.040, 0.048)), t)
        return loc, tgt, 46.0

    elif f <= 420:
        # Shot 5 — Close-Up 4: Low-Angle Ground-Level Stride (Tibia Sickle + Navy Tarsus + TPU Kufe + Pushrods behind!)
        t = smoothstep((f - 367) / 53.0)
        loc = lerp_vec(Vector((0.50, -0.32, -0.004)), Vector((0.38, -0.47, 0.024)), t)
        tgt = lerp_vec(Vector((0.230, -0.215, -0.022)), Vector((0.215, -0.210, -0.016)), t)
        return loc, tgt, 56.0

    else:
        # Shot 6: Slow Orbit Part B (+142° -> +322° = -38°, 180° in 7.5 s = 24.0 deg/s -> seamless loop!)
        u = (f - 421) / 180.0
        az = az0 + math.radians(180.0 + 180.0 * u)
        deg_tot = 180.0 + 180.0 * u
        el = math.radians(21.5) + math.radians(5.0) * math.sin(2.0 * math.pi * (deg_tot / 360.0))
        rad = 1.12 + 0.04 * math.cos(2.0 * math.pi * (deg_tot / 360.0))
        loc = Vector((
            target_orbit.x + rad * math.cos(el) * math.cos(az),
            target_orbit.y + rad * math.cos(el) * math.sin(az),
            target_orbit.z + rad * math.sin(el),
        ))
        return loc, target_orbit, 42.0

for f in range(F_START, F_END + 1):
    loc, tgt, lens_mm = eval_camera(f)
    cam_obj.location = loc
    cam_obj.rotation_euler = (tgt - loc).to_track_quat("-Z", "Y").to_euler()
    cam_data.lens = lens_mm
    cam_obj.keyframe_insert(data_path="location", frame=f)
    cam_obj.keyframe_insert(data_path="rotation_euler", frame=f)
    cam_data.keyframe_insert(data_path="lens", frame=f)

bpy.ops.wm.save_as_mainfile(filepath=blend_out)
print(f"✔ Saved editable Blender scene: {{blend_out}}")

# Always render 4 crisp Full-HD (1920x1080) mechanical close-up hero stills!
CLOSEUP_SHOTS = [
    (232, "closeup_01_femur_claw_ads1115"),
    (282, "closeup_02_head_gimbal_mandibles"),
    (340, "closeup_03_hip_knee_truss"),
    (394, "closeup_04_tarsus_ground_contact"),
]
scene.render.resolution_x = 1920
scene.render.resolution_y = 1080
scene.eevee.taa_render_samples = max(12, taa_samples)
for f_idx, tag in CLOSEUP_SHOTS:
    t0 = time.time()
    scene.frame_set(f_idx)
    out_png = os.path.join(work_dir, f"{{tag}}.png")
    scene.render.filepath = out_png
    bpy.ops.render.render(write_still=True)
    print(f"✔ Rendered 1080p close-up frame {{f_idx}} ({{time.time()-t0:.2f}} s) -> {{out_png}}")

# Restore video resolution & samples
scene.render.resolution_x = res_x
scene.render.resolution_y = res_y
scene.eevee.taa_render_samples = taa_samples

if preview_only:
    for f_idx, tag in [
        (15,  "preview_01_orbit_front_right"),
        (110, "preview_02_orbit_front_left"),
        (480, "preview_03_orbit_rear_hud"),
        (570, "preview_04_orbit_right_flank"),
    ]:
        t0 = time.time()
        scene.frame_set(f_idx)
        out_png = os.path.join(frames_dir, f"{{tag}}.png")
        scene.render.filepath = out_png
        bpy.ops.render.render(write_still=True)
        print(f"✔ Rendered preview frame {{f_idx}} ({{time.time()-t0:.2f}} s) -> {{out_png}}")
else:
    t_anim = time.time()
    scene.render.filepath = os.path.join(frames_dir, "frame_")
    bpy.ops.render.render(animation=True)
    print(f"✔ Rendered full {{F_END}}-frame walking animation in {{time.time()-t_anim:.1f}} s -> {{frames_dir}}")
"""
    tmp_bl = os.path.join(EXPORT_DIR, "_tmp_walk_blender.py")
    with open(tmp_bl, "w", encoding="utf-8") as f:
        f.write(blender_py)
    try:
        subprocess.run([BLENDER_BIN, "--background", "--python", tmp_bl], check=True)
    finally:
        if os.path.exists(tmp_bl):
            os.remove(tmp_bl)


def encode_videos(frames_dir: str, mp4_out: str, webm_out: str, fps: int = 24) -> None:
    pattern = os.path.join(frames_dir, "frame_%04d.png")
    subprocess.run(
        [
            "ffmpeg", "-y", "-framerate", str(fps), "-i", pattern,
            "-c:v", "libx264", "-preset", "slow", "-crf", "18",
            "-pix_fmt", "yuv420p", "-movflags", "+faststart",
            mp4_out,
        ],
        check=True,
    )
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
    parser = argparse.ArgumentParser(description="Render Lasius 25-DoF walking with slow orbit & 4 mechanical close-ups.")
    parser.add_argument("--resolution", default="1280x720", help="WxH, e.g. 1280x720 or 1920x1080")
    parser.add_argument("--samples", type=int, default=10, help="EEVEE TAA render samples")
    parser.add_argument("--preview", action="store_true", help="Render 4 orbit preview stills + 4 1080p close-ups only")
    parser.add_argument("--skip-freecad", action="store_true", help="Reuse cached OBJ/MTL from previous run")
    parser.add_argument("--keep-frames", action="store_true", help="Keep individual PNG frames after encoding")
    args = parser.parse_args()

    width, height = (int(x) for x in args.resolution.lower().split("x"))
    stem = "lasius_walking"
    obj_file = os.path.join(EXPORT_DIR, f"{stem}.obj")
    mtl_file = os.path.join(EXPORT_DIR, f"{stem}.mtl")
    blend_out = os.path.join(EXPORT_DIR, f"{stem}.blend")
    work_dir = os.path.join(EXPORT_DIR, stem)
    frames_dir = os.path.join(work_dir, "frames")
    mp4_out = os.path.join(work_dir, f"{stem}.mp4")
    webm_out = os.path.join(work_dir, f"{stem}.webm")

    if not args.skip_freecad or not os.path.exists(obj_file):
        print("=== Step 1: Extracting Lasius 25-DoF articulated links via FreeCAD ===")
        run_freecad_export(obj_file, mtl_file)

    print(f"=== Step 2: Building & rendering Blender slow-orbit + 4-close-up scene ({width}x{height}, preview={args.preview}) ===")
    if not args.preview and os.path.exists(frames_dir):
        shutil.rmtree(frames_dir)
    run_blender_walking(obj_file, blend_out, work_dir, frames_dir, width, height, args.samples, args.preview)

    if not args.preview:
        print("=== Step 3: Encoding MP4 + WebM via ffmpeg ===")
        encode_videos(frames_dir, mp4_out, webm_out, fps=24)
        if not args.keep_frames:
            shutil.rmtree(frames_dir)

    print("\n=== DONE ===")


if __name__ == "__main__":
    main()
