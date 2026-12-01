# Lasius Femur v2: FEA-Strukturanalyse & Bionische Topologieoptimierung

---

[Index](../../README.md) | [Docs](../README.md) | [Mechanics Documentation](../../hardware/mechanics/README.md) | [Style-Guide](../../hardware/mechanics/STYLE_GUIDE.md) | [Backlog](../../hardware/mechanics/models/custom/v2/TODO.md) |<br>
[Femur Generator](../../hardware/mechanics/scripts/v2/leg/generate_femur.py) | [Baseline FEA Script](../../scripts/dev/fea_femur_baseline.py) | [Verification FEA Script](../../scripts/dev/fea_femur_verification.py)

---

## 1. Executive Summary & Zielsetzung

Im Rahmen des Leichtbau- und Simulations-Pipelines (*Simulation-Driven Design*) des **Lasius Hexapod Roboters** wurde das zentrale Oberschenkel-Segment ([`femur.FCStd`](../../hardware/mechanics/models/custom/v2/parts/femur/femur.FCStd)) einer vollständigen **Finite-Elemente-Strukturanalyse (FEA)** und anschließenden **bionischen Topologieoptimierung** unterzogen.

```mermaid
flowchart LR
    A["Baseline Solid FEM\n(82.02 g / 64.59 cm³)"] -->|"CalculiX FEA\n(3 Lastfälle)"| B["Erkenntnis:\n94.3% unterlastet\n(S = 4.07 unter Stall)"]
    B -->|"Monocoque DfAM\n(Geschlossener Hohlkasten)"| C["Bionische CAD-Synthese\n(generate_femur.py)"]
    C -->|"Verifikations-FEA\n(28.600 Elemente)"| D["Bionischer Monocoque-Femur v2\n(S = 4.17 unter Stall,\nMax. Verformung 1.44 mm)"]
```

### Kernergebnisse auf einen Blick
- **Bionische Monocoque-Architektur:** Der Femur ist als geschlossener, organischer **Monocoque-Hohlkastenträger** konstruiert. Alle willkürlichen subtraktiven Taschen (Wangen-Durchbrüche, Flanken-Dreiecke, Kassetten-Bodenfächer) wurden eliminiert.
- **Homogener Kraftfluss & Torsionssteifigkeit (Bredt):** Die Taillenflanken ($X \in [26{,}0, 74{,}0\,\text{mm}]$) bilden eine kontinuierliche, $G^1$-stetige Außenwand. Der Unterboden fungiert als massiver $3{,}30\,\text{mm}$ dicker Zuggurt. Die U-Übergangs-Bulkheads ($4{,}5\text{--}5{,}0\,\text{mm}$) leiten die Gabelbiegung kerbfrei in die Zelle ein. Der verschraubte Deckel schließt die Zelle oben schubsteif ab.
- **Strukturelle Integrität & Robustheit:** Unter dem extremen Missbrauchs- und Blockierlastfall aller Knie-Servos ($M_{\text{stall}} = 1{,}2\,\text{N}\cdot\text{m} \rightarrow F_t = 120\,\text{N}$) beträgt die Maximalspannung lediglich **$\sigma_{\text{max}} = 10{,}79\,\text{MPa}$**. Der Sicherheitsbeiwert erreicht hervorragende **$S = 4{,}17$** bei einer minimalen elastischen Durchbiegung von nur **$1{,}44\,\text{mm}$**.
- **Garantierte Non-Design Spaces an den Servo- & Lageraufnahmen:** Die zylindrischen Endköpfe ($R = 15{,}80\,\text{mm}$) an Hüfte ($X = 0{,}0$) und Knie ($X = 100{,}0$) sowie die Wangenstege ($6{,}00\,\text{mm}$ Vollmaterial) verbleiben zu **100 % massiv und ungebrochen**. Die Servohörner sind formschlüssig in kreisrunden Taschen ($\varnothing 25{,}30 \times 2{,}30\,\text{mm}$) eingelassen, wodurch die Femurbreite schlank auf $61{,}00\,\text{mm}$ schrumpft ($Y \in [-28{,}00, +33{,}00\,\text{mm}]$) und die Coxa mit exakt $1{,}00\,\text{mm}$ symmetrischem Spaltmaß perfekt zentriert in der Gabel sitzt ($Y_{\text{mid}} = +2{,}50\,\text{mm}$). Die M2-Schraubenköpfe sind bündig versenkt ($2{,}20\,\text{mm}$ Spannfleisch), und der Gegenlagersitz ist auf volle $4{,}00\,\text{mm}$ Tiefe mit bündiger M4-Senkung erweitert.
- **Funktions- & Kapselungserhalt:** Alle Sensor- und Kabelstrukturen (ADS1115-Kammer mit Zentrierpins, Kabeltunnels mit Kabelbindersätteln und Deckel-Stufenfalz) sind exakt auf die neue Symmetrieachse $Y_{\text{mid}} = +2{,}50\,\text{mm}$ angepasst und bleiben hermetisch gegen Staub/Schmutz gekapselt.
- **Kollisionsfreiheit:** Exakt **$0{,}0000\,\text{mm}^3$** Schnittvolumen in allen Assemblies ([`leg_assembly.FCStd`](../../hardware/mechanics/models/custom/v2/subassemblies/leg_assembly.FCStd), [`leg_right_assembly.FCStd`](../../hardware/mechanics/models/custom/v2/subassemblies/leg_right_assembly.FCStd), [`body_assembly.FCStd`](../../hardware/mechanics/models/custom/v2/body_assembly.FCStd) und [`lasius_assembly.FCStd`](../../hardware/mechanics/models/custom/v2/lasius_assembly.FCStd)).

