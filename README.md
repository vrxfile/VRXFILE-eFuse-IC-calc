# VRXFILE-eFuse-IC-calc

External component calculator, characteristic plotter, and typical schematic generator for **eFuse / smart load-switch ICs**.

## Features

- **12 supported eFuse ICs** calibrated directly against official manufacturer datasheets (`FPF2101` and `FPF2123` explicitly marked as `obsolete`).
- **Operating range inputs**: minimum, nominal, and maximum input voltage (`Vin_min / Vin_nom / Vin_max`) and trip current (`Ilim_min / Ilim_nom / Ilim_max`).
- **Soft-start & protection timers**: configurable `Tss` (`C_SS` / `C_DVDT` / `C_GATE` + `R_GATE`), overcurrent blanking (`C_ITIMER` or PMBus `OC_TIMER`), auto-retry delay (`C_RETRY_DLY` / `C_RETRY`, PMBus `RETRY_CONFIG`, or external `FLT → ON/EN` RC network), and retry counter (`NRETRY`).
- **Fault response modes**: device-specific selection between `constant-current`, `auto-retry`, and `latch-off`.
- **Automatic component sizing**:
  - Current-limit, current-sense, and current-monitor resistors (`R_ILIM`, `R_IMON`, `R_SET`, `R_SENSE` in `mΩ`, startup `R_ILIM`, `R_IREF`)
  - Undervoltage lockout divider (`R_UV1`, `R_UV2`) and 3-resistor `UV/OV` window divider (`R3`, `R2`, `R1`) where supported
  - Timing and slew-rate capacitors (`C_SS`, `C_DVDT`, `C_GATE`, `C_ITIMER`, `C_RETRY_DLY`, `C_RETRY`, `C_NRETRY`, RC `C_RETRY`)
  - Minimum input/output ceramic capacitors (`Cin`, `Cout`), voltage derating, and inrush current estimate
  - Power dissipation (`25 °C` / `85 °C`), voltage drop, estimated `T_j`, and recommended PCB GND thermal polygon area by layer count and copper weight
- **Three real-time plots**:
  1. Trip current vs. programming/sense resistor (`R_ILIM` / `R_IMON` / `R_SET` in `kΩ`, or `R_SENSE` in `mΩ`) with min/max tolerance band and operating point
  2. Trip current vs. junction temperature (`-40 °C` to `+125 °C`)
  3. IC power dissipation vs. load (`0%` to `100%` of `Ilim_nom`) at `25 °C` and `85 °C`
- **Exports & UI**:
  - **6 UI themes** (`Dark`, `Light`, `GTA (Miami)`, `Fallout (Pip-Boy)`, `Umbrella Corporation`, `Metro 2033`) dynamically restyling the interface, tables, live characteristic plots, and exported PDF reports
  - Dedicated **IC Technical Specifications table** dialog (`IC SPECS TABLE` / `ХАРАКТЕРИСТИКИ ИС`) displaying verified datasheet parameters for the selected device
  - Interactive schematic viewer with **PNG / SVG** export
  - 4-page **PDF engineering report** styled with the selected UI theme (inputs & calculation results, IC technical specifications table, 3 characteristic plots, typical application schematic)
  - Multilingual interface supporting **11 languages**: English (`EN`), Russian (`RU`), German (`DE`), French (`FR`), Italian (`IT`), Spanish (`ES`), Hebrew (`HE`), Polish (`PL`), Simplified Chinese (`ZH`), Arabic (`AR`), and Persian (`FA`) with automatic **RTL layout** support for Hebrew, Arabic, and Persian

## Supported eFuse ICs

