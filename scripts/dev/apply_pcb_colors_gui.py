#!/usr/bin/env python3
"""
Persist Authentic Real-World PCB/Component Colors & Atomic Protected Boards in FreeCAD 1.1 GUI
==============================================================================================
Run inside FreeCAD GUI (e.g., via FreeCAD MCP execute_code):
  1. Converts every multi-component electronic board & sensor COTS file into ONE single
     atomic, protected `Part::Feature` (keeping the exact canonical root object name!)
     with exact per-face `ShapeAppearance` colors preserved for every PCB substrate, IC,
     metal shield, USB 3.0 blue insert, green screw terminal, yellow/red/black servo header,
     gold contact pin, aluminum ultrasonic transducer, coated optical lens, and wire lead.
     -> Single-click Spacebar visibility toggle in Tree View & 3D Viewport!
  2. Persists authentic Style Guide §6 colors on all single-part COTS & regenerated v2
     assemblies while ensuring `OverrideMaterial = False` on every multi-color atomic board.
"""

import FreeCAD as App
import Part

REPO = "/home/bjoern/Workspace/Hexapods/lasius"
COTS = f"{REPO}/hardware/mechanics/models/cots"
V2 = f"{REPO}/hardware/mechanics/models/custom/v2"

# Exact real-world RGB color map by feature name inside COTS & custom boards
FEATURE_COLORS = {
    # Headers & Sockets
    "Collar":                (0.10, 0.10, 0.12),
    "Collar_GND":            (0.10, 0.10, 0.12),
    "Collar_VCC":            (0.80, 0.14, 0.14),
    "Collar_PWM":            (0.92, 0.76, 0.08),
    "Pins":                  (0.88, 0.72, 0.20),
    "Socket_Body":           (0.10, 0.10, 0.12),
    "Solder_Pins":           (0.78, 0.80, 0.84),
    # Raspberry Pi 4 Model B
    "RPi4_PCB":              (0.06, 0.44, 0.18),  # Emerald Green FR4
    "RPi4_SoC_IHS":          (0.84, 0.86, 0.88),  # Satin Chrome BCM2711 IHS
    "RPi4_Components":       (0.76, 0.78, 0.82),  # Brushed Nickel USB/Eth/HDMI/WiFi
    "RPi4_USB3_Blue":        (0.05, 0.35, 0.88),  # Signature USB 3.0 Blue
    "RPi4_ICs_Black":        (0.10, 0.10, 0.12),  # LPDDR4 RAM, AV jack, CSI/DSI
    # PCA9685 16-Channel PWM Controller
    "PCA9685_PCB":           (0.06, 0.32, 0.78),  # Royal Blue FR4
    "PCA9685_IC":            (0.10, 0.10, 0.12),  # Matte Black TSSOP-28
    "PCA9685_Cap_Body":      (0.08, 0.14, 0.28),  # Dark Navy Electrolytic
    "PCA9685_Cap_Top":       (0.82, 0.84, 0.86),  # Brushed Aluminum Cap Top
    "PCA9685_Terminal":      (0.08, 0.62, 0.24),  # Bright Phoenix Green Terminal
    "PCA9685_Term_Screws":   (0.80, 0.82, 0.84),  # Zinc Silver Screws
    # TCA9548A I2C Multiplexer
    "TCA9548A_PCB":          (0.42, 0.14, 0.68),  # Deep Violet/Purple FR4
    "TCA9548A_IC":           (0.10, 0.10, 0.12),
    # Sensor Hub Carrier Board
    "Carrier_PCB":           (0.04, 0.34, 0.22),  # Dark Forest/Teal Green FR4
    "Cap_Electrolytic_Body": (0.08, 0.14, 0.28),
    "Cap_Electrolytic_Top":  (0.82, 0.84, 0.86),
    "Cap_MLCC":              (0.76, 0.56, 0.32),  # Warm Tan SMD Ceramic
    # VL53L5CX 9-Zone ToF
    "VL53L5CX_PCB":          (0.76, 0.10, 0.12),  # SparkFun Crimson Red FR4
    "Optical_Package":       (0.14, 0.11, 0.10),  # Dark Charcoal/Espresso Housing
    "Optical_Lenses":        (0.06, 0.10, 0.26),  # Coated Optical Indigo Glass
    # Adafruit BNO085 9-DOF IMU
    "BNO085_PCB":            (0.07, 0.08, 0.10),  # Adafruit Matte Black FR4
    "BNO085_IC":             (0.24, 0.25, 0.28),  # Slate Grey LGA-28 Contrast
    "BNO085_Crystal":        (0.82, 0.80, 0.72),  # Silver-Gold SMD Crystal
    "STEMMA_QT_Sockets":     (0.92, 0.90, 0.84),  # Cream-White JST-SH
    # ADS1115 16-Bit ADC
    "ADS1115_PCB":           (0.08, 0.44, 0.88),  # Cobalt/Sky Blue FR4
    "ADS1115_IC":            (0.10, 0.10, 0.12),
    # 0.96" I2C OLED Display
    "OLED_PCB":              (0.05, 0.22, 0.56),  # Dark Navy Blue FR4
    "OLED_Glass":            (0.04, 0.05, 0.07),  # Glossy Pitch-Black Glass
    "OLED_Zone_Yellow":      (0.98, 0.82, 0.10),  # Luminous Amber-Yellow
    "OLED_Zone_Blue":        (0.10, 0.76, 0.98),  # Luminous Cyan-Blue
    "OLED_Header_Body":      (0.10, 0.10, 0.12),
    "OLED_Header_Pins":      (0.88, 0.72, 0.20),
    # Raspberry Pi Camera Module 3
    "Cam_PCB":               (0.06, 0.44, 0.18),  # RPi Emerald Green FR4
    "Cam_Module":            (0.10, 0.10, 0.12),  # Black IMX708 Autofocus Module
    "Cam_Lens_Glass":        (0.06, 0.10, 0.24),  # Coated Optical Glass
    "Cam_FFC_Connector":     (0.90, 0.88, 0.82),  # Cream CSI Connector
    # US-100 Ultrasonic Distance Sensor
    "US100_PCB":             (0.06, 0.38, 0.78),  # Medium Cyan-Blue FR4
    "US100_Transducers":     (0.82, 0.84, 0.87),  # Brushed Aluminum Cans
    "US100_Mesh":            (0.24, 0.26, 0.30),  # Dark Metallic Acoustic Mesh
    "US100_Crystal":         (0.84, 0.86, 0.88),  # Polished Silver Oscillator
    "US100_Header":          (0.10, 0.10, 0.12),  # Matte Black Header
    # 3A-6S 5V UBEC
    "UBEC_PCB":              (0.10, 0.54, 0.24),  # Bright Green FR4
    "UBEC_Inductor":         (0.18, 0.19, 0.21),  # Ferrite Charcoal
    "UBEC_Cap":              (0.08, 0.14, 0.28),  # Dark Navy Cap
    "UBEC_Jumper":           (0.05, 0.35, 0.88),  # Blue Jumper Shunt
    "UBEC_Wires_Pos":        (0.82, 0.12, 0.12),  # Red Silicone
    "UBEC_Wires_Neg":        (0.10, 0.10, 0.12),  # Black Silicone
    # Hobbywing 10A UBEC
    "UBEC_HW_Casing":        (0.10, 0.11, 0.14),  # Matte Black CNC Aluminum
    "UBEC_HW_Ferrite":       (0.12, 0.64, 0.28),  # Hobbywing Green Ferrite Ring
    "UBEC_HW_Wires_Pos":     (0.82, 0.12, 0.12),
    "UBEC_HW_Wires_Neg":     (0.10, 0.10, 0.12),
    # 2S LiPo Battery Pack
    "LiPo_Pack":             (0.85, 0.65, 0.10),  # Gold/Amber Pack Wrap
    "LiPo_Collar":           (0.10, 0.10, 0.12),
    "LiPo_Lead_Pos":         (0.82, 0.12, 0.12),
    "LiPo_Lead_Neg":         (0.10, 0.10, 0.12),
    "LiPo_XT60":             (0.95, 0.80, 0.15),  # Amass Yellow XT60
    "LiPo_JST_XH":           (0.92, 0.90, 0.84),  # White JST-XH Balance Plug
    # 6x6 Tactile Pushbutton
    "Button_Body":           (0.20, 0.22, 0.25),
    "Button_Plunger":        (0.85, 0.48, 0.10),
    "Button_Pins":           (0.82, 0.84, 0.86),
}

