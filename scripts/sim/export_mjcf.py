#!/usr/bin/env python3
"""
Generate Lasius Hexapod v2 MJCF (`body_assembly.FCStd`) for MuJoCo / MJX Physics Simulation.

Reads (Single Source of Truth — shared with `export_urdf.py`):
- Physical inertias, masses & geometry: hardware/mechanics/export/inertias.json
- Link-local meter-scaled Binary STL meshes: hardware/mechanics/export/urdf/meshes/*.stl

Outputs:
- hardware/mechanics/export/mujoco/lasius.xml

Design Notes:
- References `meshdir="../urdf/meshes"` so zero STL mesh files are duplicated.
- Uses primitive collision geometry (boxes + 6 foot spheres) with `contype`/`conaffinity`
  bitmasks (`robot=1/2`, `ground=2/1`) for fast, artifact-free contacts and future
  MuJoCo MJX (JAX GPU) compatibility.
- Uses `<freejoint/>` on `base_link` (`nq=25, nv=24`) and 18 `<position>` actuators
  calibrated to Reely NR-645 MG BB servos (`forcerange = ±1.1 N·m`).
"""

from __future__ import annotations

import json
import math
from pathlib import Path
import xml.dom.minidom
import xml.etree.ElementTree as ET

REPO_ROOT = Path(__file__).resolve().parent.parent.parent
INERTIAS_PATH = REPO_ROOT / "hardware" / "mechanics" / "export" / "inertias.json"
MJCF_OUT_DIR = REPO_ROOT / "hardware" / "mechanics" / "export" / "mujoco"
MJCF_OUT_PATH = MJCF_OUT_DIR / "lasius.xml"
URDF_MESH_DIR = REPO_ROOT / "hardware" / "mechanics" / "export" / "urdf" / "meshes"


def _fmt3(v) -> str:
    return f"{v[0]:.6f} {v[1]:.6f} {v[2]:.6f}"


def _fmt_inertia(d: dict) -> str:
    return f"{d.get('ixx', 1e-5):.8e} {d.get('iyy', 1e-5):.8e} {d.get('izz', 1e-5):.8e}"


def _add_visual_mesh(body_elem: ET.Element, mesh_name: str, material_name: str) -> None:
    ET.SubElement(
        body_elem,
        "geom",
        {
            "class": "visual",
            "type": "mesh",
            "mesh": mesh_name,
            "material": material_name,
        },
    )


def _add_collision_box(
    body_elem: ET.Element,
    name: str,
    pos_xyz,
    full_size_xyz,
) -> None:
    """Adds a collision box (converting URDF full extents to MuJoCo half-extents)."""
    half_size = [0.5 * s for s in full_size_xyz]
    ET.SubElement(
        body_elem,
        "geom",
        {
            "name": name,
            "class": "collision",
            "type": "box",
            "pos": _fmt3(pos_xyz),
            "size": _fmt3(half_size),
        },
    )


def _compute_nominal_standing_qpos() -> list[float]:
    """
    Computes the neutral v2 bionic ant stance (18 joint angles in URDF/MJCF radians)
    for the MJCF `<keyframe name="stand"/>`.
    """
    import sys

    sys.path.insert(0, str(REPO_ROOT / "software" / "lasius-core" / "src"))
    from lasius.core.motion.gait import GaitType, LegIdentifier, OmniGait
    from lasius.core.motion.kinematics import calculate_leg_ik

    gait = OmniGait(
        gait_type=GaitType.TRIPOD,
        walk_x=0.0,
        walk_y=0.0,
        step_length=40.0,
        step_height=30.0,
        gait_speed=1.0,
        smooth_transitions=True,
    )
    coords = gait.tick()
    leg_order = [
        LegIdentifier.LEFT_FRONT,
        LegIdentifier.LEFT_MIDDLE,
        LegIdentifier.LEFT_REAR,
        LegIdentifier.RIGHT_FRONT,
        LegIdentifier.RIGHT_MIDDLE,
        LegIdentifier.RIGHT_REAR,
    ]
    angles: list[float] = []
    for leg_id in leg_order:
        x, y, z = coords[leg_id]
        c_deg, f_deg, t_deg = calculate_leg_ik(
            x, y, z, coxa_len=56.5, femur_len=100.0, tibia_len=152.6
        )
        angles.extend(
            [
                math.radians(-c_deg),
                math.radians(-f_deg),
                math.radians(t_deg + 90.0),
            ]
        )
    return angles


