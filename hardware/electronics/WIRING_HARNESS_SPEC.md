# Hexapod:Lasius – Kabelbaum- & Konfektionierungs-Spezifikation (Wiring Harness Spec)

---

[Index](../../README.md) | [Software](../../software/README.md) | [Hardware](../../hardware/README.md) | [Docs](../../docs/README.md) |<br>
[Wiring & Schematics](wiring/README.md) | [Closed Loop Plan](../../docs/hardware/closed_loop_plan.md) | [Wiring Plan](../../docs/hardware/wiring_plan.md) | [Electronics Backlog](TODO.md)

---

Dieses Dokument definiert die exakten **Leitungslängen, Kabelbaum-Strukturen, Steckerbelegungen und Werkstatt-Anleitungen** für den Bau und die Serien-Konfektionierung der 18-DOF-Elektronik von **Hexapod:Lasius**. Alle Längenmaße basieren auf den realen 3D-B-Rep-Modellen der Generation v2 (`lasius_wiring_assembly.FCStd`, `body_assembly.FCStd`, `leg_assembly.FCStd`, `coxa_cable_guide.FCStd`, `chassis_core_assembly.FCStd`).

---

## 1. Master-Übersicht: Leitungslängen & Schnittmaße

### 1.1 Bein-Innenverkabelung (Single-Leg Sub-Harness, 6 Beine)

Jedes Bein verfügt über eine autarke Sensorik-Kammer im Oberschenkel ([`parts/femur/femur.FCStd`](../mechanics/models/custom/v2/parts/femur/femur.FCStd)), in der ein 4-Kanal-AD-Wandler (**ADS1115 `V280`**) sitzt.