ATOMIC_BOARDS = [
    (f"{COTS}/rpi4_model_b.FCStd",                       "Raspberry_Pi_4"),
    (f"{COTS}/pca9685_board.FCStd",                      "PCA9685_Board"),
    (f"{COTS}/tca9548a_board.FCStd",                     "TCA9548A_Board"),
    (f"{COTS}/vl53l5cx_board.FCStd",                     "VL53L5CX_Board"),
    (f"{COTS}/bno085_board.FCStd",                       "BNO085_Board"),
    (f"{COTS}/ads1115_board.FCStd",                      "ADS1115_Board"),
    (f"{COTS}/oled_096_i2c.FCStd",                       "OLED_096_I2C"),
    (f"{COTS}/rpi_camera_v3.FCStd",                      "RPi_Camera_v3"),
    (f"{COTS}/ultrasonic_us100.FCStd",                   "Ultrasonic_US100"),
    (f"{COTS}/ubec_3a.FCStd",                            "UBEC_3A"),
    (f"{COTS}/ubec_hobbywing_10a.FCStd",                 "UBEC_Hobbywing_10A"),
    (f"{COTS}/battery_lipo_2s.FCStd",                    "Battery_LiPo_2S"),
    (f"{COTS}/button_tactile_6x6.FCStd",                 "Button_Tactile_6x6"),
    (f"{V2}/parts/chassis/sensor_hub_board.FCStd",       "Sensor_Hub_Board"),
]