| Part Number | Manufacturer | Vin Range | Ilim Range | Rds(on) typ | Fault Modes | Key Notes |
| :--- | :--- | :---: | :---: | :---: | :--- | :--- |
| **AP22653QW6-7** | Diodes Inc. | 3.0 – 5.5 V | 0.125 – 1.735 A | 55 mΩ | `constant-current` | `R_ILIM` (15–210 kΩ), `FAULT#` 10 kΩ pull-up |
| **FPF2101 (obsolete)** | onsemi / Fairchild | 1.8 – 5.5 V | 0.20 – 0.40 A (fixed) | 125 mΩ | `auto-retry` | **Active-Low `ON#`** (tie to GND), 160 ms retry, `Cout(max)` check |
| **FPF2123 (obsolete)** | onsemi / Fairchild | 1.8 – 5.5 V | 0.15 – 1.50 A | 125 mΩ | `auto-retry` | `R_SET = 460 / I_LIM`, 160 ms retry, `Cout(max)` check |
| **LTC4368HDD-2#PBF** | Analog Devices | 2.5 – 60.0 V (-40..+100 V prot.) | 0.50 – 50.0 A | ext. N-MOSFET | `auto-retry`, `latch-off` | Ext. M1/M2 MOSFETs, `R_SENSE` (`+50 mV` fwd / `-3 mV` rev), 3-R `UV/OV`, `R_GATE = 22 kΩ + C_GATE`, `C_RETRY` (`5.5 ms/nF`) |
| **NPS4053GV-Q100** | Nexperia | 2.5 – 5.5 V | 0.11 – 2.50 A | 55 mΩ | `constant-current`, `auto-retry` | `auto-retry` uses **`FLT` tied to `ON`** + `10 kΩ` & `0.1 µF` RC (Fig. 24) |
| **SIPQ32433BDN-T1E3** | Vishay Siliconix | 2.8 – 22.0 V | 0.30 – 4.50 A | 78 mΩ | `auto-retry` | `R_SET = 6.18 / I_LIM`, `C_SS`, UVLO (`1.25 V`), `OVP → GND` (24 V int.) |
| **SLG59M1707V** | Renesas / Dialog | 2.5 – 5.5 V | 1.00 – 4.00 A | 13 mΩ | `constant-current` | `R_SET` (20–80 kΩ), `IOUT` `100 µA/A` (`R_IMON \|\| 10 nF`), `VDD` `0.1 µF` |
| **TPS2557QDRB** | Texas Instruments | 2.5 – 6.5 V | 0.50 – 5.00 A | 22 mΩ | `constant-current`, `auto-retry` | `auto-retry` ties `FAULT#` via `1 kΩ` to `EN` + `100 kΩ` & `0.22 µF` RC (Fig. 8-1) |
| **TPS2561AQDRC** | Texas Instruments | 2.5 – 6.5 V | 0.25 – 2.80 A (×2) | 44 mΩ/ch | `constant-current`, `auto-retry` | Dual-ch; `auto-retry` ties `FAULT1#/2#` to `EN1/2` + `2× 100 kΩ` & `2× 0.22 µF` (Fig. 14) |
| **TPS259824ONRGE** | Texas Instruments | 2.7 – 16.3 V | 2.00 – 15.0 A | 2.7 mΩ | `auto-retry`, `latch-off` | `ILIM`, `IMON`, `UVLO`, `DVDT`, `ITIMER`, `RETRY_DLY`, `NRETRY`, `LDSTRT → GND` |
| **TPS259850RQPR** | Texas Instruments | 4.5 – 16.0 V | 10.0 – 60.0 A | 0.59 mΩ | `latch-off` | `IMON`, startup `ILIM`, `R_IREF = 40.2 kΩ \|\| 1 nF`, `SWEN` pull-up, `VDD` RC (`10 Ω + 2.2 µF`) |
| **TPS25990ARQPR** | Texas Instruments | 2.9 – 16.0 V | 7.0 – 50.0 A (60 A pk) | 0.79 mΩ | `latch-off`, `auto-retry` | PMBus 1.3 (`OC_TIMER`/`RETRY_CONFIG`), `IMON \|\| 22 pF`, startup `ILIM`, `IREF/DAC2 = 1 nF`, `SWEN` pull-up, `VDD` RC |

## Key Datasheet Wiring Notes

