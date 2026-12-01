# Design Brief: Modular Desk Development Stand (v2.2)

This document defines the user-approved architecture, geometric constraints, target file layout, and acceptance criteria for the modular Lasius v2 Desk Development Stand.

---

## 1. User-Approved Requirements

1. **Dual-Base System (Free-Standing + Clamped):**
   - **Compact Free-Standing 4-Arm X-Star Base (`desk_stand_base.FCStd`):** Single-piece printable within Bambu Lab X2D Dual-Nozzle build volume (`≤ 235.0 × 235.0 × 250.0 mm`, target footprint `230 × 230 mm` → `Ø ~310 mm` diagonal span across rounded arm ends). Designed for free placement anywhere on the desk during robot assembly and wiring. Features 45° bionic Warren-truss arms and 4× round TPU 95A anti-slip pads.
   - **22.1 mm Tabletop C-Clamp + Rigid Crane Mast (`desk_stand_clamp.FCStd` + `desk_stand_column.FCStd`):** Retain the existing 38 mm I-beam C-clamp unchanged (prints flat on its side for continuous XY perimeter loops). Bolt the hollow 6-bay crane-lattice mast (`desk_stand_column.FCStd`, `44.0 × 44.0 × 221.9 mm`, `≤ 235 mm` X2D) directly onto the clamp via `4× DIN 7991 M4×20` + `4× DIN 934 M4` for maximum bending stiffness with zero lower joint play; top terminates in the identical `Ø 44 mm` thrust shoulder + `Ø 26 mm` `360°` swivel spigot.

2. **Dual-Height Modularity (Low X-Star Base + High Clamped Crane Mast):**
   - **Low Assembly Mode (`H_BELLY = 85.0 mm` on X-Star Base):**
     - Free-standing X-Star Base places its `Ø 44 mm` thrust shoulder at `H_SHOULDER = +63.0 mm` above the desk (`Z_DESK_TOP_LOW = -95.00 mm`, `Z_SHOULDER = -32.05 mm`).
   - **High Dynamic/Test Mode (`H_BELLY = 235.0 mm` on Clamped Crane Mast):**
     - Rigidly clamped 6-bay hollow crane-lattice mast brings belly height to `235.0 mm` (`Z_DESK_TOP_HIGH = -245.00 mm`), preserving full leg sweep clearance (`-90°/0°` straight down ≥ `+5.8 mm` above desk).
   - **2-Second Head Swap:** Either head (`Desk_Stand_Cradle` or `Desk_Stand_Leg_Mount`) transfers tool-free between the X-Star Base and the Clamped Crane Mast using the identical `Ø 26 mm` `360°` swivel spigot and 1× M4 lock knob.

3. **360° Swivel Head Interface (PETG Plain Bearing, Zero Extra COTS):**
   - **Unified Cylindrical Spigot:** `Ø 26.00 mm` (`R = 13.00 mm`) × `20.00 mm` engagement height, printed upright for concentric layers and smooth rotation, with a `1.50 × 45°` top lead-in bevel.
   - **Thrust Bearing Shoulder:** Flat `Ø 44.00 mm` (`R = 22.00 mm`) PETG-on-PETG bearing shoulder (`0.05 mm` nominal CAD gap between mating planes).
   - **Female Socket (in Cradle, Leg Mount, and Extension Column bottom):** `Ø 26.30 mm` (`R = 13.15 mm`, `0.15 mm`/side FDM running clearance) with `0.60 × 45°` bottom lead-in chamfer.
   - **Retained Swivel + Pull-Down Clamp + Form-Fit Detents:**
     - Continuous 360° `45°` circumferential retention groove centered near `Z_LOCK_AXIS` (offset slightly downward by `0.35 mm` so tightening the `DIN 933 M4×20` bolt + orange `Desk_Stand_Lock_Knob` creates an axial pull-down clamping force onto the `Ø 44 mm` shoulder).
     - `8 × 45°` deeper conical index dimples inside the groove (every `45°`) so tightening in an index position provides positive rotational form-fit against high torque (especially `1.2 N·m` Coxa torque during single-leg bench tests and column-to-base locking).
     - Loosening the M4 thumbscrew by 1–1.5 turns keeps the head captured (cannot be pulled off accidentally) while allowing smooth 360° rotation without lifting the robot.

4. **Interchangeable Heads (Unchanged Robot Interfaces):**
   - `desk_stand_cradle.FCStd`: Keep exact 4-peg TPU click-in docking geometry at `(±58.0, ±26.55)` and `Z_BELLY_FLOOR = -10.00 mm` (`Chassis_Belly_Pan` unchanged!). Upgrade center hub to `Ø 44 mm` bearing shoulder + `Ø 26.30 mm` socket + M4 lock boss (check zero clearance collision with Belly Pan, Battery Hatch, and legs).
   - `desk_stand_leg_mount.FCStd`: Keep exact 1:1 `Body_Bottom` (`684ZZ`) + `Body_Top` (`4× M2 BCD Ø16`) interface and `±55°` Coxa yaw clearance. Upgrade lower socket hub to `Ø 44 mm` bearing shoulder + `Ø 26.30 mm` socket + M4 lock boss (support-free printing on `Y` flank or upright-compatible; keep within X2D).

