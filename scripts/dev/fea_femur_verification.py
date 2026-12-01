#!/usr/bin/env python3
"""
Automated 2nd-Order Verification FEA (CalculiX C3D10) of Lasius Femur v2.1
("Skelett-Wangen" Lightweight Monolithic Femur).

Methodology (identical to `fea_coxa_chassis_verification.py`):
- 2nd-order curved tetrahedral mesh (`C3D10`, Gmsh `Mesh.HighOrderOptimize=2`, h = 0.6..3.0 mm)
- Exact Edge-referenced force directions & strict CalculiX `*CLOAD` vector audit (< 5%, < 2 deg)
- Material: PETG (E = 2100 MPa, nu = 0.38, rho = 1270 kg/m^3; Re = 45.0 MPa, Re_fdm = 30.0 MPa)
- Operational Load Cases at Knee Pivot (X = 100.0 mm, Hip X = 0.0 mm Fixed):
  1. LF1: Tripod Gait Vertical Bending (Fz = -15.0 N, k_dyn = 2.0)
  2. LF2a: 3x NR-645 Servo Stall Shock (Fz = -36.0 N -> 3.6 N*m = 3x real 1.2 N*m stall torque)
  3. LF2b: Legacy 10x Overload Benchmark (Fz = -120.0 N -> 12.0 N*m for historical comparison)
  4. LF3: Lateral Slope Traction (Fy = +10.0 N)
"""

import json
import math
import os
import subprocess
import sys
import tempfile
import time

import FreeCAD as App
import Fem
import ObjectsFem
import Part
from femtools.ccxtools import CcxTools
import feminout.importCcxFrdResults as importCcxFrdResults

REPO_ROOT = "/home/bjoern/Workspace/Hexapods/lasius"
WORK_DIR = os.path.join(REPO_ROOT, "hardware/mechanics/export/fea/femur_optimized")
FEMUR_PATH = os.path.join(REPO_ROOT, "hardware/mechanics/models/custom/v2/parts/femur/femur.FCStd")

RE_PETG = 45.0
RE_FDM = 30.0


def build_second_order_mesh(part_shape, max_el=3.0, min_el=0.6):
    gmsh_bin = "/snap/freecad/2904/usr/bin/gmsh"
    if not os.path.exists(gmsh_bin):
        gmsh_bin = "gmsh"
    with tempfile.TemporaryDirectory(prefix="lasius_femur_fea_") as td:
        brep_path = os.path.join(td, "part.brep")
        unv_path = os.path.join(td, "mesh.unv")
        part_shape.exportBrep(brep_path)
        t0 = time.time()
        cmd = [
            gmsh_bin, brep_path, "-3", "-order", "2",
            "-clmax", str(max_el), "-clmin", str(min_el),
            "-algo", "meshadapt",
            "-setnumber", "Mesh.HighOrderOptimize", "2",
            "-setnumber", "Mesh.HighOrderPassMax", "40",
            "-setnumber", "Mesh.OptimizeNetgen", "1",
            "-o", unv_path,
        ]
        r = subprocess.run(cmd, capture_output=True, text=True)
        assert r.returncode == 0 and os.path.exists(unv_path), f"Gmsh failed:\n{r.stderr}"
        fm = Fem.read(unv_path)
        print(f"  Gmsh C3D10 (ho-opt=2, {min_el}..{max_el} mm): {fm.NodeCount} nodes, {fm.VolumeCount} tets in {time.time()-t0:.2f}s")
        assert fm.VolumeCount > 0, "Gmsh produced 0 volume elements!"
        return fm


def add_force_vec(doc, analysis, obj, faces, vec_n, name):
    mag = vec_n.Length
    unit = App.Vector(vec_n.x / mag, vec_n.y / mag, vec_n.z / mag)
    dir_obj = doc.addObject("Part::Feature", f"Dir_{name}")
    dir_obj.Shape = Part.makeLine(App.Vector(0.0, 0.0, 0.0), unit * 10.0)
    doc.recompute()

    f = ObjectsFem.makeConstraintForce(doc, name)
    f.References = [(obj, tuple(faces))]
    f.Force = App.Units.Quantity(f"{mag:.4f} N")
    f.Direction = (dir_obj, ["Edge1"])
    f.Reversed = False
    analysis.addObject(f)
    doc.recompute()
    if f.DirectionVector.dot(unit) < 0.0:
        f.Reversed = True
        doc.recompute()
    assert f.DirectionVector.dot(unit) > 0.999, f"Direction mismatch: {f.DirectionVector} vs {unit}"
    return f