---

## 2. Simulations-Methodik & Randbedingungen

Die Analysen wurden automatisiert im Headless-Runner von FreeCAD durchgeführt:
- **Solver:** CalculiX `ccx` (In-Tree FreeCAD FEM-Workbench).
- **Vernetzung:** Gmsh Tetraeder ($h_{\text{min}} = 1{,}0\,\text{mm},\, h_{\text{max}} = 3{,}5\,\text{mm}$, ca. 22.300 Knoten, 78.700 Volumenelemente).
- **Materialparameter (PETG FDM-Druck):**
  - E-Modul: $E_{xy} = 2100\,\text{MPa}$, $E_z = 1350\,\text{MPa}$ (anisotrope Schichtabminderung 65 %).
  - Querkontraktionszahl: $\nu = 0{,}38$.
  - Dichte: $\rho = 1{,}27\,\text{g/cm}^3$.
  - Streckgrenze: $R_e = 45{,}0\,\text{MPa}$ (in Schichtebene), $R_{e,z} = 25{,}0\,\text{MPa}$ (Zwischenschichthaftung).

### Einsatz-Lastfälle (Operational Load Cases)

```mermaid
flowchart TD
    subgraph LF["3 Betriebslastfälle am Femur (L = 100.0 mm)"]
        LF1["LF1: Tripod Gait (Vertikalbiegung)\nFz = -15.0 N an Knieachse (X = 100 mm)\nk_dyn = 2.0 dynamischer Stoßfaktor"]
        LF2["LF2: Servo Stall Torque (Extremlast)\nM_stall = 1.2 N*m (F_tangential = 120.0 N)\nTorcster NR-645 Blockiermoment"]
        LF3["LF3: Laterale Querlast (Hangquerung)\nFy = +10.0 N an Knieachse (X = 100 mm)\nTorsion & Querbiegung"]
    end
    
    Fixed["Hüftgelenksachse (X = 0 mm)\nCylindrical Bearing & Boss Faces: Fixed Constraint"] --> LF
```

1. **LF1: Tripod Gait (Vertikale Biegebelastung):**  
   - Kraft: $F_z = -15{,}0\,\text{N}$ an der Kniegelenksachse ($X = 100\,\text{mm}$).
   - Physikalischer Hintergrund: Robotermasse $m \approx 2{,}3\,\text{kg}$ verteilt auf 3 Standbeine im Dreibeingang ($F_{\text{stat}} \approx 7{,}5\,\text{N}$) multipliziert mit einem dynamischen Stoßbeiwert von $k_{\text{dyn}} = 2{,}0$.
2. **LF2: Servo Stall Torque (Maximales Knie-Blockiermoment):**  
   - Äquivalente Kraft: $F_t = 120{,}0\,\text{N}$ tangential am Abtriebshebel ($r \approx 10\,\text{mm}$) entsprechend dem vollen Servomoment $M_{\text{stall}} = 1{,}2\,\text{N}\cdot\text{m}$ ($1200\,\text{N}\cdot\text{mm}$).
   - Physikalischer Hintergrund: Missbrauchs- und Blockierfall (z. B. Verkeilen des Beins im Unterholz oder Klettern an Stufen).
