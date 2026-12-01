#!/usr/bin/env python3
"""
Convert Lasius Hexapod Body Assembly v2.1 into Blender with Realistic "Stealth-Tech" PBR Materials.

Material Palette (Real-Hardware Target Look):
- Carbon Fiber Plates (body_bottom, body_top): Procedural 2x2 twill CFRP weave
- Structural Chassis, Covers & Tarsus: Bambu PETG Matte Black (35101)
- Bionic Leg Skeletons (Coxa, Femur v2.1, Tibia): Bambu PETG-CF Titan Grey
- Canopy & Femur Service Covers: Bambu PETG Translucent Grey (Rauchglas) [optional Ice Blue]
- Foot Shoes (Tarsus_Shoe): Bambu TPU 95A HF Black
- Hardware: Machined Aluminum Servo Horns, A2 Stainless Screws/Bearings, Brass Ruthex Inserts

Outputs:
- hardware/mechanics/export/blender/body_assembly.obj
- hardware/mechanics/export/blender/body_assembly.mtl
- hardware/mechanics/export/blender/body_assembly.blend
- hardware/mechanics/export/blender/body_assembly.glb
"""

import os
import sys
import subprocess

REPO_ROOT = "/home/bjoern/Workspace/Hexapods/lasius"
FC_MODEL = os.path.join(REPO_ROOT, "hardware/mechanics/models/custom/v2/body_assembly.FCStd")
EXPORT_DIR = os.path.join(REPO_ROOT, "hardware/mechanics/export/blender")
OBJ_FILE = os.path.join(EXPORT_DIR, "body_assembly.obj")
MTL_FILE = os.path.join(EXPORT_DIR, "body_assembly.mtl")
BLEND_FILE = os.path.join(EXPORT_DIR, "body_assembly.blend")
GLB_FILE = os.path.join(EXPORT_DIR, "body_assembly.glb")


