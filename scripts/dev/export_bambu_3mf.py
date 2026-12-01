#!/usr/bin/env python3
"""
Export canonical Lasius v2 FreeCAD parts to STEP, high-res STL, and ready-to-print
Bambu Studio (.3mf) project files configured for Bambu Lab X2D (0.4 mm Dual-Nozzle).

Usage:
    python3 scripts/dev/export_bambu_3mf.py --part femur
    python3 scripts/dev/export_bambu_3mf.py --part femur --preview-dir /path/to/dir

Notes:
    - Both FreeCAD and Bambu Studio run as Ubuntu snaps without access to /tmp.
      All temporary helper scripts and resolved JSON preset files are placed inside
      `hardware/mechanics/export/timeline_cache/_bambu_export_tmp/` (gitignored) and
      cleaned up automatically after export.
    - Bambu Studio CLI does not recursively resolve `"inherits"` / `"include"` chains
      on externally passed JSON files; this script resolves the complete system BBL
      profile hierarchy before invoking Bambu Studio so every machine, process, and
      filament parameter (layer height, densities, temperatures, gcodes) is 100% authentic.
    - Source `.FCStd` files are opened read-only and never modified.
"""

from __future__ import annotations

import argparse
import json
import os
import shutil
import subprocess
import xml.etree.ElementTree as ET
import zipfile
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any


REPO_ROOT = Path("/home/bjoern/Workspace/Hexapods/lasius")
FREECAD_CMD = Path("/snap/bin/freecad.cmd")
BAMBU_CMD = Path("/snap/bin/bambu-studio")
BBL_PROFILES = Path("/snap/bambu-studio/current/opt/bambu-studio/resources/profiles/BBL")
SNAP_TMP_ROOT = REPO_ROOT / "hardware/mechanics/export/timeline_cache/_bambu_export_tmp"


@dataclass(frozen=True)
class FilamentSpec:
    """Resolved system filament preset + visual preview color."""

    profile_name: str
    color_hex: str


@dataclass(frozen=True)
class PartExportConfig:
    """Export specification for a single canonical Lasius part."""

    part_id: str
    rel_model_path: str
    object_name: str
    rotate_x_deg: float = 0.0
    rotate_y_deg: float = 0.0
    rotate_z_deg: float = 0.0
    linear_deflection: float = 0.02
    angular_deflection: float = 0.10
    machine_name: str = "Bambu Lab X2D 0.4 nozzle"
    base_process_name: str = "0.20mm Standard @BBL X2D"
    process_name: str = "0.20mm Lasius Sweet-Spot @BBL X2D"
    filaments: tuple[FilamentSpec, ...] = (
        FilamentSpec("Bambu PETG HF @BBL X2D 0.4 nozzle", "#3B4252"),   # Anthrazit / Slate Grey
        FilamentSpec("Bambu PLA Basic @BBL X2D 0.4 nozzle", "#00AE42"),  # Support Interface Green
    )
    process_overrides: dict[str, Any] = field(default_factory=dict)
    expected_plate_dims_mm: tuple[float, float, float] | None = None


LASIUS_FEMUR_SWEET_SPOT_OVERRIDES: dict[str, Any] = {
    "curr_bed_type": "Textured PEI Plate",
    "wall_loops": "4",
    "sparse_infill_density": "20%",
    "sparse_infill_pattern": "gyroid",
    "top_shell_layers": "5",
    "bottom_shell_layers": "5",
    # X2D has 6 (extruder_id, extruder_variant) slots: 1..3 Direct Drive (PETG), 4..6 Bowden (PLA)
    "outer_wall_speed": ["100", "100", "100", "50", "50", "50"],
    "enable_support": "1",
    "support_type": "tree(auto)",
    "support_threshold_angle": "30",
    "support_filament": "1",
    "support_interface_filament": "2",
    "support_top_z_distance": "0",
    "support_bottom_z_distance": "0",
    "support_interface_top_layers": "2",
    "support_interface_bottom_layers": "2",
    "support_interface_spacing": "0",
}

PART_CONFIGS: dict[str, PartExportConfig] = {
    "femur": PartExportConfig(
        part_id="femur",
        rel_model_path="custom/v2/parts/femur/femur.FCStd",
        object_name="Femur_Body",
        # Rx(+90°) maps CAD Y=-28.00 mm (flat rear bearing cheek) to Z_min (flat on PEI bed).
        rotate_x_deg=90.0,
        process_overrides=LASIUS_FEMUR_SWEET_SPOT_OVERRIDES,
        expected_plate_dims_mm=(131.6, 31.6, 61.0),
    ),
}