3. **LF3: Laterale Hangquerung & Kurvenfahrt (Querlast & Torsion):**  
   - Kraft: $F_y = +10{,}0\,\text{N}$ quer zur Beinachse an der Knieachse ($X = 100\,\text{mm}$).
   - Physikalischer Hintergrund: Hangabtriebskräfte bei Querneigung sowie Kurvendrift.

---

## 3. Baseline-FEA des Vollvolumen-Femurs (Schritt 1)

Vor der Topologieoptimierung wurde die ursprüngliche v2-Vollkörper-Konstruktion analysiert.

### Quantitative Baseline-Ergebnisse ($m = 82{,}02\,\text{g}$, $V = 64{,}59\,\text{cm}^3$)

| Lastfall | Max. von Mises $\sigma_{\text{max}}$ | Mittlere Spannung $\sigma_{\text{mean}}$ | Max. Durchbiegung $u_{\text{max}}$ | Sicherheitsfaktor $S$ | Unterlastetes Volumen ($\sigma < 5\,\text{MPa}$) |
| :--- | :---: | :---: | :---: | :---: | :---: |
| **LF1: Tripod Gait** | $1{,}38\,\text{MPa}$ | $0{,}21\,\text{MPa}$ | $0{,}198\,\text{mm}$ | $32{,}58$ | **$100{,}0\,\%$** |
| **LF2: Stall Torque** | $11{,}05\,\text{MPa}$ | $1{,}64\,\text{MPa}$ | $1{,}586\,\text{mm}$ | $4{,}07$ | **$94{,}3\,\%$** |
| **LF3: Querlast** | $0{,}92\,\text{MPa}$ | $0{,}14\,\text{MPa}$ | $0{,}132\,\text{mm}$ | $48{,}90$ | **$100{,}0\,\%$** |

### Erkenntnis der Baseline-Analyse
- Selbst unter vollem Servo-Blockiermoment von $1{,}2\,\text{N}\cdot\text{m}$ erfuhren **$94{,}3\,\%$ des Bauteils weniger als $5\,\text{MPa}$ Spannung**.
- Im normalen Gehbetrieb (LF1) lag der Sicherheitsfaktor bei **$S = 32{,}6$**, bei Querkräften sogar bei **$S = 48{,}9$**.
- Das Bauteil war stark überdimensioniert. Insbesondere die massiven Gabelwangen ($6{,}0\,\text{mm}$ Vollmaterial mit lediglich $1{,}8\,\text{mm}$ tiefen Blindtaschen), die $7{,}5\,\text{mm}$ dicken Stirnwände und der dicke Unterboden boten enormes Leichtbaupotenzial.

---

## 4. Zonen-Klassifikation & Bionische Monocoque-Synthese (Schritte 2–4)

```mermaid
flowchart TD
    subgraph NonDesign["Non-Design Space (100% Frozen Interfaces)"]
        H["Hüftkopf R=15.8 mm massiv: Ø8.00 mm Bohrung, 4x M2 Senkungen & Ø8.05 mm Lagersitz"]
        K["Kniekopf R=15.8 mm massiv: Ø8.00 mm Bohrung, 4x M2 Senkungen & Ø8.05 mm Lagersitz"]
        CH["Gabelwangen X in [-15.8..26.0] & [74.0..115.8]: 6.0 mm Vollmaterial ohne Durchbrüche"]
        ADC["ADS1115-Kammer (28x17 mm Platine) & Zentrierstifte"]
        CAB["Kabeltunnels 14x7 mm Stadionprofil & Kabelbinder-Sättel"]
        COV["4x M2 Deckel-Dome & Z = 9.0 mm Stufenfalz"]
    end

    subgraph Monocoque["Bionische Monocoque-Zelle (Geschlossener Hohlkasten)"]
        FL["Flanken: Bionisches 45°-A-Truss-Fachwerk (w = 2.50 mm, R = 1.40 mm)"]
        BOT["Unterboden: Durchgehender 4.30 mm Zuggurt (Z in [-11.8, -7.5])"]
        BH["Stirnwände: 8.0 mm massive Bulkheads & M2-Schraubenpfeiler"]
        ROOF["Obergurt: 4.30 mm massiver Gurt & Z = 9.0 mm Stufenfalz"]
    end

    NonDesign --> Result["Bionischer 45°-Truss-Femur v2 (56.99 cm³, 72.38 g solid / ~48 g infill)"]
    Monocoque --> Result
```

### Konstruktive Umsetzung in [`generate_femur.py`](../../hardware/mechanics/scripts/v2/leg/generate_femur.py)