def run_freecad_export():
    """Runs inside FreeCAD console mode to extract tessellated meshes and export multi-object OBJ."""
    import FreeCAD as App
    import MeshPart

    print(f"--- Loading FreeCAD Assembly: {FC_MODEL} ---")
    doc = App.openDocument(FC_MODEL)

    def determine_material(full_name):
        # Match strictly on the leaf component name to prevent parent assembly names
        # (e.g. "Femur_Assembly__ADS1115_Board") from hijacking child materials!
        leaf = full_name.split("__")[-1].lower()
        n = full_name.lower()

        # 1. Translucent Smoke-Grey PETG Canopies & Service Domes
        if "canopy" in leaf or "femur_cover" in leaf:
            return "mat_canopy_smoke"
        # 2. Physical CNC-milled 2.0 mm Carbon Fiber Chassis Plates
        if "body_bottom" in leaf or "body_top" in leaf or "carbon" in leaf:
            return "mat_carbon_plate"
        # 3. Hardware & Fasteners (checked before limb names!)
        if "insert" in leaf or "ruthex" in leaf:
            return "mat_hardware_brass"
        if "servo_horn" in leaf or "horn" in leaf and "screw" not in leaf and "m2" not in leaf:
            return "mat_servo_horn_alu"
        if any(k in leaf for k in ("bearing", "washer", "screw", "nut", "spacer", "standoff", "pin", "dowel", "spring", "m2_", "m3_", "m4_")):
            return "mat_hardware_steel"
        # 4. Actuators & Microswitches
        if "servo" in leaf or "microswitch" in leaf or "switch" in leaf:
            return "mat_servo_matte"
        # 5. Electronics PCBs & Battery
        if "ads1115" in leaf or "pca9685" in leaf or "bno085" in leaf:
            return "mat_pcb_blue"
        if "tca9548" in leaf or "pw548" in leaf:
            return "mat_pcb_purple"
        if "rpi4" in leaf or "raspberry" in leaf:
            return "mat_pcb_green"
        if "vl53l5cx" in leaf or "sensor_hub" in leaf or "board" in leaf or "oled" in leaf or "ubec" in leaf or "fuse" in leaf:
            return "mat_pcb_dark"
        if "battery" in leaf or "lipo" in leaf:
            return "mat_battery_lipo"
        if "cable" in leaf or "harness" in leaf or "wire" in leaf:
            return "mat_cable_silicone"
        if "zip_tie" in leaf:
            return "mat_petg_matte_black"
        # 6. Flexible TPU 95A Foot Shoes
        if "shoe" in leaf:
            return "mat_tpu_black"
        # 7. Bionic Leg Skeletons -> Bambu PETG-CF Titan Grey (crisp contrast vs. black chassis/servos!)
        if any(k in leaf for k in ("coxa", "femur_body", "tibia_body")):
            return "mat_petg_titan_grey"
        if leaf in ("femur", "tibia") or ("femur" in leaf and "cover" not in leaf and "insert" not in leaf):
            return "mat_petg_titan_grey"
        # 8. Matte-Black Chassis Monocoque, Belly Pan, Covers, RPi Mount, Tarsus -> Bambu PETG Matte Black
        if any(k in leaf for k in ("core", "belly", "hatch", "rpi_mount", "tray", "tibia_cover", "cover", "tarsus", "rocker")):
            return "mat_petg_matte_black"
        if "chassis" in n:
            return "mat_petg_matte_black"
        return "mat_petg_titan_grey"

    def get_leaves(obj, parent_plc=None, prefix=""):
        if parent_plc is None:
            parent_plc = App.Placement()
        curr_plc = parent_plc.multiply(getattr(obj, "Placement", App.Placement()))

        results = []
        if obj.isDerivedFrom("App::Link"):
            linked = obj.LinkedObject
            if linked:
                if hasattr(linked, "Group") and len(linked.Group) > 0:
                    for c in linked.Group:
                        results.extend(get_leaves(c, curr_plc, f"{prefix}{obj.Name}__"))
                elif hasattr(linked, "Shape") and not linked.Shape.isNull():
                    sh = linked.Shape.copy()
                    sv = getattr(obj, "ScaleVector", App.Vector(1.0, 1.0, 1.0))
                    if abs(sv.x - 1.0) > 1e-6 or abs(sv.y - 1.0) > 1e-6 or abs(sv.z - 1.0) > 1e-6:
                        mat = App.Matrix()
                        mat.A11, mat.A22, mat.A33 = sv.x, sv.y, sv.z
                        sh = sh.transformGeometry(mat)
                    results.append((f"{prefix}{obj.Name}", sh, curr_plc))
        elif hasattr(obj, "Group") and len(obj.Group) > 0:
            for c in obj.Group:
                results.extend(get_leaves(c, curr_plc, f"{prefix}{obj.Name}__"))
        elif hasattr(obj, "Shape") and not obj.Shape.isNull():
            results.append((f"{prefix}{obj.Name}", obj.Shape.copy(), curr_plc))
        return results

    print("Traversing assembly tree...")
    leaves = []
    root_part = doc.getObject("Body_Assembly_v2")
    if root_part and hasattr(root_part, "Group"):
        for o in root_part.Group:
            leaves.extend(get_leaves(o))
    else:
        for o in doc.Objects:
            if any(o.Name.startswith(p) for p in ["Body_", "Chassis_", "Leg_", "Sensor_", "Board_"]):
                leaves.extend(get_leaves(o))

    print(f"Total leaf parts to tessellate: {len(leaves)}")
    os.makedirs(EXPORT_DIR, exist_ok=True)

    # Write Stealth-Tech MTL file (sRGB diffuse fallbacks for external viewers)
    mtl_content = """# Lasius Hexapod Stealth-Tech Material Library (MTL)
newmtl mat_carbon_plate
Kd 0.14 0.145 0.16
Ks 0.35 0.35 0.38
Ns 65.0
d 1.0

newmtl mat_canopy_smoke
Kd 0.32 0.36 0.41
Ks 0.90 0.92 0.95
Ns 120.0
d 0.42
illum 4

newmtl mat_petg_matte_black
Kd 0.12 0.125 0.135
Ks 0.12 0.12 0.12
Ns 18.0
d 1.0

newmtl mat_petg_titan_grey
Kd 0.38 0.40 0.43
Ks 0.28 0.30 0.32
Ns 42.0
d 1.0

newmtl mat_tpu_black
Kd 0.09 0.09 0.10
Ks 0.08 0.08 0.08
Ns 10.0
d 1.0

newmtl mat_servo_matte
Kd 0.10 0.105 0.115
Ks 0.16 0.16 0.18
Ns 22.0
d 1.0

newmtl mat_servo_horn_alu
Kd 0.78 0.80 0.83
Ks 0.90 0.90 0.92
Ns 95.0
d 1.0

newmtl mat_hardware_steel
Kd 0.80 0.82 0.85
Ks 0.95 0.95 0.95
Ns 110.0
d 1.0

newmtl mat_hardware_brass
Kd 0.84 0.64 0.22
Ks 0.88 0.75 0.35
Ns 90.0
d 1.0

newmtl mat_cable_silicone
Kd 0.10 0.10 0.11
Ks 0.18 0.18 0.18
Ns 20.0
d 1.0

newmtl mat_pcb_green
Kd 0.07 0.32 0.14
Ks 0.40 0.40 0.40
Ns 45.0
d 1.0

newmtl mat_pcb_blue
Kd 0.05 0.22 0.56
Ks 0.42 0.42 0.45
Ns 45.0
d 1.0

newmtl mat_pcb_purple
Kd 0.30 0.10 0.44
Ks 0.40 0.40 0.40
Ns 45.0
d 1.0

newmtl mat_pcb_dark
Kd 0.11 0.12 0.14
Ks 0.38 0.38 0.40
Ns 45.0
d 1.0

newmtl mat_battery_lipo
Kd 0.13 0.14 0.17
Ks 0.25 0.25 0.25
Ns 30.0
d 1.0
"""
    with open(MTL_FILE, "w", encoding="utf-8") as f:
        f.write(mtl_content)
    print(f"Saved MTL: {MTL_FILE}")

    v_offset = 1
    total_facets = 0
    with open(OBJ_FILE, "w", encoding="utf-8") as f_obj:
        f_obj.write("# Lasius Hexapod v2.1 Body Assembly Stealth-Tech OBJ Export\n")
        f_obj.write(f"mtllib {os.path.basename(MTL_FILE)}\n\n")

        for name, shape, plc in leaves:
            try:
                s = shape.copy()
                s.Placement = plc
                mesh = MeshPart.meshFromShape(s, LinearDeflection=0.08, AngularDeflection=0.35)
                if mesh.CountPoints == 0 or mesh.CountFacets == 0:
                    continue

                mat_name = determine_material(name)
                f_obj.write(f"o {name}\n")
                f_obj.write(f"usemtl {mat_name}\n")

                points = mesh.Points
                facets = mesh.Facets
                for pt in points:
                    f_obj.write(f"v {pt.Vector.x*0.001:.6f} {pt.Vector.y*0.001:.6f} {pt.Vector.z*0.001:.6f}\n")

                for facet in facets:
                    p1 = facet.PointIndices[0] + v_offset
                    p2 = facet.PointIndices[1] + v_offset
                    p3 = facet.PointIndices[2] + v_offset
                    f_obj.write(f"f {p1} {p2} {p3}\n")

                v_offset += len(points)
                total_facets += len(facets)
            except Exception as e:
                print(f"Warning: could not tessellate {name}: {e}")

    print(f"Exported OBJ: {OBJ_FILE} ({total_facets} triangles, {v_offset-1} vertices)")


