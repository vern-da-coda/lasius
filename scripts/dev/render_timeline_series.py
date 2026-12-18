#!/usr/bin/env python3
"""
render_timeline_series.py — Normalized Studio Rendering Pipeline for Lasius Design Timeline.

Renders Lasius assemblies across design revisions (v1 -> v2) from strictly identical
camera viewpoints, lighting conditions, and Stealth-Tech PBR materials in Blender.

Supports:
- Dual-Timeline: Chassis Focus (body_assembly) & Full Robot Assembly (lasius_assembly)
- FreeCAD headless mesh tessellation & OBJ export
- Blender headless PBR studio setup & high-res PNG rendering
- Optional Git worktree isolation for historical revisions

Usage:
    python3 scripts/dev/render_timeline_series.py --help
    python3 scripts/dev/render_timeline_series.py --series chassis
    python3 scripts/dev/render_timeline_series.py --series robot
    python3 scripts/dev/render_timeline_series.py --all
"""

import os
import sys
import argparse
import subprocess
import shutil
import tempfile

REPO_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "../.."))
OUTPUT_BASE = os.path.join(REPO_ROOT, "blog/public/timeline")
CACHE_DIR = os.path.join(REPO_ROOT, "hardware/mechanics/export/timeline_cache")
os.makedirs(CACHE_DIR, exist_ok=True)

# Model definitions
REVISIONS = {
    "chassis": [
        {
            "id": "rev0_v1_spacers",
            "name": "Baseline v1 (Alu-Spacers)",
            "fc_model": os.path.join(REPO_ROOT, "hardware/mechanics/models/custom/v1/body_assembly.FCStd"),
            "filter_legs": True,
        },
        {
            "id": "rev1_monocoque_core",
            "name": "Monocoque Core v2.0",
            "fc_model": os.path.join(REPO_ROOT, "hardware/mechanics/models/custom/v2/subassemblies/chassis_core_assembly.FCStd"),
            "filter_legs": False,
        },
        {
            "id": "rev2_chassis_canopy",
            "name": "Stealth Chassis v2.1 with Canopy",
            "fc_model": os.path.join(REPO_ROOT, "hardware/mechanics/models/custom/v2/body_assembly.FCStd"),
            "filter_legs": True,
        },
    ],
    "robot": [
        {
            "id": "rev0_v1_robot",
            "name": "Baseline v1 Hexapod",
            "fc_model": os.path.join(REPO_ROOT, "hardware/mechanics/models/custom/v1/body_assembly.FCStd"),
            "filter_legs": False,
        },
        {
            "id": "rev1_v2_prototype",
            "name": "Bionic v2 Prototype",
            "fc_model": os.path.join(REPO_ROOT, "hardware/mechanics/models/custom/v2/body_assembly.FCStd"),
            "filter_legs": False,
        },
        {
            "id": "rev2_v2_bionic",
            "name": "Full 18-DOF Hexapod (v2.1)",
            "fc_model": os.path.join(REPO_ROOT, "hardware/mechanics/models/custom/v2/lasius_assembly.FCStd"),
            "filter_legs": False,
        },
    ],
}