def _make_mat(rgb, transparency=0.0):
    m = App.Material()
    m.DiffuseColor = (float(rgb[0]), float(rgb[1]), float(rgb[2]), 1.0)
    m.Transparency = float(transparency)
    return m


def _collect_colored_leaves(obj, parent_pl=App.Placement(), out=None):
    if out is None:
        out = []
    pl = parent_pl.multiply(obj.Placement) if hasattr(obj, "Placement") else parent_pl
    if obj.TypeId == "App::Part":
        for ch in obj.Group:
            _collect_colored_leaves(ch, pl, out)
    elif obj.TypeId == "App::Link":
        tgt = obj.LinkedObject
        if tgt is not None:
            _collect_colored_leaves(tgt, pl, out)
    elif obj.isDerivedFrom("Part::Feature") and obj.Shape and not obj.Shape.isNull():
        col = FEATURE_COLORS.get(obj.Name, (0.65, 0.65, 0.68))
        sh = obj.Shape.copy()
        if parent_pl != App.Placement():
            sh.Placement = parent_pl.multiply(sh.Placement)
        out.append((sh, col))
    return out


def flatten_board_to_atomic_multicolor(fcstd_path, root_name):
    doc = App.openDocument(fcstd_path)
    root = doc.getObject(root_name)
    if root is None:
        raise RuntimeError(f"Root {root_name} not found in {fcstd_path}")
    if root.TypeId == "Part::Feature":
        # Already flattened; close cleanly
        App.closeDocument(doc.Name)
        print(f"✔ Already atomic: {root_name}")
        return
    label = root.Label
    leaves = _collect_colored_leaves(root)
    if not leaves:
        raise RuntimeError(f"No leaf shapes in {fcstd_path}")
    shapes = [s for s, _ in leaves]
    mats = []
    for sh, rgb in leaves:
        m = _make_mat(rgb)
        for _ in sh.Faces:
            mats.append(m)
    comp = Part.makeCompound(shapes)
    assert len(comp.Faces) == len(mats), f"Face/Material mismatch in {root_name}: {len(comp.Faces)} vs {len(mats)}"
    n_faces = len(comp.Faces)
    n_cols = len(set(tuple(round(c, 2) for c in m.DiffuseColor) for m in mats))

    # Close original & any auto-opened linked header docs cleanly BEFORE creating fresh atomic doc!
    for dn in list(App.listDocuments().keys()):
        try:
            App.closeDocument(dn)
        except Exception:
            pass

    doc_new = App.newDocument(f"atomic_{root_name}")
    atomic = doc_new.addObject("Part::Feature", root_name)
    atomic.Label = label
    atomic.Shape = comp
    if hasattr(atomic, "ViewObject") and atomic.ViewObject is not None:
        atomic.ViewObject.ShapeAppearance = mats
        atomic.ViewObject.DisplayMode = "Flat Lines"
        atomic.ViewObject.Visibility = True
    doc_new.recompute()
    doc_new.saveAs(fcstd_path)
    App.closeDocument(doc_new.Name)
    print(f"✔ Atomic multi-color board: {root_name:22s} ({n_faces:4d} faces, {n_cols} distinct colors)")


