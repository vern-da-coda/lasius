# Hexapod:Lasius – 3D-Druckanleitung & Fertigungs-Teileliste (Bambu Lab & DfAM)

---

[Index](../../README.md) | [Software](../../software/README.md) | [Hardware](../../hardware/README.md) | [Docs](../../docs/README.md) |<br>
[Mechanics README](README.md) | [Style-Guide](STYLE_GUIDE.md) | [Femur FEA Report](../../docs/hardware/femur_topology_optimization_report.md) | [Wiring Harness Spec](../electronics/WIRING_HARNESS_SPEC.md)

---

Dieses Dokument enthält die verbindliche **3D-Druckanleitung** für die Fertigung aller mechanischen Eigenkonstruktionen der **Generation v2** auf **Bambu Lab 3D-Druckern** (X1-Carbon / X-Serie / P1S / A1 mit $256 \times 256 \times 256\,\text{mm}$ Bauraum) sowie die vollständige **Teileliste (Bill of Materials / BOM)** aller 3D-Druckteile, Zukauf- und Normteile für den schlüsselfertigen Aufbau des 18-DOF-Hexapods **Hexapod:Lasius**.

> [!IMPORTANT]
> **Chassis-Platten-Invariante (Hardware-Freeze):**  
> Die beiden $2{,}0\,\text{mm}$ Carbonfaser-Platten ([`body_bottom.FCStd`](models/custom/v1/parts/body_bottom.FCStd) und [`body_top.FCStd`](models/custom/v1/parts/body_top.FCStd)) **existieren bereits als physische, fertig gefräste Hardware** und werden **nicht 3D-gedruckt**! Sämtliche v2-3D-Druckkomponenten (Monocoque-Zentralkern, Belly Pan, Canopy, Montageblöcke) passen sich exakt an das bestehende Kontur- und Bohrungsraster dieser Carbonplatten an.

---

## 1. Vollständige Teileliste (Bill of Materials / BOM)

### 1.1 Eigene 3D-Druckteile (Custom Parts v2)

Alle Teile sind parametrisch in FreeCAD konstruiert und für FDM-Drucker mit $256 \times 256\,\text{mm}$ Druckbett optimiert.