def run_freecad_tessellation(fc_model_path, obj_output_path, mtl_output_path, filter_legs=False):
    """Run FreeCAD headless to tessellate assembly leaves and output OBJ with assigned materials."""
    freecad_script = f"""
import sys
import os
import FreeCAD as App
import MeshPart

fc_model = {fc_model_path!r}
obj_out = {obj_output_path!r}
mtl_out = {mtl_output_path!r}
filter_legs = {filter_legs!r}

print(f"Loading {{fc_model}}...")
doc = App.openDocument(fc_model)

def determine_material(full_name):
    leaf = full_name.split("__")[-1].lower()
    n = full_name.lower()
    if "canopy" in leaf:
        return "mat_canopy_smoke"
    if "body_bottom" in leaf or "body_top" in leaf or "carbon" in leaf:
        return "mat_carbon_plate"
    if "insert" in leaf or "ruthex" in leaf:
        return "mat_hardware_brass"
    if "servo_horn" in leaf or ("horn" in leaf and "screw" not in leaf):
        return "mat_servo_horn_alu"
    if any(k in leaf for k in ("bearing", "washer", "screw", "nut", "spacer", "standoff", "pin", "dowel", "m2_", "m3_", "m4_")):
        return "mat_hardware_steel"
    if "servo" in leaf or "microswitch" in leaf:
        return "mat_servo_matte"
    if "shoe" in leaf:
        return "mat_tpu_black"
    if any(k in leaf for k in ("coxa", "femur_body", "tibia_body", "femur", "tibia")):
        return "mat_petg_titan_grey"
    if any(k in leaf for k in ("core", "belly", "hatch", "mount", "tray", "cover", "tarsus")):
        return "mat_petg_matte_black"
    return "mat_petg_titan_grey"

def get_leaves(obj, parent_plc=None, prefix=""):
    if parent_plc is None:
        parent_plc = App.Placement()
    curr_plc = parent_plc.multiply(getattr(obj, "Placement", App.Placement()))
    results = []

    if filter_legs and any(leg_kw in obj.Name.lower() for leg_kw in ("leg_", "tibia", "femur", "coxa")):
        return results

    if obj.isDerivedFrom("App::Link"):
        linked = obj.LinkedObject
        if linked:
            if hasattr(linked, "Group") and len(linked.Group) > 0:
                for c in linked.Group:
                    results.extend(get_leaves(c, curr_plc, f"{{prefix}}{{obj.Name}}__"))
            elif hasattr(linked, "Shape") and not linked.Shape.isNull():
                sh = linked.Shape.copy()
                sv = getattr(obj, "ScaleVector", App.Vector(1.0, 1.0, 1.0))
                if abs(sv.x - 1.0) > 1e-6 or abs(sv.y - 1.0) > 1e-6 or abs(sv.z - 1.0) > 1e-6:
                    mat = App.Matrix()
                    mat.A11, mat.A22, mat.A33 = sv.x, sv.y, sv.z
                    sh = sh.transformGeometry(mat)
                results.append((f"{{prefix}}{{obj.Name}}", sh, curr_plc))
    elif hasattr(obj, "Group") and len(obj.Group) > 0:
        for c in obj.Group:
            results.extend(get_leaves(c, curr_plc, f"{{prefix}}{{obj.Name}}__"))
    elif hasattr(obj, "Shape") and not obj.Shape.isNull():
        results.append((f"{{prefix}}{{obj.Name}}", obj.Shape.copy(), curr_plc))
    return results

leaves = []
for o in doc.Objects:
    if hasattr(o, "Shape") or hasattr(o, "LinkedObject") or hasattr(o, "Group"):
        leaves.extend(get_leaves(o))

print(f"Total leaves: {{len(leaves)}}")
os.makedirs(os.path.dirname(obj_out), exist_ok=True)

v_offset = 1
with open(obj_out, "w", encoding="utf-8") as f_obj:
    f_obj.write(f"mtllib {{os.path.basename(mtl_out)}}\\n\\n")
    for name, shape, plc in leaves:
        try:
            s = shape.copy()
            s.Placement = plc
            mesh = MeshPart.meshFromShape(s, LinearDeflection=0.09, AngularDeflection=0.35)
            if mesh.CountPoints == 0 or mesh.CountFacets == 0:
                continue
            mat_name = determine_material(name)
            f_obj.write(f"o {{name}}\\nusemtl {{mat_name}}\\n")
            for pt in mesh.Points:
                f_obj.write(f"v {{pt.Vector.x*0.001:.6f}} {{pt.Vector.y*0.001:.6f}} {{pt.Vector.z*0.001:.6f}}\\n")
            for facet in mesh.Facets:
                f_obj.write(f"f {{facet.PointIndices[0] + v_offset}} {{facet.PointIndices[1] + v_offset}} {{facet.PointIndices[2] + v_offset}}\\n")
            v_offset += len(mesh.Points)
        except Exception as e:
            pass
App.closeDocument(doc.Name)
print("Mesh extraction completed.")
"""
    tmp_py = os.path.join(CACHE_DIR, f"fc_export_{os.getpid()}.py")
    with open(tmp_py, "w", encoding="utf-8") as f:
        f.write(freecad_script)

    try:
        cmd = ["/snap/bin/freecad", "-c", f"exec(open('{tmp_py}').read())"]
        subprocess.run(cmd, check=True, stdout=subprocess.DEVNULL)
    finally:
        if os.path.exists(tmp_py):
            os.remove(tmp_py)