**Scherfreie v2-Kabelführung (Unified `-Y_leg`-Flanke & Ventral-Femur):**
- **Tibia:** Das 2-adrige Fußschalterkabel läuft 100 % intern und gerade (ohne Haarnadelkurve, $R_{\min} \ge 10{,}9\,\text{mm}$) durch einen $\varnothing 2{,}60\,\text{mm}$-Kanal im $5{,}80\,\text{mm}$ breiten Oberwangen-Mittelsteg bis zum geneigten Austritt am vorderen Servoblock $(6{,}6, 27{,}2, 18{,}0)$ direkt zur Knie-Servotülle.
- **Femur:** Alle Leitungen laufen vom Knie über die druckbettbündige bionische Knie-Kralle an der `-Y`-Schulter (`Face108`, `Y = -28,0 mm`, `Ø 6,0 mm`) vertikal nach unten in den mit **4× M2×6 bündig verschraubten stealth-facettierten „Twin-Hutzen“-Bauchdeckel** ([`parts/femur/femur_belly_cover.FCStd`](../mechanics/models/custom/v2/parts/femur/femur_belly_cover.FCStd), **v2.5**): Die Mitte (`X = 44,6 … 55,4 mm`) liegt mit `0,0 mm` Überstand **100 % bündig** in der gebogenen Femur-Sanduhrkontur (`Z = -10,60 mm`); nur direkt am Hüft- und Knie-Ausgang erheben sich zwei pfeilförmig auslaufende, **45°-gefaste Stealth-Kabelhutzen** auf die volle Durchlasshöhe (`Z = -16,25 mm`, `5,40 mm` lichte Höhe, passend zu den Seitenwangen-Chevrons und dem oberen `Femur_Cover`-Deck). `Tibia_PWM` wölbt sich hinter den Auslasshutzen spannungsfrei nach oben in den nach unten **vollständig offenen ADS1115-Service-Raum** (`Z ≈ -5,60 mm`, `Y = +1,2 mm`, seitlich frei neben den Steckern), während alle 9 ADS1115-Adern geradlinig vertikal in die beiden 4-Pin-Stecker aufsteigen (direkter Stecker-Zugang von unten ohne Öffnen des oberen `Femur_Cover`!).
- **Hüfte & Coxa → Chassis (6× unter-`Body_Top` U-Aussparungen & Clockspring-Führung, Option B „Clean“):** Alle 11 hüftquerenden Adern (`Femur_PWM` 3×, `Tibia_PWM` 3×, `I²C` 4×, `Coxa_Pot` 1×) laufen gebündelt **unterhalb des Hüftgelenks an der `Femur_Servo`-Leitung entlang** (kein Kabel über dem M4-Hüftlagerkopf, 100 % freier Schraubenzugang). Der Coxa-Servo führt seine Leitungen (`Coxa_PWM` 3× + `Coxa_Pot` 1× `WH`) über den kompakten, flachen Seitenauslass direkt auf derselben `-Y_leg`-Flanke aus (alte `+Y`-Öffnung verschlossen, Femur-Schraubenblock massiv), und alle 13 Stränge laufen vereint durch die **2 direkt mitgedruckten bionischen Coxa-Krallen** (`Clip #1` & `Clip #2`, `Z_body = 8,0 mm`). Ab `Clip #2` steigt der `8 mm`-Gewebeschlauch über den hinteren Coxa-Rücken (`50,1 mm`) senkrecht in die kompakte **Snap-In Entry Cradle** (`2,10 mm` Wandung, stützfreie `45°`-Rückhaltelippe, `6,40 mm` Mundweite) der auf den 2 hinteren `Coxa_Servo`-M3-Schrauben verschraubten **[`Coxa_Cable_Guide`](../mechanics/models/custom/v2/parts/coxa/coxa_cable_guide.FCStd)** (`1,95 g` PETG, `210°`-Spool-Drum `R_out = 14,20 mm`, glatte Tangentenbogen-Kontur, 61 Fasen, `0,60 mm` Abstand zum `Ø 25 mm`-Servohorn, `0,75 mm` unter `Body_Top`; `coxa.FCStd` bleibt 100 % unverändert). Von dort legt sich der Stamm als **isometrische `66,1 mm`-Uhrfeder-Halbspirale** (`ΔL ≤ 0,14 mm` über volle `±43°` Coxa-Yaw; `≥ +2,03 mm` Horn-Abstand, `≥ +4,89 mm` Selbstabstand, `≥ +0,98 mm` U-Notch-Randspiel; 30/30 Posen im 3D-B-Rep-Gate verifiziert) in die direkt gegenüber der Standard-Stance liegende, gefaste **U-Aussparung** im oberen `Chassis_Core_Upper` (`W = 8,50 mm`, `Z = 44,80–53,28 mm`, direkt unter `Body_Top`) und wird unmittelbar dahinter an einem stützfrei mitgedruckten **Zugentlastungs-Ösenpaar** (`Z = 42,40–51,40 mm`) per Micro-Kabelbinder fixiert.
  - **Klassisch symmetrische 6-Bein-Anordnung:** Alle 3 linken Beine (`FL, ML, RL` = `leg_assembly.FCStd`) und alle 3 rechten Beine (`FR, MR, RR` = `leg_right_assembly.FCStd`) sind wieder vollständig spiegelsymmetrisch — die alte Zwischenbucht-Sonderlösung mit vertauschten Vorderbeinen entfällt ersatzlos, und die Seitenwand von `Chassis_Core_Upper` bleibt unterhalb von `Z = 44,80 mm` vollständig geschlossen.
- **Ummantelung (Schwarzer Gewebeschlauch):** Der gesamte außenliegende Bein-Kabelbaum wird in **schwarzem PET-Geflechtschlauch** (4 / 6 / 8 mm) mit schwarzen Schrumpfschlauch-Abschlüssen an den Y-Abzweigen und Steckerenden eingefasst (siehe Abschnitt 1.4). Lediglich der interne Tibia-Oberwangenkanal (`Ø 2,60 mm` für 2× AWG 28 Fußschalter) sowie die letzten `~10 mm` an den Servotüllen und dem ADS1115-Ventralport bleiben ungesleevt.