| Baugruppe | Bauteil / CAD-Modell | Stk. | Material | Farbe ([Style-Guide](STYLE_GUIDE.md)) | Slicer-Ausrichtung / Bemerkung |
| :--- | :--- | :---: | :--- | :--- | :--- |
| **Bein (6×)** | [**`coxa.FCStd`**](models/custom/v2/parts/coxa/coxa.FCStd) | 6 | **PETG** / **PETG-CF** | Anthrazit / Slate Grey | Flach auf Seitenwange (`Y = 0`: `0,70 mm × 45°` Bettfase, Oberseite `R = 1,00 mm` + Sichelkamm `R = 0,90 mm`); **hochgezogene `3,0 mm`-Scherwangen bis `NR-645`-Oberkante (`Y = 42,75 mm`) mit 2-Etagen-`45°`-Fachwerk (unteres A-Truss + `5,5 mm`-Mittelgurt bündig zur oberen Femur-Servo-Wange + oberes 5-Dreieck-Warren-Truss)** — 100 % stützfrei. |
| **Bein (6×)** | [**`femur.FCStd`**](models/custom/v2/parts/femur/femur.FCStd) | 6 | **PETG** / **PETG-CF** | Anthrazit / Slate Grey | Flach auf ebene Seitenwange ($Y = -28\,\text{mm}$); schlanke $28{,}6\,\text{mm}$ Kapsel, `R = 1,00 mm` Außenfillets + stützfreie $45^\circ$-Skelett-Wangen (v2.1). |
| **Bein (6×)** | [**`femur_cover.FCStd`**](models/custom/v2/parts/femur/femur_cover.FCStd) | 6 | **PETG Transluzent** | Eisblau-Transluzent / Graphitschwarz | Flach auf Oberseite; schlanke v2.1-Haube ($4{,}7\,\text{g}$ massiv) mit $45^\circ$-Chevron-Kühlschlitzen. |
| **Bein (6×)** | [**`tibia.FCStd`**](models/custom/v2/parts/tibia/tibia.FCStd) | 6 | **PETG** / **PETG-CF** | Anthrazit / Slate Grey | Flach auf Seitenfläche (`-Z`: `0,70 mm × 45°` Bettfase, `+Z` Klinge `R = 1,00 mm`, Kniewangen `R = 0,90 mm`); Zug-/Biegekräfte in XY-Schichtebene. |
| **Bein (6×)** | [**`tibia_cover.FCStd`**](models/custom/v2/parts/tibia/tibia_cover.FCStd) | 6 | **PETG** | Graphitschwarz | Flach auf Druckbett; Formschluss-Bajonettlaschen + `R = 0,85 mm` Außenkanten-Fillet. |
| **Bein (6×)** | [**`tarsus.FCStd`**](models/custom/v2/parts/tarsus/tarsus.FCStd) | 6 | **PETG** / **PETG-CF** | Anthrazit / Slate Grey | Flach auf `-Z`-Seite (`0,60 mm × 45°` Bettfase, `+Z` `R = 0,80 mm` Exoskelett-Fillet); federgelagerter Schaft für Fußschalter. |
| **Bein (6×)** | [**`tarsus_shoe.FCStd`**](models/custom/v2/parts/tarsus/tarsus_shoe.FCStd) | 6 | **TPU 95A** | Schwarz | Aufrecht / Sohle flach; 100 % Infill für elastische Stoßabsorption (`R = 1,00 mm` Außenkante). |
| **Chassis** | [**`chassis_core_lower.FCStd`**](models/custom/v2/parts/chassis/chassis_core_lower.FCStd) | 1 | **PETG** / **PA-CF** | Anthrazit / Slate Grey | Ebene 1 ($Z = 0{,}02\dots 23{,}99\,\text{mm}$, `43,5 cm³` / `55,2 g` massiv): Akkufach, Boden-Plug, zentrierter Front-Schwalbenschwanz-Zapfen (`X = 79..85 mm`) & Formschluss-Zentrierkragen; 0 % Innenraum-Support! |
| **Chassis** | [**`chassis_core_upper.FCStd`**](models/custom/v2/parts/chassis/chassis_core_upper.FCStd) | 1 | **PETG** / **PA-CF** | Anthrazit / Slate Grey | Ebene 2 ($Z = 24{,}01\dots 53{,}28\,\text{mm}$, `49,6 cm³` / `63,0 g` massiv): Plan auf Zwischenboden — **100 % stützfrei**; `PCA9685` symmetrisch auf `Y = ±7,00 mm` versetzt (+4 mm DuPont-Steckraum)! |
| **Chassis** | [**`chassis_belly_pan.FCStd`**](models/custom/v2/parts/chassis/chassis_belly_pan.FCStd) | 1 | **PETG** | Anthrazit / Slate Grey | Flach auf Innenboden; $45^\circ$-Fase für ToF-Sensoröffnung. |
| **Chassis** | [**`chassis_battery_hatch.FCStd`**](models/custom/v2/parts/chassis/chassis_battery_hatch.FCStd) | 1 | **PETG** | Graphitschwarz | Flach auf Druckbett. Werkzeuglose Akkuverriegelung. |
| **Chassis** | [**`chassis_rpi_mount.FCStd`**](models/custom/v2/parts/chassis/chassis_rpi_mount.FCStd) | 1 | **PETG** | Technisches Blau / Schwarz | Flach auf untere Trägerplatte. |
| **Chassis** | [**`chassis_canopy.FCStd`**](models/custom/v2/parts/chassis/chassis_canopy.FCStd) | 1 | **PETG Transluzent** / PMMA | Eisblau-Transluzent / Anthrazit | Einteiliges Magnet-Canopy mit integrierten RPi-Chevrons, UBEC-Abluftschlitzen & offenen Heck-Schalterbögen; diagonal auf $256 \times 256\,\text{mm}$ Druckbett platzieren. |
| **Kopf (2-DoF)** | [**`head_mount.FCStd`**](models/custom/v2/parts/head/head_mount.FCStd) | 1 | **PETG** | Anthrazit / Slate Grey | Aufrecht auf $Z = 2{,}02\,\text{mm}$; $G^1$-Monocoque-Kontur ($R_1 = 45{,}00\,\text{mm} \rightarrow R_2 = 25{,}84\,\text{mm}$, 100 % zwischen den Carbonplatten `X ≤ 135 mm`), **Z-Stack für 2× `Miuzei MZ996`** (Splines nach vorn, Kabel nach hinten), 4× captive `DIN 934 M3` `(128, ±12)` & `684ZZ`-Yaw-Gabel (`PIV_X = 158,0 mm`, `44,7 cm³` / ~`56,8 g` massiv). |
| **Kopf (2-DoF)** | [**`head_cardan.FCStd`**](models/custom/v2/parts/head/head_cardan.FCStd) | 1 | **PETG** | Technisches Blau | Flach auf $Z = -4{,}60\,\text{mm}$ — **100 % stützfrei**; Heavy-Duty `Ø12 mm` Nabe (`Ø4,1 mm` M4 Yaw + 2× captive `DIN 439 M4` Pitch-Taschen, `1,5 cm³`). |
| **Kopf (2-DoF)** | [**`head_platform.FCStd`**](models/custom/v2/parts/head/head_platform.FCStd) | 1 | **PETG** | Anthrazit / Slate Grey | Flach auf Rückwand; `684ZZ`-Pitch-Gabel, doppelseitige M3-Uniball-Gabeln, **3-Ebenen-Sensor-Bulkhead (`VL53L5CX`, `US-100`, `RPi Camera v3`)** & `4× M3`-Modularflansch (`25,1 cm³` / ~`21 g`). |
| **Kopf (2-DoF)** | [**`head_cover.FCStd`**](models/custom/v2/parts/head/head_cover.FCStd) | 1 | **PETG** | Graphitschwarz | Aufrecht auf Rückkante ($X = 14{,}5\,\text{mm}$); `68 mm` Bionik-Visier mit `US-100`-Facettenaugen-Tuben, `63°`-ToF- & `45°`-Kamera-Blende + Chevrons (`22,0 cm³` / ~`19 g`). |
| **Mandibeln** | [**`head_mandible_base.FCStd`**](models/custom/v2/parts/head/head_mandible_base.FCStd) & [**`head_mandible_cap.FCStd`**](models/custom/v2/parts/head/head_mandible_cap.FCStd) | 1 + 1 | **PETG** | Anthrazit / Slate Grey | **2-teiliges, 100 % stützfreies Getriebegehäuse** (`4× M3` bündig versenkt in Oberteil + 2× Zentrierzapfen + vorderer Versteifungspfeiler): flach auf `Z = -27,95` / `-42,25 mm`; einseitig offene `3× 684ZZ`-Sitze & `DIN 439 M4`-Tasche (`10,9 + 12,3 cm³` / ~`29,6 g`). |
| **Mandibeln** | [**`head_mandible_gear_left.FCStd`**](models/custom/v2/parts/head/head_mandible_gear_left.FCStd) & [**`head_mandible_gear_right.FCStd`**](models/custom/v2/parts/head/head_mandible_gear_right.FCStd) | 1 + 1 | **PETG** | Technisches Blau | Flach auf `Z = 0` **100 % stützfrei**; Heavy-Duty `8,4 mm` Evolventen-Stirnräder (`m = 1,5 mm, z = 18`, $S = 3{,}4$), versenkte `4× M2×5`-Rundhorn-Aufnahme links & vertikaler `12,25 mm`-Schwalbenschwanz-Zapfen (`5,7 + 6,0 cm³` / ~`14,8 g`). |
| **Mandibeln** | [**`head_mandible_left.FCStd`**](models/custom/v2/parts/head/head_mandible_left.FCStd) & [**`head_mandible_right.FCStd`**](models/custom/v2/parts/head/head_mandible_right.FCStd) | 1 + 1 | **TPU 95A** | Schwarz | **Bionische Fin-Ray®-Greiffinger (`H = 16,0 mm`)**; um `180°` gedreht flach auf Deckkappe **100 % stützfrei** (externe Spule!): `1,30 mm` geriffelte Innenflanke, `1,40 mm` Rücken, `5× 0,90 mm` vorgepfeilte Querstege (`6` Zellen), Schnellwechsel-Schwalbenschwanz + `1× M2×6` (`2× 4,5 cm³` / ~`11,0 g`). |

---

### 1.2 Mechanische Kauf-, Norm- & Verbindungsteile (COTS)