def _index_bbl_profiles(subdir: str) -> dict[str, dict[str, Any]]:
    """Index all BBL system JSON profiles in machine/, process/, or filament/ by `name`."""
    idx: dict[str, dict[str, Any]] = {}
    root = BBL_PROFILES / subdir
    for p in root.rglob("*.json"):
        try:
            data = json.loads(p.read_text(encoding="utf-8"))
        except Exception:
            continue
        name = data.get("name")
        if name:
            idx[name] = data
    return idx


def resolve_bbl_profile(subdir: str, profile_name: str) -> dict[str, Any]:
    """Recursively flatten `"inherits"` and `"include"` from Bambu Studio system profiles."""
    idx = _index_bbl_profiles(subdir)

    def _rec(name: str, seen: set[str]) -> dict[str, Any]:
        if name in seen:
            return {}
        seen.add(name)
        if name not in idx:
            raise FileNotFoundError(f"Missing BBL {subdir} profile in inheritance chain: {name!r}")
        raw = idx[name]
        merged: dict[str, Any] = {}
        parent = raw.get("inherits")
        if parent:
            merged.update(_rec(parent, seen))
        for inc in raw.get("include", []):
            merged.update(_rec(inc, seen))
        for k, v in raw.items():
            if k not in ("inherits", "include"):
                merged[k] = v
        return merged

    resolved = _rec(profile_name, set())
    resolved["instantiation"] = "true"
    return resolved


def run_freecad_export(
    cfg: PartExportConfig,
    fcstd_path: Path,
    step_path: Path,
    stl_path: Path,
    work_dir: Path,
) -> dict[str, Any]:
    """Export analytical STEP and high-resolution binary STL from a FreeCAD document."""
    step_path.parent.mkdir(parents=True, exist_ok=True)
    stl_path.parent.mkdir(parents=True, exist_ok=True)
    meta_path = work_dir / f"fc_meta_{cfg.part_id}.json"
    helper_py = work_dir / f"fc_export_{cfg.part_id}.py"

    helper_code = f"""import json
import os
import sys
import FreeCAD as App
import MeshPart

fcstd_path = {str(fcstd_path)!r}
object_name = {cfg.object_name!r}
step_path = {str(step_path)!r}
stl_path = {str(stl_path)!r}
meta_path = {str(meta_path)!r}
lin_defl = {cfg.linear_deflection!r}
ang_defl = {cfg.angular_deflection!r}

doc = App.openDocument(fcstd_path, True)
obj = doc.getObject(object_name)
if obj is None:
    raise RuntimeError(f"Object '{{object_name}}' not found in {{fcstd_path}}")

shape = obj.Shape
if not shape.isValid() or len(shape.Solids) != 1:
    raise RuntimeError(
        f"Invalid solid for '{{object_name}}': valid={{shape.isValid()}}, solids={{len(shape.Solids)}}"
    )

shape.exportStep(step_path)
mesh = MeshPart.meshFromShape(
    Shape=shape,
    LinearDeflection=lin_defl,
    AngularDeflection=ang_defl,
    Relative=False,
)
mesh.write(stl_path)

bb = shape.BoundBox
meta = {{
    "object_name": object_name,
    "valid": bool(shape.isValid()),
    "solids": len(shape.Solids),
    "volume_mm3": round(float(shape.Volume), 2),
    "solid_mass_petg_g": round(float(shape.Volume) / 1000.0 * 1.27, 2),
    "cad_bbox_mm": {{
        "x": [round(bb.XMin, 3), round(bb.XMax, 3), round(bb.XLength, 3)],
        "y": [round(bb.YMin, 3), round(bb.YMax, 3), round(bb.YLength, 3)],
        "z": [round(bb.ZMin, 3), round(bb.ZMax, 3), round(bb.ZLength, 3)],
    }},
    "mesh_facets": int(mesh.CountFacets),
    "mesh_points": int(mesh.CountPoints),
    "mesh_is_solid": bool(mesh.isSolid()),
}}
with open(meta_path, "w", encoding="utf-8") as fh:
    json.dump(meta, fh, indent=2)

App.closeDocument(doc.Name)
print("FREECAD_EXPORT_OK", json.dumps(meta))
sys.stdout.flush()
os._exit(0)
"""
    helper_py.write_text(helper_code, encoding="utf-8")

    env = os.environ.copy()
    env["PYTHONUNBUFFERED"] = "1"
    res = subprocess.run(
        [str(FREECAD_CMD), str(helper_py)],
        capture_output=True,
        text=True,
        env=env,
        check=False,
    )
    if res.returncode != 0 or not meta_path.exists():
        raise RuntimeError(
            f"FreeCAD export failed (rc={res.returncode}):\nSTDOUT:\n{res.stdout}\nSTDERR:\n{res.stderr}"
        )
    return json.loads(meta_path.read_text(encoding="utf-8"))