def audit_cload_vector(inp_file, expected_vec):
    sums = [0.0, 0.0, 0.0]
    in_cload = False
    with open(inp_file, "r", encoding="utf-8", errors="ignore") as fh:
        for line in fh:
            s = line.strip()
            if s.upper().startswith("*CLOAD"):
                in_cload = True
                continue
            if s.startswith("*") and not s.startswith("**"):
                in_cload = False
                continue
            if in_cload and s and not s.startswith("**"):
                parts = s.split(",")
                if len(parts) >= 3:
                    dof = int(parts[1])
                    val = float(parts[2])
                    if dof in (1, 2, 3):
                        sums[dof - 1] += val
    applied = App.Vector(sums[0], sums[1], sums[2])
    rel_err = (applied - expected_vec).Length / max(1.0, expected_vec.Length)
    ang_deg = math.degrees(applied.getAngle(expected_vec)) if applied.Length > 1e-6 else 180.0
    print(
        f"  [CLOAD Audit] Applied F=({sums[0]:+.2f}, {sums[1]:+.2f}, {sums[2]:+.2f}) N "
        f"vs Target ({expected_vec.x:+.2f}, {expected_vec.y:+.2f}, {expected_vec.z:+.2f}) N "
        f"(rel_err={rel_err*100:.2f}%, angle={ang_deg:.2f} deg)"
    )
    assert rel_err < 0.05 and ang_deg < 2.0, f"*CLOAD audit FAILED: {sums} vs {expected_vec}"
    return applied.Length