| Baugruppe | Komponente | Spezifikation / Norm | Stk. | Funktion / Einsatzort |
| :--- | :--- | :--- | :---: | :--- |
| **Gelenklager** | Miniatur-Rillenkugellager | **684ZZ** ($\varnothing 8{,}0 \times 4{,}0 \times 3{,}0\,\text{mm}$) | **25×** | 18× Beine (Chassis/Hüfte/Knie) + **4× Kopf-Cardan** + **3× Mandibel-Lagerung** |
| **Gegenlager** | Flache Sechskantmutter | **DIN 439 M4** ($SW = 7{,}1\,\text{mm}, H = 2{,}2\,\text{mm}$) | **22×** | 18× Bein-Gegenlager + **3× Kopf-Cardan** (`1×` Yaw + `2×` Pitch) + **1× Mandibel Rechts** |
| **Gelenkachsen** | Senkkopfschrauben | **DIN 7991 M4 × 20 mm** + **3× M4 × 10 mm** (A2 Edelstahl) | **20× + 3×** | 18× Beine + **1× Kopf-Cardan Yaw** + **1× Mandibel Rechts** (`M4×20`) + **2× Kopf-Cardan Pitch** & **1× Mandibel Links Gegenlager** (`M4×10`) |
| **Passscheiben** | Distanzscheiben | **DIN 988 $\varnothing 8 \times \varnothing 4 \times 0{,}5\,\text{mm}$** | **18×** | Freilauf zwischen Kugellager-Innenring und Gelenkgabel (Beine) |
| **Gewindeeinsätze** | Ruthex Heat-Set Inserts | **Ruthex M2** ($L = 4{,}0\,\text{mm}, \varnothing_{\text{Bohr}} = 3{,}2\,\text{mm}$) | **40×** | 24× Femur-Deckel (4/Bein), 12× Tibia-/Tarsus-Deckel (2/Bein), **4× `Head_Cover`** (`head_platform.FCStd`) |
| **Gewindeeinsätze** | Ruthex Heat-Set Inserts | **Ruthex M3** ($L = 5{,}7\,\text{mm}, \varnothing_{\text{Bohr}} = 4{,}0\,\text{mm}$) | **4×** | **4× abnehmbarer Mandibel-Modularflansch** in `head_platform.FCStd` *(optional +4× für `gaster_power_assembly.FCStd`)* |
| **Kern-Zuganker** | Rund-Distanzhülse / Gewindemuffe | **M3 × 50 mm** ($\varnothing 5{,}0\,\text{mm}$ Alu / Messing, Innengewinde) | **4×** | Durchgehende Zuganker in den 4 `Chassis_Core`-Eckpfeilern `(±45, ±30 mm)` (`standoff_m3x50_round.FCStd`); ersetzt 8× Ruthex M3 & spannt `Lower` + `Upper` spielfrei zwischen `Body_Bottom` & `Body_Top` |
| **Deckel- & Fin-Schrauben** | Senkkopfschrauben (Innensechskant) | **DIN 7991 M2 × 6 mm** (A2 Edelstahl, SW 1,3) | **42×** | 24× `femur_cover`, 12× `tibia_cover`, **4× `head_cover`**, **2× TPU-Fin-Ray-Schnellwechsel-Sicherung** (oben im Schwalbenschwanz) |
| **Servohorn & M2-Elektronik** | Linsenkopfschrauben (Innensechskant) | **ISO 7380 M2 × 5 mm** (`+ 4× M2 × 4 mm`) + **21× ISO 7380 M3 × 6 mm** (Zentrierschrauben) | **90× + 4× + 21×** | 72× Bein-Servohörner + **4× Mandibel-Rundhorn** + **21× `M3×6` Horn-Zentrierschrauben** (alle 21 Servos: `6× Coxa`, `6× Hip`, `6× Knie`, `2× Hals`, `1× Mandibel`!) + **8× `PCA9685`** + **4× Boden-`VL53L5CX`** + **2× `3P3T`-Master-Switch** + **4× `M2×4` OLED HUD** |
| **Platinen-Schrauben M2.5** | Linsenkopfschrauben (Innensechskant) | **ISO 7380 M2.5 × 5 mm** (A2 Edelstahl, selbstschneidend in $\varnothing 2{,}05\text{--}2{,}10\,\text{mm}$ PETG) | **6×** | 4× Raspberry Pi 4 (`chassis_rpi_mount`) + 2× `Sensor_Hub_Board` (`chassis_core_upper`) — **keine Ruthex-M2.5-Hülsen nötig** |
| **Servo-Befestigung (alle 21 Servos)** | Senkkopfschrauben (Innensechskant) | **DIN 7991 M3 × 10 / 8 / 6 mm** (A2 Edelstahl, direkt selbstschneidend in $\varnothing 2{,}80\,\text{mm}$ PETG-Pilotbohrungen) | **72× + 8× + 4×** | **72× `M3×10`** für alle 18× Bein-Servos (`24× Coxa`, `24× Femur`, `24× Knie`), **4× `M3×6`** (Hals-Rückwand vor Schwalbenschwanz) + **4× `M3×8`** (Hals-Frontschott) für 2× Hals-`MZ996`, **4× `M3×8`** für 1× Mandibel-`MZ996` |
| **Chassis & Kopf M3** | Senk- & Linsenkopfschrauben + Muttern | **DIN 7991 M3 × 10 mm** + **ISO 7380 M3 × 6 mm** + **DIN 934 M3** (`+ M3×16`) | **10× + 4× + 4× Muttern** | **10× `DIN 7991 M3×10`** (`4× Belly Pan` + `4× RPi_Mount` in `Standoff_M3x50` + `2× Heck-Ausleger` `-90/-120`; keine losen Innenmuttern!), **4× `ISO 7380 M3×6` + 4× captive `DIN 934 M3`** (`head_mount` `128, ±12`), **4× `M3×10`** Mandibel-Modularflansch, **4× `M3×16`** Mandibel-Deckel, **4× `M3×16`** + Muttern für Uniball-Gabeln |
| **Tarsus-Feder** | Zylindrische Druckfeder (Edelstahl) | [**`compression_spring_4x12.FCStd`**](models/cots/compression_spring_4x12.FCStd) — **$\varnothing_{\text{a}} = 4{,}5\,\text{mm}$ ($\varnothing_{\text{i}} \approx 3{,}3\,\text{mm}$), $d \approx 0{,}5\text{--}0{,}6\,\text{mm}$, $L_0 = 12\,\text{mm}$** | **6×** | Druckfeder für 3D-Exoskelett-Tarsus (geführt auf $\varnothing 2{,}90\,\text{mm}$ Zentrierdorn, Einbaulänge `11,30 mm`, $> 1{,}85\,\text{N}$ Rückstellkraft) |
| **Tarsus-Pivot** | Zylinderstift / Achse (COTS) | [**`dowel_pin_3x12.FCStd`**](models/cots/dowel_pin_3x12.FCStd) — **DIN 7 / ISO 2338 $\varnothing 3{,}0 \times 12{,}0\,\text{mm}$** (A2 Edelstahl, beidseitig angefast) | **6×** | 6× Drehachse des Tarsus im Tibia-Gabelkopf |
| **Kopf-Koppelstangen** | Heavy-Duty M3 Metall-Uniball-Schubstange (COTS) | [**`pushrod_m3_heavy_duty.FCStd`**](models/cots/pushrod_m3_heavy_duty.FCStd) — **4× M3 Metall-Gelenkköpfe (Uniballs, Auge `Ø3 mm`) + M3-Gewindestange/`Ø5,5 mm`-Hülse (`L = 50,00 mm`)** | **2×** | Hochbelastbare, spielfreie 2-DoF-Anlenkung zwischen den nach vorn ausgerichteten Z-gestapelten `MZ996`-Hörnern (`R = 20 mm`) und den doppelseitigen M3-Gabeln an `head_platform.FCStd` |
| **Canopy-Magnete** | Neodym-Scheibenmagnet | **$\varnothing 5{,}0 \times 2{,}0\,\text{mm}$** (N52) | **8×** | 4× in `chassis_rpi_mount`-Pfeilern + 4× in `chassis_canopy`-Zentrierbechern (`±48, ±36 mm`, geringes Streufeld zum BNO085) |
| **IMU-Befestigung** | Nylon- / Messing-Schrauben | **ISO 7380 M2.5 × 4 mm** (nichtmagnetisches Nylon!) | **4×** | Befestigung des Adafruit BNO085 auf dem Front-Deck von `chassis_rpi_mount` (`0,50 mm` isolierender PETG-Boden über leitendem CFRP gewahrt!) |