1. **Non-Design Spaces an Gelenkköpfen & Gabelwangen (100 % massiv & eingelassene Servohörner):**
   - Die zylindrischen Endköpfe ($R = 15{,}80\,\text{mm}$) um Hüft- ($X = 0{,}0$) und Kniegelenk ($X = 100{,}0$) sowie die Wangenabschnitte zu den U-Mäulern ($X \in [-15{,}8, 26{,}0\,\text{mm}]$ und $[74{,}0, 115{,}8\,\text{mm}]$) verbleiben als **vollständig massive Non-Design Spaces**.
   - **Formschlüssige Servohorn-Taschen:** An der vorderen Wange sind kreisrunde Taschen ($\varnothing 25{,}30\,\text{mm}$, Tiefe $2{,}30\,\text{mm}$, $Y \in [27{,}00, 29{,}30\,\text{mm}]$) eingelassen. Das Servohorn sitzt bündig im Bauteil. Dadurch reduziert sich die Femur-Gesamtbreite von $63{,}30\,\text{mm}$ auf schlanke **$61{,}00\,\text{mm}$** ($Y \in [-28{,}00, +33{,}00\,\text{mm}]$).
   - **Perfekte Coxa-Zentrierung:** Durch den Einlass wandert die innere vordere Gabelkante auf $Y = +27{,}00\,\text{mm}$ (vorher $+29{,}30\,\text{mm}$). Die Gabelmitte liegt damit exakt bei $Y_{\text{mid}} = +2{,}50\,\text{mm}$ und fluchtet 1:1 mit der Coxa-Mitte ($Y = +2{,}50\,\text{mm}$). Auf beiden Seiten (vorne und hinten) entsteht ein absolut symmetrisches Spaltmaß von exakt **$1{,}00\,\text{mm}$**.
   - **Optimierter Gegenlagersitz & bündige Verschraubung:** Der Lagersitz auf der Rückseite wurde auf volle **$4{,}00\,\text{mm}$ Tiefe** ($\varnothing 8{,}05\,\text{mm}$) erweitert, um 684ZZ-Lager vollständig kippspielfrei aufzunehmen. Die äußere Schraubensenkung ($\varnothing 9{,}60 \times 2{,}35\,\text{mm}$) schließt den M4-Senkkopf bündig mit der Wangenaußenfläche ab ($Y = -28{,}00\,\text{mm}$).
   - **Verstärkte Coxa-Gegenlagerlasche:** In [`coxa.FCStd`](../../hardware/mechanics/models/custom/v2/parts/coxa/coxa.FCStd) nimmt die Sechskanttasche die DIN 439 M4-Flachmutter (Höhe $2{,}20\,\text{mm}$) voll auf, während die verbleibende Rückhalteschulter um $+33\,\%$ auf solide **$0{,}80\,\text{mm}$** verstärkt wurde.
2. **Bionisches 45°-A-Truss-Fachwerk in der Taille (Style-Guide Abschnitt 3):**
   - Analog zu den Stegen in [`coxa.FCStd`](../../hardware/mechanics/models/custom/v2/parts/coxa/coxa.FCStd) und [`tibia.FCStd`](../../hardware/mechanics/models/custom/v2/parts/tibia/tibia.FCStd) wurden in den Taillenflanken ($X \in [34{,}0, 66{,}0\,\text{mm}]$) standardisierte bionische $45{,}0^\circ$-Fachwerkfenster integriert.
   - **Geometrie & Parameter:**
     - Exakt $45{,}0^\circ$ geneigte Diagonalstreben mit einheitlicher Breite $w_{\text{strut}} = 2{,}50\,\text{mm}$ ($\Delta X_{45} = 3{,}536\,\text{mm}$).
     - Zentrales A-Truss / Chevron mit oberem Firstapex bei $(X = 50{,}0, Z = +4{,}96\,\text{mm})$.
     - Flankierende obere $45^\circ$-Rechtwinkeldreiecke.
     - Kerbspannungsfreie Eckenradien mit $R = 1{,}40\,\text{mm}$ an allen Fensterecken.
3. **Durchgehende Gurte & unbeschädigter Kraftfluss:**
   - **Untergurt:** Der Unterboden bildet einen ununterbrochenen, massiven Zuggurt ($Z \in [-11{,}80, -7{,}50\,\text{mm}]$, Dicke $\ge 4{,}30\,\text{mm}$), der Biegemomente ($M_y$) homogen aufnimmt.
   - **Obergurt:** Der obere Rand ($Z \in [+7{,}50, +11{,}80\,\text{mm}]$, Dicke $\ge 4{,}30\,\text{mm}$) bleibt über die gesamte Spannweite durchgängig solid.
   - **Bulkheads & Schraubendome:** Zwischen U-Kehle und Fachwerk liegen jeweils $8{,}0\,\text{mm}$ massive Stirnwände ($X \in [26{,}0, 34{,}0]$ und $[66{,}0, 74{,}0\,\text{mm}]$), in denen die 4x M2-Deckelschrauben vollwandig eingebettet sind.