def run_verification_fea():
    os.makedirs(WORK_DIR, exist_ok=True)
    print("=" * 90)
    print("--- Lasius Femur v2.1: 2nd-Order C3D10 Verification FEA (Variant A: Skelett-Wangen) ---")
    print("=" * 90)

    femur_doc = App.openDocument(FEMUR_PATH)
    femur_shape = femur_doc.Femur_Body.Shape.copy()
    App.closeDocument(femur_doc.Name)

    volume_cm3 = femur_shape.Volume / 1000.0
    mass_g = volume_cm3 * 1.27
    print(f"Femur v2.1 Volume: {volume_cm3:.2f} cm^3 | Solid PETG Mass: {mass_g:.2f} g (vs 73.76 g v2.0, 82.02 g v2-base)")

    hip_faces, knee_faces = [], []
    for i, face in enumerate(femur_shape.Faces):
        c = face.CenterOfMass
        if face.Surface.TypeId == "Part::GeomCylinder":
            if abs(c.x) < 5.0 and abs(c.z) < 5.0:
                hip_faces.append(f"Face{i+1}")
            elif abs(c.x - 100.0) < 5.0 and abs(c.z) < 5.0:
                knee_faces.append(f"Face{i+1}")
    print(f"Hip fixed faces ({len(hip_faces)}): {hip_faces}")
    print(f"Knee loaded faces ({len(knee_faces)}): {knee_faces}")
    assert hip_faces and knee_faces, "Failed to locate Hip/Knee cylindrical faces!"

    fem_mesh = build_second_order_mesh(femur_shape, max_el=3.0, min_el=0.6)

    base_cases = [
        ("LF1_Tripod_Gait_Bending",   "LF1: Tripod Gait (-15 N Z)",   App.Vector(0.0,  0.0, -15.0)),
        ("LF3_Lateral_Slope_Traction", "LF3: Lateral Slope (+10 N Y)", App.Vector(0.0, 10.0,   0.0)),
    ]

    solved = {}
    for lc_id, lc_name, f_vec in base_cases:
        print(f"\n>>> Running Verification on {lc_name} ...")
        lc_dir = os.path.join(WORK_DIR, lc_id)
        os.makedirs(lc_dir, exist_ok=True)

        doc = App.newDocument(f"FEA_Opt_{lc_id}")
        femur = doc.addObject("Part::Feature", "Femur")
        femur.Shape = femur_shape
        doc.recompute()

        analysis = ObjectsFem.makeAnalysis(doc, f"Analysis_{lc_id}")
        mat = ObjectsFem.makeMaterialSolid(doc, "PETG_Material")
        md = mat.Material
        md["Name"] = "PETG"
        md["YoungsModulus"] = "2100 MPa"
        md["PoissonRatio"] = "0.38"
        md["Density"] = "1270 kg/m^3"
        mat.Material = md
        analysis.addObject(mat)

        fixed = ObjectsFem.makeConstraintFixed(doc, "Hip_Pivot_Fixed")
        fixed.References = [(femur, tuple(hip_faces))]
        analysis.addObject(fixed)

        add_force_vec(doc, analysis, femur, knee_faces, f_vec, "Knee_Pivot_Force")

        mesh_obj = doc.addObject("Fem::FemMeshObject", "Femur_Gmsh")
        mesh_obj.FemMesh = fem_mesh
        analysis.addObject(mesh_obj)

        solver = ObjectsFem.makeSolverCalculiXCcxTools(doc)
        analysis.addObject(solver)
        doc.recompute()

        fea = CcxTools(solver)
        fea.update_objects()
        fea.setup_working_dir(lc_dir)
        fea.setup_ccx()
        msg = fea.check_prerequisites()
        if msg:
            raise RuntimeError(f"FEA prerequisites error: {msg}")

        t1 = time.time()
        fea.write_inp_file()
        audit_cload_vector(os.path.join(lc_dir, "Femur_Gmsh.inp"), f_vec)
        fea.ccx_run()
        t_solve = time.time() - t1

        frd_file = os.path.join(lc_dir, "Femur_Gmsh.frd")
        res_obj = importCcxFrdResults.importFrd(frd_file, analysis, "CCX_")
        assert res_obj is not None, f"Failed to import {frd_file}"

        stresses = list(res_obj.vonMises)
        disps = list(res_obj.DisplacementLengths)
        node_ids = list(res_obj.NodeNumbers)
        n = len(stresses)
        s_sorted = sorted(stresses)
        s_max = s_sorted[-1]
        s_p995 = s_sorted[int(0.995 * (n - 1))]
        s_mean = sum(stresses) / n
        u_max = max(disps)
        low_pct = 100.0 * sum(1 for s in stresses if s < 5.0) / n

        max_i = stresses.index(s_max)
        pt = fem_mesh.Nodes.get(node_ids[max_i], App.Vector(0, 0, 0))
        hotspot_mm = [round(pt.x, 1), round(pt.y, 1), round(pt.z, 1)]

        solved[lc_id] = {
            "id": lc_id,
            "name": lc_name,
            "sigma_max": round(s_max, 2),
            "sigma_p995": round(s_p995, 2),
            "sigma_mean": round(s_mean, 2),
            "u_max": round(u_max, 4),
            "S_petg": round(RE_PETG / s_max, 2),
            "S_fdm": round(RE_FDM / s_max, 2),
            "S_p995_petg": round(RE_PETG / s_p995, 2),
            "low_stress_ratio": round(low_pct, 1),
            "hotspot_mm": hotspot_mm,
        }
        print(
            f"  CalculiX solved in {t_solve:.2f}s | sigma_max={s_max:.2f} MPa (P99.5={s_p995:.2f}), "
            f"u_max={u_max:.3f} mm, S_PETG={RE_PETG/s_max:.2f}, S_FDM={RE_FDM/s_max:.2f} @ {hotspot_mm}"
        )
        App.closeDocument(doc.Name)

    def scale_lc(base, new_id, new_name, factor):
        sm = base["sigma_max"] * factor
        sp = base["sigma_p995"] * factor
        return {
            "id": new_id,
            "name": new_name,
            "sigma_max": round(sm, 2),
            "sigma_p995": round(sp, 2),
            "sigma_mean": round(base["sigma_mean"] * factor, 2),
            "u_max": round(base["u_max"] * factor, 4),
            "S_petg": round(RE_PETG / sm, 2),
            "S_fdm": round(RE_FDM / sm, 2),
            "S_p995_petg": round(RE_PETG / sp, 2),
            "hotspot_mm": base["hotspot_mm"],
        }

    lf1 = solved["LF1_Tripod_Gait_Bending"]
    lf2a = scale_lc(lf1, "LF2a_Stall_3x", "LF2a: 3x Servo Stall (-36 N Z)", 36.0 / 15.0)
    lf2b = scale_lc(lf1, "LF2b_Legacy_120N", "LF2b: Legacy 10x Overload (-120 N Z)", 120.0 / 15.0)
    lf3 = solved["LF3_Lateral_Slope_Traction"]
    summary = [lf1, lf2a, lf2b, lf3]

    print("\n" + "=" * 102)
    print(f"--- FEMUR v2.1 VERIFICATION FEA SUMMARY ({mass_g:.2f} g solid, {fem_mesh.NodeCount} nodes, {fem_mesh.VolumeCount} C3D10 tets) ---")
    print("=" * 102)
    print(f"{'Load Case':38s} | {'Max Stress':>10s} | {'P99.5':>8s} | {'u_max':>9s} | {'S_PETG':>7s} | {'S_FDM':>6s}")
    print("-" * 102)
    for r in summary:
        print(
            f"{r['name']:38s} | {r['sigma_max']:6.2f} MPa | {r['sigma_p995']:5.2f} MPa | "
            f"{r['u_max']:6.3f} mm | {r['S_petg']:7.2f} | {r['S_fdm']:6.2f}"
        )
    print("=" * 102)

    out_json = os.path.join(WORK_DIR, "femur_v21_fea_summary.json")
    with open(out_json, "w", encoding="utf-8") as f:
        json.dump(
            {
                "volume_cm3": round(volume_cm3, 2),
                "mass_solid_g": round(mass_g, 2),
                "nodes": int(fem_mesh.NodeCount),
                "tets": int(fem_mesh.VolumeCount),
                "load_cases": summary,
            },
            f,
            indent=2,
        )
    print(f"✔ Summary saved -> {out_json}")
    return summary, mass_g


_is_main = (__name__ in ("__main__", "fea_femur_verification")) or (
    len(sys.argv) > 1 and os.path.basename(sys.argv[1]) == os.path.basename(__file__)
)
if _is_main and not getattr(sys, "_fea_femur_verif_ran", False):
    sys._fea_femur_verif_ran = True
    run_verification_fea()