---

### 1.3 Elektronik-, Aktuator- & Sensorkomponenten

| Komponente | Typ / Modell | Stk. | Bemerkung |
| :--- | :--- | :---: | :--- |
| **Servo-Aktuatoren (Beine)** | **Torcster / Reely NR-645 MG BB** | **18×** | Metallgetriebe, kugelgelagert; 150 mm weiße Poti-Litze herausgeführt |
| **Servo-Aktuatoren (Kopf & Mandibeln)** | **Miuzei MZ996** (`servo_mz996.FCStd`, `15 kg·cm`, `180°`, 25T Metallgetriebe) | **3×** | **2×** stationär (Z-Stack) in `head_mount.FCStd` (2-DoF Parallel-Hals) + **1×** stehend im abnehmbaren Mandibel-Modul *(übrige 2× aus 5er-Pack für 2-DoF-Gaster)* |
| **Bein-Wandler** | **ADS1115 (V280)** Breakout | **6×** | 16-Bit I²C ADC Modul im Femur (`SCL` vor `SDA`, Adresse `0x48`) |
| **Filterkondensatoren** | **100 nF MLCC Keramikkondensator** (50V, Code 104) | **24×** | Je 4× pro Wandler direkt an Stiftleiste gelötet (A0..A3 nach GND) |
| **Pull-Up-Widerstand** | **10 kΩ** Metallschicht 0,25W | **6×** | Je 1× pro Wandler zwischen A3 und VDD (Fußschalter) |
| **Fußsensor** | **Omron D2FC-F-K** oder **D2F-L** | **6×** | Subminiatur-Mikroschalter in der Tibia-Kralle |
| **Hauptrechner** | **Raspberry Pi 4 Model B** (4GB / 8GB) | **1×** | Linux Hauptsteuerung via I²C Master |
| **PWM-Servotreiber** | **PCA9685** 16-Kanal I²C Breakout | **2×** | Daisy-Chain: Links `0x40`, Rechts `0x42` (freie Kanäle `CH3` L/R = Hals, `CH7` = Mandibel) |
| **I²C-Multiplexer** | **TCA9548A / PW548A** (violett) | **1×** | Adresse `0x71` (`A0 → 3,3V`), trennt alle 6 Bein-Wandler |
| **Zentralplatine** | [**Sensor-Hub Carrier PCB**](../electronics/pcb/sensor_hub/README.md) | **1×** | Maßgeschneidertes KiCad-Board ($54 \times 22\,\text{mm}$) auf Zwischenboden |
| **ToF-Sensoren (Boden + Kopf)** | **VL53L5CX** Time-of-Flight Distanzsensor | **2×** | 1× abwärts gerichtet in `chassis_belly_pan.FCStd` ($X = -58{,}5\,\text{mm}$) + **1× vorwärts gerichtet in der Kopf-Stirn** (`ΔZ = 60 mm` über Mandibeln, 100 % freies `63°`-FoV) |
| **Kopf-Ultraschallsensor** | **US-100 / HC-SR04P** (`ultrasonic_us100.FCStd`, **`3,3 V`-nativ!**) | **1×** | `45 × 20 mm` Distanzmodul auf Augen-Linie (`2× Ø16 mm` Schallwandler als bionische Facettenaugen; Redundanz für Glas/Spiegel/Sonnenlicht, direkt 3,3 V Pi-GPIO/UART-kompatibel) |
| **Kopf-Kamera** | **Raspberry Pi Camera Module 3** (`rpi_camera_v3.FCStd`) | **1×** | Sony IMX708 Autofokus-Kamera im unteren Kopf-Visier (gerader Blick + direkter Blick auf die Mandibel-Greifzone) |
| **Lagesensor (IMU)** | **Adafruit BNO085** 9-DOF IMU (PID 4754) | **1×** | Front-Deck von `chassis_rpi_mount.FCStd` ($X = +75{,}0, Y = 0{,}0, Z = 58{,}32\,\text{mm}$); nichtmagnetische M2.5-Schrauben |
| **Spannungsversorgung** | **2× Hobbywing BEC 10A V2-Car (`HW30603003`, 6,0 V)** + 5,1 V Pi-Buck (`ubec_3a`) | **2× + 1×** | Alle 3 UBECs thermisch isoliert auf `Body_Top` / `chassis_rpi_mount.FCStd` (2× Hobbywing Heck-Deck `X = -79,5, Y = ±21,5`, `ubec_3a` portfreie `+Y`-Flanke `X = 0, Y = +39,5`) oder alternativ im 2-DoF Power-Gaster (`gaster_power_assembly.FCStd`, Option G2) |
| **Bedienfeld & HUD (Option 3)** | **Interner Akku-XT60** + **25 A Mini-ATM Sicherung** + **1× `3P3T` Master-Switch** + **1× `6×6 mm` Safe-Shutdown-Taster (`GPIO3`)** + **2× `Ø3 mm` Status-LEDs** + **1× `0,96"` I²C OLED (`128×64` SSD1306 Dual-Zone)** | **1 / 1 / 1 / 1 / 2 / 1** | Heck-Telemetrie-Cockpit auf `chassis_rpi_mount.FCStd`: `3P3T` Master links (`-116, +14,5`), Safe-Shutdown + Grün/Rot-LEDs rechts (`-116, -14,5`), `0,96"` OLED (`-106,5, 0, -27°`, `i2c-3`) hinter Canopy-Sichtfenster, `25 A` Top-Pull-Sicherung mittig im freien UBEC-Korridor (`-76, 0`) |

---

## 2. Bambu Lab Slicer- & Fertigungsrichtlinien