| Signal / Leitung | Adern & Querschnitt | Farbe | 3D-Pfad im CAD (P1–P3) | Bewegungsschleife & Reserve | Konfektionier-Länge (Schnittmaß) | Anschluss / Pin |
| :--- | :--- | :--- | :---: | :---: | :---: | :--- |
| **Coxa-Poti** (Hüft-Yaw) | 1× AWG 28 Silikon | **Weiß** (`WH`) | 126 – 158 mm | $\Delta 32{,}5\,\text{mm}$ (Unter-Hüft-Bogen) + 30 mm Strip | **190 mm** | Servo-Schleifer $\rightarrow$ Wandler `A0` |
| **Femur-Poti** (Oberschenkel) | 1× AWG 28 Silikon | **Weiß** (`WH`) | 51 – 79 mm | $\Delta 27{,}7\,\text{mm}$ (Hüftbogen) + 25 mm Strip | **110 mm** | Servo-Schleifer $\rightarrow$ Wandler `A1` |
| **Tibia-Poti** (Knie) | 1× AWG 28 Silikon | **Weiß** (`WH`) | 103 – 126 mm | $\Delta 23{,}1\,\text{mm}$ (Kniebogen + J-Clip) + 25 mm Strip | **155 mm** | Servo-Schleifer $\rightarrow$ Wandler `A2` |
| **Fußsensor** (Omron D2F-L) | 2× AWG 28 Silikon | **Orange** (`NO`)<br>**Schwarz** (`COM`) | 207 – 225 mm | $\Delta 18{,}2\,\text{mm}$ (Oberwangen-Kanal + J-Clip) + 30 mm Strip | **260 mm** | Mikroschalter $\rightarrow$ Wandler `A3` & `GND` |

> [!TIP]
> **Serienfertigung der 18 Servos:**  
> Wenn alle 18 Servos einheitlich mit einer **200 mm** langen weißen Poti-Litze ausgestattet werden, passt das Maß direkt für alle 6 Coxa-Servos; bei Femur und Tibia kann die Litze beim Crimpen gekürzt werden oder die Reserve verbleibt sauber als Serviceschleife unter dem ADS1115.

---

### 1.2 Leg-to-Chassis I²C-Uplink (6 Beine $\rightarrow$ Zentrale Verteilerschiene)

Verbindung vom **Wandler (`ADS1115 V280`)** in der Femur-Kammer über die Coxa-Aufstiegsführung, die isometrische `66 mm`-Clockspring-Spirale und die 6 unter-`Body_Top` U-Aussparungen direkt von oben zur zentralen **3,3 V / GND-Schiene** und dem **Multiplexer (`PW548A / PCA9548A`)** auf dem Zwischenboden ($X = 0{,}0, Y = 0{,}0, Z = 28{,}0\,\text{mm}$).

| Bein / Position | Kanal-Nr. | I²C-SDA-Farbe | 3D-Pfad im CAD (Max P1) | Strip & Service-Reserve | Standardisierte Schnittlänge |
| :--- | :---: | :--- | :---: | :---: | :---: |
| **Left Front (FL)** | `CH0` | **Blau** (`BU`) | 317 mm | +33 mm Reserve (`ΔL_Yaw ≤ 0,14 mm`) | **350 mm** |
| **Left Middle (ML)** | `CH1` | **Grün** (`GN`) | 275 mm | +75 mm Reserve (`ΔL_Yaw ≤ 0,13 mm`) | **350 mm** |
| **Left Rear (RL)** | `CH2` | **Violett** (`VT`) | 313 mm | +37 mm Reserve (`ΔL_Yaw ≤ 0,12 mm`) | **350 mm** |
| **Right Front (FR)** | `CH3` | **Orange** (`OG`) | 317 mm | +33 mm Reserve (`ΔL_Yaw ≤ 0,14 mm`) | **350 mm** |
| **Right Middle (MR)** | `CH4` | **Weiß** (`WH`) | 275 mm | +75 mm Reserve (`ΔL_Yaw ≤ 0,13 mm`) | **350 mm** |
| **Right Rear (RR)** | `CH5` | **Grau** (`GY`) | 313 mm | +37 mm Reserve (`ΔL_Yaw ≤ 0,12 mm`) | **350 mm** |

*Adern-Zusammensetzung je Uplink (4-polig AWG 28):*
1. **Rot** (`RD`): `3,3 V` Logik-Versorgung
2. **Schwarz** (`BK`): `GND` Masse
3. **Gelb** (`YE`): `SCx` I²C-Takt
4. **Kanal-Farbe**: `SDx` I²C-Daten