def write_resolved_presets(
    cfg: PartExportConfig,
    work_dir: Path,
) -> tuple[Path, Path, list[Path]]:
    """Write fully resolved machine, process (+ overrides), and filament JSON presets."""
    machine_data = resolve_bbl_profile("machine", cfg.machine_name)
    # Keep Prime Tower inside X2D Dual-Nozzle intersection (Nozzle 2 requires X >= 20.5 mm).
    machine_data["default_wipe_tower_pos"] = "0.82x0.88"
    machine_json = work_dir / f"machine_{cfg.part_id}.json"
    machine_json.write_text(json.dumps(machine_data, indent=2), encoding="utf-8")

    process_data = resolve_bbl_profile("process", cfg.base_process_name)
    process_data["name"] = cfg.process_name
    process_data["from"] = "user"
    process_data["inherits"] = cfg.base_process_name
    process_data["wipe_tower_x"] = ["195"]
    process_data["wipe_tower_y"] = ["205"]
    process_data.update(cfg.process_overrides)
    process_json = work_dir / f"process_{cfg.part_id}.json"
    process_json.write_text(json.dumps(process_data, indent=2), encoding="utf-8")

    filament_jsons: list[Path] = []
    for i, fspec in enumerate(cfg.filaments, start=1):
        fdata = resolve_bbl_profile("filament", fspec.profile_name)
        fdata["default_filament_colour"] = [fspec.color_hex]
        fdata["filament_colour"] = [fspec.color_hex]
        fjson = work_dir / f"filament_{i}_{cfg.part_id}.json"
        fjson.write_text(json.dumps(fdata, indent=2), encoding="utf-8")
        filament_jsons.append(fjson)

    return machine_json, process_json, filament_jsons


def run_bambu_slice_export(
    cfg: PartExportConfig,
    stl_path: Path,
    threemf_path: Path,
    machine_json: Path,
    process_json: Path,
    filament_jsons: list[Path],
    work_dir: Path,
    export_png: bool,
) -> tuple[subprocess.CompletedProcess[str], list[Path]]:
    """Invoke Bambu Studio CLI to orient, slice, and package the .3mf (+ optional plate PNG)."""
    threemf_path.parent.mkdir(parents=True, exist_ok=True)
    bambu_out_dir = work_dir / "bambu_out"
    bambu_out_dir.mkdir(parents=True, exist_ok=True)

    cmd = [
        str(BAMBU_CMD),
        "--load-settings",
        f"{machine_json};{process_json}",
        "--load-filaments",
        ";".join(str(p) for p in filament_jsons),
        "--allow-mix-temp",
        "--arrange",
        "1",
        "--ensure-on-bed",
        "--slice",
        "0",
        "--outputdir",
        str(bambu_out_dir),
        "--export-3mf",
        str(threemf_path.name),
    ]
    if abs(cfg.rotate_x_deg) > 1e-6:
        cmd.extend(["--rotate-x", f"{cfg.rotate_x_deg:g}"])
    if abs(cfg.rotate_y_deg) > 1e-6:
        cmd.extend(["--rotate-y", f"{cfg.rotate_y_deg:g}"])
    if abs(cfg.rotate_z_deg) > 1e-6:
        cmd.extend(["--rotate", f"{cfg.rotate_z_deg:g}"])
    cmd.append(str(stl_path))

    res = subprocess.run(cmd, capture_output=True, text=True, check=False)
    generated_3mf = bambu_out_dir / threemf_path.name
    if res.returncode != 0 or not generated_3mf.exists():
        raise RuntimeError(
            f"Bambu Studio CLI failed (rc={res.returncode}):\n"
            f"CMD: {' '.join(cmd)}\nSTDOUT:\n{res.stdout}\nSTDERR:\n{res.stderr}"
        )

    shutil.copy2(generated_3mf, threemf_path)

    png_files: list[Path] = []
    if export_png:
        png_dir = work_dir / "bambu_png"
        png_dir.mkdir(parents=True, exist_ok=True)
        # Bambu Studio requires `--export-png` in a dedicated invocation (no --slice / --export-3mf).
        png_env = os.environ.copy()
        png_env.setdefault("GDK_BACKEND", "x11")
        png_cmd = [
            str(BAMBU_CMD),
            "--export-png",
            "0",
            "--camera-view",
            "0",
            "--outputdir",
            str(png_dir),
            str(generated_3mf),
        ]
        subprocess.run(png_cmd, capture_output=True, text=True, env=png_env, check=False)
        png_files = sorted(png_dir.glob("*.png"))

    return res, png_files