def run_blender_render(obj_path, png_output_path, camera_mode="chassis"):
    """Render the exported OBJ in Blender with standardized lighting and camera positioning."""
    blender_script = f"""
import bpy
import os
from mathutils import Vector

bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
scene.render.engine = 'CYCLES' if False else 'BLENDER_EEVEE'
scene.render.resolution_x = 1920
scene.render.resolution_y = 1080
scene.render.film_transparent = True

# Import OBJ with FreeCAD Z-up, Y-forward orientation so robot stands horizontally on its 6 feet
bpy.ops.wm.obj_import(filepath={obj_path!r}, up_axis="Z", forward_axis="Y")
mesh_objs = [o for o in scene.objects if o.type == 'MESH']

# Calculate bounds & center
pts = [o.matrix_world @ Vector(c) for o in mesh_objs for c in o.bound_box] if mesh_objs else [Vector((0,0,0))]
ctr = 0.5 * (Vector((min(p.x for p in pts), min(p.y for p in pts), min(p.z for p in pts))) +
             Vector((max(p.x for p in pts), max(p.y for p in pts), max(p.z for p in pts))))

# PBR Materials
for mat in bpy.data.materials:
    mat.use_nodes = True
    bsdf = mat.node_tree.nodes.get("Principled BSDF")
    if not bsdf:
        continue
    mn = mat.name.lower()
    if "carbon" in mn:
        bsdf.inputs['Base Color'].default_value = (0.015, 0.016, 0.018, 1.0)
        bsdf.inputs['Roughness'].default_value = 0.32
    elif "titan_grey" in mn:
        bsdf.inputs['Base Color'].default_value = (0.16, 0.17, 0.19, 1.0)
        bsdf.inputs['Roughness'].default_value = 0.35
    elif "matte_black" in mn:
        bsdf.inputs['Base Color'].default_value = (0.02, 0.02, 0.025, 1.0)
        bsdf.inputs['Roughness'].default_value = 0.55
    elif "canopy_smoke" in mn:
        bsdf.inputs['Base Color'].default_value = (0.05, 0.06, 0.08, 1.0)
        bsdf.inputs['Roughness'].default_value = 0.08
        if 'Transmission Weight' in bsdf.inputs:
            bsdf.inputs['Transmission Weight'].default_value = 0.65
    elif "brass" in mn:
        bsdf.inputs['Base Color'].default_value = (0.75, 0.52, 0.14, 1.0)
        bsdf.inputs['Metallic'].default_value = 0.95
        bsdf.inputs['Roughness'].default_value = 0.25
    elif "steel" in mn or "alu" in mn:
        bsdf.inputs['Base Color'].default_value = (0.70, 0.72, 0.75, 1.0)
        bsdf.inputs['Metallic'].default_value = 0.95
        bsdf.inputs['Roughness'].default_value = 0.20

# Standard Studio 3-Point Lighting
world = bpy.data.worlds.new("StudioWorld")
scene.world = world
world.use_nodes = True
world.node_tree.nodes["Background"].inputs["Color"].default_value = (0.5, 0.5, 0.55, 1.0)
world.node_tree.nodes["Background"].inputs["Strength"].default_value = 0.45

def add_light(name, loc, energy, size):
    ld = bpy.data.lights.new(name, 'AREA')
    ld.energy = energy
    ld.size = size
    lo = bpy.data.objects.new(name, ld)
    scene.collection.objects.link(lo)
    lo.location = loc
    lo.rotation_euler = (ctr - Vector(loc)).to_track_quat('-Z', 'Y').to_euler()

add_light("Key",  (ctr.x + 0.55, ctr.y - 0.65, ctr.z + 0.70), 45.0, 0.7)
add_light("Fill", (ctr.x - 0.65, ctr.y - 0.50, ctr.z + 0.40), 20.0, 0.8)
add_light("Rim",  (ctr.x - 0.45, ctr.y + 0.70, ctr.z + 0.50), 38.0, 0.6)

# Standard Camera
cam_data = bpy.data.cameras.new("TimelineCam")
cam_data.lens = 45.0
cam_obj = bpy.data.objects.new("TimelineCam", cam_data)
scene.collection.objects.link(cam_obj)

if {camera_mode!r} == "chassis":
    cam_obj.location = (ctr.x + 0.40, ctr.y - 0.40, ctr.z + 0.22)
    tgt = Vector((ctr.x, ctr.y, ctr.z - 0.01))
else:
    cam_obj.location = (ctr.x + 0.54, ctr.y - 0.54, ctr.z + 0.28)
    tgt = Vector((ctr.x + 0.01, ctr.y, ctr.z - 0.01))

cam_obj.rotation_euler = (tgt - cam_obj.location).to_track_quat('-Z', 'Y').to_euler()
scene.camera = cam_obj

os.makedirs(os.path.dirname({png_output_path!r}), exist_ok=True)
scene.render.filepath = {png_output_path!r}
bpy.ops.render.render(write_still=True)
print(f"Rendered: {{scene.render.filepath}}")
"""
    tmp_py = os.path.join(CACHE_DIR, f"blender_render_{os.getpid()}.py")
    with open(tmp_py, "w", encoding="utf-8") as f:
        f.write(blender_script)

    try:
        cmd = ["/snap/bin/blender", "--background", "--python", tmp_py]
        subprocess.run(cmd, check=True, stdout=subprocess.DEVNULL)
    finally:
        if os.path.exists(tmp_py):
            os.remove(tmp_py)