> [!NOTE]
> Durch die zentrische Anordnung des Multiplexers bei $(0, 0)$ und die 6 symmetrischen U-Aussparungen bleiben alle 6 I²C-Strecken kompakt ($275\dots 317\,\text{mm}$ in maximal gestreckter Hüft-Hochstellung P1); die isometrische Clockspring-Führung benötigt praktisch keinen Yaw-Längenausgleich ($\Delta L \le 0{,}14\,\text{mm}$ über $\pm 43^\circ$). Alle 6 Kabelstränge können einheitlich auf **350 mm** abgelängt werden.

---

### 1.3 Servo-PWM-Zuleitungen (18 Servos $\rightarrow$ PCA9685 PWM-Controller)

*Werkseitige Kabellänge der Torcster / Reely NR-645 Servos: ca. **300 mm**.*

| Servo-Position | Ziel-Controller | Effektiver 3D-Pfad (3D-CAD-Gate) | Status des 300 mm Werkskabels |
| :--- | :--- | :---: | :--- |
| **Coxa-Servos (6×)** | PCA9685 Links (`0x40`) / Rechts (`0x42`) | 168 – 241 mm<br>(`FL 169, ML 190, RL 240` \| `FR 241, MR 192, RR 168`) | **Ausreichend** (`+59 … +132 mm` Reserve) |
| **Femur-Servos (6×)** | PCA9685 Links (`0x40`) / Rechts (`0x42`) | 215 – 289 mm<br>(`FL 217, ML 238, RL 288` \| `FR 289, MR 240, RR 215`) | **Ausreichend — alle 6/6 ohne Verlängerung!** (`+11 … +85 mm` Reserve dank `RL = CH0–2` / `FL = CH8–10` auf `0x40`) |
| **Tibia-Servos nah** (`FL`, `ML`, `MR`, `RR`) | Zugeordneter PCA9685 | 394 – 418 mm | **Verlängerung erforderlich:** `150 mm` Servo-Verlängerung (gesamt 450 mm) oder Neucrimpen auf 430 mm. |
| **Tibia-Servos fern** (`RL`, `FR`) | Zugeordneter PCA9685 | 466 – 467 mm | **Verlängerung erforderlich:** `200 mm` Servo-Verlängerung (gesamt 500 mm) oder Neucrimpen auf 480 mm. |

---

### 1.4 Gewebeschlauch- & Schrumpfschlauch-Konfektionierung (6 Beine)

Der gesamte außenliegende Kabelbaum wird in **schwarzem PET-Geflechtschlauch** (expandierbar, abriebfest, z. B. Techflex Flexo PET) eingefasst. Die Übergänge an den Servotüllen, am ADS1115-Ventralport und an den Y-Zusammenführungen werden mit **schwarzem 2:1 / 3:1-Schrumpfschlauch** (`~8–10 mm` Abschnitte) gegen Ausfransen gesichert.

| Kabelbaum-Abschnitt | Geführte Adern | PET-Gewebeschlauch | Eff. Ø (mit Schlauch) | Halter-Bohrung | 3D-Länge / Bein (Max P1) | Bedarf 6 Beine (+15 % Verschnitt) |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| **Knie-Drop** (Knie-Tülle $\rightarrow$ `Face108` $\rightarrow$ Twin-Hutze `+X`) | 6 (`Tibia_PWM`, `Tibia_Pot`, `Foot_SW`) | **4 mm** (exp. 3–7 mm) | ~4,6–4,8 mm | `6,2 × 5,40 mm` | ~110 mm | ~0,8 m |
| **Femur Bauchraum innen** (über bündigem Twin-Hutzen-Deckel) | 3 (`Tibia_PWM`) | **4 mm** | ~3,8–4,0 mm | offene Kammer | ~28 mm | ~0,20 m |
| **Femur-Servo-Abzweig** (Tülle $\rightarrow$ Hüft-Y) | 3 (`Femur_PWM`) | **4 mm** | ~3,8–4,0 mm | frei unter Wange | ~45 mm | ~0,35 m |
| **Coxa-Portal-Abzweig** (`-Y`-Seitenauslass) | 4 (`Coxa_PWM`, `Coxa_Pot`) | **4 mm** | ~4,0–4,3 mm | `8,1 × 6,65 mm` | ~15 mm | ~0,15 m |
| **Femur Twin-Hutze `-X` $\rightarrow$ Unter-Hüfte** | 8–9 (`Tibia_PWM`, `I²C`, `Coxa/Femur_Pot`) | **6 mm** (exp. 4–9 mm) | ~5,2–5,5 mm | `6,2 × 5,40 mm` | ~90 mm | ~0,65 m |
| **Coxa-Stamm #1** (Hüft-Y $\rightarrow$ Coxa Kralle #1) | 11 (+ `Femur_PWM`) | **6 mm** | ~5,5–5,9 mm | `Ø 6,8 mm` | ~40 mm | ~0,30 m |
| **Coxa-Stamm #2 → Aufstieg → 66 mm Clockspring → U-Notch** | 13 (+ `Coxa_PWM`) | **8 mm** (exp. 5–12 mm) | ~6,3–6,5 mm | `Ø 7,8 mm` (`Clip #2`) → Cradle `6,40 mm` → U-Notch `8,50 mm` | ~123 mm (`50,1` Aufstieg + `72,6` Spirale/Notch) | ~0,90 m (+Chassis) |

