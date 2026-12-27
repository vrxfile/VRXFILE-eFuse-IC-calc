# VRXFILE-eFuse-IC-calc — Complete User Manual

**Engineering external-component calculator, characteristic plotter, and typical application schematic generator for electronic fuse (eFuse) and smart load-switch ICs**

- **Program Version:** 1.0.0
- **Author:** Rostislav Varzar
- **Contact:** `vrxfile@mail.ru`, `vrxfile1987@gmail.com`
- **Platforms:** Web Application (React / TypeScript / Vite) and Standalone Desktop Application (Python 3.9+ / Tkinter / Matplotlib)
- **Code Generation:** Code generated with **Google AI Studio (Neon 4)**

---

## Table of Contents

1. [Purpose and Feature Overview](#1-purpose-and-feature-overview)
2. [Installation, System Requirements, and Launch](#2-installation-system-requirements-and-launch)
3. [User Interface Overview](#3-user-interface-overview)
4. [Supported eFuse ICs (12 Devices)](#4-supported-efuse-ics-12-devices)
5. [Calculation Methodology and Official Datasheet Formulas](#5-calculation-methodology-and-official-datasheet-formulas)
6. [Interactive Characteristic Plots](#6-interactive-characteristic-plots)
7. [IC Technical Specifications Table](#7-ic-technical-specifications-table)
8. [Typical Application Schematic Generator and PNG / SVG Export](#8-typical-application-schematic-generator-and-png--svg-export)
9. [4-Page Themed PDF Engineering Report](#9-4-page-themed-pdf-engineering-report)
10. [Interface Visual Themes (6 Themes)](#10-interface-visual-themes-6-themes)
11. [Multilingual Interface and RTL Support (11 Languages)](#11-multilingual-interface-and-rtl-support-11-languages)
12. [Key Datasheet Wiring and Layout Guidelines](#12-key-datasheet-wiring-and-layout-guidelines)
13. [Typical Design Workflow and Troubleshooting](#13-typical-design-workflow-and-troubleshooting)

---

## 1. Purpose and Feature Overview

**VRXFILE-eFuse-IC-calc** is designed for hardware and power-electronics engineers developing power distribution rails and protection circuits against overcurrent, short circuits, overvoltage, brownouts, and reverse polarity. The application automates external-component sizing directly from official manufacturer datasheet equations and eliminates routine manual calculation errors.

### Key Capabilities

- **12 datasheet-calibrated eFuse ICs and protection controllers** from Analog Devices, Diodes Inc., Nexperia, onsemi / Fairchild, Renesas / Dialog, Texas Instruments, and Vishay Siliconix (legacy devices `FPF2101` and `FPF2123` are explicitly labeled `obsolete`).
- **Complete current- and voltage-programming calculations:** programming resistors `R_ILIM`, `R_IMON`, `R_SET`, inline current-sense shunts `R_SENSE` (in mΩ) with forward and reverse thresholds, startup `R_ILIM`, reference networks `R_IREF` / `IREF/DAC2`, 2-resistor `UVLO` dividers, and 3-resistor `UV/OV` window dividers.
- **Timing and soft-start sizing:** `C_SS`, `C_DVDT`, gate slew-rate RC network `R_GATE + C_GATE`, overcurrent blanking timer `C_ITIMER`, auto-retry delay `C_RETRY_DLY` / `C_RETRY`, retry counter `NRETRY`, external `FLT → ON/EN` RC auto-retry networks, and **PMBus 1.3** register settings (`OC_TIMER`, `RETRY_CONFIG`).
- **Capacitor sizing and thermal analysis:** minimum ceramic input/output capacitors `Cin` and `Cout` with voltage derating, inrush current estimate `I_inrush`, `Cout(max)` verification, power dissipation at `25 °C` and `85 °C`, voltage drop `V_drop`, estimated junction temperature `T_j`, and recommended PCB `GND` copper thermal polygon area across `1–20` PCB layers and `0.5–3 oz` copper weights.
- **Three real-time characteristic plots:** `Ilim(R)` with min/max tolerance band and active operating point, junction-temperature drift `Ilim(Tj)`, and power dissipation vs. load `P_D(Load)`.
- **Interactive typical application schematic** automatically annotated with all calculated component values and exportable to **PNG** and **SVG**.
- **IC Technical Specifications modal** displaying 16 verified datasheet parameters for the selected device.
- **4-page PDF engineering report** styled automatically with the active UI theme.
- **6 UI themes** and **11 interface languages** with automatic **RTL** (right-to-left) layout for Hebrew, Arabic, and Persian.
- **Full cross-platform parity:** all formulas, specification tables, schematics, themes, and translations are synchronized between the web application and the standalone Python script `VRXFILE-eFuse-IC-calc.py`.

---

## 2. Installation, System Requirements, and Launch

### 2.1. Desktop Application (Python / Tkinter)

#### System Requirements

- Operating System: Windows 10/11, Linux (Debian/Ubuntu/Fedora/Arch), or macOS.
- **Python 3.9** or newer with the `tkinter` GUI module.
- On Debian/Ubuntu Linux, install Tk support if not already present:
  ```bash
  sudo apt-get install python3-tk
  ```
- For proper rendering of CJK and RTL scripts (Simplified Chinese, Arabic, Hebrew, Persian) inside plots and exported PDF reports, install system Unicode fonts such as `DejaVu Sans` (bundled with Matplotlib), `Noto Sans CJK SC` / `Microsoft YaHei`, `Noto Sans Arabic`, and `Noto Sans Hebrew`.

#### Dependencies (`requirements.txt`)

| Package | Minimum Version | Purpose |
| :--- | :---: | :--- |
| `numpy` | `>= 1.24.0` | Numerical arrays and curve generation for plots |
| `matplotlib` | `>= 3.7.0` | Rendering the 3 characteristic plots, schematics, PNG/SVG export, and multi-page PDF (`PdfPages`) |
| `Pillow` | `>= 9.5.0` | Raster image handling and high-DPI PNG saving |

Standard Python library modules used (no `pip` installation required): `tkinter` (`ttk`, `ttk.Style`, `ttk.Treeview`, `messagebox`, `filedialog`), `math`, `textwrap`, `datetime`.

#### Install and Run

```bash
pip install -r requirements.txt
python VRXFILE-eFuse-IC-calc.py
```

### 2.2. Web Application (React / TypeScript / Vite)

#### System Requirements

- Node.js **18+** and npm.
- Modern web browser (Chrome, Edge, Firefox, or Safari).

#### Install and Run

```bash
npm install
npm run dev
```

The development server runs at `http://localhost:3000`. To build the production bundle, execute:

```bash
npm run build
```

---

## 3. User Interface Overview

The workspace is organized into a top navigation bar, a left input-parameter panel, and a main results/visualization workspace.

### 3.1. Top Navigation Bar

- **Primary Views:**
  1. **Calculator** — input controls, 4 summary KPI cards, detailed engineering breakdown, and 3 interactive characteristic plots.
  2. **Schematic** — full-size typical application schematic populated with calculated component values and **PNG / SVG** export actions.
  3. **Python Script** — interactive viewer and download hub for `VRXFILE-eFuse-IC-calc.py`, `requirements.txt`, `README.md`, and the user manuals (`manuals/USER_MANUAL_RU.{md,pdf}` and `manuals/USER_MANUAL_EN.{md,pdf}`), plus one-click copy to clipboard.
  4. **Author** — author metadata, version, contact emails, complete list of 12 supported eFuse ICs, and project deliverables.
- **Language Selector (11 Languages):** switches the entire UI, plot axis labels, specification table, schematic annotations, and PDF report immediately; automatically enables `RTL` direction for Hebrew, Arabic, and Persian.
- **Theme Selector (6 Themes):** dynamically restyles the interface, tables, live plots, schematic canvas, and exported PDF report.
- **Quick `.py` Download:** one-click download button for the standalone Python desktop script.

### 3.2. Left Input Parameter Panel

1. **Device & Fault Mode:**
   - Alphabetical dropdown list of all 12 supported ICs with a concise technical summary underneath.
   - Switching devices automatically loads datasheet-recommended defaults and disables unsupported fault modes or timers for that IC.
   - Fault response mode selector: `constant-current` (active current limiting), `auto-retry` (hiccup / automatic restart), and `latch-off` (latched off until reset).
2. **Operating Voltage Range (`Vin_min`, `Vin_nom`, `Vin_max`):** numeric inputs paired with synchronized sliders (V).
3. **Trip Current Range (`Ilim_min`, `Ilim_nom`, `Ilim_max`):** numeric inputs and sliders (A); automatically locked for `FPF2101`, which has an internal fixed threshold.
4. **Soft-Start & Protection Timers:**
   - `Tss` (ms) — output voltage ramp / soft-start duration (`C_SS` / `C_DVDT` / `C_GATE`).
   - `T_ITIMER` (ms) — overcurrent blanking interval (`C_ITIMER` or PMBus `OC_TIMER`).
   - `T_RETRY` (ms) — auto-retry cool-down delay (`C_RETRY_DLY`, `C_RETRY`, external RC network, or PMBus `RETRY_CONFIG`).
   - `NRETRY` — retry count selection (`4`, `16`, `64`, `256`, `Infinite (GND)`) for devices exposing a retry-counter pin (`TPS259824ONRGE`).
5. **PCB Thermal Parameters:**
   - **PCB Layers:** `1`, `2`, `4`, `6`, `8`, `12`, `14`, `16`, `20` layers.
   - **Copper Weight:** `0.5 oz (18 µm)`, `1 oz (35 µm)`, `2 oz (70 µm)`, `3 oz (105 µm)`.
6. **Action Buttons:**
   - **Calculate** — runs full recalculation (in the web app, results also update live on every parameter change).
   - **Clear** — clears current calculation results and plots.
   - **PDF / Print** — generates the 4-page themed engineering report.
   - **IC Specs** — opens the modal table with all 16 verified datasheet parameters for the selected IC.

### 3.3. Main Workspace (Calculator View)

- **4 KPI Summary Cards:**
  1. Primary programming resistor or current-sense shunt (`R_ILIM` / `R_IMON` / `R_SET` in kΩ, or `R_SENSE` in mΩ) with `min–max` spread.
  2. `UVLO` divider (`R_UV1` / `R_UV2`) or `UV / OV` window divider (`R3 / R2 / R1` for `LTC4368HDD-2#PBF`).
  3. Minimum `Cin / Cout` capacitance, recommended capacitor voltage rating, and estimated inrush current `I_inrush`.
  4. Power dissipation `P_D` at `25 °C / 85 °C`, recommended `GND` thermal polygon area, and estimated junction temperature `T_j`.
- **Structured Engineering Summary (5 Sections):** current-limit & monitor resistors, `UVLO / OV` divider, timing & slew-rate capacitors, input/output capacitors, and thermal / PCB copper polygon results with datasheet application notes.
- **3 Live Characteristic Plots** with interactive hover tooltips in the web app and Matplotlib canvases in the desktop version.

---

## 4. Supported eFuse ICs (12 Devices)

All electrical limits and equations are calibrated against official manufacturer datasheets.

| # | Part Number | Manufacturer | Package | `Vin` Range | `Ilim` Range | `Rds(on)` typ @ 25 °C | Fault Modes | Status & Key Features |
| :-: | :--- | :--- | :--- | :---: | :---: | :---: | :--- | :--- |
| 1 | **AP22653QW6-7** | Diodes Inc. | SOT26 (6-pin) | 3.0 – 5.5 V | 0.125 – 1.735 A | 55 mΩ | `constant-current` | Active; `R_ILIM` (15–210 kΩ), `FAULT#` (10 kΩ pull-up) |
| 2 | **FPF2101** | onsemi / Fairchild | SOT23-5 | 1.8 – 5.5 V | 0.20 – 0.40 A (fixed) | 125 mΩ | `auto-retry` | **Obsolete**; active-low `ON# → GND`, 160 ms retry, `Cout(max)` check |
| 3 | **FPF2123** | onsemi / Fairchild | SOT23-5 | 1.8 – 5.5 V | 0.15 – 1.50 A | 125 mΩ | `auto-retry` | **Obsolete**; `R_SET = 460 / I_LIM`, 160 ms retry, `Cout(max)` check |
| 4 | **LTC4368HDD-2#PBF** | Analog Devices | DFN-10 (3×3 mm) | 2.5 – 60.0 V (-40..+100 V prot.) | 0.50 – 50.0 A | ext. N-MOSFET | `auto-retry`, `latch-off` | Active; ext. `M1/M2` MOSFETs, `R_SENSE` (`+50 mV / -3 mV`), 3-R `UV/OV`, `R_GATE + C_GATE`, `C_RETRY` |
| 5 | **NPS4053GV-Q100** | Nexperia | SOT753 (TSOP5) | 2.5 – 5.5 V | 0.11 – 2.50 A | 55 mΩ | `constant-current`, `auto-retry` | Active (AEC-Q100); `auto-retry` via `FLT → ON` RC (10 kΩ + 0.1 µF, Fig. 24) |
| 6 | **SIPQ32433BDN-T1E3** | Vishay Siliconix | QFN-10 (3×3 mm) | 2.8 – 22.0 V | 0.30 – 4.50 A | 78 mΩ | `auto-retry` | Active (AEC-Q100); `R_SET = 6.18 / I_LIM`, `C_SS`, `UVLO` (`1.25 V`), `OVP → GND` |
| 7 | **SLG59M1707V** | Renesas / Dialog | STQFN-14 | 2.5 – 5.5 V | 1.00 – 4.00 A | 13 mΩ | `constant-current` | Active; `R_SET` (20–80 kΩ), `IOUT` monitor `100 µA/A` (`R_IMON \|\| 10 nF`), `VDD` `0.1 µF` |
| 8 | **TPS2557QDRB** | Texas Instruments | SON-8 (DRB) | 2.5 – 6.5 V | 0.50 – 5.00 A | 22 mΩ | `constant-current`, `auto-retry` | Active (AEC-Q100); `auto-retry` via `FAULT# → 1 kΩ → EN` + RC (100 kΩ + 0.22 µF, Fig. 8-1) |
| 9 | **TPS2561AQDRC** | Texas Instruments | VSON-10 (DRC) | 2.5 – 6.5 V | 0.25 – 2.80 A (×2) | 44 mΩ/ch | `constant-current`, `auto-retry` | Active (dual-ch); `auto-retry` via 2× `FAULTx# → ENx` + 2× RC (100 kΩ + 0.22 µF, Fig. 14) |
| 10 | **TPS259824ONRGE** | Texas Instruments | VQFN-24 (RGE) | 2.7 – 16.3 V | 2.00 – 15.0 A | 2.7 mΩ | `auto-retry`, `latch-off` | Active; `ILIM`, `IMON`, `UVLO`, `DVDT`, `ITIMER`, `RETRY_DLY`, `NRETRY`, `LDSTRT → GND` |
| 11 | **TPS259850RQPR** | Texas Instruments | VQFN-HR-26 (RQP) | 4.5 – 16.0 V | 10.0 – 60.0 A | 0.59 mΩ | `latch-off` | Active; `IMON`, startup `ILIM`, `R_IREF = 40.2 kΩ \|\| 1 nF`, `SWEN`, `VDD` RC (`10 Ω + 2.2 µF`) |
| 12 | **TPS25990ARQPR** | Texas Instruments | VQFN-HR-26 (RQP) | 2.9 – 16.0 V | 7.0 – 50.0 A (60 A pk) | 0.79 mΩ | `latch-off`, `auto-retry` | Active; **PMBus 1.3** (`OC_TIMER`, `RETRY_CONFIG`), `IMON \|\| 22 pF`, startup `ILIM`, `IREF/DAC2 = 1 nF`, `SWEN`, `VDD` RC |

---

## 5. Calculation Methodology and Official Datasheet Formulas

### 5.1. Current-Limit Programming (`R_ILIM`, `R_IMON`, `R_SET`, `R_SENSE`)

| Part Number | Formula Type | Sizing Equation | Notes |
| :--- | :--- | :--- | :--- |
| **AP22653QW6-7** | Power-law | `R_ILIM (kΩ) = (25.134 / I_LIM)^(1 / 0.9675)` | Valid 15–210 kΩ, ±7% accuracy |
| **FPF2101** | Fixed | No external resistor required | Internal `I_LIM = 0.20–0.40 A` (typ. 0.30 A) |
| **FPF2123** | Inverse | `R_SET (kΩ) = 460 / I_LIM` | Valid 307–3067 kΩ |
| **LTC4368HDD-2#PBF** | Shunt (mΩ) | `R_SENSE (mΩ) = 50 mV / I_OC,FWD`; `I_OC,REV = -3 mV / R_SENSE` | Bidirectional circuit breaker (`+50 mV` fwd / `-3 mV` rev) |
| **NPS4053GV-Q100** | Inverse | `R_ILIM (kΩ) = 23.6 / I_LIM` | Valid 9.4–215 kΩ, ±8% |
| **SIPQ32433BDN-T1E3** | Inverse | `R_SET (kΩ) = 6.18 / I_LIM` | Valid 1.37–20.6 kΩ |
| **SLG59M1707V** | Inverse | `R_SET (kΩ) = 80 / I_LIM` | Valid 20–80 kΩ; `IOUT = 100 µA/A` |
| **TPS2557QDRB** | Power-law | `R_ILIM (kΩ) = (113.849 / I_LIM)^(1 / 1.0049)` | Valid 20–240 kΩ |
| **TPS2561AQDRC** | Power-law | `R_ILIM (kΩ) = (53.098 / I_LIM)^(1 / 0.989)` | Valid 18–215 kΩ per channel |
| **TPS259824ONRGE** | Offset inverse | `R_ILIM (kΩ) = 1.46 / (I_LIM - 0.11)` | `IMON` monitor: `G_IMON = 246 µA/A` (`R_IMON` for 2.0 V FS) |
| **TPS259850RQPR** | Primary `IMON` | `R_IMON (kΩ) = 54.975 / I_OCP`; `R_ILIM_start = (1.1 / 3) × R_IMON` | `G_IMON = 18.19 µA/A`, `R_IREF = 40.2 kΩ \|\| 1 nF` |
| **TPS25990ARQPR** | Primary `IMON` | `R_IMON (kΩ) = 55.0055 / I_OCP`; `R_ILIM_start = (1.1 / 3) × R_IMON` | `G_IMON = 18.18 µA/A`, `IREF/DAC2 = 1 nF` (1.0 V PMBus) |

### 5.2. Undervoltage & Overvoltage Protection (`UVLO` and `UV / OV` Window)

- **Standard 2-Resistor `UVLO` Divider** (`SIPQ32433BDN-T1E3`, `TPS259824ONRGE`, `TPS259850RQPR`, `TPS25990ARQPR`):
  ```text
  R_UV1 = R_UV2 × (Vin_min / V_UVLO_th - 1)
  ```
  where `V_UVLO_th = 1.25 V` (`R_UV2 = 10 kΩ`) for `SIPQ32433BDN-T1E3`, `V_UVLO_th = 1.20 V` (`R_UV2 = 10 kΩ`) for `TPS259824ONRGE`, and `V_UVLO_th = 1.20 V` (`R_UV2 = 100 kΩ`) for `TPS259850RQPR` and `TPS25990ARQPR`.
- **3-Resistor `UV / OV` Window Divider** (`LTC4368HDD-2#PBF`, datasheet Rev. C, p. 12):
  Using a combined lower leg `R1 + R2 = 150 kΩ` (`V_th = 0.50 V` on both `UV` and `OV` comparators):
  ```text
  R3 = (R1 + R2) × (Vin_min - 0.50) / 0.50
  R1 = (R1 + R2 + R3) × (0.50 / Vin_max)
  R2 = (R1 + R2) - R1
  ```
  At default settings (`UV = 7.0 V`, `OV = 36.0 V`), this yields `R3 = 1950.0 kΩ`, `R2 = 120.8 kΩ`, and `R1 = 29.17 kΩ`.

### 5.3. Soft-Start & Slew-Rate Control (`C_SS`, `C_DVDT`, `C_GATE`)

Output slew rate is calculated as `SR = Vin_nom / Tss` (V/ms):

- **SIPQ32433BDN-T1E3 (`C_SS`):** `C_SS (nF) = 45 / SR`
- **TPS259824ONRGE (`C_DVDT`):** `C_DVDT (nF) = 4.6 µA / SR`
- **TPS259850RQPR (`C_DVDT`):** `C_DVDT (nF) = 1.65 µA / SR`
- **TPS25990ARQPR (`C_DVDT`):** `C_DVDT (nF) = 42.0 µA / SR`
- **LTC4368HDD-2#PBF (`R_GATE + C_GATE`):** `C_GATE (nF) = 35.0 µA / SR`, placed in series with `R_GATE = 22 kΩ` for fast pull-down stability and reverse-polarity protection.

### 5.4. Protection Timers & Auto-Retry

- **Overcurrent Blanking Timer (`C_ITIMER`):**
  - `TPS259824ONRGE`: `C_ITIMER (nF) = T_ITIMER (ms) × (2.1 / 0.98)`
  - `TPS259850RQPR`: `C_ITIMER (nF) = T_ITIMER (ms) × 1.38`
  - `TPS25990ARQPR`: configured digitally over **PMBus `OC_TIMER` (`0xE6`)** across `0–27.8 ms` (default `2.18 ms`); no external capacitor required.
- **Auto-Retry Cool-Down Timer (`C_RETRY_DLY` / `C_RETRY` / RC / PMBus):**
  - `TPS259824ONRGE`: `C_RETRY_DLY (nF) = T_RETRY / 46.83 - 0.004` (in `latch-off` mode, tie `RETRY_DLY` to `GND` or configure `NRETRY`).
  - `LTC4368HDD-2#PBF`: `C_RETRY (nF) = T_RETRY / 5.5` (31 charge/discharge cycles, `5.5 ms/nF`, zero offset; tie `RETRY` to `GND` for `latch-off`).
  - `TPS25990ARQPR`: configured via **PMBus `RETRY_CONFIG` (`0xE7`)** from `55–7000 ms` (default `870 ms`; `0` = `latch-off`).
  - External RC auto-retry (`NPS4053GV-Q100`, `TPS2557QDRB`, `TPS2561AQDRC`): `C_RETRY (µF) = T_RETRY (ms) / R_RETRY (kΩ)`, also computing the effective restart delay to the `V_EN_th` threshold.

### 5.5. Capacitors, Thermal Analysis, and PCB GND Polygon

- **Capacitor Voltage Rating (`Cin / Cout`):** automatically chosen from standard ratings (`6.3`, `10`, `16`, `25`, `35`, `50`, `63`, `100`, `160 V`) with at least `1.5 × Vin_max` derating margin (X7R / X5R ceramic recommended).
- **Inrush Current Estimate:** `I_inrush = Cout (µF) × (Vin_nom / Tss) × 10^-3` (A).
- **`Cout(max)` Check** (`FPF2101`, `FPF2123`): verifies the maximum load capacitance that can charge within the `10 ms` blanking time without nuisance current-limit trips.
- **Power Dissipation and Junction Temperature:**
  ```text
  P_D(25°C) = I_lim_nom² × R_ds(on,25°C) + Vin_nom × I_q
  P_D(85°C) = I_lim_nom² × R_ds(on,25°C) × (1 + α_Rds × 60°C) + Vin_nom × I_q
  T_j_est   = 25°C + P_D(85°C) × R_θJA_eff
  ```
  For `LTC4368HDD-2#PBF`, the dissipation estimate reflects the combined conduction loss of the external back-to-back MOSFETs (`M1/M2`) and shunt resistor `R_SENSE`.
- **Recommended PCB GND Thermal Polygon (`S_GND`):** scales the datasheet baseline copper area proportionally to calculated dissipation, adjusted by PCB layer-count factors (`1.35` for 1-layer down to `0.41` for 20-layer boards) and copper weight (`1.30` for `0.5 oz` down to `0.65` for `3 oz`).

---

## 6. Interactive Characteristic Plots

Both the **Calculator** view and Page 3 of the **PDF Engineering Report** render three live plots:

1. **Trip Current vs. Programming Resistor / Shunt (`I_lim vs. R`)**
   - The horizontal axis automatically switches between `R_ILIM` / `R_IMON` / `R_SET` in **kΩ** and `R_SENSE` in **mΩ** (for `LTC4368HDD-2#PBF`).
   - Displays the nominal curve, shaded `min/max` manufacturing tolerance band, and a red operating-point marker.
2. **Trip Current vs. Junction Temperature (`I_lim vs. Tj`, -40 °C to +125 °C)**
   - Models each device's trip-current temperature coefficient and plots the full industrial/automotive `min/max` envelope.
3. **IC Power Dissipation vs. Load (`P_D vs. Load`, 0% – 100% of `Ilim_nom`)**
   - Plots parabolic loss curves at both `Tj = 25 °C` and `Tj = 85 °C`, accounting for positive `Rds(on)` thermal drift.

In the web application, hovering over any plot displays live precision coordinate tooltips.

---

## 7. IC Technical Specifications Table

Clicking **IC Specs** opens a dedicated modal dialog containing a structured **16-row engineering table** verified against the official datasheet of the selected IC:

1. Part Number & Production Status (`Active` / `Obsolete`)
2. Manufacturer
3. Package & Channel Count
4. Operating Input Voltage Range `Vin` (plus `-40..+100 V` protection range for `LTC4368HDD-2#PBF`)
5. Current-Limit Range `Ilim` & Accuracy
6. Typical On-Resistance `Rds(on)` @ 25 °C & Thermal Coefficient
7. Quiescent Supply Current `Iq`
8. Junction-to-Ambient Thermal Resistance `RθJA` & Baseline GND Area
9. Supported Fault Response Modes
10. Current-Limit Programming Method (`R_ILIM` / `R_IMON` / `R_SET` / `R_SENSE` / fixed)
11. Load Current Monitoring (`IMON` / `IOUT`)
12. Undervoltage / Overvoltage Protection (`UVLO` / 3-resistor `UV/OV` window)
13. Soft-Start & Slew-Rate Control (`C_SS` / `C_DVDT` / `GATE RC` / internal)
14. Fault Timers, Auto-Retry, `NRETRY`, PMBus 1.3, and `FAULT#` Flag
15. Minimum Input & Output Capacitors (`Cin / Cout`)
16. Datasheet Application & Wiring Notes

The table is localized into all **11 languages** and automatically included on **Page 2** of every exported PDF report.

---

## 8. Typical Application Schematic Generator and PNG / SVG Export

The **Schematic** tab renders a clean vector application circuit in real time with every calculated component value, operating `Vin` / `Ilim` range, fault mode, recommended `GND` thermal polygon area, and estimated `T_j`.

### Supported Circuit Topologies

- **Standard Single-Channel eFuse:** `Cin`, `UVLO` divider (`R_UV1/R_UV2`), `C_SS` / `C_DVDT`, `R_ILIM` / `R_SET`, `R_IMON` (with `10 nF` filter for `SLG59M1707V` or `22 pF` for `TPS25990ARQPR`), `C_ITIMER`, `C_RETRY_DLY`, `NRETRY`, `FAULT#` pull-up, and `Cout`.
- **Dual-Channel Topology (`TPS2561AQDRC`):** dual power outputs `OUT1 / OUT2`, separate `EN1 / EN2` and `FAULT1# / FAULT2#` pins, and dual external RC auto-retry networks when `auto-retry` is active.
- **External RC Auto-Retry (`NPS4053GV-Q100`, `TPS2557QDRB`, `TPS2561AQDRC`):** selecting `auto-retry` automatically draws the feedback loop `FLT → ON` (or `FAULT# → 1 kΩ → EN`), pull-up resistor `R_RETRY`, and timing capacitor `C_RETRY` to `GND`.
- **Active-Low Enable (`FPF2101`):** automatically ties `ON#` to `GND` (active-low enable) instead of `VIN`.
- **High-Current Controllers (`TPS259850RQPR`, `TPS25990ARQPR`):** renders `R_IMON`, startup `R_ILIM`, `R_IREF = 40.2 kΩ \|\| 1 nF` (or `C_IREF = 1.0 nF` on `IREF/DAC2` plus `PMBus 1.3 (SCL/SDA, 0x40)` for `TPS25990ARQPR`), `SWEN` pull-up (`100 kΩ → V_STBY`), and `VDD` RC filter (`10 Ω + 2.2 µF`).
- **External Back-to-Back N-MOSFET Controller (`LTC4368HDD-2#PBF`):** dedicated top power rail `VIN → M1 / M2 (100V) → R_SENSE (mΩ) → VOUT`, clean Kelvin-sensed `SENSE` and `VOUT` connections without wire crossings, 3-resistor `R3 / R2 / R1` divider to `UV` and `OV`, gate RC network `R_GATE (22 kΩ) + C_GATE`, `SHDN#`, open-drain `FAULT#` (`100 kΩ`), and `RETRY` (`C_RETRY` or `GND` in `latch-off` mode).

### Export Formats

- **Save PNG:** high-resolution raster export (2× Retina Canvas scaling in the web app, 200 DPI in the Python desktop app).
- **Save SVG:** crisp vector graphic ready for engineering documentation, schematics, and design reviews.

---

## 9. 4-Page Themed PDF Engineering Report

Clicking **PDF / Print** produces a complete **4-page engineering report**:

1. **Page 1 — Input Parameters & Calculation Results:** selected device, fault response mode, voltage/current limits, PCB stack-up, and the complete step-by-step component sizing breakdown.
2. **Page 2 — IC Technical Specifications Table:** all 16 verified datasheet parameters.
3. **Page 3 — Characteristic Plots:** all three live plots (`Ilim vs. R`, `Ilim vs. Tj`, `P_D vs. Load`) with tolerance bands and operating point.
4. **Page 4 — Typical Application Schematic:** fully annotated circuit diagram matching the current calculation.

**Theme-Matched Styling:** every PDF report automatically inherits the active UI theme (`Light`, `Dark`, `GTA (Miami)`, `Fallout (Pip-Boy)`, `Umbrella Corporation`, or `Metro 2033`) across backgrounds, accents, tables, charts, and schematic colors. In the web application, the report prints via the browser's Print-to-PDF dialog (enable **Background graphics** to preserve dark/custom theme colors); in the Python desktop app, it writes directly to a `.pdf` file via `matplotlib.backends.backend_pdf.PdfPages`.

---

## 10. Interface Visual Themes (6 Themes)

Six complete themes can be switched instantaneously without losing entered parameters:

| # | Theme | Visual Concept |
| :-: | :--- | :--- |
| 1 | **Light** | Clean high-contrast engineering light palette with crisp blue accents and neutral typography |
| 2 | **Dark** | Deep graphite workspace with balanced cyan-blue accents for low-fatigue sessions |
| 3 | **GTA (Miami)** | Vice-City neon night palette: deep indigo-violet surfaces with vivid magenta and cyan accents |
| 4 | **Fallout (Pip-Boy)** | Retro CRT terminal aesthetic: deep dark-green backdrop with glowing phosphor-green graphics and text |
| 5 | **Umbrella Corporation** | Corporate biolab styling: charcoal-black and gunmetal steel surfaces with sharp crimson accents and crisp white typography |
| 6 | **Metro 2033** | Post-apocalyptic tunnel palette: smoky dark-bronze surfaces with warm amber and rust-orange indicators |

Theme selection updates the main UI, IC Specs dialog, live plots, schematic canvas, and exported PDF report simultaneously.

---

## 11. Multilingual Interface and RTL Support (11 Languages)

The UI, IC summaries, technical specifications table, plot axes, schematic labels, and PDF reports are translated into **11 languages**:

| Code | Language | Writing Direction |
| :---: | :--- | :---: |
| `en` | English | LTR |
| `ru` | Русский (Russian) | LTR |
| `de` | Deutsch (German) | LTR |
| `fr` | Français (French) | LTR |
| `it` | Italiano (Italian) | LTR |
| `es` | Español (Spanish) | LTR |
| `pl` | Polski (Polish) | LTR |
| `zh` | 简体中文 (Simplified Chinese) | LTR |
| `he` | עברית (Hebrew) | **RTL** |
| `ar` | العربية (Arabic) | **RTL** |
| `fa` | فارسی (Persian / Farsi) | **RTL** |

Selecting Hebrew (`he`), Arabic (`ar`), or Persian (`fa`) automatically enables right-to-left (`dir="rtl"`) layout across controls and tables while preserving clean left-to-right readability for engineering formulas, SI units, and pin designators.

---

## 12. Key Datasheet Wiring and Layout Guidelines

- **External RC Auto-Retry (`NPS4053GV-Q100`, `TPS2557QDRB`, `TPS2561AQDRC`):**
  - `NPS4053GV-Q100` (§13.3, Fig. 24): tie open-drain `FLT` directly to `ON`, pull up to `VIN` through `R_RETRY = 10 kΩ`, and connect `C_RETRY` (default `0.1 µF`) to `GND`.
  - `TPS2557QDRB` (§8.4.3, Fig. 8-1): connect `FAULT#` to `EN` through a `1 kΩ` series discharge resistor, pull `EN` up to `VIN` via `R_FAULT = 100 kΩ`, and connect `C_RETRY` (default `0.22 µF`) to `GND`.
  - `TPS2561AQDRC` (§10.2.1.2.7, Fig. 14): apply the same network to both channels (`FAULT1# → EN1`, `FAULT2# → EN2`, each with `100 kΩ` pull-up and `0.22 µF` capacitor).
- **Active-Low Enable (`FPF2101`):** `ON#` is active-low and must be tied to `GND` (not `VIN`) to turn the switch on.
- **External Back-to-Back N-MOSFETs (`LTC4368HDD-2#PBF`, Rev. C):**
  - Use dual back-to-back N-channel MOSFETs (`M1`, `M2`) rated for the full positive surge (`100 V`) and reverse input (`-40 V`) protection window.
  - Route `SENSE` and `VOUT` as dedicated Kelvin traces directly to the pads of shunt resistor `R_SENSE`.
  - Place `R_GATE = 22 kΩ` in series with `C_GATE` to stabilize fast gate pull-down and preserve reverse-polarity protection speed.
  - Place at least `1 µF` capacitance from `VOUT` to `GND` to guarantee stable internal charge-pump operation.
- **High-Current eFuses & PMBus 1.3 (`TPS259850RQPR`, `TPS25990ARQPR`):**
  - Pull up `SWEN` (`100 kΩ`) to a `2.5–5 V` standby rail (`V_STBY`) prior to asserting enable.
  - Supply the logic `VDD` pin from `VIN` through an RC filter (`10 Ω + 2.2 µF`).
  - For `TPS25990ARQPR` (SLVSGG4C): place a `22 pF` filter capacitor in parallel with `R_IMON`, bypass `IREF/DAC2` with `1 nF` (omit external `R_IREF`), and pull up `SCL`, `SDA`, and `SMBA#` with `10 kΩ` resistors to `3.3 V`.
- **Unused Pin Handling (`TPS259824ONRGE`, `SIPQ32433BDN-T1E3`):**
  - On `TPS259824ONRGE`, tie unused `LDSTRT` to `GND`, and rate `C_DVDT` for at least `Vin_max + 4 V`.
  - On `SIPQ32433BDN-T1E3`, tie `OVP` to `GND` when using the internal `24 V` overvoltage threshold.

---

## 13. Typical Design Workflow and Troubleshooting

### Step-by-Step Design Procedure

1. Choose an eFuse IC from the **eFuse IC** dropdown (open **IC Specs** to verify `Vin`, `Ilim`, and `Rds(on)` ratings).
2. Select the required fault response mode (`constant-current`, `auto-retry`, or `latch-off`).
3. Enter the operating input voltage window (`Vin_min`, `Vin_nom`, `Vin_max`) and desired trip current window (`Ilim_min`, `Ilim_nom`, `Ilim_max`).
4. Configure soft-start duration `Tss` and, where supported, `T_ITIMER`, `T_RETRY`, and `NRETRY`.
5. Set your PCB stack-up (**PCB Layers** and **Copper Weight**) to size the `GND` thermal copper polygon accurately.
6. Inspect the operating point across `Ilim(R)`, `Ilim(Tj)`, and `P_D(Load)` and verify there are no `Cout(max)` or thermal warnings.
7. Switch to the **Schematic** tab to inspect component values and export **PNG / SVG**, then generate the 4-page **PDF Report**.

### Common Troubleshooting

- **Invalid `Vin` or `Ilim` range error:** confirm that `min <= nom <= max` and all values fall inside the selected IC's rated limits.
- **`ModuleNotFoundError: No module named 'tkinter'` on Linux:** install Tk support via `sudo apt-get install python3-tk`.
- **Missing CJK, Arabic, Hebrew, or Persian glyphs in Python PDF exports:** install Noto system font packages (`sudo apt-get install fonts-noto-cjk fonts-noto-core`).
- **Missing dark/custom theme backgrounds when printing PDF from a browser:** enable **Background graphics** in the browser's Print dialog before saving as PDF.

---

*Documentation prepared for **VRXFILE-eFuse-IC-calc v1.0.0** · Author: Rostislav Varzar (`vrxfile@mail.ru`, `vrxfile1987@gmail.com`) · Generated with Google AI Studio (Neon 4).*