### 2.1 Druckbett & Haftung
* **Platte:** **Textured PEI Plate** (strukturiertes PEI-Federstahlblech).
* **Betttemperatur:**
  * **PETG / PETG-CF:** $75\text{--}80\,^\circ\text{C}$
  * **TPU 95A:** $35\text{--}45\,^\circ\text{C}$ (auf strukturierter PEI-Platte kein Kleber nötig; Bauteil vor dem Abnehmen vollständig abkühlen lassen!).
  * **PA-CF:** $100\,^\circ\text{C}$ (geschlossener Bauraum zwingend).

### 2.2 Nozzle & Wandstärken-Profile
* **Nozzle-Typ:** **$0{,}4\,\text{mm}$ gehärteter Stahl (Hardened Steel)**.  
  *Wichtig:* Bei abrasiven Filamenten wie PETG-CF oder PA-CF verschleißen Edelstahl- und Messingdüsen innerhalb weniger hundert Gramm.
* **Wandlinien (Perimeter):** **5 bis 6 Wandlinien** einstellen (Wandstärke $\ge 2{,}0\text{--}2{,}4\,\text{mm}$).
  * *Konstruktiver Grund:* Die FEA-Belastungsanalysen zeigen, dass 90 % der dynamischen Biegemomente von den Außenkonturen aufgenommen werden. Mit 5 Wandlinien werden alle bionischen Fachwerkstreben ($w = 2{,}50\,\text{mm}$) als **100 % massives Volllaminat** gedruckt.
* **Top- / Bottom-Shells:** Mindestens **5 Deck- und 5 Bodenschichten** (min. $1{,}0\text{--}1{,}2\,\text{mm}$).

### 2.3 Infill-Strategie
* **Infill-Muster:** **Gyroid** oder **3D-Wabe (3D-Honeycomb)**.
* **Infill-Dichte:** **35 % bis 45 %**.
* *Warnung vor 'Grid'-Infill:* Niemals klassisches *Grid*- oder *Triangles*-Infill verwenden! Bei den hohen Verfahrgeschwindigkeiten der Bambu Lab Drucker schlägt die Düse an den Schnittpunkten derselben Schicht an, was bei PETG zu Schichtversatz und Rissbildung führen kann. Gyroid kreuzt sich nicht auf derselben Ebene.

### 2.4 Kühlung & Geschwindigkeiten (Maximale Schichtverschweißung)
* **Außenwand-Geschwindigkeit:** Auf **$80\text{--}120\,\text{mm/s}$** begrenzen (Standard-Profile sind mit $> 200\,\text{mm/s}$ zu schnell für maximale Zugfestigkeit).
* **Volumetric Speed Limit:** Max. **$12\text{--}14\,\text{mm}^3/\text{s}$** für Standard-PETG; $14\text{--}16\,\text{mm}^3/\text{s}$ für High-Speed-PETG.
* **Bauteillüfter:** Max. **30–50 %**. Zu starke Kühlung kühlt das abgelegte PETG schockartig ab und schwächt die inter-layer Bindung um bis zu 40 %.
* **Bauraum-Lüftung:** Bei reinem PETG den oberen Glasdeckel oder die Fronttür einen Fingerbreit geöffnet lassen (Bauraum $< 38\,^\circ\text{C}$), um Heat-Creep im Extruder zu verhindern.

### 2.5 Multi-Material-Support-Trick mit dem AMS
Falls ein **Bambu AMS** vorhanden ist:
* **PLA als Stütz-Grenzschicht (Support Interface) für PETG:**
  * PLA und PETG haften molekular **nicht** aneinander.
  * Im Slicer das Bauteil aus PETG drucken, als Stützmaterial ebenfalls PETG wählen, aber für **Support Interface (Kontaktfläche)** normales PLA zuweisen.
  * **Top Z-Distance (Z-Abstand):** Auf exakt **$0{,}00\,\text{mm}$** setzen!
  * *Ergebnis:* Die Stützstrukturen brechen nach dem Druck vollkommen rückstandsfrei wie Glas ab; Kugellagerkragen und Überhänge werden spiegelglatt wie auf dem Druckbett.
* **TPU 95A Handling:** TPU **niemals über das AMS** zuführen (Gefahr des Verhedderns in den Rollen). Immer direkt von der externen Spulenhalterung an der Rückseite des Druckers zuführen.

---

## 3. Detaillierte Druck- & Slicing-Anleitung je Bauteil

```text
Bauteil-Druckbett-Belegung (Bambu Lab 256 x 256 mm):
┌────────────────────────────────────────────────────────┐
│  Platte 1: 6x Femur_Body (flach auf Seitenwange)       │
│  Platte 2: 6x Tibia_Body + 6x Tarsus (flach auf Seite) │
│  Platte 3: 6x Coxa (flach auf Seitenwange)             │
│  Platte 4: 1x Chassis_Core_Lower + 1x Chassis_Core_Upper│
│            + 1x Belly_Pan + 1x Battery_Hatch            │
│  Platte 5: 6x Femur_Cover + 6x Tibia_Cover + Covers    │
│  Platte 6: 6x Tarsus_Shoe (TPU 95A, externe Spule)     │
│  Platte 7: 1x Chassis_Canopy (diagonal auf Bett)       │
└────────────────────────────────────────────────────────┘
```

### 3.1 Femur v2.1 ([`femur.FCStd`](models/custom/v2/parts/femur/femur.FCStd) & [`femur_cover.FCStd`](models/custom/v2/parts/femur/femur_cover.FCStd))
* **Druckausrichtung:** Auf die flache Außenwange legen ($Y = -28{,}00\,\text{mm}$ liegt plan auf dem Bett).
* **Stützstrukturen:**
  * Die durchgehenden $45^\circ$-Skelett-Wangenfenster stehen senkrecht zur Druckplatte ($0^\circ$ Überhang) und drucken **100 % stützfrei**.
  * **Tree Supports (Auto, $30^\circ$):** Für die erhabene Mittelkapsel, die obere Gabelwange ($Y = +27\dots +33\,\text{mm}$) sowie die 684ZZ-Lagersitze (auf Dual-Extruder-Druckern wie Bambu Lab H2D/X2D ideal mit PLA-Support-Interface bei $0{,}00\,\text{mm}$ Z-Abstand).
* **Druckparameter & reale Bambu-Studio-Massen (PETG, $0{,}20\,\text{mm}$ Schichthöhe, Gyroid):**
  * **Empfohlen (Sweet Spot — `4 Wandlinien, 20 % Gyroid`):** **`36,9 g` Body + `4,3 g` Cover = `41,2 g`** (`247,1 g` für alle 6 Beine; **$-122{,}4\,\text{g}$ / $-33\,\%$** ggü. v2.0 `5P/40 %`), Druckzeit ca. **2 h 20 min** pro Femur.
  * **Ultralight (`3 Wandlinien, 15 % Gyroid`):** **`31,8 g` Body + `4,0 g` Cover = `35,8 g`** (`215,0 g` für alle 6 Beine; **$-154{,}5\,\text{g}$ / $-42\,\%$** ggü. v2.0 `5P/40 %`), Druckzeit ca. **2 h 10 min** pro Femur.
  * **Heavy-Duty (`5 Wandlinien, 40 % Gyroid`):** `44,3 g` Body + `4,4 g` Cover = `48,6 g` (`291,8 g` für alle 6 Beine), Druckzeit ca. 2 h 39 min.