> [!TIP]
> **Werkstatt-Empfehlung (Stückliste gesamt für alle 6 Beine inkl. Chassis-Führung & Reserve):**
> - **PET-Gewebeschlauch Schwarz `4 mm`:** `2,0 m`
> - **PET-Gewebeschlauch Schwarz `6 mm`:** `1,5 m`
> - **PET-Gewebeschlauch Schwarz `8 mm`:** `1,5 m`
> - **Schrumpfschlauch Schwarz (3:1, `6 mm` & `9 mm`):** je `1,0 m` (ca. 10–12 kurze `8 mm`-Manschetten pro Bein für alle Tüllen- und Y-Abschlüsse; Schnittkanten des PET-Schlauchs vor dem Aufziehen kurz mit Heißschneider/Feuerzeug versiegeln).
> - **Montagehinweis `Coxa_Cable_Guide` & Clockspring-Uhrfeder:** Die `Coxa_Cable_Guide` wird mit den **2 hinteren `Coxa_Servo`-M3-Schrauben** (`+2,40 mm` angehobener Schraubenkopf-Sitz in den integrierten Senkungen) direkt auf den Coxa-Servo geschraubt. Der `8 mm`-Stamm steigt hinter `Clip #2` senkrecht in die **Snap-In Entry Cradle** (`Ø 6,5 mm` Gewebeschlauch rastet leicht elastisch hinter die `6,40 mm`-Lippe ein), legt sich spannungsfrei als freie **`66,1 mm`-Uhrfeder-Halbspirale** um die `210°`-Spool-Drum unterhalb von `Body_Top`, tritt durch die direkt gegenüberliegende **U-Aussparung** in `Chassis_Core_Upper` ein und wird unmittelbar dahinter am stützfrei mitgedruckten Ösenpaar per Micro-Kabelbinder zugentlastet. An **Coxa Kralle #1** liegt der `6 mm`-Schlauch leicht ovalisiert unter der unteren Ecke des `Femur_Servo`.
> - **Software-Hinweis `PCA9685_Left` (`0x40`) & klassische Bein-Symmetrie:** Durch die Rückkehr zur klassisch symmetrischen Bein-Anordnung (`FL, ML, RL` = `leg_assembly`; `FR, MR, RR` = `leg_right_assembly`) entsprechen alle `orientation`-Vorzeichen direkt der Standard-Symmetrie (`+1` links, `-1` rechts). Da `PCA9685_Left` (`0x40`) in der vorderen Chassishälfte (`X = +43,25 mm`) mit **`CH0–2` zur Mitte/hinten (`X ≈ +24 … +29 mm`)** und **`CH8–10` nach vorn (`X ≈ +45 … +50 mm`)** verbaut ist, werden **`RL` auf `CH0–2`** und **`FL` auf `CH8–10`** gesteckt (so reichen alle 6 werkseitigen `300 mm`-Femur-Servokabel ohne Verlängerung!). In [`software/lasius-core/src/lasius/core/config.yaml`](../../software/lasius-core/src/lasius/core/config.yaml) müssen dafür die Kanäle von `left_front_*` (`8, 9, 10`) und `left_rear_*` (`0, 1, 2`) entsprechend getauscht werden.