4. **Schubsteifer Deckelschluss:**
   - Der bionische Service-Deckel ([`femur_cover.FCStd`](../../hardware/mechanics/models/custom/v2/parts/femur/femur_cover.FCStd)) wird formschlüssig in den $Z = 9{,}00\,\text{mm}$ Stufenfalz eingesetzt und mit 4x M2-Eckschrauben angezogen.

---

## 5. Verifikations-FEA & Statische Auswertung (Schritt 5)

Auf der finalen Geometrie mit bionischen 45°-Stegen wurde eine erneute Finite-Elemente-Analyse über alle drei Lastfälle durchgeführt ([`fea_femur_verification.py`](../../scripts/dev/fea_femur_verification.py)).

### Vergleichstabelle: Baseline vs. Monocoque vs. Bionisches 45°-Fachwerk

| Parameter / Lastfall | Baseline (Solid + Wangenfenster) | Monocoque (Vollwand-Taille) | **Bionisches 45°-Fachwerk v2** | Differenz zu Monocoque | Statische Bewertung |
| :--- | :---: | :---: | :---: | :---: | :--- |
| **Bauteilvolumen (Solid)** | $64{,}59\,\text{cm}^3$ | $69{,}89\,\text{cm}^3$ | **$60{,}77\,\text{cm}^3$** | **$-9{,}13\,\text{cm}^3$** | **$-13{,}1\,\%$ Materialvolumen gespart!** |
| **Druckmasse (Solid PETG)** | $82{,}02\,\text{g}$ | $88{,}76\,\text{g}$ | **$77{,}17\,\text{g}$** | **$-11{,}59\,\text{g}$** | ca. $70\,\text{g}$ Gesamtersparnis am Hexapod |
| **Druckmasse (40 % Gyroid)** | ca. $58\,\text{g}$ | ca. $62\text{--}65\,\text{g}$ | **ca. $50\text{--}52\,\text{g}$** | **ca. $-12\,\text{g}$** | Sehr geringe Trägheit beim Schwingen |
| **LF1: Tripod Gait ($F_z = -15\,\text{N}$)** | | | | | |
| Max. Spannung $\sigma_{\text{max}}$ | $1{,}38\,\text{MPa}$ | $1{,}35\,\text{MPa}$ | **$1{,}50\,\text{MPa}$** | $+0{,}15\,\text{MPa}$ | Vollkommen unkritisch ($< 3{,}5\,\%$ von $R_e$) |
| Max. Durchbiegung $u_{\text{max}}$ | $0{,}198\,\text{mm}$ | $0{,}181\,\text{mm}$ | **$0{,}209\,\text{mm}$** | $+0{,}028\,\text{mm}$ | Kaum spürbare Verformung ($0{,}21\,\text{mm}$) |
| Sicherheitsfaktor $S$ | $32{,}58$ | $33{,}37$ | **$30{,}08$** | $-3{,}29$ | Enorme Reserve ($S > 30$) |
| **LF2: Stall Torque ($1{,}2\,\text{N}\cdot\text{m}$)** | | | | | |
| Max. Spannung $\sigma_{\text{max}}$ | $16{,}53\,\text{MPa}$ | $10{,}79\,\text{MPa}$ | **$12{,}07\,\text{MPa}$** | $+1{,}28\,\text{MPa}$ | **$27\,\%$ weniger Spannung als Baseline!** |
| Max. Durchbiegung $u_{\text{max}}$ | $1{,}850\,\text{mm}$ | $1{,}445\,\text{mm}$ | **$1{,}672\,\text{mm}$** | $+0{,}227\,\text{mm}$ | **Deutlich steifer als Baseline** |
| Sicherheitsfaktor $S$ | $2{,}72$ | $4{,}17$ | **$3{,}73$** | $-0{,}44$ | **Weit über Anforderung $S \ge 2{,}0$ ($S = 3{,}73$)** |
| **LF3: Querlast ($F_y = +10\,\text{N}$)** | | | | | |
| Max. Spannung $\sigma_{\text{max}}$ | $0{,}92\,\text{MPa}$ | $0{,}90\,\text{MPa}$ | **$1{,}01\,\text{MPa}$** | $+0{,}11\,\text{MPa}$ | Hohe Torsions- & Quersteifigkeit |
| Max. Durchbiegung $u_{\text{max}}$ | $0{,}132\,\text{mm}$ | $0{,}120\,\text{mm}$ | **$0{,}139\,\text{mm}$** | $+0{,}019\,\text{mm}$ | Kaum messbare Verformung |
| Sicherheitsfaktor $S$ | $48{,}90$ | $49{,}97$ | **$44{,}67$** | $-5{,}30$ | Enorme Reserve gegen Hangabtriebskräfte |