### 3.2 Tibia ([`tibia.FCStd`](models/custom/v2/parts/tibia/tibia.FCStd)) & Tarsus ([`tarsus.FCStd`](models/custom/v2/parts/tarsus/tarsus.FCStd))
* **Druckausrichtung:** Flach auf die Seitenfläche legen.  
  *Vorteil:* Die Zug- und Biegekräfte der Kniekralle wirken parallel zu den Extrusionslinien der XY-Ebene.
* **Stützstrukturen:** Support für die untere Gegenlager-Tasche (DIN 439 Mutter-Sitz) und den Schacht des Tarsus-Führungszapfens.
* **Druckparameter:** 6 Wandlinien, 45 % Gyroid, $0{,}16\,\text{mm}$ Schichthöhe.

### 3.3 Coxa ([`coxa.FCStd`](models/custom/v2/parts/coxa/coxa.FCStd))
* **Druckausrichtung:** Flach auf die ebene Gegenlager-Seitenwange legen.
* **Stützstrukturen:** Minimal; der Zwillingsservokäfig überbrückt stützfrei oder mit leichten Baumstützen im Servoschacht.
* **Druckparameter:** 5 Wandlinien, 40 % Gyroid.

### 3.4 Tarsus-Schuh ([`tarsus_shoe.FCStd`](models/custom/v2/parts/tarsus/tarsus_shoe.FCStd)) & Fin-Ray®-Mandibeln ([`head_mandible_left.FCStd`](models/custom/v2/parts/head/head_mandible_left.FCStd) / [`head_mandible_right.FCStd`](models/custom/v2/parts/head/head_mandible_right.FCStd))
* **Material:** **TPU 95A** (z. B. Bambu TPU 95A HF, **externe Spule**, niemals AMS!).
* **Druckausrichtung:**
  * **`tarsus_shoe.FCStd`:** Aufrecht, Sohlenfläche flach auf dem Bett (**100 % Infill** / 6 Wandlinien).
  * **`head_mandible_{left,right}.FCStd` (Fin-Ray® `H = 16,0 mm`):** **Um `180°` gedreht flach auf die ebene Oberkappe (`Z = 16,0 mm`) legen** — **100 % stützfrei**! Alle Extrusionsbahnen laufen unterbrechungsfrei durch Innenflanke (`1,30 mm` = 3 Perimeter), Rücken (`1,40 mm`) und alle 5 vorgepfeilten Querstege (`0,90 mm` = 2 Perimeter).
* **Druckparameter (Fin-Ray® TPU 95A):** **Arachne-Wandgenerator aktivieren**, `3 Wandlinien`, `0,20 mm` Schichthöhe, `100 %` Wandfüllung (keine Infill-Lücken in den Stegen), Druckgeschwindigkeit max. $30\text{--}40\,\text{mm/s}$, Retraction minimal (`0,4 mm`) gegen Stringing in den 6 Zellen.
* **Zugehörige PETG-Getriebeteile (`100 % stützfrei`):** `head_mandible_base` (flach auf `Z = -27,95`), `head_mandible_cap` (flach auf `Z = -42,25`) und `head_mandible_gear_{left,right}` (flach auf `Z = 0`, `5 Wandlinien` / `0,16 mm` Schichthöhe für präzise `m = 1,5`-Evolventenflanken).

### 3.5 Zweistufiger Monocoque-Chassis-Kern ([`chassis_core_lower.FCStd`](models/custom/v2/parts/chassis/chassis_core_lower.FCStd) & [`chassis_core_upper.FCStd`](models/custom/v2/parts/chassis/chassis_core_upper.FCStd))
Durch die horizontale Formschluss-Teilung bei `Z_SPLIT = 24,00 mm` entfällt **100 % des ehemaligen Innenraum-Supports**, und Änderungen am Akkufach erfordern nur den Neudruck der ~`40 g`-Unterwanne:
* **`chassis_core_lower.FCStd` (Ebene 1 — Akkufach, `45,2 cm³` / `57,4 g` massiv):** Aufrecht auf die untere `Body_Bottom`-Plugfläche (`Z = 0,02 mm`) legen. **0 % Support im Akkufach** ($45^\circ$-LiPo-Stopprippen, $45^\circ$-Bogen-Schott und $45^\circ$-Zungenrampen drucken komplett frei; nur lokaler `2 mm`-Rand-Support unter dem äußeren Eckpfeiler-/Schwalbenschwanz-Kragen).
* **`chassis_core_upper.FCStd` (Ebene 2 — Elektronikwanne, `51,4 cm³` / `65,3 g` massiv):** Plan auf die Unterseite des Zwischenbodens (`Z = 24,01 mm`) legen. **100 % stützfrei druckbar** (Pfeiler-Zentriersenkungen haben $45^\circ$-Innenkegel, Zungen-Nuten laufen durch den Zwischenboden, $0{,}35\,\text{mm}$-Außenfase verhindert Elefantenfuß).
* **Montage (Option 1):** Beide Hälften über die 4 Pfeiler-Zentrierkragen & 5 Innen-Führungszungen zusammenstecken, die **4× `M3 × 50 mm` Rund-Distanzhülsen (`Ø5,0 mm`)** in die durchgehenden `Ø5,25 mm` Pfeilerbohrungen einschieben und `Belly_Pan` (unten) sowie `RPi_Mount` (oben) mit den vorhandenen `M3 × 10/12 mm` Senkschrauben verspannen.
* **Druckparameter:** 5 Wandlinien, 40 % Gyroid, $0{,}20\,\text{mm}$ Schichthöhe.