def verify_3mf_archive(
    cfg: PartExportConfig,
    threemf_path: Path,
) -> dict[str, Any]:
    """Inspect and assert all critical settings, plate geometry, and slice metadata in the .3mf."""
    with zipfile.ZipFile(threemf_path, "r") as zf:
        names = set(zf.namelist())
        required_entries = [
            "3D/3dmodel.model",
            "Metadata/project_settings.config",
            "Metadata/plate_1.json",
            "Metadata/slice_info.config",
        ]
        missing = [e for e in required_entries if e not in names]
        if missing:
            raise AssertionError(f"Missing required entries in {threemf_path}: {missing}")

        proj_cfg = json.loads(zf.read("Metadata/project_settings.config").decode("utf-8"))
        plate_json = json.loads(zf.read("Metadata/plate_1.json").decode("utf-8"))
        slice_xml = zf.read("Metadata/slice_info.config").decode("utf-8")
        plate_png_in_zip = [n for n in sorted(names) if n.startswith("Metadata/plate_1") and n.endswith(".png")]

        root = ET.fromstring(slice_xml)
        plate_el = root.find("plate")
        slice_meta: dict[str, str] = {}
        filaments_used: list[dict[str, str]] = []
        warnings_list: list[dict[str, str]] = []
        if plate_el is not None:
            for m in plate_el.findall("metadata"):
                k, v = m.attrib.get("key", ""), m.attrib.get("value", "")
                if k:
                    slice_meta[k] = v
            for f in plate_el.findall("filament"):
                filaments_used.append(dict(f.attrib))
            for w in plate_el.findall("warning"):
                warnings_list.append(dict(w.attrib))

        world_bb = compute_3mf_plate_bbox(zf)

    # Assert key Bambu Lab X2D Dual-Nozzle & Sweet-Spot settings
    checks = {
        "printer_settings_id": cfg.machine_name,
        "layer_height": "0.2",
        "wall_loops": "4",
        "sparse_infill_density": "20%",
        "sparse_infill_pattern": "gyroid",
        "top_shell_layers": "5",
        "bottom_shell_layers": "5",
        "enable_support": "1",
        "support_type": "tree(auto)",
        "support_threshold_angle": "30",
        "support_filament": "1",
        "support_interface_filament": "2",
        "support_top_z_distance": "0",
        "support_bottom_z_distance": "0",
        "support_interface_top_layers": "2",
        "support_interface_spacing": "0",
        "curr_bed_type": "Textured PEI Plate",
    }
    mismatches: list[str] = []
    for k, expected in checks.items():
        actual = proj_cfg.get(k)
        if str(actual) != str(expected):
            mismatches.append(f"{k}: expected={expected!r}, actual={actual!r}")

    if proj_cfg.get("filament_type") != ["PETG", "PLA"]:
        mismatches.append(f"filament_type: expected=['PETG', 'PLA'], actual={proj_cfg.get('filament_type')!r}")

    if abs(world_bb["z"][0]) > 0.05:
        mismatches.append(f"plate Z_min expected 0.00 mm, got {world_bb['z'][0]:.3f} mm")

    if cfg.expected_plate_dims_mm is not None:
        ex, ey, ez = cfg.expected_plate_dims_mm
        ax, ay, az = world_bb["x"][2], world_bb["y"][2], world_bb["z"][2]
        if abs(ax - ex) > 0.5 or abs(ay - ey) > 0.5 or abs(az - ez) > 0.5:
            mismatches.append(
                f"plate dims expected ({ex}, {ey}, {ez}) mm, got ({ax:.2f}, {ay:.2f}, {az:.2f}) mm"
            )

    if len(filaments_used) < 2:
        mismatches.append(
            f"expected 2 active filaments (PETG body/base + PLA support interface), got {filaments_used}"
        )
    else:
        f_by_id = {f.get("id"): f for f in filaments_used}
        if f_by_id.get("1", {}).get("type") != "PETG" or float(f_by_id.get("1", {}).get("used_g", "0")) <= 1.0:
            mismatches.append(f"unexpected filament 1 usage: {f_by_id.get('1')}")
        if f_by_id.get("2", {}).get("type") != "PLA" or float(f_by_id.get("2", {}).get("used_g", "0")) <= 0.1:
            mismatches.append(f"unexpected filament 2 (PLA interface) usage: {f_by_id.get('2')}")

    if mismatches:
        raise AssertionError("3MF verification mismatches:\n  " + "\n  ".join(mismatches))

    return {
        "entries_count": len(names),
        "printer_settings_id": proj_cfg.get("printer_settings_id"),
        "print_settings_id": proj_cfg.get("print_settings_id"),
        "filament_settings_id": proj_cfg.get("filament_settings_id"),
        "filament_type": proj_cfg.get("filament_type"),
        "curr_bed_type": proj_cfg.get("curr_bed_type"),
        "layer_height": proj_cfg.get("layer_height"),
        "outer_wall_speed": proj_cfg.get("outer_wall_speed"),
        "wall_loops": proj_cfg.get("wall_loops"),
        "sparse_infill_density": proj_cfg.get("sparse_infill_density"),
        "sparse_infill_pattern": proj_cfg.get("sparse_infill_pattern"),
        "support_type": proj_cfg.get("support_type"),
        "support_filament": proj_cfg.get("support_filament"),
        "support_interface_filament": proj_cfg.get("support_interface_filament"),
        "support_top_z_distance": proj_cfg.get("support_top_z_distance"),
        "filament_maps": slice_meta.get("filament_maps"),
        "plate_bbox_mm": world_bb,
        "plate_json_bbox_objects": plate_json.get("bbox_objects"),
        "slice_prediction_s": int(slice_meta["prediction"]) if slice_meta.get("prediction") else None,
        "slice_weight_g": float(slice_meta["weight"]) if slice_meta.get("weight") else None,
        "filaments_used": filaments_used,
        "warnings": warnings_list,
        "embedded_plate_pngs": plate_png_in_zip,
    }