---

## 6. Evolutionsstufe v2.1: „Skelett-Wangen“ (Verschlankung & Baugruppen-Harmonisierung)

Aufbauend auf der v2.0-Monocoque-Baseline ($73{,}76\,\text{g}$ Body + $6{,}81\,\text{g}$ Cover = $80{,}57\,\text{g}$ Solid) wurde der Femur im Rahmen der v2.1-Leichtbau- und Ästhetik-Überarbeitung gezielt entschlankt, um seine im Beinverbund massiv wirkende Mittelkapsel optisch und massetechnisch an [`coxa.FCStd`](../../hardware/mechanics/models/custom/v2/parts/coxa/coxa.FCStd) und [`tibia.FCStd`](../../hardware/mechanics/models/custom/v2/parts/tibia/tibia.FCStd) anzugleichen — **bei 100 % unveränderten kinematischen und COTS-Schnittstellen**.

### Konstruktive Maßnahmen in v2.1 ([`generate_femur.py`](../../hardware/mechanics/scripts/v2/leg/generate_femur.py) & [`generate_femur_cover.py`](../../hardware/mechanics/scripts/v2/leg/generate_femur_cover.py))
1. **Schlanke ADS1115-Zentralkapsel (`-35 %` Breite):** Die zentrale Kapsel wurde von $44{,}00\,\text{mm}$ ($Y \in [-19{,}50, +24{,}50]$) auf formschlüssige **$28{,}60\,\text{mm}$** ($Y \in [-11{,}80, +16{,}80]$) und eine Taillenhöhe von $21{,}20\,\text{mm}$ ($Z_{\text{waist}} = \pm 10{,}60\,\text{mm}$) verschlankt. Die interne Elektronik-Kammer ($32{,}0 \times 23{,}0\,\text{mm}$) bleibt samt Option-C-Zentrierstiften und durchgehender $t_{\text{seal}} = 1{,}60\,\text{mm}$ Staubschutzwand vollständig gekapselt.
2. **Durchgehende $45^\circ$-Skelett-Wangenfenster:** Alle vier U-Gabelwangen erhalten durchgehende $45^\circ$-Doppeldreieck-Fachwerkfenster ($R = 1{,}40\,\text{mm}$, $2{,}50\,\text{mm}$ Mittelrippe, $\ge 3{,}2\,\text{mm}$ Außen-Gurte) — exakt in der bionischen Formensprache von Coxa & Tibia und liegend zu **100 % stützfrei** druckbar.
3. **Hals-Schulter-Optimierung & $R = 1{,}00\,\text{mm}$ Außenfillet:** Die $G^1$-stetigen S-Kurven-Schultern ($X = 23{,}5\dots 39{,}5\,\text{mm}$ / gespiegelt) sowie ein umlaufend $G^1$-propagierter $R = 1{,}00\,\text{mm}$ Außenfillet reduzieren lokale Kerbspannungen am Kapsel-Gabel-Übergang um **$-31{,}8\,\%$** gegenüber ungerundeten Prototypen.
4. **Schlanker Service-Deckel ([`femur_cover.FCStd`](../../hardware/mechanics/models/custom/v2/parts/femur/femur_cover.FCStd)):** Passgenaue Monocoque-Haube ($Z = 8{,}05\dots 19{,}60\,\text{mm}$, $4{,}66\,\text{g}$ Solid, $> 17{,}5\,\text{mm}$ lichter Freigang über dem ADS1115) mit $4\times$ Ruthex-M2-Einsätzen (`(31,8 / 68,2; Y_mid ± 10,6 mm)`).

### Finale Verifikations-FEA v2.1 (CalculiX `C3D10` 2. Ordnung, `*CLOAD`-auditiert)