SINGLE_PART_COLORS = [
    (f"{COTS}/screw_m3x6_countersunk.FCStd",  "M3x6_Senkkopfschraube",  (0.78, 0.80, 0.84)),
    (f"{COTS}/screw_m3x8_countersunk.FCStd",  "M3x8_Senkkopfschraube",  (0.78, 0.80, 0.84)),
    (f"{COTS}/screw_m3x10_countersunk.FCStd", "M3x10_Senkkopfschraube", (0.78, 0.80, 0.84)),
    (f"{COTS}/screw_m3x6_button_head.FCStd",  "M3x6_Linsenkopfschraube",(0.78, 0.80, 0.84)),
    (f"{COTS}/screw_m3x12_button_head.FCStd", "M3x12_Linsenkopfschraube",(0.78, 0.80, 0.84)),
    (f"{COTS}/screw_m3x16_button_head.FCStd", "M3x16_Linsenkopfschraube",(0.78, 0.80, 0.84)),
    (f"{COTS}/nut_m3_din934.FCStd",           "M3_Sechskantmutter",     (0.78, 0.80, 0.84)),
    (f"{COTS}/screw_m25x5_button_head.FCStd", "M25x5_Linsenkopfschraube",(0.78, 0.80, 0.84)),
    (f"{COTS}/screw_m25x4_nylon_button_head.FCStd", "M25x4_Nylon_Linsenkopfschraube", (0.94, 0.93, 0.88)),
    (f"{COTS}/screw_m2_button_head.FCStd",    "M2_Linsenkopfschraube",  (0.78, 0.80, 0.84)),
    (f"{COTS}/screw_m2x4_button_head.FCStd",  "M2x4_Linsenkopfschraube",(0.78, 0.80, 0.84)),
    (f"{COTS}/screw_m2_countersunk.FCStd",    "M2_Senkkopfschraube",    (0.78, 0.80, 0.84)),
    (f"{COTS}/screw_m4x20_countersunk.FCStd", "M4x20_Senkkopfschraube", (0.78, 0.80, 0.84)),
    (f"{COTS}/screw_m4x25_countersunk.FCStd", "M4x25_Senkkopfschraube", (0.78, 0.80, 0.84)),
    (f"{COTS}/insert_m2_ruthex.FCStd",        "Ruthex_M2_Insert",       (0.85, 0.70, 0.20)),
    (f"{COTS}/standoff_m3x50_round.FCStd",    "Standoff_M3x50_Round",   (0.76, 0.78, 0.82)),
    (f"{COTS}/magnet_5x2.FCStd",              "Magnet_5x2",             (0.78, 0.80, 0.84)),
    (f"{COTS}/pushrod_m3_heavy_duty.FCStd",   "Pushrod_M3_Heavy_Duty",  (0.76, 0.79, 0.83)),
    (f"{COTS}/servo_mz996.FCStd",             "Servo_MZ996",            (0.10, 0.10, 0.12)),
    (f"{COTS}/servo_mz996_horn.FCStd",        "Servo_MZ996_Horn",       (0.16, 0.16, 0.18)),
    (f"{COTS}/servo_mz996_disc.FCStd",        "Servo_MZ996_Disc",       (0.16, 0.16, 0.18)),
    (f"{COTS}/xt60e_m.FCStd",                 "Inlet_XT60E_M",          (0.95, 0.80, 0.15)),
    (f"{COTS}/fuse_mini_atm.FCStd",           "Fuse_Mini_ATM",          (0.90, 0.90, 0.92)),
    (f"{COTS}/switch_mini_slide.FCStd",       "Switch_Mini_Slide",      (0.18, 0.18, 0.20)),
    (f"{COTS}/led_3mm.FCStd",                 "LED_3mm",                (0.12, 0.85, 0.30)),
    (f"{V2}/parts/chassis/chassis_core_lower.FCStd", "Chassis_Core_Lower", (0.20, 0.22, 0.25)),
    (f"{V2}/parts/chassis/chassis_core_upper.FCStd", "Chassis_Core_Upper", (0.25, 0.28, 0.32)),
    (f"{V2}/parts/chassis/chassis_rpi_mount.FCStd",  "Chassis_RPi_Mount",  (0.24, 0.24, 0.28)),
    (f"{V2}/parts/chassis/chassis_canopy.FCStd",     "Chassis_Canopy",     (0.18, 0.22, 0.28)),
    (f"{V2}/parts/head/head_mount.FCStd",     "Head_Mount",             (0.20, 0.22, 0.25)),
    (f"{V2}/parts/head/head_cardan.FCStd",    "Head_Cardan",            (0.18, 0.22, 0.28)),
    (f"{V2}/parts/head/head_platform.FCStd",  "Head_Platform",          (0.20, 0.22, 0.25)),
    (f"{V2}/parts/head/head_cover.FCStd",     "Head_Cover",             (0.15, 0.15, 0.18)),
    (f"{V2}/parts/head/head_mandible_base.FCStd", "Head_Mandible_Base", (0.20, 0.22, 0.25)),
    (f"{V2}/parts/head/head_mandible_cap.FCStd",  "Head_Mandible_Cap",  (0.20, 0.22, 0.25)),
    (f"{V2}/parts/head/head_mandible_gear_left.FCStd",  "Head_Mandible_Gear_Left",  (0.18, 0.22, 0.28)),
    (f"{V2}/parts/head/head_mandible_gear_right.FCStd", "Head_Mandible_Gear_Right", (0.18, 0.22, 0.28)),
    (f"{V2}/parts/head/head_mandible_left.FCStd",  "Head_Mandible_Left",  (0.11, 0.12, 0.14)),
    (f"{V2}/parts/head/head_mandible_right.FCStd", "Head_Mandible_Right", (0.11, 0.12, 0.14)),
    (f"{V2}/parts/coxa/coxa.FCStd",           "Coxa",                   (0.18, 0.22, 0.28)),
    (f"{V2}/parts/femur/femur.FCStd",         "Femur_Body",             (0.18, 0.22, 0.28)),
    (f"{V2}/parts/femur/femur_cover.FCStd",   "Femur_Cover",            (0.18, 0.22, 0.28)),
    (f"{V2}/parts/tibia/tibia.FCStd",         "Tibia_Body",             (0.22, 0.22, 0.24)),
    (f"{V2}/parts/tibia/tibia_cover.FCStd",   "Tibia_Cover",            (0.26, 0.26, 0.30)),
]

