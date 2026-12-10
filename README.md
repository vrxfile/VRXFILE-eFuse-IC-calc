# VRXFILE-eFuse-IC-calc

External component calculator, characteristic plotter, and typical schematic generator for **eFuse / smart load-switch ICs**.

## Features

- **10 supported eFuse ICs** calibrated directly against official manufacturer datasheets (`FPF2101` and `FPF2123` explicitly marked as `obsolete`).
- **Operating range inputs**: minimum, nominal, and maximum input voltage (`Vin_min / Vin_nom / Vin_max`) and trip current (`Ilim_min / Ilim_nom / Ilim_max`).
- **Soft-start & protection timers**: configurable `Tss` (`C_SS` / `C_DVDT`), overcurrent blanking (`C_ITIMER`), auto-retry delay (`C_RETRY_DLY` or external `FLT → ON/EN` RC network), and retry counter (`NRETRY`).
- **Fault response modes**: device-specific selection between `constant-current`, `auto-retry`, and `latch-off`.
- **Automatic component sizing**:
  - Current-limit and current-monitor resistors (`R_ILIM`, `R_IMON`, `R_SET`, startup `R_ILIM`, `R_IREF`)
  - Undervoltage lockout divider (`R_UV1`, `R_UV2`) where supported
  - Timing and slew-rate capacitors (`C_SS`, `C_DVDT`, `C_ITIMER`, `C_RETRY_DLY`, `C_NRETRY`, RC `C_RETRY`)
  - Minimum input/output ceramic capacitors (`Cin`, `Cout`), voltage derating, and inrush current estimate
  - Power dissipation (`25 °C` / `85 °C`), voltage drop, estimated `T_j`, and recommended PCB GND thermal polygon area by layer count and copper weight
- **Three real-time plots**:
  1. Trip current vs. programming resistor (`R_ILIM` / `R_IMON` / `R_SET`) with min/max tolerance band and operating point
  2. Trip current vs. junction temperature (`-40 °C` to `+125 °C`)
  3. IC power dissipation vs. load (`0%` to `100%` of `Ilim_nom`) at `25 °C` and `85 °C`
- **Exports & UI**:
  - **Dark / Light theme toggle** switching the interface, tables, and live characteristic plots between dark and light themes while keeping PDF reports print-ready on white pages
  - Dedicated **IC Technical Specifications table** dialog (`IC SPECS TABLE` / `ХАРАКТЕРИСТИКИ ИС`) displaying verified datasheet parameters for the selected device
  - Interactive schematic viewer with **PNG / SVG** export
  - 4-page **PDF engineering report** (inputs & calculation results, IC technical specifications table, 3 characteristic plots, typical application schematic)
  - Bilingual **English / Russian** interface (`EN` / `RU`)

## Supported eFuse ICs