### 3.6 Optionales Zubehör: Modularer Schreibtisch-Entwicklungsständer v2.2 (Dual-Base & 360°-Gleitlager: [`desk_stand_assembly.FCStd`](models/custom/v2/tooling/desk_stand/desk_stand_assembly.FCStd), [`desk_stand_low_assembly.FCStd`](models/custom/v2/tooling/desk_stand/desk_stand_low_assembly.FCStd), [`desk_stand_docked_assembly.FCStd`](models/custom/v2/tooling/desk_stand/desk_stand_docked_assembly.FCStd), [`desk_stand_docked_low_assembly.FCStd`](models/custom/v2/tooling/desk_stand/desk_stand_docked_low_assembly.FCStd) & Einzelbein-Prüfstand [`desk_stand_leg_test_assembly.FCStd`](models/custom/v2/tooling/desk_stand/desk_stand_leg_test_assembly.FCStd))
Modularer Dual-Base-Entwicklungsständer mit zwei Arbeitshöhen (**Low Assembly Mode `H = 85 mm`** freistehend mitten auf dem Schreibtisch auf dem kompakten X-Sternfuß für Montage & Verkabelung; **High Dynamic/Test Mode `H = 235 mm`** starr an der `22,1 mm`-Tischkante geklemmt mit $+5{,}85\,\text{mm}$ Sicherheitsabstand selbst bei vollständig senkrecht gestrecktem Bein `−90° / 0°`, $+8{,}3\,\text{mm}$ am extremen Software-Limit `−76° / +22°`, $+48{,}8\,\text{mm}$ im Gait-Squat; offener Mittelkanal für VL53L5CX-ToF & XT60-Labornetzteil). Alle 10 Einzelteile erfüllen den **Bambu Lab X2D Dual-Nozzle Bauraum (`≤ 235,0 × 235,0 × 250,0 mm`)** ohne Teilung.

* **Einheitliches 360°-PETG-Gleitlager (null Zusatz-COTS):** Sowohl der X-Sternfuß (`desk_stand_base.FCStd`) als auch der geklemmte Kran-Mast (`desk_stand_column.FCStd`) tragen oben denselben stehend gedruckten zylindrischen **`Ø 26,0 × 20,0 mm`-Steckzapfen** (`1,5 × 45°` Einführfase, `Ø 44,0 mm` plane Gleitlagerschulter) mit umlaufender `45°`-Fangnut (`−0,35 mm` Pull-Down-Keilwirkung beim Klemmen) und **8× `45°`-Rastmulden** gegen hohe Drehmomente. Beide Köpfe (`desk_stand_cradle.FCStd`, `desk_stand_leg_mount.FCStd`, `Ø 26,30 mm` Buchse) sitzen spielfrei auf, tragen eine gekapselte `DIN 934 M4`-Mutter und werden per **1× M4-Rändelschraube** (`desk_stand_lock_knob.FCStd` auf `DIN 933 M4 × 20 mm`) geklemmt — **1,5 Umdrehungen lösen** ermöglicht verlustgesichertes **360°-Drehen** ohne Abheben des Roboters und werkzeugloses Umsetzen zwischen X-Sternfuß und Kran-Mast in Sekunden.
* **Tischklemmen-Gewinde (Metall-in-Metall):** Die Klemmspindel nutzt bewusst **kein gedrucktes Kunststoffgewinde**, sondern eine **`DIN 933 M8 × 40 mm` Stahl-Sechskantschraube**, die in einer verdrehsicher gekapselten **`DIN 934 M8` Stahlmutter** in der unteren Klemmenwange läuft. Sowohl der M8-Sterngriff als auch der M4-Gleitlager-Klemmknauf besitzen **3× interne Crush-Ribs** für spielfreien axialen Presssitz ohne Kleber.

| Bauteil | Material | Abmessungen & Druckausrichtung (Bambu Lab X2D Dual-Nozzle OK) | Stützen & Bambu-Lab-Praxistipps |
| :--- | :--- | :--- | :--- |
| [**`desk_stand_base.FCStd`**](models/custom/v2/tooling/desk_stand/parts/desk_stand_base.FCStd) | **PETG** (Anthrazit) | **Aufrecht auf Unterseite** (`Z = -93,8 mm`; $228{,}0 \times 228{,}0 \times 81{,}8\,\text{mm}$ / `Ø ~310 mm` diagonal, `302,9 cm³` / ~`257 g`) — 4-Arm-X-Sternfuß mit 12× `45°`-Warren-Fachwerkfenstern, `45°`-Innenkuppel & `Ø 26 mm` Dreh-Zapfen (`H_Bauch = 85 mm`) | **Praktisch 0 g Support** (alle Fachwerke, Innenkuppel, Nut & Rastmulden `45°`). Einzige kleine Brücke: 4× runde TPU-Fuß-Taschen (`Ø 24,5 × 1,0 mm`) auf der Unterseite — durch eingelegte TPU-Füße unsichtbar oder optional minimaler Support unter die 4 Taschen (`< 2 g`); 4–5 Wandlinien, 30–40 % Gyroid |
| [**`desk_stand_clamp.FCStd`**](models/custom/v2/tooling/desk_stand/parts/desk_stand_clamp.FCStd) | **PETG** (Anthrazit) | **Flach auf Seitenflanke** ($77{,}0 \times 60{,}0 \times 38{,}8\,\text{mm}$, `66,8 cm³` / ~`57 g`) — I-Träger-C-Rücken & verjüngte Wangen, durchgehende XY-Perimeter | Stützfrei (bis auf lokalen Zentrierbund), 6 Wandlinien, 40 % Gyroid |
| [**`desk_stand_column.FCStd`**](models/custom/v2/tooling/desk_stand/parts/desk_stand_column.FCStd) | **PETG** (Anthrazit) | **Aufrecht auf 36×36-mm-Fußflansch** ($44{,}0 \times 44{,}0 \times 221{,}9\,\text{mm}$, `70,4 cm³` / ~`60 g`) — direkt per `4× M4` verschraubter hohler 6-Rauten-Kran-Gittermast (`2,50 mm` Streben, `37°–48°` Fensterwinkel, `~46°`-Innenpyramide, max. `42,4°` Kragenübergang) + `Ø 26 mm` Dreh-Zapfen | **100 % stützfrei (0 g Support!)** — nur kurze Brücken an den 4× M4-Mutternschlitzen (`7,25 mm`) & der Zentriertasche (`10,4 mm`). **Wichtig auf dem X2D:** **`6–8 mm` Outer Brim** für sichere Betthaftung bei `~6 : 1` Schlankheit, mindestens **3–6 Wandlinien** (damit `2,50 mm` Streben zu 100 % aus durchgehenden Wandlinien bestehen), Lüfter `30–40 %` für optimale Z-Schichthaftung, ab **`Z > 150 mm`** Druckgeschwindigkeit moderat drosseln für saubere Zapfenkühlung |
| [**`desk_stand_cradle.FCStd`**](models/custom/v2/tooling/desk_stand/parts/desk_stand_cradle.FCStd) | **PETG** (Tech.-Blau) | **Flach auf Unterseite** (`Z = -32,0 mm`; $129{,}0 \times 63{,}0 \times 28{,}6\,\text{mm}$, `64,4 cm³` / ~`55 g`) — plan aufliegende `45°`-Warren-Fachwerk-Wiege mit `Ø 44 mm` Gleitlagerschulter, oben offener `Ø 26,30 mm` Buchse, gekapselter `DIN 934 M4`-Mutter & 4 PETG-Kerndornen (`(±58,0; ±26,55 mm)`) | **100 % stützfrei**, 5 Wandlinien, 40 % Gyroid |
| [**`desk_stand_leg_mount.FCStd`**](models/custom/v2/tooling/desk_stand/parts/desk_stand_leg_mount.FCStd) | **PETG** (Tech.-Blau) | **Flach auf Seitenflanke** ($90{,}3 \times 71{,}5 \times 44{,}0\,\text{mm}$, `63,8 cm³` / ~`54 g`) — optionaler Einzelbein-Prüfadapter mit `Ø 44 mm` Schulter + `Ø 26,30 mm` Buchse & `DIN 934 M4`-Mutter (1:1 `Body_Bottom`-`684ZZ`-Sitz + `Body_Top`-Servohorn-Flansch, `±55°` Coxa-Yaw, **links & rechts kompatibel**) | Minimale Baumstütze im oberen `Ø 23 mm`-Flansch-Rücksprung, 5 Wandlinien, 40 % Gyroid |
| [**`desk_stand_knob.FCStd`**](models/custom/v2/tooling/desk_stand/parts/desk_stand_knob.FCStd) | **PETG** (Graphit) | 2 Klemmen-Teile plan auf Boden: **M8-Sterngriff** (mit 3× Crush-Ribs) + **M8-Druckteller** (`Ø 26 mm`) | **100 % stützfrei**, 5 Wandlinien, 40 % Gyroid |
| [**`desk_stand_lock_knob.FCStd`**](models/custom/v2/tooling/desk_stand/parts/desk_stand_lock_knob.FCStd) | **PETG** (Signal-Orange) | **Um 90° gedreht flach auf der Griff-Rückseite** (`Ø 19 mm` Sterngriff auf dem Bett, `Ø 10 mm` Kragen zeigt nach oben; 3× Crush-Ribs) | **100 % stützfrei (0 g Support!)** — nur `~1,5–2,8 mm` innere Brücke über dem Sechskantsitz; 5 Wandlinien, 40 % Gyroid |
| [**`desk_stand_clamp_pads.FCStd`**](models/custom/v2/tooling/desk_stand/parts/desk_stand_clamp_pads.FCStd) | **TPU 95A** (Schwarz) | 2× Tischklemmen-Antirutschpads (oben + unten) flach auf Druckbett (**externe Spule**, kein AMS!) | **100 % stützfrei**, 100 % Infill / 4 Wandlinien |
| [**`desk_stand_cradle_sleeve.FCStd`**](models/custom/v2/tooling/desk_stand/parts/desk_stand_cradle_sleeve.FCStd) | **TPU 95A** (Orange / Schwarz) | **4× drucken** — elastische Klick-Rast-Hülse aufrecht auf ebenem Bodenflansch (`Z = 0`, **externe Spule**) | **100 % stützfrei**, 100 % Infill / 4 Wandlinien |
| [**`desk_stand_base_pad.FCStd`**](models/custom/v2/tooling/desk_stand/parts/desk_stand_base_pad.FCStd) | **TPU 95A** (Schwarz) | **4× drucken** — runder Antirutsch-Standfuß (`Ø 24,0 × 2,1 mm`) für den X-Sternfuß flach auf Druckbett (**externe Spule**) | **100 % stützfrei**, 100 % Infill / 4 Wandlinien |