---

## 2. Platinen-Stecker & Pinbelegungen

### 2.1 Wandler-Platine (`ADS1115 V280`) in der Femur-Kammer (6×, Option 1a)

**Einbaulage & Steckrichtung (Option 1a – „Hochgesetzt & Header nach unten“):**
- **Platinenlage:** Die blaue Bestückungsseite (ADS1115-IC + Siebdruck `ADS1115 V280`) zeigt **nach oben (`+Z`)** direkt unter die Sichtfenster des `Femur_Cover` (`Z_PCB = +4,50 … +6,10 mm`, `0,50 mm` unterhalb der Deckel-Dichtlippe). Zwei kurze Niederhalter-Hülsen im Deckel (`Z_bot = +6,25 mm`) sichern die Platine spielfrei auf den beiden Passstiften.
- **10-Pin-Stiftleiste nach unten (`-Z`) eingelötet:** Die beiliegende unbestückte 2,54 mm Stiftleiste wird von der **Unterseite** durchgesteckt und oben auf der Bestückungsseite verlötet (Steckpins ragen in den nach unten weit offenen `12,60 mm` Service-Raum `Z = -8,10 … +4,50 mm` direkt über dem Twin-Hutzen-Bauchdeckel).
- **Wartungs-Ablauf:** Zum An-/Abstecken der Leitungen einfach die 4× M2×6 des unteren `Femur_Belly_Cover` lösen $\rightarrow$ **beide 4-Pin-Stecker liegen sofort frei von unten zugänglich** (das obere `Femur_Cover` muss nur zum Platinen-Tausch geöffnet werden).

**Hardware-Befund (`V280`):** `SCL` liegt vor `SDA`!

```text
Pin-Header Belegung (Stiftleiste nach UNTEN -Z gelötet):
  [ 1: VDD ]  ── 3,3 V Logik (Rot)
  [ 2: GND ]  ── Masse (Schwarz)
  [ 3: SCL ]  ── I²C Takt SCx (Gelb)
  [ 4: SDA ]  ── I²C Daten SDx (Kanal-Farbe)
  [ 5: ADDR]  ── Feste Lötbrücke auf Pin 2 (GND) -> Adresse 0x48
  [ 6: ALRT]  ── (unbeschaltet)
  [ 7: A0  ]  ── Coxa-Poti (Weiß)      [+ 100 nF nach GND auf Platinen-Oberseite]
  [ 8: A1  ]  ── Femur-Poti (Weiß)     [+ 100 nF nach GND auf Platinen-Oberseite]
  [ 9: A2  ]  ── Tibia-Poti (Weiß)     [+ 100 nF nach GND auf Platinen-Oberseite]
  [ 10: A3 ]  ── Fuß-Schalter (Orange) [+ 100 nF nach GND & 10 kΩ Pull-up nach VDD]
```

#### Passiv-Bauteile (sauber auf der **Platinen-Oberseite `+Z`** an den Lötenden verlötet, `4,50 mm` Kopffreiheit unter Deckel):
1. **4× 100 nF MLCC Keramikkondensatoren (Code 104):**
   - Zwischen `A0` und `GND`
   - Zwischen `A1` und `GND`
   - Zwischen `A2` und `GND`
   - Zwischen `A3` und `GND`
2. **1× 10 kΩ SMD- oder Bedrahteter Widerstand:**
   - Zwischen `A3` und `VDD` (`3,3 V`) als definierter Pull-up.
3. **1× Drahtbrücke:**
   - Zwischen `ADDR` und `GND`.

#### Steckverbinder am Wandler (von unten `-Z` gesteckt, kompakter Stecker $\le 8\,\text{mm}$ Bauhöhe empfohlen):
- **Stecker 1 (I²C-Uplink, 4-polig Kurz-Dupont / JST-Buchse):**  
  `[1: Rot (3,3 V), 2: Schwarz (GND), 3: Gelb (SCx), 4: Kanal-Farbe (SDx)]` $\rightarrow$ Pins 1–4.