def compute_3mf_plate_bbox(zf: zipfile.ZipFile) -> dict[str, list[float]]:
    """Compute exact transformed XYZ bounding box of all build items inside a Bambu 3MF."""
    ns_core = "http://schemas.microsoft.com/3dmanufacturing/core/2015/02"
    ns_prod = "http://schemas.microsoft.com/3dmanufacturing/production/2015/06"

    def parse_transform(t_str: str | None) -> tuple[float, ...]:
        if not t_str:
            return (1.0, 0.0, 0.0, 0.0, 1.0, 0.0, 0.0, 0.0, 1.0, 0.0, 0.0, 0.0)
        vals = [float(x) for x in t_str.split()]
        if len(vals) != 12:
            raise ValueError(f"Unexpected 3MF transform length {len(vals)}: {t_str}")
        return tuple(vals)

    def mat_mul(a: tuple[float, ...], b: tuple[float, ...]) -> tuple[float, ...]:
        def row(m: tuple[float, ...], r: int) -> tuple[float, float, float]:
            return (m[3 * r], m[3 * r + 1], m[3 * r + 2])

        ar0, ar1, ar2, ar3 = row(a, 0), row(a, 1), row(a, 2), row(a, 3)
        br0, br1, br2, br3 = row(b, 0), row(b, 1), row(b, 2), row(b, 3)

        def mul_vec(v: tuple[float, float, float], add_t: bool) -> tuple[float, float, float]:
            x = v[0] * br0[0] + v[1] * br1[0] + v[2] * br2[0] + (br3[0] if add_t else 0.0)
            y = v[0] * br0[1] + v[1] * br1[1] + v[2] * br2[1] + (br3[1] if add_t else 0.0)
            z = v[0] * br0[2] + v[1] * br1[2] + v[2] * br2[2] + (br3[2] if add_t else 0.0)
            return (x, y, z)

        return (
            *mul_vec(ar0, False),
            *mul_vec(ar1, False),
            *mul_vec(ar2, False),
            *mul_vec(ar3, True),
        )

    def load_model_objects(model_zip_path: str) -> dict[str, ET.Element]:
        root = ET.fromstring(zf.read(model_zip_path.lstrip("/")))
        objs: dict[str, ET.Element] = {}
        for obj in root.findall(f".//{{{ns_core}}}object"):
            oid = obj.attrib.get("id")
            if oid:
                objs[oid] = obj
        return objs

    model_cache: dict[str, dict[str, ET.Element]] = {}

    def get_obj(path: str, oid: str) -> ET.Element:
        key = path.lstrip("/")
        if key not in model_cache:
            model_cache[key] = load_model_objects(key)
        return model_cache[key][oid]

    mins = [float("inf"), float("inf"), float("inf")]
    maxs = [float("-inf"), float("-inf"), float("-inf")]

    def visit(model_path: str, oid: str, xf: tuple[float, ...]) -> None:
        obj = get_obj(model_path, oid)
        mesh = obj.find(f"{{{ns_core}}}mesh")
        if mesh is not None:
            verts = mesh.find(f"{{{ns_core}}}vertices")
            if verts is not None:
                m0, m1, m2, m3, m4, m5, m6, m7, m8, tx, ty, tz = xf
                for v in verts.findall(f"{{{ns_core}}}vertex"):
                    vx = float(v.attrib["x"])
                    vy = float(v.attrib["y"])
                    vz = float(v.attrib["z"])
                    wx = vx * m0 + vy * m3 + vz * m6 + tx
                    wy = vx * m1 + vy * m4 + vz * m7 + ty
                    wz = vx * m2 + vy * m5 + vz * m8 + tz
                    if wx < mins[0]: mins[0] = wx
                    if wy < mins[1]: mins[1] = wy
                    if wz < mins[2]: mins[2] = wz
                    if wx > maxs[0]: maxs[0] = wx
                    if wy > maxs[1]: maxs[1] = wy
                    if wz > maxs[2]: maxs[2] = wz
        comps = obj.find(f"{{{ns_core}}}components")
        if comps is not None:
            for c in comps.findall(f"{{{ns_core}}}component"):
                c_path = c.attrib.get(f"{{{ns_prod}}}path", model_path)
                c_oid = c.attrib["objectid"]
                c_xf = parse_transform(c.attrib.get("transform"))
                visit(c_path, c_oid, mat_mul(c_xf, xf))

    root = ET.fromstring(zf.read("3D/3dmodel.model"))
    build = root.find(f"{{{ns_core}}}build")
    if build is not None:
        for item in build.findall(f"{{{ns_core}}}item"):
            oid = item.attrib["objectid"]
            item_xf = parse_transform(item.attrib.get("transform"))
            visit("3D/3dmodel.model", oid, item_xf)

    return {
        "x": [round(mins[0], 3), round(maxs[0], 3), round(maxs[0] - mins[0], 3)],
        "y": [round(mins[1], 3), round(maxs[1], 3), round(maxs[1] - mins[1], 3)],
        "z": [round(mins[2], 3), round(maxs[2], 3), round(maxs[2] - mins[2], 3)],
    }


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Export Lasius FreeCAD parts to STEP, STL, and Bambu Lab X2D .3mf."
    )
    parser.add_argument(
        "--part",
        required=True,
        choices=sorted(PART_CONFIGS.keys()),
        help="Canonical part ID to export.",
    )
    parser.add_argument(
        "--preview-dir",
        type=Path,
        default=None,
        help="Optional directory to save Bambu Studio plate preview PNG(s).",
    )
    args = parser.parse_args()
    cfg = PART_CONFIGS[args.part]

    rel_no_ext = Path(cfg.rel_model_path).with_suffix("")
    fcstd_path = REPO_ROOT / "hardware/mechanics/models" / cfg.rel_model_path
    step_path = REPO_ROOT / "hardware/mechanics/export/step" / rel_no_ext.with_suffix(".step")
    stl_path = REPO_ROOT / "hardware/mechanics/export/stl" / rel_no_ext.with_suffix(".stl")
    threemf_path = REPO_ROOT / "hardware/mechanics/export/3mf" / rel_no_ext.with_suffix(".3mf")

    work_dir = SNAP_TMP_ROOT / cfg.part_id
    if work_dir.exists():
        shutil.rmtree(work_dir)
    work_dir.mkdir(parents=True, exist_ok=True)

    try:
        print(f"=== Exporting '{cfg.part_id}' ({fcstd_path.name}) for Bambu Lab X2D ===")
        fc_meta = run_freecad_export(cfg, fcstd_path, step_path, stl_path, work_dir)
        print(
            f"✔ STEP & STL exported | Facets={fc_meta['mesh_facets']}, Solid={fc_meta['mesh_is_solid']}, "
            f"Vol={fc_meta['volume_mm3']} mm^3 ({fc_meta['solid_mass_petg_g']} g PETG solid)"
        )
        print(f"  STEP: {step_path}")
        print(f"  STL : {stl_path}")

        machine_json, process_json, filament_jsons = write_resolved_presets(cfg, work_dir)
        _, png_files = run_bambu_slice_export(
            cfg,
            stl_path,
            threemf_path,
            machine_json,
            process_json,
            filament_jsons,
            work_dir,
            export_png=(args.preview_dir is not None),
        )
        print(f"✔ Bambu Studio X2D 3MF sliced & saved: {threemf_path}")

        if args.preview_dir is not None:
            args.preview_dir.mkdir(parents=True, exist_ok=True)
            copied_pngs: list[Path] = []
            for p in png_files:
                dst = args.preview_dir / f"{cfg.part_id}_{p.name}"
                shutil.copy2(p, dst)
                copied_pngs.append(dst)
            if not copied_pngs:
                with zipfile.ZipFile(threemf_path, "r") as zf:
                    for name in sorted(zf.namelist()):
                        if name.startswith("Metadata/plate_1") and name.endswith(".png"):
                            dst = args.preview_dir / f"{cfg.part_id}_{Path(name).name}"
                            dst.write_bytes(zf.read(name))
                            copied_pngs.append(dst)
            for p in copied_pngs:
                print(f"✔ Plate preview PNG saved: {p}")
            if not copied_pngs:
                print("ℹ No OpenGL plate PNG produced by headless Bambu Studio snap.")

        ver = verify_3mf_archive(cfg, threemf_path)
        pred_s = ver["slice_prediction_s"] or 0
        hrs, rem = divmod(pred_s, 3600)
        mins, secs = divmod(rem, 60)
        print("=== 3MF Verification Summary ===")
        print(f"  Machine       : {ver['printer_settings_id']} | Bed: {ver['curr_bed_type']}")
        print(f"  Process       : {ver['print_settings_id']} | layer={ver['layer_height']} mm, outer_wall_speed={ver['outer_wall_speed']}")
        print(f"  Filaments     : {ver['filament_settings_id']} ({ver['filament_type']}) | filament_maps={ver['filament_maps']}")
        print(
            f"  Sweet Spot    : walls={ver['wall_loops']}, infill={ver['sparse_infill_density']} "
            f"{ver['sparse_infill_pattern']}, support={ver['support_type']} "
            f"(base={ver['support_filament']}, iface={ver['support_interface_filament']}, z_dist={ver['support_top_z_distance']})"
        )
        bb = ver["plate_bbox_mm"]
        print(
            f"  Plate BBox    : X={bb['x'][0]}..{bb['x'][1]} ({bb['x'][2]} mm), "
            f"Y={bb['y'][0]}..{bb['y'][1]} ({bb['y'][2]} mm), "
            f"Z={bb['z'][0]}..{bb['z'][1]} ({bb['z'][2]} mm)"
        )
        print(f"  Slice Time    : {hrs}h {mins:02d}m {secs:02d}s ({pred_s} s)")
        print(f"  Total Weight  : {ver['slice_weight_g']} g")
        for f in ver["filaments_used"]:
            print(
                f"    Filament {f.get('id')}: {f.get('type')} -> "
                f"{f.get('used_g')} g ({f.get('used_m')} m)"
            )
        if ver["warnings"]:
            print(f"  Slicer Warnings: {ver['warnings']}")
        print("✅ 3MF verification PASSED!")
        return 0
    finally:
        if SNAP_TMP_ROOT.exists():
            shutil.rmtree(SNAP_TMP_ROOT, ignore_errors=True)


if __name__ == "__main__":
    raise SystemExit(main())
