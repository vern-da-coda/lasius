#!/usr/bin/env python3
"""
Verify FreeCAD App::Link integrity across all assembly models.
"""

import os
import FreeCAD as App

repo_root = "/home/bjoern/Workspace/Hexapods/lasius"
models_dir = os.path.join(repo_root, "hardware/mechanics/models")

assembly_files = [
    os.path.join(models_dir, "custom/v1/leg_assembly.FCStd"),
    os.path.join(models_dir, "custom/v1/body_assembly.FCStd"),
    os.path.join(models_dir, "custom/v2/subassemblies/chassis_core_assembly.FCStd"),
    os.path.join(models_dir, "custom/v2/subassemblies/chassis_assembly.FCStd"),
    os.path.join(models_dir, "custom/v2/subassemblies/head_assembly.FCStd"),
    os.path.join(models_dir, "custom/v2/subassemblies/gaster_assembly.FCStd"),
    os.path.join(models_dir, "custom/v2/subassemblies/gaster_power_assembly.FCStd"),
    os.path.join(models_dir, "custom/v2/subassemblies/femur_assembly.FCStd"),
    os.path.join(models_dir, "custom/v2/subassemblies/tarsus_assembly.FCStd"),
    os.path.join(models_dir, "custom/v2/subassemblies/tibia_assembly.FCStd"),
    os.path.join(models_dir, "custom/v2/subassemblies/leg_assembly.FCStd"),
    os.path.join(models_dir, "custom/v2/subassemblies/leg_right_assembly.FCStd"),
    os.path.join(models_dir, "custom/v2/body_assembly.FCStd"),
    os.path.join(models_dir, "custom/v2/lasius_assembly.FCStd"),
    os.path.join(models_dir, "custom/v2/lasius_wiring_assembly.FCStd"),
    os.path.join(models_dir, "custom/v2/tooling/desk_stand/desk_stand_assembly.FCStd"),
    os.path.join(models_dir, "custom/v2/tooling/desk_stand/desk_stand_low_assembly.FCStd"),
    os.path.join(models_dir, "custom/v2/tooling/desk_stand/desk_stand_docked_assembly.FCStd"),
    os.path.join(models_dir, "custom/v2/tooling/desk_stand/desk_stand_docked_low_assembly.FCStd"),
    os.path.join(models_dir, "custom/v2/tooling/desk_stand/desk_stand_leg_test_assembly.FCStd"),
    os.path.join(models_dir, "custom/v2/archive/electronics_tray/electronics_tray_assembly.FCStd"),
]

total_links = 0
broken_links = 0

print("=== Verifying CAD Links Across All Assemblies ===")
for asm_path in assembly_files:
    if not os.path.exists(asm_path):
        print(f"File not found: {asm_path}")
        continue
    rel_path = os.path.relpath(asm_path, repo_root)
    doc = App.openDocument(asm_path)
    asm_links = [obj for obj in doc.Objects if obj.isDerivedFrom("App::Link")]
    total_links += len(asm_links)
    asm_broken = 0
    for lnk in asm_links:
        target = lnk.LinkedObject
        if target is None:
            print(f"  ❌ Broken link in {rel_path}: {lnk.Name} ({lnk.Label}) -> None")
            asm_broken += 1
            broken_links += 1
    if asm_broken == 0:
        print(f"  ✅ {rel_path}: {len(asm_links)} links OK")
    # Close all documents (including partially-loaded external dependencies) so
    # subsequent assemblies do not collide with partial-load caches in FreeCAD.
    for d in list(App.listDocuments().values()):
        try:
            App.closeDocument(d.Name)
        except Exception:
            pass

print(f"\n============================================================")
print(f"Total Assemblies Checked: {len(assembly_files)}")
print(f"Total Links Checked:      {total_links}")
print(f"Broken Links:             {broken_links}")
print(f"============================================================")

import sys, os
if broken_links > 0:
    print("❌ Broken CAD links detected!")
    sys.stdout.flush()
    os._exit(1)
else:
    print("✅ All CAD links verified successfully!")
    sys.stdout.flush()
    os._exit(0)