- **Stecker 2 (Analog-Feedback, 4-polig Kurz-Dupont / JST-Buchse):**  
  `[1: Weiß (A0 Coxa), 2: Weiß (A1 Femur), 3: Weiß (A2 Tibia), 4: Orange (A3 Fuß)]` $\rightarrow$ Pins 7–10.
- **Masse Fußschalter:** Die schwarze `COM`-Ader des Fußschalters wird auf Pin 2 (`GND`) bzw. die Masseleitung des I²C-Steckers gecrimpt/gelötet.

---

### 2.2 Zentrale 3,3 V / GND-Verteilerschiene & Multiplexer (`PW548A`)

Da der violette `PW548A`-Multiplexer auf seinen Kanälen `CH0–CH7` nur `SDx` und `SCx` bereitstellt, fasst die Verteilerplatine die Versorgungs- und Signalleitungen pro Bein zusammen:

```text
Bein-Steckplätze (6x 4-polig, polarisiert oder farblich markiert):
  Pin 1: 3,3 V  (Rot, von zentraler 3,3 V-Schiene)
  Pin 2: GND    (Schwarz, von zentraler Logik-Masse)
  Pin 3: SCx    (Gelb, vom entsprechenden Multiplexer-Kanal SC0–SC5)
  Pin 4: SDx    (Kanal-Farbe, vom entsprechenden Multiplexer-Kanal SD0–SD5)
```

- **Mux-Adresse Jumper `A0`:** Fest auf `3,3 V` gebrückt $\rightarrow$ Multiplexer antwortet auf **`0x71`** (kein Boot-Konflikt mit PCA9685 `0x70 ALLCALL`).
- **Massebezug:** Die Logik-Masse dieser Schiene wird über **genau eine** niederohmige Referenzleitung an den zentralen `Star-GND` des 6 V-Leistungskreises angebunden.

---

### 2.3 PWM-Treiber (`PCA9685`, 2×)

- **Controller Links (`0x40`, vordere Chassishälfte `X = +43,25 mm`):** 9 Servo-Kanäle für die linken Beine (**`RL: CH0–2`**, `ML: CH4–6`, **`FL: CH8–10`** — `RL` nutzt die mittig/hinten liegenden Kanäle `CH0–2`, damit auch `RL_Femur` mit `287,6 mm` im `300 mm`-Werkskabel bleibt). Erweiterung `CH3` / `CH11` frei für linke Mandibel/Kopf.
- **Controller Rechts (`0x42`, Jumper A1 gebrückt, hintere Chassishälfte `X = -43,25 mm`):** 9 Servo-Kanäle für die rechten Beine (`FR: CH0–2`, `MR: CH4–6`, `RR: CH8–10` — `FR` nutzt die mittig/vorn liegenden Kanäle `CH0–2` mit `288,8 mm`). Erweiterung `CH3` / `CH11` frei für rechte Mandibel/Kopf.
- Standard 3-polige Servo-Stecker: `[Braun/Schwarz = GND, Rot = V+ (6V), Gelb/Orange = PWM Signal]`.

---

## 3. Werkstatt-Anleitung: Servo-Umbau (Poti-Leitung Weiß)

### Benötigtes Werkzeug & Material
- 17× Torcster / Reely NR-645 MG BB Servos
- Feindraht-Lötkolben mit feiner Bleistiftspitze (ca. 300–320 °C) und feines Elektroniklot
- Hochflexible Silikonlitze **AWG 28 oder AWG 30 in Weiß**
- Feinmechaniker-Kreuzschlitz-Schraubendreher (Größe **PH0** oder **PH00**)
- Feine Pinzette, Abisolierzange, Schere
- Schrumpfschlauch ($\varnothing 1{,}0\,\text{mm}$) oder Kapton-Tape
- Digitalmultimeter mit feinen Prüfspitzen

---

### Durchführung Schritt für Schritt