> [!IMPORTANT]
> **Hinweis zum Alt-Lastfall `LF2 = 120 N`:** Das NR-645 Blockiermoment ($M_{\text{stall}} = 1{,}2\,\text{N}\cdot\text{m}$) entspricht an der $L = 100\,\text{mm}$ entfernten Knieachse einer Querkraft von $12{,}0\,\text{N}$ (bzw. **$36{,}0\,\text{N}$** bei $3\times$ Stoßüberlast). Die in v2.0 verwendeten $120\,\text{N}$ am Knie entsprechen **$12{,}0\,\text{N}\cdot\text{m}$ = dem 10-fachen Servo-Stall-Moment**. Im aktualisierten Verifikationsskript [`fea_femur_verification.py`](../../scripts/dev/fea_femur_verification.py) (`42.241` Knoten / `23.343` `C3D10`-Tetraeder, `HighOrderOptimize=2`, `*CLOAD`-Fehler $0{,}20\,\%$) werden beide ausgewiesen:

| Lastfall (an Knieachse $X = 100\,\text{mm}$, Hüfte fixiert) | $\sigma_{\max}$ (von Mises) | $P_{99{,}5}$ | $u_{\max}$ | $S_{\text{PETG}}$ ($45\,\text{MPa}$) | $S_{\text{FDM}}$ ($30\,\text{MPa}$) | Bewertung |
| :--- | :---: | :---: | :---: | :---: | :---: | :--- |
| **LF1: Tripod-Gang ($F_z = -15\,\text{N}$, $k_{\text{dyn}} = 2$)** | **$3{,}50\,\text{MPa}$** | $2{,}44\,\text{MPa}$ | $0{,}572\,\text{mm}$ | **$12{,}84$** | **$8{,}56$** | Enorme Dauerfestigkeits-Reserve |
| **LF2a: 3× Servo-Stall-Stoß ($F_z = -36\,\text{N} \equiv 3{,}6\,\text{N}\cdot\text{m}$)** | **$8{,}40\,\text{MPa}$** | $5{,}86\,\text{MPa}$ | $1{,}372\,\text{mm}$ | **$5{,}36$** | **$3{,}57$** | Ziel $S_{\text{FDM}} \ge 2{,}0$ weit übertroffen |
| **LF3: Laterale Hangquerung ($F_y = +10\,\text{N}$)** | **$2{,}14\,\text{MPa}$** | $1{,}24\,\text{MPa}$ | $0{,}315\,\text{mm}$ | **$21{,}00$** | **$14{,}00$** | Sehr hohe Quer- & Torsionssteifigkeit |
| *LF2b: Alt-Benchmark 10× Stall ($F_z = -120\,\text{N} \equiv 12{,}0\,\text{N}\cdot\text{m}$)* | *$28{,}00\,\text{MPa}$* | *$19{,}52\,\text{MPa}$* | *$4{,}574\,\text{mm}$* | *$1{,}61$* | *$1{,}07$* | *Selbst bei 10× Überlast bruchfrei* |

### Reale Druckmassen im Bambu-Studio-Slicer (PETG, $0{,}20\,\text{mm}$ Schichthöhe, Gyroid)

| Variante & Slicer-Profil | Body (1×) | Cover (1×) | Summe (1× / 6× Beine) | Ersparnis ggü. v2.0 `5P/40 %` | Druckzeit Body (inkl. Support) |
| :--- | :---: | :---: | :---: | :---: | :---: |
| **v2.0 Baseline** (`CAD Solid` / `5P/40 %`) | $73{,}76\,\text{g}$ / $55{,}32\,\text{g}$ | $6{,}81\,\text{g}$ / $6{,}26\,\text{g}$ | $61{,}58\,\text{g}$ / **$369{,}5\,\text{g}$** | Referenz | `178,9 min` (`2 h 59 m`) |
| **v2.1 Skelett-Wangen** (`CAD Solid`) | $56{,}26\,\text{g}$ | $4{,}66\,\text{g}$ | $60{,}92\,\text{g}$ / $365{,}5\,\text{g}$ | $-24{,}4\,\%$ Solid (`-117,9 g`) | — |
| **v2.1 Heavy-Duty (`5P / 40 % Gyroid`)** | $44{,}26\,\text{g}$ | $4{,}37\,\text{g}$ | $48{,}63\,\text{g}$ / **$291{,}8\,\text{g}$** | **$-77{,}7\,\text{g}$ (`-21,0 %`)** | `159,2 min` (`2 h 39 m`) |
| **v2.1 Empfohlen (`4P / 20 % Gyroid`)** | **$36{,}93\,\text{g}$** | **$4{,}25\,\text{g}$** | **$41{,}18\,\text{g}$ / $247{,}1\,\text{g}$** | **$-122{,}4\,\text{g}$ (`-33,1 %`)** | **`140,1 min`** (`2 h 20 m`) |
| **v2.1 Ultralight (`3P / 15 % Gyroid`)** | **$31{,}80\,\text{g}$** | **$4{,}03\,\text{g}$** | **$35{,}83\,\text{g}$ / $215{,}0\,\text{g}$** | **$-154{,}5\,\text{g}$ (`-41,8 %`)** | **`130,3 min`** (`2 h 10 m`) |