- **External RC Auto-Retry (`NPS4053GV-Q100`, `TPS2557QDRB`, `TPS2561AQDRC`)**:
  - `NPS4053GV-Q100` (datasheet §13.3, Fig. 24): connect open-drain `FLT` directly to `ON`, pull up to `VIN` via `R_RETRY = 10 kΩ`, and connect `C_RETRY` (default `0.1 µF`) to `GND` (`τ = R_RETRY × C_RETRY`).
  - `TPS2557QDRB` (datasheet §8.4.3, Fig. 8-1): connect `FAULT#` to `EN` through a `1 kΩ` series resistor, pull up `EN` to `VIN` via `R_FAULT = 100 kΩ`, and connect `C_RETRY` (default `0.22 µF`) to `GND`.
  - `TPS2561AQDRC` (datasheet §10.2.1.2.7, Fig. 14): connect `FAULT1# → EN1` and `FAULT2# → EN2`, each with `100 kΩ` pull-up to `VIN` and `C_RETRY` (default `0.22 µF`) to `GND`.
- **Active-Low Enable (`FPF2101`)**: `ON#` is active-low and must be pulled to `GND` (not `VIN`) to enable the switch.
- **External Back-to-Back MOSFET Controller (`LTC4368HDD-2#PBF`, Analog Devices Rev. C)**:
  - Place dual back-to-back N-channel MOSFETs (`M1`, `M2`) on the main power rail with a Kelvin-sensed inline shunt `R_SENSE` (`+50 mV` forward trip `R_SENSE = 50 mV / I_OC,FWD`; `-3 mV` reverse trip `I_OC,REV = -3 mV / R_SENSE`) between `SENSE` and `VOUT`.
  - Use a 3-resistor `UV/OV` window divider (`R3 / R2 / R1` with `R1 + R2 = 150 kΩ`, `0.50 V` thresholds, `32 ms` recovery delay), an inrush RC network `R_GATE = 22 kΩ + C_GATE` (`I_GATE(UP) = 35 µA`) from `GATE` to `GND`, and `C_RETRY` (`5.5 ms/nF`) for auto-retry or tie `RETRY` to `GND` for latch-off.
- **High-Current Biasing & PMBus 1.3 (`TPS259850RQPR`, `TPS25990ARQPR`, TI SLVSGG4C)**:
  - Pull up `SWEN` (`100 kΩ`) to a `2.5–5 V` standby supply prior to enable, and feed `VDD` through a `10 Ω + 2.2 µF` RC filter from `VIN`.
  - For `TPS25990ARQPR`: `R_IMON = 55.0055 / I_OCP` (`kΩ`, parallel `22 pF`), startup `R_ILIM = (1.1 / 3) × R_IMON`, `C_DVDT = 42 µA / SR`, `UVLO` (`Vth = 1.20 V`, `R_UV2 = 100 kΩ`), bypass `IREF/DAC2` with `1 nF` (no external `R_IREF`), and pull up `SCL/SDA/SMBA#` (`10 kΩ` to `3.3 V`) for PMBus 1.3 telemetry and fault timers (`OC_TIMER` reg `0xE6`, `RETRY_CONFIG` reg `0xE7`).

## Installation & Usage

### Desktop Application (Python / Tkinter)

#### Prerequisites

- Python **3.9+** with `tkinter`
- On Debian/Ubuntu Linux, install Tk support if not present:
  ```bash
  sudo apt-get install python3-tk
  ```
- Optional system fonts for CJK, Arabic, Hebrew, and Persian glyphs in plots and PDF reports: `Noto Sans CJK SC`, `Noto Sans Arabic`, `Noto Sans Hebrew` (or Windows `Microsoft YaHei` / `Tahoma`).

#### Install Dependencies

```bash
pip install -r requirements.txt
```

#### Run the Desktop Application

```bash
python VRXFILE-eFuse-IC-calc.py
```

### Web Application (React / Vite)

```bash
npm install
npm run dev
```

## Documentation

- Complete User Manual — English: [`manuals/USER_MANUAL_EN.md`](./manuals/USER_MANUAL_EN.md) · [`manuals/USER_MANUAL_EN.pdf`](./manuals/USER_MANUAL_EN.pdf)
- Complete User Manual — Russian: [`manuals/USER_MANUAL_RU.md`](./manuals/USER_MANUAL_RU.md) · [`manuals/USER_MANUAL_RU.pdf`](./manuals/USER_MANUAL_RU.pdf)

## Author & Generation

- **Rostislav Varzar**
- Email: `vrxfile@mail.ru`, `vrxfile1987@gmail.com`
- Code generated with **Google AI Studio (Neon 4)**