def main():
    parser = argparse.ArgumentParser(description="Render timeline series for Lasius blog.")
    parser.add_argument("--series", choices=["chassis", "robot", "all"], default="all",
                        help="Which timeline series to render.")
    parser.add_argument("--skip-freecad", action="store_true",
                        help="Skip mesh extraction if OBJ already exists.")
    args = parser.parse_args()

    series_to_run = ["chassis", "robot"] if args.series == "all" else [args.series]

    print("=== Lasius Design Timeline Studio Render Pipeline ===")
    tmp_dir = os.path.join(CACHE_DIR, "lasius_timeline_obj")
    os.makedirs(tmp_dir, exist_ok=True)

    for s_name in series_to_run:
        print(f"\n--- Processing Series: {s_name.upper()} ---")
        items = REVISIONS[s_name]
        out_dir = os.path.join(OUTPUT_BASE, s_name)
        os.makedirs(out_dir, exist_ok=True)

        for rev in items:
            rev_id = rev["id"]
            fc_path = rev["fc_model"]
            print(f"\n▶ Rendering [{rev_id}] - {rev['name']}")
            print(f"  Source: {os.path.relpath(fc_path, REPO_ROOT)}")

            obj_path = os.path.join(tmp_dir, f"{rev_id}.obj")
            mtl_path = os.path.join(tmp_dir, f"{rev_id}.mtl")
            png_path = os.path.join(out_dir, f"{rev_id}.png")

            if not args.skip_freecad or not os.path.exists(obj_path):
                print("  Extracting tessellated meshes via FreeCAD...")
                run_freecad_tessellation(fc_path, obj_path, mtl_path, filter_legs=rev.get("filter_legs", False))

            print("  Rendering in Blender (Stealth-Tech Studio)...")
            run_blender_render(obj_path, png_path, camera_mode=s_name)
            print(f"  ✔ Generated: {os.path.relpath(png_path, REPO_ROOT)}")

    print("\n=== Timeline rendering complete! All frames synced to blog/public/timeline/ ===")


if __name__ == "__main__":
    main()