#### Schritt 1: Gehäuse vorsichtig öffnen
1. Das Servo mit dem Abtrieb nach unten auf die Arbeitsmatte legen.
2. Die 4 langen Gehäuseschrauben an der Unterseite herausdrehen.
3. Den unteren Plastik-Gehäusedeckel behutsam senkrecht nach oben abziehen.
4. *Wichtig:* Den oberen Getriebedeckel nicht anheben, damit die gefetteten Metallzahnräder nicht herausfallen.

#### Schritt 2: Potentiometer-Schleifer lokalisieren
1. Die kleine Servoplatine leicht anheben oder zur Seite neigen, um freien Blick auf die 3 Anschlüsse des Drehpotentiometers zu erhalten.
2. Das Potentiometer besitzt 3 Anschlusspins:
   - Die beiden **äußeren Pins** liegen an Masse und der internen Referenzspannung.
   - Der **mittlere Pin** ist der bewegliche Schleiferabgriff (Wiper), der das Joint-Winkelsignal liefert.

#### Schritt 3: Weiße Ader anlöten
1. Ein Stück weiße Silikonlitze (**180 mm**) an einem Ende ca. 1,5–2,0 mm abisolieren und mit minimal Lot vorverzinnen.
2. Die Litze zügig und präzise an den **mittleren Anschluss** des Potentiometers anlöten (Lötzeit $< 2\,\text{s}$, um den Kunststoffkörper des Potis nicht zu überhitzen).
3. Sicherstellen, dass keine Zinnbrücke zu den Nachbarpins oder zum Servogehäuse besteht.
4. Lötstelle mit einem winzigen Tropfen Heißkleber oder Kapton-Band gegen Erschütterung und Berührung sichern.

#### Schritt 4: Leitungsführung & Zusammenbau
1. Die weiße Litze parallel zum bestehenden 3-adrigen Servokabel durch die seitliche Gummitülle bzw. Gehäuse-Aussparung nach außen führen.
2. Die Elektronikplatine wieder sauber in die Führungsnuten des Gehäuses einsetzen.
3. Den unteren Gehäusedeckel aufsetzen; dabei strikt darauf achten, dass keine Leitungen im Dichtungsrand eingeklemmt werden.
4. Die 4 Gehäuseschrauben über Kreuz handfest anziehen.

---

### Schritt 5: Zwingende Qualitäts- & Überspannungs-Prüfung (QC Gate)

> [!CAUTION]
> **Elektrische Zerstörungsgefahr bei Fehlverkabelung:**  
> Wird versehentlich einer der äußeren Pins kontaktiert oder liegt ein interner Kurzschluss vor, kann die Spannung $3{,}3\,\text{V}$ überschreiten. Bei Anschluss an den ADS1115 zerstört eine Spannung $> 3{,}6\,\text{V}$ den ADC-Kanal und gefährdet den Raspberry Pi!

Jedes der 17 modifizierten Servos muss vor dem Weiterbau zwingend dieses Messprotokoll durchlaufen:

```text
Messaufbau:
  [ Labornetzteil / 6V Quelle ] ───> Servo Rot (+) & Braun/Schwarz (-)
  [ Digitalmultimeter (DC V)  ] ───> COM an Braun/Schwarz (-)
                                ───> V-Prüfspitze an neue weiße Leitung
```

#### Prüf-Kriterien:
1. **Ruhespannung bei Mittelstellung (Neutral ~1500 µs):**
   * Sollwert: **$1{,}55\,\text{V} \dots 1{,}57\,\text{V}$**
2. **Spannungshub über den manuellen oder servogesteuerten Stellweg ($\pm 60^\circ$ bis $\pm 90^\circ$):**
   * Bei Drehung im Uhrzeigersinn: Spannung steigt monoton bis max. ca. **$2{,}10\dots 2{,}25\,\text{V}$**.
   * Bei Drehung gegen den Uhrzeigersinn: Spannung sinkt monoton bis min. ca. **$0{,}88\dots 1{,}00\,\text{V}$**.
3. **Hard-Limit Sicherheitskriterium:**
   * Zu **keinem Zeitpunkt** des gesamten Drehwinkels darf die gemessene Spannung **$\mathbf{> 3{,}30\,\text{V}}$** betragen!
4. **Freigabe:** Erst wenn Kriterien 1–3 erfüllt sind, erhält das Servo das Freigabelabel für die Montage im Chassis.