* **Zusätzliche Normteile für den Ständer:**
  * **High Mode (Klemme + Kran-Mast + Cradle):** `1× DIN 933 M8 × 40 mm` Sechskantschraube, `1× DIN 934 M8` Mutter, `4× DIN 7991 M4 × 20 mm` Senkkopfschrauben (direkter Mast-Flansch an Klemme), `1× DIN 933 M4 × 20 mm` Sechskantschraube (Gleitlager-Klemmknauf), `5× DIN 934 M4` Sechskantmuttern (`4×` Mast-Flansch + `1×` in `desk_stand_cradle.FCStd`).
  * **Low Mode (X-Sternfuß + Cradle):** Nutzt denselben `M4 × 20 mm` Gleitlager-Klemmknauf (`0` zusätzliche Schrauben!).
  * **Optionaler Einzelbein-Prüfadapter (`desk_stand_leg_mount.FCStd`):** `+1× DIN 934 M4` Mutter + `4× ISO 7380 M2 × 5 mm` aus der regulären Bein-BOM für das Coxa-Servohorn (optional `2× 20 mm` Klettband für Hochdynamik-Tests).

---

## 4. Nachbearbeitung & Werkstatt-Montage

### 4.1 Einschmelzen der Ruthex Heat-Set Gewindeeinsätze
1. **Werkzeug:** Lötkolben mit spezieller planer Einschmelzspitze für M2 / M3 (z. B. Ruthex Lötspitzenset).
2. **Temperatur:** Lötkolben auf **$220\text{--}230\,^\circ\text{C}$** für PETG ($260\,^\circ\text{C}$ für PA-CF) einstellen.
3. **Durchführung:**
   * Gewindeeinsatz senkrecht in die gedruckte $8^\circ$-Einführschräge einsetzen.
   * Mit der warmen Lötspitze ohne seitlichen Druck leicht axial nach unten führen, bis der Rand des Inserts ca. **$0{,}1\text{--}0{,}2\,\text{mm}$ unter die Bauteiloberfläche** einsinkt.
   * Lötspitze zügig nach oben abziehen und den Kunststoff sofort 10 Sekunden lang mit einer planen Metallfläche (z. B. Rückseite einer Feile) andrücken, damit der Insert plan und fest sitzt.

### 4.2 Einpressen der Kugellager & Flachmuttern
1. **684ZZ Kugellager ($\varnothing 8 \times 3\,\text{mm}$):**
   * Die Lagersitze sind im CAD mit $\varnothing 8{,}05\,\text{mm}$ auf leichten Presssitz dimensioniert.
   * Bei Bedarf Bohrung mit einem Rundschaber säubern und das Lager mit einer M4-Schraube und zwei Beilagscheiben kontrolliert axial in den Sitz einziehen.
2. **DIN 439 M4 Muttern:**
   * In die $SW = 7{,}10\,\text{mm}$ Sechskanttaschen einlegen. Falls die Passung stramm ist, mit dem Lötkolben auf niedrigster Stufe ganz leicht erwärmen und flach bündig eindrücken.

### 4.3 Qualitätskontrolle vor dem Zusammenbau (QC Gate)
- [ ] Alle Bohrungen für Servohörner ($\varnothing 2{,}0\,\text{mm}$) frei von Stringing.
- [ ] M4-Gegenlagerachsen drehen sich ohne Spiel und ohne Klemmen leichtgängig im 684ZZ-Lager.
- [ ] Der Omron-Fußschalter klickt im Tarsus sauber, bevor der Tarsus an den harten Endanschlag anschlägt.
- [ ] Das ADS1115-Breakout liegt flach und wackelfrei auf den beiden Zentrierstiften der Femur-Kammer auf.