# Assembly link color/transparency styling (explicit None -> OverrideMaterial=False for atomic multi-color boards!)
ASSEMBLY_LINK_STYLES = {
    f"{V2}/subassemblies/chassis_core_assembly.FCStd": {
        "Chassis_Core_Lower":  ((0.20, 0.22, 0.25), 0),
        "Chassis_Core_Upper":  ((0.25, 0.28, 0.32), 0),
        "Board_PCA9685_Left":  (None, 0),
        "Board_PCA9685_Right": (None, 0),
        "Board_Sensor_Hub":    (None, 0),
        "Board_TCA9548A":      (None, 0),
        "Battery_LiPo_2S":     (None, 0),
    },
    f"{V2}/subassemblies/chassis_assembly.FCStd": {
        "Body_Bottom":           ((0.16, 0.16, 0.18), 0),
        "Body_Top":              ((0.16, 0.16, 0.18), 0),
        "Chassis_Belly_Pan":     ((0.26, 0.26, 0.30), 0),
        "Chassis_Battery_Hatch": ((0.28, 0.30, 0.34), 0),
        "Chassis_RPi_Mount":     ((0.24, 0.24, 0.28), 0),
        "Chassis_Canopy":        ((0.18, 0.22, 0.28), 0),
        "Switch_Master_3P3T":    ((0.78, 0.18, 0.18), 0),
        "LED_Status_5V_Green":   ((0.12, 0.85, 0.30), 0),
        "LED_Status_6V_Red":     ((0.92, 0.16, 0.14), 0),
        "Fuse_Mini_ATM_25A":     ((0.90, 0.90, 0.92), 0),
        "Board_RPi4":            (None, 0),
        "Sensor_VL53L5CX_ToF":   (None, 0),
        "Sensor_BNO085_IMU":     (None, 0),
        "Display_OLED_096_HUD":  (None, 0),
        "Button_Safe_Shutdown":  (None, 0),
        "UBEC_3A_Pi":            (None, 0),
        "UBEC_Hobbywing_Left":   (None, 0),
        "UBEC_Hobbywing_Right":  (None, 0),
    },
    f"{V2}/subassemblies/head_assembly.FCStd": {
        "Head_Mount":          ((0.20, 0.22, 0.25), 0),
        "Head_Cardan":         ((0.18, 0.22, 0.28), 0),
        "Head_Platform":       ((0.20, 0.22, 0.25), 0),
        "Head_Cover":          ((0.15, 0.15, 0.18), 0),
        "Head_Mandible_Base":  ((0.20, 0.22, 0.25), 0),
        "Head_Mandible_Cap":   ((0.20, 0.22, 0.25), 0),
        "Head_Mandible_Gear_Left":  ((0.18, 0.22, 0.28), 0),
        "Head_Mandible_Gear_Right": ((0.18, 0.22, 0.28), 0),
        "Head_Mandible_Left":  ((0.11, 0.12, 0.14), 0),
        "Head_Mandible_Right": ((0.11, 0.12, 0.14), 0),
        "RPi_Camera_v3":       (None, 0),
        "Front_ToF_VL53L5CX":  (None, 0),
    },
    f"{V2}/subassemblies/femur_assembly.FCStd": {
        "Femur_Body":    ((0.18, 0.22, 0.28), 0),
        "Femur_Cover":   ((0.18, 0.22, 0.28), 0),
        "ADS1115_Board": (None, 0),
    },
    f"{V2}/subassemblies/tibia_assembly.FCStd": {
        "Tibia_Body":       ((0.22, 0.22, 0.24), 0),
        "Tibia_Cover":      ((0.26, 0.26, 0.30), 0),
        "Knee_Servo_Body":  ((0.28, 0.30, 0.36), 0),
        "Knee_Servo_Horn":  ((0.75, 0.76, 0.78), 0),
    },
    f"{V2}/subassemblies/leg_assembly.FCStd": {
        "Coxa":             ((0.18, 0.22, 0.28), 0),
        "Coxa_Servo":       ((0.28, 0.30, 0.36), 0),
        "Femur_Servo_Body": ((0.28, 0.30, 0.36), 0),
        "Femur_Servo_Horn": ((0.75, 0.76, 0.78), 0),
    },
    f"{V2}/subassemblies/leg_right_assembly.FCStd": {
        "Coxa":             ((0.18, 0.22, 0.28), 0),
        "Femur_Body":       ((0.18, 0.22, 0.28), 0),
        "Femur_Cover":      ((0.18, 0.22, 0.28), 0),
        "ADS1115_Board":    (None, 0),
        "Tibia_Body":       ((0.22, 0.22, 0.24), 0),
        "Tibia_Cover":      ((0.26, 0.26, 0.30), 0),
        "Coxa_Servo":       ((0.28, 0.30, 0.36), 0),
        "Femur_Servo_Body": ((0.28, 0.30, 0.36), 0),
        "Femur_Servo_Horn": ((0.75, 0.76, 0.78), 0),
        "Knee_Servo_Body":  ((0.28, 0.30, 0.36), 0),
        "Knee_Servo_Horn":  ((0.75, 0.76, 0.78), 0),
    },
    f"{V2}/body_assembly.FCStd": {},
    f"{V2}/lasius_assembly.FCStd": {},
}