def build_mjcf(out_path: Path = MJCF_OUT_PATH) -> Path:
    print(f"--- Generating Lasius v2 Body Assembly MJCF for MuJoCo: {out_path} ---")

    with open(INERTIAS_PATH, "r", encoding="utf-8") as f:
        inertias = json.load(f)

    geom = inertias["_geometry"]
    coxa_len = geom["coxa_len_m"]            # 0.0565 m
    femur_len = geom["femur_len_m"]          # 0.1000 m
    foot_pos_l = geom["foot_pos_left_m"]     # Exact compact Kufe sole center (Left)
    foot_pos_r = geom["foot_pos_right_m"]    # Exact compact Kufe sole center (Right)

    mujoco = ET.Element("mujoco", model="lasius_hexapod_v2")

    # -------------------------------------------------------------
    # Compiler & Physics Options (250 Hz physics matching LasiusGymEnv)
    # -------------------------------------------------------------
    ET.SubElement(
        mujoco,
        "compiler",
        {
            "angle": "radian",
            "meshdir": "../urdf/meshes",
            "autolimits": "true",
        },
    )
    ET.SubElement(
        mujoco,
        "option",
        {
            "timestep": "0.004",
            "gravity": "0 0 -9.81",
            "integrator": "implicitfast",
            "solver": "Newton",
            "iterations": "30",
            "noslip_iterations": "3",
        },
    )

    # Viewer visual settings
    visual = ET.SubElement(mujoco, "visual")
    ET.SubElement(visual, "headlight", {"diffuse": "0.65 0.65 0.65", "ambient": "0.3 0.3 0.3", "specular": "0.1 0.1 0.1"})
    ET.SubElement(visual, "rgba", {"haze": "0.12 0.18 0.25 1"})
    ET.SubElement(visual, "global", {"azimuth": "135", "elevation": "-25"})

    # -------------------------------------------------------------
    # Defaults (Clean separation of visual / collision / foot / joint / servo)
    # -------------------------------------------------------------
    default = ET.SubElement(mujoco, "default")
    ET.SubElement(default, "joint", {"limited": "true", "damping": "0.02", "frictionloss": "0.02", "armature": "0.004"})
    ET.SubElement(default, "position", {"kp": "120.0", "kv": "0.35", "forcerange": "-1.10 1.10"})

    def_vis = ET.SubElement(default, "default", {"class": "visual"})
    ET.SubElement(def_vis, "geom", {"contype": "0", "conaffinity": "0", "group": "1"})

    def_col = ET.SubElement(default, "default", {"class": "collision"})
    ET.SubElement(
        def_col,
        "geom",
        {
            "contype": "1",
            "conaffinity": "2",
            "group": "3",
            "condim": "3",
            "friction": "1.2 0.005 0.0001",
            "rgba": "0.80 0.25 0.25 0.25",
        },
    )

    def_foot = ET.SubElement(default, "default", {"class": "foot"})
    ET.SubElement(
        def_foot,
        "geom",
        {
            "contype": "1",
            "conaffinity": "2",
            "group": "2",
            "condim": "3",
            "friction": "1.8 0.005 0.0001",
            "solref": "0.003 1.0",
            "solimp": "0.95 0.99 0.0005",
            "rgba": "0.11 0.12 0.14 1.0",
        },
    )

    # -------------------------------------------------------------
    # Assets: Textures, Materials & Shared STL Meshes
    # -------------------------------------------------------------
    asset = ET.SubElement(mujoco, "asset")
    ET.SubElement(
        asset,
        "texture",
        {
            "type": "skybox",
            "builtin": "gradient",
            "rgb1": "0.28 0.36 0.48",
            "rgb2": "0.08 0.10 0.14",
            "width": "512",
            "height": "3072",
        },
    )
    ET.SubElement(
        asset,
        "texture",
        {
            "type": "2d",
            "name": "groundplane_tex",
            "builtin": "checker",
            "mark": "edge",
            "rgb1": "0.22 0.26 0.30",
            "rgb2": "0.16 0.20 0.24",
            "markrgb": "0.45 0.50 0.55",
            "width": "300",
            "height": "300",
        },
    )
    ET.SubElement(
        asset,
        "material",
        {
            "name": "groundplane_mat",
            "texture": "groundplane_tex",
            "texuniform": "true",
            "texrepeat": "5 5",
            "reflectance": "0.15",
        },
    )
    ET.SubElement(
        asset,
        "material",
        {
            "name": "terrain_mat",
            "rgba": "0.40 0.44 0.38 1.0",
            "specular": "0.15",
            "shininess": "0.2",
        },
    )

    materials = [
        ("carbon_dark",      "0.16 0.16 0.18 1.0", "0.35", "0.4"),
        ("petg_anthracite",  "0.22 0.24 0.27 1.0", "0.30", "0.3"),
        ("petg_graphite",    "0.15 0.17 0.21 1.0", "0.30", "0.3"),
        ("canopy_navy",      "0.18 0.22 0.28 0.35", "0.50", "0.6"),
        ("coxa_navy",        "0.18 0.22 0.28 1.0", "0.35", "0.4"),
        ("femur_navy",       "0.18 0.22 0.28 1.0", "0.35", "0.4"),
        ("tarsus_navy",      "0.18 0.22 0.28 1.0", "0.35", "0.4"),
        ("kufe_dark",        "0.11 0.12 0.14 1.0", "0.35", "0.4"),
        ("servo_matte",      "0.14 0.15 0.18 1.0", "0.20", "0.2"),
        ("pcb_green",        "0.08 0.52 0.24 1.0", "0.25", "0.3"),
        ("pcb_blue",         "0.06 0.38 0.86 1.0", "0.25", "0.3"),
        ("pcb_red",          "0.75 0.15 0.15 1.0", "0.25", "0.3"),
        ("pcb_black",        "0.09 0.10 0.13 1.0", "0.25", "0.3"),
    ]
    for mat_name, rgba, spec, shin in materials:
        ET.SubElement(
            asset,
            "material",
            {"name": mat_name, "rgba": rgba, "specular": spec, "shininess": shin},
        )

    mesh_files = [
        "body_bottom.stl",
        "body_top.stl",
        "chassis_core.stl",
        "chassis_belly_pan.stl",
        "chassis_battery_hatch.stl",
        "chassis_rpi_mount.stl",
        "chassis_canopy.stl",
        "rpi4_model_b.stl",
        "vl53l5cx_board.stl",
        "bno085_board.stl",
    ]
    for h_stl in (
        "head_structure.stl",
        "head_navy.stl",
        "head_mandibles.stl",
        "head_servos.stl",
        "head_camera.stl",
        "head_tof.stl",
    ):
        if (URDF_MESH_DIR / h_stl).is_file():
            mesh_files.append(h_stl)
    for side in ("left", "right"):
        mesh_files.extend(
            [
                f"coxa_{side}.stl",
                f"coxa_servo_{side}.stl",
                f"femur_servo_{side}.stl",
                f"femur_{side}.stl",
                f"femur_cover_{side}.stl",
                f"tibia_{side}.stl",
                f"tibia_cover_{side}.stl",
                f"knee_servo_{side}.stl",
                f"tarsus_{side}.stl",
                f"tarsus_shoe_{side}.stl",
            ]
        )
        if (URDF_MESH_DIR / f"ads1115_{side}.stl").is_file():
            mesh_files.append(f"ads1115_{side}.stl")

    for fname in mesh_files:
        mesh_path = URDF_MESH_DIR / fname
        if not mesh_path.is_file():
            raise FileNotFoundError(f"Expected shared STL mesh not found: {mesh_path}")
        mesh_name = fname[:-4]
        ET.SubElement(asset, "mesh", {"name": mesh_name, "file": fname})

    # -------------------------------------------------------------
    # Worldbody: Lighting, Flat Floor & Floating-Base Robot
    # -------------------------------------------------------------
    worldbody = ET.SubElement(mujoco, "worldbody")
    ET.SubElement(
        worldbody,
        "light",
        {"pos": "0.5 -0.5 1.8", "dir": "-0.25 0.25 -1", "directional": "true", "castshadow": "true"},
    )
    ET.SubElement(
        worldbody,
        "geom",
        {
            "name": "floor",
            "type": "plane",
            "size": "0 0 0.05",
            "material": "groundplane_mat",
            "contype": "2",
            "conaffinity": "1",
            "group": "0",
            "condim": "3",
            "friction": "1.2 0.005 0.0001",
        },
    )

    # 1. Base Link (Full v2 Monocoque Chassis from body_assembly.FCStd)
    # Body origin at Z = 0.064 m -> CoM at Z = 0.096 m (matches PyBullet resetBasePosition 0.098 m)
    base_body = ET.SubElement(worldbody, "body", {"name": "base_link", "pos": "0 0 0.064"})
    ET.SubElement(base_body, "freejoint", {"name": "base_freejoint"})

    chassis_parts_mass_g = sum(
        inertias[k]["mass_g"]
        for k in [
            "body_bottom", "body_top", "chassis_core", "chassis_belly_pan",
            "chassis_battery_hatch", "chassis_rpi_mount", "chassis_canopy",
            "rpi4_model_b", "vl53l5cx_board", "bno085_board",
        ]
    )
    head_keys = ["head_structure", "head_navy", "head_mandibles", "head_servos", "head_camera", "head_tof"]
    head_mass_g = sum(inertias[k]["mass_g"] for k in head_keys if k in inertias)
    core_chassis_g = chassis_parts_mass_g + 165.0 + 95.0
    chassis_mass_kg = (core_chassis_g + head_mass_g) * 1e-3
    if head_mass_g > 0.0:
        hx_m = sum(inertias[k]["mass_g"] * inertias[k]["com_m"][0] for k in head_keys if k in inertias) / head_mass_g
        hz_m = sum(inertias[k]["mass_g"] * inertias[k]["com_m"][2] for k in head_keys if k in inertias) / head_mass_g
        com_x = (head_mass_g * hx_m) / (core_chassis_g + head_mass_g)
        com_z = (core_chassis_g * 0.032 + head_mass_g * hz_m) / (core_chassis_g + head_mass_g)
        chassis_com = [com_x, 0.0, com_z]
        dy_shift = (head_mass_g * 1e-3) * (hx_m - com_x) ** 2 + (core_chassis_g * 1e-3) * (com_x) ** 2
    else:
        chassis_com = [0.0, 0.0, 0.032]
        dy_shift = 0.0
    chassis_inertia = {"ixx": 0.0044, "iyy": 0.0085 + dy_shift, "izz": 0.0115 + dy_shift}

    ET.SubElement(
        base_body,
        "inertial",
        {
            "pos": _fmt3(chassis_com),
            "mass": f"{chassis_mass_kg:.6f}",
            "diaginertia": _fmt_inertia(chassis_inertia),
        },
    )

    # Reference sites matching CAD hardware placements
    ET.SubElement(base_body, "site", {"name": "imu_site", "pos": "0.075000 0.000000 0.058320", "size": "0.005", "rgba": "0.1 0.8 0.2 0.8", "group": "4"})
    ET.SubElement(base_body, "site", {"name": "belly_tof_site", "pos": "-0.058500 0.000000 -0.004000", "size": "0.004", "rgba": "0.9 0.2 0.2 0.8", "group": "4"})

    for mesh_name, mat_name in [
        ("body_bottom", "carbon_dark"),
        ("body_top", "carbon_dark"),
        ("chassis_core", "petg_anthracite"),
        ("chassis_belly_pan", "petg_graphite"),
        ("chassis_battery_hatch", "petg_graphite"),
        ("chassis_rpi_mount", "petg_anthracite"),
        ("chassis_canopy", "canopy_navy"),
        ("rpi4_model_b", "pcb_green"),
        ("vl53l5cx_board", "pcb_red"),
        ("bno085_board", "pcb_black"),
    ]:
        _add_visual_mesh(base_body, mesh_name, mat_name)

    for mesh_name, mat_name in [
        ("head_structure", "petg_anthracite"),
        ("head_navy", "coxa_navy"),
        ("head_mandibles", "kufe_dark"),
        ("head_servos", "servo_matte"),
        ("head_camera", "pcb_green"),
        ("head_tof", "pcb_red"),
    ]:
        if (URDF_MESH_DIR / f"{mesh_name}.stl").is_file():
            _add_visual_mesh(base_body, mesh_name, mat_name)

    _add_collision_box(base_body, "col_base_link", [0.0, 0.0, 0.036], [0.240, 0.120, 0.092])
    if head_mass_g > 0.0:
        _add_collision_box(base_body, "col_head_assembly", [0.185, 0.0, 0.016], [0.110, 0.066, 0.068])

    # 2. Six Modular v2 Legs (Exact body_assembly.FCStd mount points & kinematics)
    legs_info = [
        # id, name, x_m, y_m, z_m, yaw_rad, is_right
        ("lf", "left_front",    0.086,  0.065, 0.01725,  math.radians(45.0),  False),
        ("lm", "left_middle",   0.000,  0.075, 0.01725,  math.radians(90.0),  False),
        ("lr", "left_rear",    -0.086,  0.065, 0.01725,  math.radians(135.0), False),
        ("rf", "right_front",   0.086, -0.065, 0.01725, -math.radians(45.0),  True),
        ("rm", "right_middle",  0.000, -0.075, 0.01725, -math.radians(90.0),  True),
        ("rr", "right_rear",   -0.086, -0.065, 0.01725, -math.radians(135.0), True),
    ]

    coxa_mass = (inertias["coxa"]["mass_g"] + 2.0 * 56.0) * 1e-3
    coxa_com = [0.032, 0.0, 0.004]
    coxa_inertia = {
        "ixx": inertias["coxa"]["inertia_kg_m2"]["ixx"] + 3.5e-5,
        "iyy": inertias["coxa"]["inertia_kg_m2"]["iyy"] + 6.5e-5,
        "izz": inertias["coxa"]["inertia_kg_m2"]["izz"] + 6.5e-5,
    }

    femur_mass = (inertias["femur_body"]["mass_g"] + inertias["femur_cover"]["mass_g"] + 3.0) * 1e-3
    femur_com = [femur_len * 0.50, 0.0, 0.0]
    femur_inertia = {
        "ixx": inertias["femur_body"]["inertia_kg_m2"]["ixx"] + 1.5e-5,
        "iyy": inertias["femur_body"]["inertia_kg_m2"]["iyy"] + 5.0e-5,
        "izz": inertias["femur_body"]["inertia_kg_m2"]["izz"] + 5.5e-5,
    }

    tibia_mass = (
        inertias["tibia"]["mass_g"]
        + inertias["tibia_cover"]["mass_g"]
        + inertias["tarsus"]["mass_g"]
        + inertias["tarsus_shoe"]["mass_g"]
        + 56.0
        + 4.0
    ) * 1e-3
    tibia_com = [0.052, 0.0, 0.005]
    tibia_inertia = {
        "ixx": inertias["tibia"]["inertia_kg_m2"]["ixx"] + 3.5e-5,
        "iyy": inertias["tibia"]["inertia_kg_m2"]["iyy"] + 9.0e-5,
        "izz": inertias["tibia"]["inertia_kg_m2"]["izz"] + 9.0e-5,
    }

    total_robot_kg = chassis_mass_kg + 6.0 * (coxa_mass + femur_mass + tibia_mass + 0.002)

    actuator_elem = ET.SubElement(mujoco, "actuator")

    for leg_id, leg_name, lx, ly, lz, lyaw, is_right in legs_info:
        side = "right" if is_right else "left"

        # --- Coxa ---
        coxa_joint_name = f"{leg_name}_coxa"
        coxa_body = ET.SubElement(
            base_body,
            "body",
            {
                "name": f"link_{leg_id}_coxa",
                "pos": _fmt3([lx, ly, lz]),
                "euler": _fmt3([0.0, 0.0, lyaw]),
            },
        )
        ET.SubElement(
            coxa_body,
            "inertial",
            {"pos": _fmt3(coxa_com), "mass": f"{coxa_mass:.6f}", "diaginertia": _fmt_inertia(coxa_inertia)},
        )
        ET.SubElement(
            coxa_body,
            "joint",
            {
                "name": coxa_joint_name,
                "type": "hinge",
                "axis": "0 0 1",
                "range": f"{math.radians(-45.0):.6f} {math.radians(45.0):.6f}",
            },
        )
        _add_visual_mesh(coxa_body, f"coxa_{side}", "coxa_navy")
        _add_visual_mesh(coxa_body, f"coxa_servo_{side}", "servo_matte")
        _add_visual_mesh(coxa_body, f"femur_servo_{side}", "servo_matte")
        _add_collision_box(coxa_body, f"col_{leg_id}_coxa", [coxa_len * 0.5, 0.0, 0.0], [0.044, 0.030, 0.030])
        ET.SubElement(actuator_elem, "position", {"name": f"act_{coxa_joint_name}", "joint": coxa_joint_name})

        # --- Femur ---
        femur_joint_name = f"{leg_name}_femur"
        femur_offset_y = 0.002500 if is_right else -0.002500
        femur_body = ET.SubElement(
            coxa_body,
            "body",
            {"name": f"link_{leg_id}_femur", "pos": _fmt3([coxa_len, femur_offset_y, 0.0])},
        )
        ET.SubElement(
            femur_body,
            "inertial",
            {"pos": _fmt3(femur_com), "mass": f"{femur_mass:.6f}", "diaginertia": _fmt_inertia(femur_inertia)},
        )
        ET.SubElement(
            femur_body,
            "joint",
            {
                "name": femur_joint_name,
                "type": "hinge",
                "axis": "0 1 0",
                "range": f"{math.radians(-90.0):.6f} {math.radians(90.0):.6f}",
            },
        )
        _add_visual_mesh(femur_body, f"femur_{side}", "femur_navy")
        _add_visual_mesh(femur_body, f"femur_cover_{side}", "femur_navy")
        if (URDF_MESH_DIR / f"ads1115_{side}.stl").is_file():
            _add_visual_mesh(femur_body, f"ads1115_{side}", "pcb_blue")
        _add_collision_box(femur_body, f"col_{leg_id}_femur", [femur_len * 0.5, 0.0, 0.0], [0.072, 0.026, 0.024])
        ET.SubElement(actuator_elem, "position", {"name": f"act_{femur_joint_name}", "joint": femur_joint_name})

        # --- Tibia ---
        tibia_joint_name = f"{leg_name}_tibia"
        tibia_body = ET.SubElement(
            femur_body,
            "body",
            {"name": f"link_{leg_id}_tibia", "pos": _fmt3([femur_len, 0.0, 0.0])},
        )
        ET.SubElement(
            tibia_body,
            "inertial",
            {"pos": _fmt3(tibia_com), "mass": f"{tibia_mass:.6f}", "diaginertia": _fmt_inertia(tibia_inertia)},
        )
        ET.SubElement(
            tibia_body,
            "joint",
            {
                "name": tibia_joint_name,
                "type": "hinge",
                "axis": "0 1 0",
                "range": f"{math.radians(-45.0):.6f} {math.radians(150.0):.6f}",
            },
        )
        _add_visual_mesh(tibia_body, f"tibia_{side}", "petg_anthracite")
        _add_visual_mesh(tibia_body, f"tibia_cover_{side}", "petg_graphite")
        _add_visual_mesh(tibia_body, f"knee_servo_{side}", "servo_matte")
        _add_visual_mesh(tibia_body, f"tarsus_{side}", "tarsus_navy")
        _add_visual_mesh(tibia_body, f"tarsus_shoe_{side}", "kufe_dark")
        y_blade = -0.0025 if is_right else 0.0025
        _add_collision_box(tibia_body, f"col_{leg_id}_tibia", [0.070, y_blade, 0.005], [0.090, 0.016, 0.022])
        ET.SubElement(actuator_elem, "position", {"name": f"act_{tibia_joint_name}", "joint": tibia_joint_name})

        # --- Fixed Foot Contact Point (Flush inside compact Kufe sole) ---
        foot_pos = foot_pos_r if is_right else foot_pos_l
        foot_body = ET.SubElement(
            tibia_body,
            "body",
            {"name": f"link_{leg_id}_foot", "pos": _fmt3(foot_pos)},
        )
        ET.SubElement(
            foot_body,
            "inertial",
            {"pos": "0 0 0", "mass": "0.002000", "diaginertia": "1.0e-06 1.0e-06 1.0e-06"},
        )
        ET.SubElement(
            foot_body,
            "geom",
            {
                "name": f"geom_{leg_id}_foot",
                "class": "foot",
                "type": "sphere",
                "size": "0.004000",
            },
        )

    # -------------------------------------------------------------
    # Keyframe: Ready-to-run neutral v2 stance for direct Viewer launch
    # -------------------------------------------------------------
    stand_angles = _compute_nominal_standing_qpos()
    qpos_str = " ".join(
        [f"{v:.6f}" for v in [0.0, 0.0, 0.064, 1.0, 0.0, 0.0, 0.0] + stand_angles]
    )
    ctrl_str = " ".join([f"{v:.6f}" for v in stand_angles])
    keyframe = ET.SubElement(mujoco, "keyframe")
    ET.SubElement(keyframe, "key", {"name": "stand", "qpos": qpos_str, "ctrl": ctrl_str})

    # Write pretty-formatted MJCF XML
    out_path.parent.mkdir(parents=True, exist_ok=True)
    raw_xml = ET.tostring(mujoco, encoding="utf-8")
    dom = xml.dom.minidom.parseString(raw_xml)
    pretty_xml = dom.toprettyxml(indent="  ")

    out_path.write_text(pretty_xml, encoding="utf-8")
    print(f"✅ Successfully exported v2 Body Assembly MJCF to: {out_path}")
    print(f"   Estimated Total Robot Mass: {total_robot_kg:.3f} kg (Chassis {chassis_mass_kg:.3f} kg + 6x Legs)")
    return out_path


if __name__ == "__main__":
    build_mjcf()