| Part Number | Manufacturer | Vin Range | Ilim Range | Rds(on) typ | Fault Modes | Key Notes |
| :--- | :--- | :---: | :---: | :---: | :--- | :--- |
| **AP22653QW6-7** | Diodes Inc. | 3.0 – 5.5 V | 0.125 – 1.735 A | 55 mΩ | `constant-current` | `R_ILIM` (15–210 kΩ), `FAULT#` 10 kΩ pull-up |
| **FPF2101 (obsolete)** | onsemi / Fairchild | 1.8 – 5.5 V | 0.20 – 0.40 A (fixed) | 125 mΩ | `auto-retry` | **Active-Low `ON#`** (tie to GND), 160 ms retry, `Cout(max)` check |
| **FPF2123 (obsolete)** | onsemi / Fairchild | 1.8 – 5.5 V | 0.15 – 1.50 A | 125 mΩ | `auto-retry` | `R_SET = 460 / I_LIM`, 160 ms retry, `Cout(max)` check |
| **NPS4053GV-Q100** | Nexperia | 2.5 – 5.5 V | 0.11 – 2.50 A | 55 mΩ | `constant-current`, `auto-retry` | `auto-retry` uses **`FLT` tied to `ON`** + `10 kΩ` & `0.1 µF` RC (Fig. 24) |
| **SIPQ32433BDN-T1E3** | Vishay Siliconix | 2.8 – 22.0 V | 0.30 – 4.50 A | 78 mΩ | `auto-retry` | `R_SET = 6.18 / I_LIM`, `C_SS`, UVLO (`1.25 V`), `OVP → GND` (24 V int.) |
| **SLG59M1707V** | Renesas / Dialog | 2.5 – 5.5 V | 1.00 – 4.00 A | 13 mΩ | `constant-current` | `R_SET` (20–80 kΩ), `IOUT` `100 µA/A` (`R_IMON \|\| 10 nF`), `VDD` `0.1 µF` |
| **TPS2557QDRB** | Texas Instruments | 2.5 – 6.5 V | 0.50 – 5.00 A | 22 mΩ | `constant-current`, `auto-retry` | `auto-retry` ties `FAULT#` via `1 kΩ` to `EN` + `100 kΩ` & `0.22 µF` RC (Fig. 8-1) |
| **TPS2561AQDRC** | Texas Instruments | 2.5 – 6.5 V | 0.25 – 2.80 A (×2) | 44 mΩ/ch | `constant-current`, `auto-retry` | Dual-ch; `auto-retry` ties `FAULT1#/2#` to `EN1/2` + `2× 100 kΩ` & `2× 0.22 µF` (Fig. 14) |
| **TPS259824ONRGE** | Texas Instruments | 2.7 – 16.3 V | 2.00 – 15.0 A | 2.7 mΩ | `auto-retry`, `latch-off` | `ILIM`, `IMON`, `UVLO`, `DVDT`, `ITIMER`, `RETRY_DLY`, `NRETRY`, `LDSTRT → GND` |
| **TPS259850RQPR** | Texas Instruments | 4.5 – 16.0 V | 10.0 – 60.0 A | 0.59 mΩ | `latch-off` | `IMON`, startup `ILIM`, `R_IREF = 40.2 kΩ \|\| 1 nF`, `SWEN` pull-up, `VDD` RC (`10 Ω + 2.2 µF`) |

## Key Datasheet Wiring Notes

- **External RC Auto-Retry (`NPS4053GV-Q100`, `TPS2557QDRB`, `TPS2561AQDRC`)**:
  - `NPS4053GV-Q100` (datasheet §13.3, Fig. 24): connect open-drain `FLT` directly to `ON`, pull up to `VIN` via `R_RETRY = 10 kΩ`, and connect `C_RETRY` (default `0.1 µF`) to `GND` (`τ = R_RETRY × C_RETRY`).
  - `TPS2557QDRB` (datasheet §8.4.3, Fig. 8-1): connect `FAULT#` to `EN` through a `1 kΩ` series resistor, pull up `EN` to `VIN` via `R_FAULT = 100 kΩ`, and connect `C_RETRY` (default `0.22 µF`) to `GND`.
  - `TPS2561AQDRC` (datasheet §10.2.1.2.7, Fig. 14): connect `FAULT1# → EN1` and `FAULT2# → EN2`, each with `100 kΩ` pull-up to `VIN` and `C_RETRY` (default `0.22 µF`) to `GND`.
- **Active-Low Enable (`FPF2101`)**: `ON#` is active-low and must be pulled to `GND` (not `VIN`) to enable the switch.
- **High-Current Biasing (`TPS259850RQPR`)**: `SWEN` must be pulled up (`100 kΩ`) to a `2.5–5 V` standby supply prior to enable, and `VDD` requires a `10 Ω + 2.2 µF` RC filter from `VIN`.

## Installation & Usage

### Prerequisites

- Python **3.9+** with `tkinter`
- On Debian/Ubuntu Linux, install Tk support if not present:
  ```bash
  sudo apt-get install python3-tk
  ```

### Install Dependencies

```bash
pip install -r requirements.txt
```

### Run the Desktop Application

```bash
python VRXFILE-eFuse-IC-calc.py
```

## Author & Generation

- **Rostislav Varzar**
- Email: `vrxfile@mail.ru`, `vrxfile1987@gmail.com`
- Code generated with **Google AI Studio (Neon 4)**