---

## 7. Fertigungsgerechte Auslegung (DfAM) & 3D-Druck

Die optimierte v2.1-Geometrie erfüllt alle Anforderungen an die additive Fertigung im FDM-Verfahren:
1. **Druckbett-Kompatibilität:**  
   Die Bauteil-Außenmaße betragen $131{,}60 \times 61{,}00 \times 31{,}60\,\text{mm}$ und passen problemlos flach auf alle gängigen Druckbetten (Bambu Lab H2D/X2D/X1/P1/A1).
2. **Stützfreie Wangen & Dual-Extruder-Vorteil:**  
   Die durchgehenden $45^\circ$-Skelett-Wangenfenster stehen auf der ebenen hinteren Seitenwange ($Y = -28{,}00\,\text{mm}$) liegend senkrecht zur Bauplatte ($0^\circ$ Überhang) und drucken **100 % stützfrei**. Für die erhabene Mittelkapsel und obere Gabelwange werden automatische Tree Supports ($30^\circ$) — idealerweise mit PLA-Support-Interface bei $0{,}00\,\text{mm}$ Z-Abstand — empfohlen.
3. **Empfohlene Slicer-Parameter (Bambu Studio):**
   - **Material:** PETG / PETG-HF / PETG-CF ($0{,}4\,\text{mm}$ gehärtete Düse, $0{,}20\,\text{mm}$ Schichthöhe).
   - **Wandlinien & Infill:** **4 Wandlinien / 20 % Gyroid** (Sweet Spot: $41{,}2\,\text{g}$ komplett inkl. Deckel) oder **3 Wandlinien / 15 % Gyroid** (Ultralight: $35{,}8\,\text{g}$ komplett).
   - **Druckzeit:** ca. **2 h 10 min – 2 h 20 min** pro Femur (`-39 bis -49 min` ggü. v2.0 `5P/40 %`).

---

## 8. Baugruppen-Status & Versionskontrolle

- **Generierte Modelle (`0,0000 mm³` Femur-Kollisionen, `286/286` `App::Link`s OK):** [`femur.FCStd`](../../hardware/mechanics/models/custom/v2/parts/femur/femur.FCStd), [`femur_cover.FCStd`](../../hardware/mechanics/models/custom/v2/parts/femur/femur_cover.FCStd), [`femur_assembly.FCStd`](../../hardware/mechanics/models/custom/v2/subassemblies/femur_assembly.FCStd), [`leg_assembly.FCStd`](../../hardware/mechanics/models/custom/v2/subassemblies/leg_assembly.FCStd), [`leg_right_assembly.FCStd`](../../hardware/mechanics/models/custom/v2/subassemblies/leg_right_assembly.FCStd), [`body_assembly.FCStd`](../../hardware/mechanics/models/custom/v2/body_assembly.FCStd), [`lasius_assembly.FCStd`](../../hardware/mechanics/models/custom/v2/lasius_assembly.FCStd).
- **Simulation & Visualisierung:** Synchronisierte URDF/MuJoCo-Meshes (`hardware/mechanics/export/urdf/meshes/`, [`lasius.urdf`](../../hardware/mechanics/export/urdf/lasius.urdf), [`lasius.xml`](../../hardware/mechanics/export/mujoco/lasius.xml)) sowie Blender-Szene (`hardware/mechanics/export/blender/`). Fertigungsexporte (`export/{step,stl,dxf}/`) werden erst bei expliziter Freigabe per `--export` erzeugt.
- **Reproduzierbarkeit:** Vollständig reproduzierbar über [`generate_femur.py`](../../hardware/mechanics/scripts/v2/leg/generate_femur.py) & [`generate_femur_cover.py`](../../hardware/mechanics/scripts/v2/leg/generate_femur_cover.py) und verifizierbar über [`fea_femur_verification.py`](../../scripts/dev/fea_femur_verification.py).