---

## 2. Target File Layout

All models under `hardware/mechanics/models/custom/v2/tooling/desk_stand/`:
- `parts/desk_stand_base.FCStd` (1 solid: Compact 4-Arm X-Star Base w/ Ø26 swivel spigot)
- `parts/desk_stand_clamp.FCStd` (1 solid: Unchanged 38 mm I-Beam C-Clamp)
- `parts/desk_stand_column.FCStd` (1 solid: 6-Bay Crane-Lattice Mast w/ 4× M4 clamp flange & Ø26 swivel spigot)
- `parts/desk_stand_cradle.FCStd` (1 solid: Ø26.3 swivel socket + 4-peg belly cradle)
- `parts/desk_stand_leg_mount.FCStd` (1 solid: Ø26.3 swivel socket + Single-Leg C-Yoke)
- `parts/desk_stand_knob.FCStd` (2 clamp solids: M8 Star Knob + M8 Swivel Pressure Cap — always linked together)
- `parts/desk_stand_lock_knob.FCStd` (1 solid: Ø19 M4 Swivel Lock Knob — shared by High, Low & Leg Test)
- `parts/desk_stand_clamp_pads.FCStd` (2 clamp TPU solids: Upper + Lower Clamp Pads — always linked together)
- `parts/desk_stand_cradle_sleeve.FCStd` (1 canonical TPU solid, linked 4× via Placement — High & Low)
- `parts/desk_stand_base_pad.FCStd` (1 canonical Ø24 TPU foot solid, linked 4× via Placement — Low)
- `desk_stand_assembly.FCStd` (High Mode = Clamp + Crane Mast + Cradle, `H = 235 mm`)
- `desk_stand_low_assembly.FCStd` (Low Assembly Mode = Compact X-Star Base + Cradle directly, `H = 85 mm`)
- `desk_stand_docked_assembly.FCStd` (Lasius 25-DoF docked on High Mode, `H = 235 mm`)
- `desk_stand_docked_low_assembly.FCStd` (Lasius 25-DoF docked on Low Assembly Mode, `H = 85 mm`)
- `desk_stand_leg_test_assembly.FCStd` (Clamp + Crane Mast + Leg Mount + v2 Leg, `H = 235 mm`)

Generator script: `hardware/mechanics/scripts/v2/tooling/generate_desk_stand.py`
Link checker: `scripts/dev/check_cad_links.py` (add the 2 new assemblies).

---

## 3. Acceptance Criteria

1. **Zero Manufacturing Exports:** Run generator **without** `--export` (per `STYLE_GUIDE.md §7.3` & `AGENTS.md`).
2. **Valid B-Rep & Bambu Lab X2D Build Volume:** Every custom part has `isValid() == True`, 1 solid per single-part `.FCStd`, and fits within `235.0 × 235.0 × 250.0 mm` (Dual-Nozzle X2D safe margin).
3. **Zero 3D B-Rep Collisions (`0.0000 mm³`):**
   - Internal pairwise check on `desk_stand_assembly`, `desk_stand_low_assembly`, and `desk_stand_leg_test_assembly`.
   - Docked clearances (`Lasius_Assembly_v2` ↔ Stand ↔ Tabletop) on both `desk_stand_docked_assembly` (High) and `desk_stand_docked_low_assembly` (Low, note: in low mode check stand ↔ chassis/belly/hatch and report leg clearance cleanly — in low mode stance legs sit at `Z ≈ -115..-120 mm` if bent down, so verify chassis/belly/coxa vs. stand and note expected stance vs. tucked leg position relative to tabletop!).
   - High-mode extreme leg sweeps (`FL +35°`, `RL -25°`, ML `-90°/0°` straight down ≥ `+5.8 mm` desk margin) and rotational sweep of swivel head (`0°, 45°, 90°, 135°, 180°`).
   - Single-leg test fixture: Left & Right v2 legs at `0°` and `±55°` Coxa yaw + `-90°/0°` straight down.
4. **100% CAD Link Integrity:** `scripts/dev/check_cad_links.py` passes with `0` broken links across all assemblies including the 2 new low-mode assemblies.
5. **Style Guide Compliance:** Follows `hardware/mechanics/STYLE_GUIDE.md` (2.50 mm struts, 45° Warren truss, chamfers/fillets, canonical color coding, centered FreeCAD camera `GuiDocument.xml`).