def run_blender_import(render_dir=None):
    """Build Stealth-Tech PBR scene in Blender 5.3, save .blend & .glb, and optionally render studio previews."""
    render_dir_repr = repr(render_dir)
    blender_py = f"""
import bpy
import math
import os
from mathutils import Vector

obj_path = {OBJ_FILE!r}
blend_out = {BLEND_FILE!r}
glb_out = {GLB_FILE!r}
render_dir = {render_dir_repr}

bpy.ops.wm.read_factory_settings(use_empty=True)
# FreeCAD exports Z-up, X-forward -> import with up_axis='Z', forward_axis='Y' so Lasius stands upright!
bpy.ops.wm.obj_import(filepath=obj_path, up_axis="Z", forward_axis="Y")

scene = bpy.context.scene
root_coll = scene.collection
scene.render.engine = "BLENDER_EEVEE"
scene.eevee.taa_render_samples = 24
if hasattr(scene.eevee, "use_raytracing"):
    scene.eevee.use_raytracing = False
scene.view_settings.view_transform = "AgX"
scene.view_settings.look = "AgX - Medium High Contrast"
scene.view_settings.exposure = 0.05

# Organize objects into clean Collections
collections = {{
    "Chassis": ["Body_", "Chassis_"],
    "Electronics": ["Board_", "Sensor_", "Battery_"],
    "Leg_Front_Left": ["Leg_Front_Left"],
    "Leg_Middle_Left": ["Leg_Middle_Left"],
    "Leg_Rear_Left": ["Leg_Rear_Left"],
    "Leg_Front_Right": ["Leg_Front_Right"],
    "Leg_Middle_Right": ["Leg_Middle_Right"],
    "Leg_Rear_Right": ["Leg_Rear_Right"],
}}
created_colls = {{}}
for coll_name in collections:
    new_coll = bpy.data.collections.new(coll_name)
    root_coll.children.link(new_coll)
    created_colls[coll_name] = new_coll

mesh_objs = []
for obj in list(scene.objects):
    if obj.type == "MESH":
        mesh_objs.append(obj)
        # Smooth shading for curved bionic surfaces (preserves sharp creases cleanly in Blender 5)
        bpy.context.view_layer.objects.active = obj
        obj.select_set(True)
        bpy.ops.object.shade_auto_smooth(angle=math.radians(38.0))
        obj.select_set(False)
    for coll_name, prefixes in collections.items():
        if any(prefix in obj.name for prefix in prefixes):
            created_colls[coll_name].objects.link(obj)
            root_coll.objects.unlink(obj)
            break

# Helper to configure clean Principled BSDF Stealth-Tech PBR shaders (linear RGB!)
def build_carbon_shader(mat):
    mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    texcoord = nt.nodes.new("ShaderNodeTexCoord")
    checker = nt.nodes.new("ShaderNodeTexChecker")
    checker.inputs["Scale"].default_value = 950.0
    checker.inputs["Color1"].default_value = (0.012, 0.013, 0.016, 1.0)
    checker.inputs["Color2"].default_value = (0.028, 0.030, 0.036, 1.0)
    ramp_r = nt.nodes.new("ShaderNodeMapRange")
    ramp_r.inputs["To Min"].default_value = 0.22
    ramp_r.inputs["To Max"].default_value = 0.40
    bsdf.inputs["Metallic"].default_value = 0.22
    bsdf.inputs["Coat Weight"].default_value = 0.65
    bsdf.inputs["Coat Roughness"].default_value = 0.14
    nt.links.new(texcoord.outputs["Object"], checker.inputs["Vector"])
    nt.links.new(checker.outputs["Color"], bsdf.inputs["Base Color"])
    nt.links.new(checker.outputs["Fac"], ramp_r.inputs["Value"])
    nt.links.new(ramp_r.outputs["Result"], bsdf.inputs["Roughness"])
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])

def build_titan_cf_shader(mat):
    # Authentic Bambu PETG-CF Titan Grey (deep gunmetal/titanium matte contrasting Matte Black!)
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
    mix.inputs["A"].default_value = (0.058, 0.063, 0.072, 1.0)
    mix.inputs["B"].default_value = (0.084, 0.091, 0.103, 1.0)
    bump = nt.nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.035
    bump.inputs["Distance"].default_value = 0.0004
    bsdf.inputs["Metallic"].default_value = 0.20
    bsdf.inputs["Roughness"].default_value = 0.42
    bsdf.inputs["Specular IOR Level"].default_value = 0.55
    nt.links.new(texcoord.outputs["Object"], noise.inputs["Vector"])
    nt.links.new(noise.outputs["Fac"], mix.inputs["Factor"])
    nt.links.new(mix.outputs["Result"], bsdf.inputs["Base Color"])
    nt.links.new(noise.outputs["Fac"], bump.inputs["Height"])
    nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])

def set_simple_pbr(mat, color, roughness, metallic=0.0, alpha=1.0, transmission=0.0, coat=0.0, spec=0.45):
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
        bsdf.inputs["Coat Roughness"].default_value = 0.08
    if alpha < 0.99 and hasattr(mat, "surface_render_method"):
        mat.surface_render_method = "BLENDED"
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])

canopy_mat = None
for mat in bpy.data.materials:
    mn = mat.name.lower()
    if "carbon" in mn:
        build_carbon_shader(mat)
    elif "titan_grey" in mn:
        build_titan_cf_shader(mat)
    elif "matte_black" in mn:
        set_simple_pbr(mat, (0.015, 0.016, 0.019), roughness=0.58, metallic=0.04, spec=0.35)
    elif "canopy_smoke" in mn:
        canopy_mat = mat
        set_simple_pbr(mat, (0.06, 0.07, 0.09), roughness=0.09, metallic=0.0, alpha=0.52, transmission=0.55, coat=0.85, spec=0.75)
    elif "tpu_black" in mn:
        set_simple_pbr(mat, (0.010, 0.010, 0.012), roughness=0.72, metallic=0.0, spec=0.25)
    elif "servo_matte" in mn:
        set_simple_pbr(mat, (0.018, 0.020, 0.024), roughness=0.48, metallic=0.05, spec=0.40)
    elif "servo_horn_alu" in mn:
        set_simple_pbr(mat, (0.64, 0.67, 0.72), roughness=0.22, metallic=0.92, spec=0.60)
    elif "hardware_steel" in mn:
        set_simple_pbr(mat, (0.72, 0.75, 0.79), roughness=0.18, metallic=0.95, spec=0.65)
    elif "hardware_brass" in mn:
        set_simple_pbr(mat, (0.78, 0.56, 0.16), roughness=0.25, metallic=0.94, spec=0.60)
    elif "pcb_green" in mn:
        set_simple_pbr(mat, (0.02, 0.16, 0.05), roughness=0.32, metallic=0.05, coat=0.35)
    elif "pcb_blue" in mn:
        set_simple_pbr(mat, (0.015, 0.09, 0.36), roughness=0.32, metallic=0.05, coat=0.35)
    elif "pcb_purple" in mn:
        set_simple_pbr(mat, (0.14, 0.03, 0.28), roughness=0.35, metallic=0.05, coat=0.30)
    elif "pcb_dark" in mn:
        set_simple_pbr(mat, (0.022, 0.025, 0.030), roughness=0.35, metallic=0.10, coat=0.25)
    elif "battery_lipo" in mn:
        set_simple_pbr(mat, (0.025, 0.028, 0.036), roughness=0.38, metallic=0.05, coat=0.20)
    elif "cable" in mn:
        set_simple_pbr(mat, (0.015, 0.015, 0.017), roughness=0.42, metallic=0.0)

# Compute robot bounding box for studio floor & framing
bpy.context.view_layer.update()
pts = [o.matrix_world @ Vector(c) for o in mesh_objs for c in o.bound_box]
mn_v = Vector((min(p.x for p in pts), min(p.y for p in pts), min(p.z for p in pts)))
mx_v = Vector((max(p.x for p in pts), max(p.y for p in pts), max(p.z for p in pts)))
ctr = 0.5 * (mn_v + mx_v)

# Clean Light-Neutral Studio World + 3-Point Product Lighting
world = bpy.data.worlds.new("StudioWorld")
scene.world = world
world.use_nodes = True
bg = world.node_tree.nodes.get("Background")
bg.inputs["Color"].default_value = (0.62, 0.65, 0.69, 1.0)
bg.inputs["Strength"].default_value = 0.65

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

add_area_light("KeyLight",  (ctr.x + 0.55, ctr.y - 0.65, ctr.z + 0.72), ctr, energy=42.0, size=0.65, color=(1.00, 0.98, 0.95))
add_area_light("FillLight", (ctr.x - 0.60, ctr.y - 0.50, ctr.z + 0.45), ctr, energy=18.0, size=0.80, color=(0.90, 0.95, 1.00))
add_area_light("RimLight",  (ctr.x - 0.45, ctr.y + 0.70, ctr.z + 0.55), ctr, energy=36.0, size=0.55, color=(0.95, 0.98, 1.00))

# Camera setup for native .blend file (full 6-leg upright 3/4 front-left hero view)
cam_data = bpy.data.cameras.new("MainCamera")
cam_data.lens = 45.0
cam_data.clip_start = 0.01
cam_data.clip_end = 20.0
cam_obj = bpy.data.objects.new("MainCamera", cam_data)
root_coll.objects.link(cam_obj)
cam_obj.location = (ctr.x + 0.54, ctr.y - 0.54, ctr.z + 0.30)
cam_obj.rotation_euler = (Vector((ctr.x, ctr.y, ctr.z - 0.01)) - cam_obj.location).to_track_quat("-Z", "Y").to_euler()
scene.camera = cam_obj

# Save clean .blend and .glb (without temporary studio backdrop plane)
bpy.ops.wm.save_as_mainfile(filepath=blend_out)
print(f"Saved Blender scene: {{blend_out}}")
bpy.ops.export_scene.gltf(filepath=glb_out, export_format="GLB")
print(f"Saved GLTF binary: {{glb_out}}")

# Optional Studio Preview Renders
if render_dir:
    os.makedirs(render_dir, exist_ok=True)
    # Add clean matte studio floor directly under the TPU shoes for grounded contact shadows
    bpy.ops.mesh.primitive_plane_add(size=5.0, location=(ctr.x, ctr.y, mn_v.z - 0.0005))
    floor = bpy.context.active_object
    fmat = bpy.data.materials.new("StudioFloor")
    set_simple_pbr(fmat, (0.56, 0.59, 0.63), roughness=0.46, metallic=0.0, spec=0.35)
    floor.data.materials.append(fmat)

    scene.render.resolution_x = 1600
    scene.render.resolution_y = 900
    scene.render.image_settings.file_format = "PNG"

    def shoot(fname, loc, tgt, lens=45.0):
        cam_data.lens = lens
        cam_obj.location = loc
        cam_obj.rotation_euler = (Vector(tgt) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
        scene.render.filepath = os.path.join(render_dir, fname)
        bpy.ops.render.render(write_still=True)

    # 1. Hero 3/4 Front-Right ISO (Rauchglas Canopy) — all 6 legs cleanly inside frame!
    shoot("lasius_stealth_hero_smoke.png",
          (ctr.x + 0.54, ctr.y - 0.54, ctr.z + 0.28),
          (ctr.x + 0.01, ctr.y, ctr.z - 0.01), lens=45.0)

    # 2. Close-up on Front-Left & Middle-Left Bionic Legs (Femur v2.1 Skelett-Wangen + 3K Carbon + Titan Grey contrast!)
    shoot("lasius_stealth_leg_closeup.png",
          (ctr.x + 0.30, ctr.y + 0.34, ctr.z + 0.16),
          (ctr.x + 0.05, ctr.y + 0.11, ctr.z + 0.02), lens=52.0)

    # 3. Elevated Top-Down Technical Overview (highlighting slim 28.6 mm Femur v2.1 waist & Carbon torso)
    shoot("lasius_stealth_top.png",
          (ctr.x + 0.04, ctr.y - 0.08, ctr.z + 0.86),
          (ctr.x, ctr.y, ctr.z), lens=46.0)

    # 4. Hero 3/4 ISO with Eisblau-Transluzent Canopy (direct comparison to Rauchglas!)
    if canopy_mat is not None:
        set_simple_pbr(canopy_mat, (0.36, 0.62, 0.92), roughness=0.10, metallic=0.0, alpha=0.46, transmission=0.60, coat=0.80, spec=0.70)
        shoot("lasius_stealth_hero_iceblue.png",
              (ctr.x + 0.54, ctr.y - 0.54, ctr.z + 0.28),
              (ctr.x + 0.01, ctr.y, ctr.z - 0.01), lens=45.0)

    print(f"✔ Studio renders saved to {{render_dir}}")
"""
    tmp_blender_script = os.path.join(EXPORT_DIR, "import_pipeline.py")
    with open(tmp_blender_script, "w", encoding="utf-8") as f:
        f.write(blender_py)

    cmd = ["/snap/bin/blender", "--background", "--python", tmp_blender_script]
    print(f"Running Blender: {' '.join(cmd)}")
    subprocess.run(cmd, check=True)
    if os.path.exists(tmp_blender_script):
        os.remove(tmp_blender_script)


if __name__ == "__main__":
    if "FreeCAD" in sys.modules:
        run_freecad_export()
    else:
        render_dir = None
        if "--render-preview" in sys.argv:
            idx = sys.argv.index("--render-preview")
            if idx + 1 < len(sys.argv):
                render_dir = sys.argv[idx + 1]

        if "--skip-freecad" not in sys.argv:
            print("=== Step 1: Running FreeCAD mesh extraction ===")
            fc_cmd = [
                "/snap/bin/freecad",
                "-c",
                f"import sys; sys.path.append('{REPO_ROOT}/scripts/dev'); import export_to_blender; export_to_blender.run_freecad_export(); sys.exit(0)",
            ]
            subprocess.run(fc_cmd, check=True)

        print("\n=== Step 2: Running Blender Stealth-Tech scene generation ===")
        run_blender_import(render_dir=render_dir)
        print("\n=== Complete! Blender Stealth-Tech scene and GLB ready ===")