def run_all():
    for path, root_name in ATOMIC_BOARDS:
        flatten_board_to_atomic_multicolor(path, root_name)

    for path, obj_name, rgb in SINGLE_PART_COLORS:
        doc = App.openDocument(path)
        obj = doc.getObject(obj_name)
        if obj and hasattr(obj, "ViewObject") and obj.ViewObject:
            obj.ViewObject.ShapeAppearance = [_make_mat(rgb)]
            obj.ViewObject.Visibility = True
        doc.recompute()
        doc.save()
        App.closeDocument(doc.Name)
    print(f"✔ Persisted single-part colors on {len(SINGLE_PART_COLORS)} parts.")

    for asm_path, style_map in ASSEMBLY_LINK_STYLES.items():
        doc = App.openDocument(asm_path)
        for o in doc.Objects:
            if o.TypeId in ("App::Origin", "App::Plane", "App::Line", "App::Point"):
                o.Visibility = False
                if hasattr(o, "ViewObject") and o.ViewObject:
                    o.ViewObject.Visibility = False
            elif o.TypeId in ("App::Part", "App::Link"):
                o.Visibility = True
                vo = o.ViewObject
                if vo:
                    vo.Visibility = True
                    if o.TypeId == "App::Link" and o.Name in style_map:
                        rgb, transp = style_map[o.Name]
                        if rgb is None:
                            vo.OverrideMaterial = False
                        else:
                            vo.OverrideMaterial = True
                            vo.ShapeMaterial = _make_mat(rgb, transp / 100.0)
        doc.recompute()
        doc.save()
        for dn in list(App.listDocuments().keys()):
            try:
                App.closeDocument(dn)
            except Exception:
                pass
    print(f"✔ Persisted assembly link styles on {len(ASSEMBLY_LINK_STYLES)} assemblies.")


if __name__ in ("__main__", "apply_pcb_colors_gui"):
    import os, sys
    run_all()
    sys.stdout.flush()
    os._exit(0)
