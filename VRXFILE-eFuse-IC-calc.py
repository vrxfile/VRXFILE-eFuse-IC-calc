# Program: VRXFILE-eFuse-IC-calc.py — eFuse IC External Components Calculator
# Author: Rostislav Varzar
# Email: vrxfile@mail.ru, vrxfile1987@gmail.com
# Version: 1.0.0

import tkinter as tk
from tkinter import ttk, messagebox, filedialog
import math
import textwrap
from datetime import datetime
import numpy as np
import matplotlib
matplotlib.use("TkAgg")
from matplotlib.figure import Figure
import matplotlib.patches as patches
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
from matplotlib.backends.backend_pdf import PdfPages


class EFuseCalculatorApp:
    """Main Tkinter desktop application for eFuse IC external component sizing, plotting, and schematic export."""

    def __init__(self, root):
        """Initialize application state, datasheet profiles, translations, UI theme, and widgets."""
        self.root = root
        self.author_name = "Rostislav Varzar"
        self.author_emails = "vrxfile@mail.ru, vrxfile1987@gmail.com"
        self.app_version = "1.0.0"
        self.lang = "en"
        self.theme = "dark"
        self.themes = self.build_themes()
        self.is_cleared = False
        self.last_output_lines = []
        self.last_plot_data = None
        self.last_schematic_data = None
        self.ic_profiles = self.build_ic_profiles()
        self.translations = self.build_translations()

        self.root.title(self.translations[self.lang]["window_title"].format(ic="TPS259824ONRGE"))
        self.root.geometry("1280x940+10+10")
        # Standard Windows window, disable maximize and resizing
        self.root.resizable(False, False)

        # Load active UI theme palette
        self._load_theme_colors(self.theme)
        self.root.configure(bg=self.bg_color)

        self.setup_styles()
        self.create_variables()
        self.create_widgets()
        self.on_ic_change()

    def build_themes(self):
        """Return dark and light color palettes for Tkinter widgets, Treeview tables, and live plots."""
        return {
            "dark": {
                "bg_color": "#000000",
                "fg_color": "#FFFFFF",
                "blue_color": "#0055FF",
                "blue_active": "#0033AA",
                "entry_bg": "#111122",
                "entry_disabled_bg": "#1E293B",
                "entry_disabled_fg": "#94A3B8",
                "plot_bg": "#0F172A",
                "plot_fg": "#F8FAFC",
                "plot_grid": "#334155",
                "plot_legend_bg": "#1E293B",
                "tree_bg": "#0F172A",
                "tree_odd": "#111827",
                "tree_even": "#1E293B",
                "tree_fg": "#F8FAFC",
                "header_bg": "#0B1120",
                "header_sub": "#93C5FD",
                "btn_close_bg": "#222233",
                "btn_close_active": "#333355",
                "btn_close_fg": "#FFFFFF",
            },
            "light": {
                "bg_color": "#F1F5F9",
                "fg_color": "#0F172A",
                "blue_color": "#0055FF",
                "blue_active": "#0033AA",
                "entry_bg": "#FFFFFF",
                "entry_disabled_bg": "#E2E8F0",
                "entry_disabled_fg": "#64748B",
                "plot_bg": "#FFFFFF",
                "plot_fg": "#0F172A",
                "plot_grid": "#AAAAAA",
                "plot_legend_bg": "#FFFFFF",
                "tree_bg": "#FFFFFF",
                "tree_odd": "#FFFFFF",
                "tree_even": "#F8FAFC",
                "tree_fg": "#0F172A",
                "header_bg": "#1E293B",
                "header_sub": "#93C5FD",
                "btn_close_bg": "#CBD5E1",
                "btn_close_active": "#94A3B8",
                "btn_close_fg": "#0F172A",
            },
        }

    def _load_theme_colors(self, theme_name):
        """Populate instance color attributes from the specified theme palette."""
        palette = self.themes[theme_name]
        self.bg_color = palette["bg_color"]
        self.fg_color = palette["fg_color"]
        self.blue_color = palette["blue_color"]
        self.blue_active = palette["blue_active"]
        self.entry_bg = palette["entry_bg"]
        self.entry_disabled_bg = palette["entry_disabled_bg"]
        self.entry_disabled_fg = palette["entry_disabled_fg"]
        self.plot_bg = palette["plot_bg"]
        self.plot_fg = palette["plot_fg"]
        self.plot_grid = palette["plot_grid"]
        self.plot_legend_bg = palette["plot_legend_bg"]
        self.tree_bg = palette["tree_bg"]
        self.tree_odd = palette["tree_odd"]
        self.tree_even = palette["tree_even"]
        self.tree_fg = palette["tree_fg"]
        self.header_bg = palette["header_bg"]
        self.header_sub = palette["header_sub"]
        self.btn_close_bg = palette["btn_close_bg"]
        self.btn_close_active = palette["btn_close_active"]
        self.btn_close_fg = palette["btn_close_fg"]

    def build_ic_profiles(self):
        """Return datasheet-verified electrical parameters and pin metadata for all 10 supported eFuse ICs."""
        return {
            "AP22653QW6-7": {
                "display_suffix": "",
                "obsolete": False,
                "vin_min_lim": 3.0,
                "vin_max_lim": 5.5,
                "def_vin_min": 3.3,
                "def_vin_nom": 5.0,
                "def_vin_max": 5.5,
                "ilim_min_lim": 0.125,
                "ilim_max_lim": 1.735,
                "def_ilim_min": 1.35,
                "def_ilim_nom": 1.50,
                "def_ilim_max": 1.65,
                "fixed_ilim": False,
                "fault_modes": ["constant-current"],
                "def_fault_mode": "constant-current",
                "res_pin": "ILIM",
                "res_name": "R_ILIM",
                "res_formula": "ap22653",
                "r_min_kohm": 15.0,
                "r_max_kohm": 210.0,
                "ilim_tol": 0.07,
                "has_imon": False,
                "g_imon_ua_per_a": 0.0,
                "has_uvlo": False,
                "v_uvlo_th": 2.65,
                "uvlo_r_bot_kohm": 0.0,
                "has_ss_cap": False,
                "has_dvdt_cap": False,
                "has_itimer_cap": False,
                "has_retry_dly_cap": False,
                "has_nretry_cap": False,
                "tss_min_lim": 0.5,
                "tss_max_lim": 0.5,
                "def_tss": 0.5,
                "itimer_min_lim": 0.0,
                "itimer_max_lim": 0.0,
                "def_itimer": 0.0,
                "retry_min_lim": 0.0,
                "retry_max_lim": 0.0,
                "def_retry": 0.0,
                "rds_on": 0.055,
                "rds_tc": 0.0038,
                "ilim_tc": -0.0005,
                "i_q": 140e-6,
                "cin_min_floor": 1.0,
                "cout_min_floor": 1.0,
                "r_theta_base": 120.0,
                "pd_ref": 0.5,
                "base_area_ref": 350.0,
                "manufacturer": "Diodes Incorporated",
                "package": "SOT26",
                "channels": 1,
                "fault_pin": "FAULT#",
                "fault_pullup_kohm": 10.0,
                "wiring_note_en": "FAULT# open-drain: 10 kOhm pull-up to VIN (7.5 ms deglitch); thermal cycling in CC mode",
                "wiring_note_ru": "FAULT# с откр. стоком: подтяжка 10 кОм к VIN (фильтр 7.5 мс); термозащита в режиме CC",
                "mode_note_en": "3.0-5.5 V, 1.5 A cont. (1.735 A lim) precision switch (55 mOhm), R_ILIM 15-210 kOhm",
                "mode_note_ru": "3.0-5.5 В, 1.5 А пост. (1.735 А порог) ключ (55 мОм), R_ILIM 15-210 кОм",
            },
            "FPF2101": {
                "display_suffix": " (obsolete)",
                "obsolete": True,
                "vin_min_lim": 1.8,
                "vin_max_lim": 5.5,
                "def_vin_min": 3.0,
                "def_vin_nom": 3.3,
                "def_vin_max": 5.0,
                "ilim_min_lim": 0.20,
                "ilim_max_lim": 0.40,
                "def_ilim_min": 0.20,
                "def_ilim_nom": 0.30,
                "def_ilim_max": 0.40,
                "fixed_ilim": True,
                "fault_modes": ["auto-retry"],
                "def_fault_mode": "auto-retry",
                "res_pin": "NONE",
                "res_name": "Internal",
                "res_formula": "fixed",
                "r_min_kohm": 0.0,
                "r_max_kohm": 0.0,
                "ilim_tol": 0.33,
                "has_imon": False,
                "g_imon_ua_per_a": 0.0,
                "has_uvlo": False,
                "v_uvlo_th": 1.60,
                "uvlo_r_bot_kohm": 0.0,
                "has_ss_cap": False,
                "has_dvdt_cap": False,
                "has_itimer_cap": False,
                "has_retry_dly_cap": False,
                "has_nretry_cap": False,
                "tss_min_lim": 0.012,
                "tss_max_lim": 0.012,
                "def_tss": 0.012,
                "itimer_min_lim": 10.0,
                "itimer_max_lim": 10.0,
                "def_itimer": 10.0,
                "retry_min_lim": 160.0,
                "retry_max_lim": 160.0,
                "def_retry": 160.0,
                "rds_on": 0.125,
                "rds_tc": 0.00333,
                "ilim_tc": 0.0008,
                "i_q": 110e-6,
                "cin_min_floor": 4.7,
                "cout_min_floor": 0.1,
                "r_theta_base": 150.0,
                "pd_ref": 0.4,
                "base_area_ref": 300.0,
                "manufacturer": "onsemi / Fairchild",
                "package": "SOT23-5",
                "channels": 1,
                "en_active_low": True,
                "fault_pin": "FLAGB",
                "fault_pullup_kohm": 100.0,
                "has_cout_max_check": True,
                "cout_max_mode": "max",
                "wiring_note_en": "ON# pin is ACTIVE-LOW (tie to GND to enable); FLAGB 100 kOhm pull-up; Cin > Cout rec.",
                "wiring_note_ru": "Вывод ON# активный НИЗКИЙ (замкнуть на GND); FLAGB подтяжка 100 кОм; рек. Cin > Cout",
                "mode_note_en": "OBSOLETE: 1.8-5.5 V, fixed 200-400 mA limit, Active-Low ON#, 10 ms blank / 160 ms auto-retry",
                "mode_note_ru": "УСТАРЕЛА (OBSOLETE): 1.8-5.5 В, фикс. 200-400 мА, ON# актив. 0, авто-повтор 160 мс",
            },
            "FPF2123": {
                "display_suffix": " (obsolete)",
                "obsolete": True,
                "vin_min_lim": 1.8,
                "vin_max_lim": 5.5,
                "def_vin_min": 3.0,
                "def_vin_nom": 3.3,
                "def_vin_max": 5.0,
                "ilim_min_lim": 0.15,
                "ilim_max_lim": 1.50,
                "def_ilim_min": 0.375,
                "def_ilim_nom": 0.50,
                "def_ilim_max": 0.625,
                "fixed_ilim": False,
                "fault_modes": ["auto-retry"],
                "def_fault_mode": "auto-retry",
                "res_pin": "ISET",
                "res_name": "R_SET",
                "res_formula": "fpf2123",
                "r_min_kohm": 0.309,
                "r_max_kohm": 3.090,
                "ilim_tol": 0.25,
                "has_imon": False,
                "g_imon_ua_per_a": 0.0,
                "has_uvlo": False,
                "v_uvlo_th": 1.60,
                "uvlo_r_bot_kohm": 0.0,
                "has_ss_cap": False,
                "has_dvdt_cap": False,
                "has_itimer_cap": False,
                "has_retry_dly_cap": False,
                "has_nretry_cap": False,
                "tss_min_lim": 0.012,
                "tss_max_lim": 0.012,
                "def_tss": 0.012,
                "itimer_min_lim": 10.0,
                "itimer_max_lim": 10.0,
                "def_itimer": 10.0,
                "retry_min_lim": 160.0,
                "retry_max_lim": 160.0,
                "def_retry": 160.0,
                "rds_on": 0.125,
                "rds_tc": 0.00333,
                "ilim_tc": 0.0007,
                "i_q": 80e-6,
                "cin_min_floor": 4.7,
                "cout_min_floor": 0.1,
                "r_theta_base": 150.0,
                "pd_ref": 0.4,
                "base_area_ref": 320.0,
                "manufacturer": "onsemi / Fairchild",
                "package": "SOT23-5",
                "channels": 1,
                "has_cout_max_check": True,
                "cout_max_mode": "min",
                "wiring_note_en": "Active-High ON; no FLAGB pin; keep Cout <= Ilim_min * 5 ms / Vin to avoid startup trip",
                "wiring_note_ru": "Вывод ON активный ВЫСОКИЙ; без FLAGB; Cout <= Ilim_min * 5 мс / Vin (без ложн. сраб.)",
                "mode_note_en": "OBSOLETE: 1.8-5.5 V, adj. 0.15-1.5 A via ISET (R_SET = 460/I_LIM, +-25%), auto-retry",
                "mode_note_ru": "УСТАРЕЛА (OBSOLETE): 1.8-5.5 В, рег. 0.15-1.5 А через ISET (+-25%), авто-повтор",
            },
            "NPS4053GV-Q100": {
                "display_suffix": "",
                "obsolete": False,
                "vin_min_lim": 2.5,
                "vin_max_lim": 5.5,
                "def_vin_min": 3.3,
                "def_vin_nom": 5.0,
                "def_vin_max": 5.5,
                "ilim_min_lim": 0.11,
                "ilim_max_lim": 2.50,
                "def_ilim_min": 0.94,
                "def_ilim_nom": 1.00,
                "def_ilim_max": 1.06,
                "fixed_ilim": False,
                "fault_modes": ["constant-current", "auto-retry"],
                "def_fault_mode": "constant-current",
                "res_pin": "ILIM",
                "res_name": "R_ILIM",
                "res_formula": "nps4053",
                "r_min_kohm": 9.31,
                "r_max_kohm": 210.0,
                "ilim_tol": 0.06,
                "has_imon": False,
                "g_imon_ua_per_a": 0.0,
                "has_uvlo": False,
                "v_uvlo_th": 2.35,
                "uvlo_r_bot_kohm": 0.0,
                "has_ss_cap": False,
                "has_dvdt_cap": False,
                "has_itimer_cap": False,
                "has_retry_dly_cap": False,
                "has_retry_rc": True,
                "retry_r_kohm": 10.0,
                "retry_dis_kohm": 0.0,
                "retry_v_ih": 1.4,
                "retry_degl_ms": 8.5,
                "retry_pin_en": "ON",
                "retry_pin_flt": "FLT",
                "retry_step_ms": 0.5,
                "has_nretry_cap": False,
                "tss_min_lim": 0.3,
                "tss_max_lim": 0.3,
                "def_tss": 0.3,
                "itimer_min_lim": 0.0,
                "itimer_max_lim": 0.0,
                "def_itimer": 0.0,
                "retry_min_lim": 0.5,
                "retry_max_lim": 500.0,
                "def_retry": 1.0,
                "rds_on": 0.055,
                "rds_tc": 0.0036,
                "ilim_tc": -0.0004,
                "i_q": 180e-6,
                "cin_min_floor": 1.0,
                "cout_min_floor": 10.0,
                "r_theta_base": 160.0,
                "pd_ref": 0.6,
                "base_area_ref": 400.0,
                "manufacturer": "Nexperia",
                "package": "SOT457 (TSOP6)",
                "channels": 1,
                "fault_pin": "FLT",
                "fault_pullup_kohm": 100.0,
                "wiring_note_en": "Auto-retry (Fig. 24, p.14): tie FLT to ON, R_RETRY=10 kOhm to VIN, C_RETRY to GND (0.1 uF def.)",
                "wiring_note_ru": "Auto-retry (рис. 24, с.14): соединить FLT с ON, R_RETRY=10 кОм к VIN, C_RETRY на GND (0.1 мкФ)",
                "mode_note_en": "2.5-5.5 V, 2.5 A AEC-Q100 eFuse (55 mOhm), R_ILIM=23.6/I_LIM, Fig.24 FLT->ON RC auto-retry",
                "mode_note_ru": "2.5-5.5 В, 2.5 А автом. eFuse (55 мОм), R_ILIM=23.6/I_LIM, рис.24 FLT->ON RC авто-повтор",
            },
            "SIPQ32433BDN-T1E3": {
                "display_suffix": "",
                "obsolete": False,
                "vin_min_lim": 2.8,
                "vin_max_lim": 22.0,
                "def_vin_min": 5.0,
                "def_vin_nom": 12.0,
                "def_vin_max": 22.0,
                "ilim_min_lim": 0.30,
                "ilim_max_lim": 4.50,
                "def_ilim_min": 1.84,
                "def_ilim_nom": 2.00,
                "def_ilim_max": 2.16,
                "fixed_ilim": False,
                "fault_modes": ["auto-retry"],
                "def_fault_mode": "auto-retry",
                "res_pin": "ILIM",
                "res_name": "R_SET",
                "res_formula": "sipq32433",
                "r_min_kohm": 1.373,
                "r_max_kohm": 20.600,
                "ilim_tol": 0.08,
                "has_imon": True,
                "imon_shared_with_ilim": True,
                "g_imon_ua_per_a": 97.1,
                "has_uvlo": True,
                "v_uvlo_th": 1.25,
                "uvlo_r_bot_kohm": 10.0,
                "has_ss_cap": True,
                "has_dvdt_cap": False,
                "has_itimer_cap": False,
                "has_retry_dly_cap": False,
                "has_nretry_cap": False,
                "tss_min_lim": 0.5,
                "tss_max_lim": 50.0,
                "def_tss": 5.0,
                "itimer_min_lim": 6.0,
                "itimer_max_lim": 6.0,
                "def_itimer": 6.0,
                "retry_min_lim": 16.0,
                "retry_max_lim": 1600.0,
                "def_retry": 160.0,
                "rds_on": 0.078,
                "rds_tc": 0.0040,
                "ilim_tc": -0.0006,
                "i_q": 250e-6,
                "cin_min_floor": 2.2,
                "cout_min_floor": 1.0,
                "r_theta_base": 44.8,
                "pd_ref": 1.0,
                "base_area_ref": 480.0,
                "manufacturer": "Vishay Siliconix",
                "package": "DFN-10",
                "channels": 1,
                "has_ovp_gnd": True,
                "fault_pin": "PGD",
                "fault_pullup_kohm": 100.0,
                "wiring_note_en": "Tie OVP -> GND for internal 24 V OVP (or divider Vth=1.2 V); PGD 100 kOhm pull-up; t_retry=32*Tss",
                "wiring_note_ru": "OVP на GND для внутр. OVP 24 В (или делитель 1.2 В); PGD подтяжка 100 кОм; t_retry=32*Tss",
                "mode_note_en": "2.8-22 V, 0.3-4.5 A auto-retry eFuse, R_SET=6.18/I_LIM, C_SS=45/SR, V_UVPR=1.25 V",
                "mode_note_ru": "2.8-22 В, 0.3-4.5 А авто-повтор eFuse, R_SET=6.18/I_LIM, C_SS=45/SR, V_UVPR=1.25 В",
            },
            "SLG59M1707V": {
                "display_suffix": "",
                "obsolete": False,
                "vin_min_lim": 2.5,
                "vin_max_lim": 5.5,
                "def_vin_min": 3.0,
                "def_vin_nom": 3.3,
                "def_vin_max": 5.0,
                "ilim_min_lim": 1.00,
                "ilim_max_lim": 4.00,
                "def_ilim_min": 1.50,
                "def_ilim_nom": 2.00,
                "def_ilim_max": 2.50,
                "fixed_ilim": False,
                "fault_modes": ["constant-current"],
                "def_fault_mode": "constant-current",
                "res_pin": "RSET",
                "res_name": "R_SET",
                "res_formula": "slg59m1707v",
                "r_min_kohm": 20.0,
                "r_max_kohm": 80.0,
                "ilim_tol": 0.25,
                "has_imon": True,
                "imon_shared_with_ilim": False,
                "g_imon_ua_per_a": 100.0,
                "has_uvlo": False,
                "v_uvlo_th": 1.90,
                "uvlo_r_bot_kohm": 0.0,
                "has_ss_cap": False,
                "has_dvdt_cap": False,
                "has_itimer_cap": False,
                "has_retry_dly_cap": False,
                "has_nretry_cap": False,
                "tss_min_lim": 1.2,
                "tss_max_lim": 1.2,
                "def_tss": 1.2,
                "itimer_min_lim": 0.0,
                "itimer_max_lim": 0.0,
                "def_itimer": 0.0,
                "retry_min_lim": 0.0,
                "retry_max_lim": 0.0,
                "def_retry": 0.0,
                "rds_on": 0.013,
                "rds_tc": 0.00385,
                "ilim_tc": -0.0005,
                "i_q": 170e-6,
                "cin_min_floor": 10.0,
                "cout_min_floor": 10.0,
                "r_theta_base": 35.0,
                "pd_ref": 0.8,
                "base_area_ref": 420.0,
                "manufacturer": "Renesas / Dialog",
                "package": "STQFN-16",
                "channels": 1,
                "imon_cap_nf": 10.0,
                "fault_pin": "FAULT#",
                "fault_pullup_kohm": 10.0,
                "wiring_note_en": "VDD (2.5-5.5 V) needs 0.1 uF bypass; IOUT pin needs 10 nF (0.01 uF) || R_IMON; FAULT# 10 kOhm",
                "wiring_note_ru": "VDD (2.5-5.5 В) шунт 0.1 мкФ; на IOUT нужен 10 нФ (0.01 мкФ) || R_IMON; FAULT# 10 кОм",
                "mode_note_en": "2.5-5.5 V, 3.5 A CuFET (13 mOhm), R_SET 20-80 kOhm (+-25%), IOUT 100 uA/A || 10 nF",
                "mode_note_ru": "2.5-5.5 В, 3.5 А CuFET (13 мОм), R_SET 20-80 кОм (+-25%), IOUT 100 мкА/А || 10 нФ",
            },
            "TPS2557QDRB": {
                "display_suffix": "",
                "obsolete": False,
                "vin_min_lim": 2.5,
                "vin_max_lim": 6.5,
                "def_vin_min": 3.3,
                "def_vin_nom": 5.0,
                "def_vin_max": 5.5,
                "ilim_min_lim": 0.50,
                "ilim_max_lim": 5.00,
                "def_ilim_min": 2.25,
                "def_ilim_nom": 2.50,
                "def_ilim_max": 2.75,
                "fixed_ilim": False,
                "fault_modes": ["constant-current", "auto-retry"],
                "def_fault_mode": "constant-current",
                "res_pin": "ILIM",
                "res_name": "R_ILIM",
                "res_formula": "tps2557",
                "r_min_kohm": 20.0,
                "r_max_kohm": 187.0,
                "ilim_tol": 0.12,
                "has_imon": False,
                "g_imon_ua_per_a": 0.0,
                "has_uvlo": False,
                "v_uvlo_th": 2.35,
                "uvlo_r_bot_kohm": 0.0,
                "has_ss_cap": False,
                "has_dvdt_cap": False,
                "has_itimer_cap": False,
                "has_retry_dly_cap": False,
                "has_retry_rc": True,
                "retry_r_kohm": 100.0,
                "retry_dis_kohm": 1.0,
                "retry_v_ih": 1.1,
                "retry_degl_ms": 9.0,
                "retry_pin_en": "EN",
                "retry_pin_flt": "FAULT#",
                "retry_step_ms": 1.0,
                "has_nretry_cap": False,
                "tss_min_lim": 2.5,
                "tss_max_lim": 2.5,
                "def_tss": 2.5,
                "itimer_min_lim": 9.0,
                "itimer_max_lim": 9.0,
                "def_itimer": 9.0,
                "retry_min_lim": 1.0,
                "retry_max_lim": 1000.0,
                "def_retry": 22.0,
                "rds_on": 0.022,
                "rds_tc": 0.0038,
                "ilim_tc": -0.0003,
                "i_q": 95e-6,
                "cin_min_floor": 4.7,
                "cout_min_floor": 10.0,
                "r_theta_base": 41.5,
                "pd_ref": 1.0,
                "base_area_ref": 500.0,
                "manufacturer": "Texas Instruments",
                "package": "VSON-8",
                "channels": 1,
                "fault_pin": "FAULT#",
                "fault_pullup_kohm": 100.0,
                "wiring_note_en": "Auto-retry (Fig. 8-1, p.11): FAULT# via 1 kOhm to EN, R_FAULT=100 kOhm to VIN, C_RETRY to GND (0.22 uF)",
                "wiring_note_ru": "Auto-retry (рис. 8-1, с.11): FAULT# через 1 кОм к EN, R_FAULT=100 кОм к VIN, C_RETRY на GND (0.22 мкФ)",
                "mode_note_en": "2.5-6.5 V, 5 A switch (22 mOhm), I_OS=113.849/R^1.0049, Fig.8-1 FAULT#->EN RC auto-retry",
                "mode_note_ru": "2.5-6.5 В, 5 А ключ (22 мОм), I_OS=113.849/R^1.0049, рис.8-1 FAULT#->EN RC авто-повтор",
            },
            "TPS2561AQDRC": {
                "display_suffix": "",
                "obsolete": False,
                "vin_min_lim": 2.5,
                "vin_max_lim": 6.5,
                "def_vin_min": 3.3,
                "def_vin_nom": 5.0,
                "def_vin_max": 5.5,
                "ilim_min_lim": 0.25,
                "ilim_max_lim": 2.80,
                "def_ilim_min": 1.93,
                "def_ilim_nom": 2.10,
                "def_ilim_max": 2.27,
                "fixed_ilim": False,
                "fault_modes": ["constant-current", "auto-retry"],
                "def_fault_mode": "constant-current",
                "res_pin": "ILIM",
                "res_name": "R_ILIM",
                "res_formula": "tps2561a",
                "r_min_kohm": 20.0,
                "r_max_kohm": 187.0,
                "ilim_tol": 0.08,
                "has_imon": False,
                "g_imon_ua_per_a": 0.0,
                "has_uvlo": False,
                "v_uvlo_th": 2.35,
                "uvlo_r_bot_kohm": 0.0,
                "has_ss_cap": False,
                "has_dvdt_cap": False,
                "has_itimer_cap": False,
                "has_retry_dly_cap": False,
                "has_retry_rc": True,
                "retry_r_kohm": 100.0,
                "retry_dis_kohm": 0.0,
                "retry_v_ih": 1.1,
                "retry_degl_ms": 9.0,
                "retry_pin_en": "EN1/2",
                "retry_pin_flt": "FAULT1#/2#",
                "retry_step_ms": 1.0,
                "has_nretry_cap": False,
                "tss_min_lim": 2.5,
                "tss_max_lim": 2.5,
                "def_tss": 2.5,
                "itimer_min_lim": 9.0,
                "itimer_max_lim": 9.0,
                "def_itimer": 9.0,
                "retry_min_lim": 1.0,
                "retry_max_lim": 1000.0,
                "def_retry": 22.0,
                "rds_on": 0.044,
                "rds_tc": 0.0038,
                "ilim_tc": -0.0003,
                "i_q": 100e-6,
                "cin_min_floor": 4.7,
                "cout_min_floor": 10.0,
                "r_theta_base": 38.1,
                "pd_ref": 1.0,
                "base_area_ref": 520.0,
                "manufacturer": "Texas Instruments",
                "package": "VSON-10",
                "channels": 2,
                "fault_pin": "FAULT1#/2#",
                "fault_pullup_kohm": 100.0,
                "wiring_note_en": "Dual-ch Auto-retry (Fig. 14, p.15): tie FAULTx# to ENx, 2x 100 kOhm to VIN, 2x C_RETRY to GND (0.22 uF)",
                "wiring_note_ru": "2-кан. Auto-retry (рис. 14, с.15): FAULTx# к ENx, 2x 100 кОм к VIN, 2x C_RETRY на GND (0.22 мкФ)",
                "mode_note_en": "2.5-6.5 V, dual-ch 2.8 A switch (44 mOhm/ch), Fig.14 FAULTx#->ENx RC auto-retry",
                "mode_note_ru": "2.5-6.5 В, 2-кан. 2.8 А ключ (44 мОм/кан.), рис.14 FAULTx#->ENx RC авто-повтор",
            },
            "TPS259824ONRGE": {
                "display_suffix": "",
                "obsolete": False,
                "vin_min_lim": 2.7,
                "vin_max_lim": 16.3,
                "def_vin_min": 10.8,
                "def_vin_nom": 12.0,
                "def_vin_max": 13.2,
                "ilim_min_lim": 2.00,
                "ilim_max_lim": 15.00,
                "def_ilim_min": 9.20,
                "def_ilim_nom": 10.00,
                "def_ilim_max": 10.80,
                "fixed_ilim": False,
                "fault_modes": ["auto-retry", "latch-off"],
                "def_fault_mode": "auto-retry",
                "res_pin": "ILIM",
                "res_name": "R_ILIM",
                "res_formula": "tps25982",
                "r_min_kohm": 0.098,
                "r_max_kohm": 0.773,
                "ilim_tol": 0.08,
                "has_imon": True,
                "imon_shared_with_ilim": False,
                "g_imon_ua_per_a": 246.0,
                "has_uvlo": True,
                "v_uvlo_th": 1.20,
                "uvlo_r_bot_kohm": 10.0,
                "has_ss_cap": False,
                "has_dvdt_cap": True,
                "dvdt_i_ua": 4.6,
                "has_itimer_cap": True,
                "itimer_nf_per_ms": 2.1429,
                "has_retry_dly_cap": True,
                "retry_ms_per_nf": 46.83,
                "has_nretry_cap": True,
                "tss_min_lim": 0.5,
                "tss_max_lim": 50.0,
                "def_tss": 5.0,
                "itimer_min_lim": 0.5,
                "itimer_max_lim": 100.0,
                "def_itimer": 5.0,
                "retry_min_lim": 10.0,
                "retry_max_lim": 2000.0,
                "def_retry": 128.0,
                "rds_on": 0.0027,
                "rds_tc": 0.0040,
                "ilim_tc": -0.0002,
                "i_q": 800e-6,
                "cin_min_floor": 10.0,
                "cout_min_floor": 22.0,
                "r_theta_base": 34.6,
                "pd_ref": 1.5,
                "base_area_ref": 600.0,
                "manufacturer": "Texas Instruments",
                "package": "VQFN-24",
                "channels": 1,
                "has_ldstrt_gnd": True,
                "wiring_note_en": "Tie unused LDSTRT -> GND; C_DVDT rated >= Vin+4 V; ensure C_ITIMER < t_GHI / 53000",
                "wiring_note_ru": "Неиспользуемый LDSTRT -> GND; C_DVDT >= Vin+4 В; проверить C_ITIMER < t_GHI / 53000",
                "mode_note_en": "2.7-16.3 V (16.9 V OVLO), 15 A CB eFuse (2.7 mOhm), ILIM/IMON/UVLO/DVDT/ITIMER/RETRY",
                "mode_note_ru": "2.7-16.3 В (16.9 В OVLO), 15 А eFuse (2.7 мОм), ILIM/IMON/UVLO/DVDT/ITIMER/RETRY",
            },
            "TPS259850RQPR": {
                "display_suffix": "",
                "obsolete": False,
                "vin_min_lim": 4.5,
                "vin_max_lim": 16.0,
                "def_vin_min": 10.8,
                "def_vin_nom": 12.0,
                "def_vin_max": 13.2,
                "ilim_min_lim": 10.00,
                "ilim_max_lim": 60.00,
                "def_ilim_min": 28.20,
                "def_ilim_nom": 30.00,
                "def_ilim_max": 31.80,
                "fixed_ilim": False,
                "fault_modes": ["latch-off"],
                "def_fault_mode": "latch-off",
                "res_pin": "IMON",
                "res_name": "R_IMON",
                "res_formula": "tps25985",
                "r_min_kohm": 0.916,
                "r_max_kohm": 5.498,
                "ilim_tol": 0.06,
                "has_imon": True,
                "imon_shared_with_ilim": False,
                "imon_is_primary": True,
                "g_imon_ua_per_a": 18.19,
                "has_uvlo": True,
                "v_uvlo_th": 1.20,
                "uvlo_r_bot_kohm": 10.0,
                "has_ss_cap": False,
                "has_dvdt_cap": True,
                "dvdt_i_ua": 42.0,
                "has_itimer_cap": True,
                "itimer_nf_per_ms": 1.38,
                "has_retry_dly_cap": False,
                "retry_ms_per_nf": 0.0,
                "has_nretry_cap": False,
                "tss_min_lim": 5.0,
                "tss_max_lim": 120.0,
                "def_tss": 10.0,
                "itimer_min_lim": 0.5,
                "itimer_max_lim": 100.0,
                "def_itimer": 16.0,
                "retry_min_lim": 0.0,
                "retry_max_lim": 0.0,
                "def_retry": 0.0,
                "rds_on": 0.00059,
                "rds_tc": 0.0040,
                "ilim_tc": -0.0002,
                "i_q": 3.28e-3,
                "cin_min_floor": 22.0,
                "cout_min_floor": 100.0,
                "r_theta_base": 19.9,
                "pd_ref": 2.0,
                "base_area_ref": 750.0,
                "manufacturer": "Texas Instruments",
                "package": "VQFN-HR",
                "channels": 1,
                "has_swen_pullup": True,
                "has_iref_pin": True,
                "wiring_note_en": "SWEN 100 kOhm -> V_STBY (2.5-5V); VDD RC 10 Ohm+2.2 uF from VIN; R_IREF=40.2 kOhm||1 nF; MODE=Open",
                "wiring_note_ru": "SWEN 100 кОм -> V_STBY (2.5-5В); VDD RC 10 Ом+2.2 мкФ от VIN; R_IREF=40.2 кОм||1 нФ; MODE=Open",
                "mode_note_en": "4.5-16 V, 10-60 A Latch-Off eFuse (0.59 mOhm), R_IREF=40.2 kOhm (1 V), IMON/ILIM/DVDT/ITIMER",
                "mode_note_ru": "4.5-16 В, 10-60 А Latch-Off eFuse (0.59 мОм), R_IREF=40.2 кОм (1 В), IMON/ILIM/DVDT/ITIMER",
            },
        }

    def build_translations(self):
        """Return English ('en') and Russian ('ru') localization dictionaries for UI labels, reports, and plots."""
        return {
            "en": {
                "window_title": "eFuse IC Calculator — {ic}",
                "ic_frame": " Select eFuse IC ",
                "ic_label": "eFuse IC:",
                "mode_label": "Fault Mode:",
                "input_frame": " Input Parameters ",
                "timers_frame": " Soft-Start & Protection Timers ",
                "pcb_frame": " PCB Parameters ",
                "res_frame": " Calculation Results ",
                "vin_min": "Min. Operating Voltage Vin_min (V):",
                "vin_nom": "Nom. Operating Voltage Vin_nom (V):",
                "vin_max": "Max. Operating Voltage Vin_max (V):",
                "ilim_min": "Min. Trip Current Ilim_min (A):",
                "ilim_nom": "Nom. Trip Current Ilim_nom (A):",
                "ilim_max": "Max. Trip Current Ilim_max (A):",
                "tss": "Soft-Start / Ramp Time Tss (ms):",
                "titimer": "Blanking Timer T_ITIMER (ms):",
                "tretry": "Auto-Retry Delay T_RETRY (ms):",
                "nretry_label": "Retry Count (NRETRY):",
                "layers_label": "Number of Layers:",
                "copper_label": "Copper Thickness:",
                "layers_values": [
                    "1 layer", "2 layers", "4 layers", "6 layers",
                    "8 layers", "12 layers", "14 layers", "16 layers", "20 layers"
                ],
                "copper_values": ["0.5 oz (18 um)", "1 oz (35 um)", "2 oz (70 um)", "3 oz (105 um)"],
                "nretry_values": ["4 retries (Open)", "16 retries", "64 retries", "256 retries", "Infinite (GND)"],
                "btn_calc": "CALCULATE",
                "btn_clear": "CLEAR",
                "btn_exit": "EXIT",
                "btn_lang": "LANG: RU",
                "btn_theme_to_light": "LIGHT",
                "btn_theme_to_dark": "DARK",
                "btn_author": "AUTHOR",
                "btn_pdf": "PDF REPORT",
                "btn_schematic": "SCHEMATIC (PNG)",
                "btn_specs": "IC SPECS TABLE",
                "cleared_msg": "Results and plots have been cleared.\nPress \"CALCULATE\" to run the calculation.",
                "err_input_title": "Input Error",
                "err_vin_range": "Minimum operating voltage (Vin_min) cannot exceed maximum voltage (Vin_max)!",
                "err_ilim_range": "Minimum trip current (Ilim_min) cannot exceed maximum trip current (Ilim_max)!",
                "dielectric": "X7R or X5R (ceramic)",
                "sec1": "1. CURRENT LIMIT & MONITOR RESISTORS:",
                "sec2": "2. UNDERVOLTAGE LOCKOUT (UVLO):",
                "sec3": "3. TIMING & SLEW-RATE CAPACITORS:",
                "sec4": "4. INPUT & OUTPUT CAPACITORS (Cin / Cout):",
                "sec5": "5. POWER DISSIPATION & THERMAL (GND):",
                "fault_mode_line": "   • Fault response mode:      {}",
                "res_nom_line": "   • {} (for Ilim_nom):     {:.3f} kOhm ({:.1f} Ohm, 1%)",
                "res_range_line": "   • {} range [min..max]:   {:.3f} .. {:.3f} kOhm",
                "res_fixed_line": "   • Internal fixed limit:     0.20..0.40 A (typ 0.30 A, no resistor)",
                "res_imon_line": "   • R_IMON (2.0 V FS @ Imax): {:.3f} kOhm (G={:.1f} uA/A)",
                "res_imon_shared": "   • IMON output (ILIM pin):   V_ILIM = 0.60 V at Ilim_nom",
                "res_startup_ilim": "   • Startup R_ILIM (N=1):     {:.3f} kOhm ({:.1f} Ohm, 1%; R_IREF=40.2 kOhm)",
                "uvlo_div_line": "   • R_UV1 (top, VIN-EN/UVLO): {:.2f} kOhm (1%)",
                "uvlo_bot_line": "   • R_UV2 (bot, EN/UVLO-GND): {:.2f} kOhm (1%, Vth={:.2f} V)",
                "uvlo_int_line": "   • Not required (internal UVLO ~{:.2f} V typ)",
                "cap_ss_line": "   • Soft-start (C_SS):        {:.2f} nF (SR={:.2f} V/ms)",
                "cap_dvdt_line": "   • Slew-rate (C_DVDT):       {:.2f} nF (SR={:.2f} V/ms)",
                "cap_itimer_line": "   • Blanking (C_ITIMER):      {:.2f} nF (T={:.1f} ms)",
                "cap_retry_line": "   • Retry delay (C_RETRY_DLY): {:.2f} nF (T={:.0f} ms)",
                "cap_retry_latch": "   • RETRY_DLY pin:            Short to GND (no auto-retry)",
                "cap_nretry_line": "   • Retry count (C_NRETRY):   {:.2f} nF ({})",
                "cap_nretry_str": "   • NRETRY pin:               {}",
                "cap_int_ss_line": "   • Internal soft-start:      ~{:.2f} ms (no external capacitor)",
                "cap_int_retry_line": "   • Auto-retry interval:      ~{:.0f} ms (internal timer)",
                "cap_retry_rc_line": "   • RC auto-retry ({}->{}):   R_RETRY={}{:.0f} kOhm (to VIN), C_RETRY={}{:.3f} uF ({:.0f} nF)",
                "cap_retry_rc_dis": "   • Fault discharge resistor: R_DIS={:.1f} kOhm (series {} -> {})",
                "cap_retry_rc_delay": "   • RC timing:                tau={:.2f} ms, t_delay~{:.2f} ms (+ {:.1f} ms deglitch)",
                "cap_retry_rc_cc": "   • {} pin (CC mode):         Open-drain with {:.0f} kOhm pull-up to VIN",
                "cin_line": "   • Input Cin:                >= {:.1f} uF, >= {} V ({})",
                "cout_line": "   • Output Cout:              >= {:.1f} uF, >= {} V ({})",
                "cout_max_line": "   • Max Cout (no false trip): <= {:.0f} uF (t_blank=5 ms @ Vin_nom)",
                "inrush_line": "   • Est. inrush current:      {:.3f} A (Cout * Vin_nom / Tss)",
                "vdrop_line": "   • Voltage drop @ 100%:      {:.1f} mV (Rds_on={:.2f} mOhm @ 25°C)",
                "pd_line": "   • Power loss @ 100% (25/85°C): {:.3f} W / {:.3f} W",
                "pcb_line": "   • PCB: {}, copper {}",
                "poly_area": "   • Recommended GND polygon:  {:.0f} mm² ({:.2f} cm²)",
                "tj_line": "   • Est. junction temp T_j:   {:.1f} °C (at T_A=25°C)",
                "wiring_note_line": "   • Datasheet note:           {}",
                "plot1_title": "{ic}: Trip Current vs. {rname}",
                "plot1_fixed_title": "{ic}: Internal Fixed Trip Current Band (No External Resistor)",
                "plot1_xlabel": "{rname} (kOhm)",
                "plot1_fixed_xlabel": "Operating Voltage Vin (V)",
                "plot1_ylabel": "I_lim (A)",
                "plot2_title": "{ic}: Trip Current vs. Junction Temperature (-40°C to +125°C)",
                "plot2_xlabel": "Temperature (°C)",
                "plot2_ylabel": "I_lim (A)",
                "plot3_title": "{ic}: IC Power Dissipation vs. Load (0% - 100% of Ilim_nom)",
                "plot3_xlabel": "Load (%)",
                "plot3_ylabel": "Power Dissipation (W)",
                "leg_nom": "Nominal",
                "leg_band": "Min / Max Band",
                "leg_op": "Operating Point",
                "leg_25c": "T_J = 25 °C",
                "leg_85c": "T_J = 85 °C",
                "author_title": "Author Information",
                "author_body": "VRXFILE-eFuse-IC-calc.py — eFuse IC External Components Calculator\nSupported eFuse ICs: AP22653QW6-7, FPF2101 (obsolete), FPF2123 (obsolete), NPS4053GV-Q100, SIPQ32433BDN-T1E3, SLG59M1707V, TPS2557QDRB, TPS2561AQDRC, TPS259824ONRGE, TPS259850RQPR\n\nAuthor: {author}\nEmail: {emails}\nVersion: {version}",
                "pdf_dialog_title": "Save PDF Report",
                "pdf_report_title": "{ic} eFuse IC Calculation Report",
                "pdf_meta_line": "Author: {author} | Email: {emails} | Version: {version} | Date: {date}",
                "pdf_inputs_header": "INPUT PARAMETERS:",
                "pdf_results_header": "CALCULATION RESULTS:",
                "pdf_plots_title": "{ic} Characteristic Curves",
                "pdf_specs_title": "{ic} — Technical Specifications Table",
                "pdf_saved_title": "PDF Report Saved",
                "pdf_saved_msg": "PDF report successfully saved to:\n{}",
                "pdf_error_title": "PDF Export Error",
                "pdf_error_msg": "Failed to generate PDF report:\n{}",
                "specs_win_title": "IC Technical Specifications — {ic}",
                "specs_col_param": "Parameter",
                "specs_col_value": "Specification",
                "specs_col_details": "Notes / Conditions",
                "specs_btn_close": "CLOSE",
                "schematic_win_title": "Typical Application Schematic — {ic}",
                "schematic_title": "{ic} — Typical eFuse Application Schematic",
                "schematic_btn_save": "SAVE IMAGE (PNG)",
                "schematic_btn_close": "CLOSE",
                "schematic_dialog_title": "Save Schematic Image",
                "schematic_saved_title": "Schematic Saved",
                "schematic_saved_msg": "Schematic image successfully saved to:\n{}",
                "schematic_error_title": "Schematic Export Error",
                "schematic_error_msg": "Failed to generate schematic image:\n{}",
                "sch_gnd_note": "GND thermal polygon",
                "sch_ceramic": "X7R/X5R",
                "sch_unit_v": "V",
                "sch_unit_a": "A",
                "sch_unit_ms": "ms",
                "sch_unit_kohm": "kOhm",
                "sch_unit_uf": "uF",
                "sch_unit_nf": "nF",
                "sch_unit_w": "W",
                "sch_unit_mm2": "mm²",
                "sch_unit_cm2": "cm²",
            },
            "ru": {
                "window_title": "Калькулятор eFuse ИС — {ic}",
                "ic_frame": " Выбор микросхемы eFuse ",
                "ic_label": "Микросхема:",
                "mode_label": "Режим срабатывания:",
                "input_frame": " Входные параметры ",
                "timers_frame": " Софт-старт и таймеры защиты ",
                "pcb_frame": " Параметры печатной платы (PCB) ",
                "res_frame": " Результаты расчета обвязки ",
                "vin_min": "Мин. рабочее напряжение Vin_min (В):",
                "vin_nom": "Ном. рабочее напряжение Vin_nom (В):",
                "vin_max": "Макс. рабочее напряжение Vin_max (В):",
                "ilim_min": "Мин. ток срабатывания Ilim_min (А):",
                "ilim_nom": "Ном. ток срабатывания Ilim_nom (А):",
                "ilim_max": "Макс. ток срабатывания Ilim_max (А):",
                "tss": "Время софт-старта Tss (мс):",
                "titimer": "Таймер перегрузки T_ITIMER (мс):",
                "tretry": "Задержка авто-повтора T_RETRY (мс):",
                "nretry_label": "Число попыток (NRETRY):",
                "layers_label": "Количество слоев:",
                "copper_label": "Толщина меди:",
                "layers_values": [
                    "1 слой", "2 слоя", "4 слоя", "6 слоев",
                    "8 слоев", "12 слоев", "14 слоев", "16 слоев", "20 слоев"
                ],
                "copper_values": ["0.5 oz (18 мкм)", "1 oz (35 мкм)", "2 oz (70 мкм)", "3 oz (105 мкм)"],
                "nretry_values": ["4 попытки (Open)", "16 попыток", "64 попытки", "256 попыток", "Бесконечно (GND)"],
                "btn_calc": "РАССЧИТАТЬ",
                "btn_clear": "ОЧИСТИТЬ",
                "btn_exit": "ВЫХОД",
                "btn_lang": "ЯЗЫК: EN",
                "btn_theme_to_light": "СВЕТЛАЯ",
                "btn_theme_to_dark": "ТЕМНАЯ",
                "btn_author": "АВТОР",
                "btn_pdf": "ОТЧЕТ PDF",
                "btn_schematic": "СХЕМА (PNG)",
                "btn_specs": "ХАРАКТЕРИСТИКИ ИС",
                "cleared_msg": "Поля результатов и графики очищены.\nНажмите «РАССЧИТАТЬ» для выполнения расчета.",
                "err_input_title": "Ошибка ввода",
                "err_vin_range": "Минимальное напряжение (Vin_min) не может быть больше максимального (Vin_max)!",
                "err_ilim_range": "Минимальный ток срабатывания (Ilim_min) не может быть больше максимального (Ilim_max)!",
                "dielectric": "X7R или X5R (керамический)",
                "sec1": "1. РЕЗИСТОРЫ ТОКА СРАБАТЫВАНИЯ И МОНИТОРИНГА:",
                "sec2": "2. ДЕЛИТЕЛЬ БЛОКИРОВКИ ПРИ ПОНИЖЕНИИ (UVLO):",
                "sec3": "3. КОНДЕНСАТОРЫ ТАЙМЕРОВ И СОФТ-СТАРТА:",
                "sec4": "4. ВХОДНОЙ И ВЫХОДНОЙ КОНДЕНСАТОРЫ (Cin / Cout):",
                "sec5": "5. ТЕПЛОВЫДЕЛЕНИЕ И ПОЛИГОН GND:",
                "fault_mode_line": "   • Режим срабатывания:       {}",
                "res_nom_line": "   • {} (для Ilim_nom):     {:.3f} кОм ({:.1f} Ом, 1%)",
                "res_range_line": "   • Диапазон {} [min..max]: {:.3f} .. {:.3f} кОм",
                "res_fixed_line": "   • Встроенный фикс. порог:   0.20..0.40 А (тип. 0.30 А, без рез.)",
                "res_imon_line": "   • R_IMON (2.0 В при Imax):  {:.3f} кОм (G={:.1f} мкА/А)",
                "res_imon_shared": "   • Монитор IMON (вывод ILIM): V_ILIM = 0.60 В при Ilim_nom",
                "res_startup_ilim": "   • Пусковой R_ILIM (N=1):    {:.3f} кОм ({:.1f} Ом, 1%; R_IREF=40.2 кОм)",
                "uvlo_div_line": "   • R_UV1 (верхн., VIN-UVLO): {:.2f} кОм (1%)",
                "uvlo_bot_line": "   • R_UV2 (нижн., UVLO-GND):  {:.2f} кОм (1%, Vth={:.2f} В)",
                "uvlo_int_line": "   • Не требуется (встроенный UVLO ~{:.2f} В тип.)",
                "cap_ss_line": "   • Софт-старт (C_SS):        {:.2f} нФ (SR={:.2f} В/мс)",
                "cap_dvdt_line": "   • Скорость нараст. (C_DVDT): {:.2f} нФ (SR={:.2f} В/мс)",
                "cap_itimer_line": "   • Таймер перегр. (C_ITIMER): {:.2f} нФ (T={:.1f} мс)",
                "cap_retry_line": "   • Задержка (C_RETRY_DLY):   {:.2f} нФ (T={:.0f} мс)",
                "cap_retry_latch": "   • Вывод RETRY_DLY:          Замкнуть на GND (без авто-повтора)",
                "cap_nretry_line": "   • Счетчик (C_NRETRY):       {:.2f} нФ ({})",
                "cap_nretry_str": "   • Вывод NRETRY:             {}",
                "cap_int_ss_line": "   • Встроенный софт-старт:    ~{:.2f} мс (без внешн. конд.)",
                "cap_int_retry_line": "   • Пауза авто-повтора:       ~{:.0f} мс (внутр. таймер)",
                "cap_retry_rc_line": "   • RC авто-повтор ({}->{}):  R_RETRY={}{:.0f} кОм (к VIN), C_RETRY={}{:.3f} мкФ ({:.0f} нФ)",
                "cap_retry_rc_dis": "   • Резистор разряда:         R_DIS={:.1f} кОм (посл. {} -> {})",
                "cap_retry_rc_delay": "   • Параметры RC-цепи:        tau={:.2f} мс, t_delay~{:.2f} мс (+ {:.1f} мс фильтр)",
                "cap_retry_rc_cc": "   • Вывод {} (режим CC):      Откр. сток, подтяжка {:.0f} кОм к VIN",
                "cin_line": "   • Входной Cin:              >= {:.1f} мкФ, >= {} В ({})",
                "cout_line": "   • Выходной Cout:            >= {:.1f} мкФ, >= {} В ({})",
                "cout_max_line": "   • Макс. Cout (без ложн.):   <= {:.0f} мкФ (t_blank=5 мс при Vin_nom)",
                "inrush_line": "   • Пусковой ток заряда Cout: {:.3f} А (Cout * Vin_nom / Tss)",
                "vdrop_line": "   • Падение напряж. @ 100%:   {:.1f} мВ (Rds_on={:.2f} мОм @ 25°C)",
                "pd_line": "   • Тепловыделение (25/85°C): {:.3f} Вт / {:.3f} Вт",
                "pcb_line": "   • Плата: {}, медь {}",
                "poly_area": "   • Рекомендуемый полигон GND: {:.0f} мм² ({:.2f} см²)",
                "tj_line": "   • Оценка T_j кристалла:     {:.1f} °C (при T_A=25°C)",
                "wiring_note_line": "   • Примечание из даташита:   {}",
                "plot1_title": "{ic}: Ток срабатывания в зависимости от {rname}",
                "plot1_fixed_title": "{ic}: Встроенный фиксированный ток срабатывания (без резистора)",
                "plot1_xlabel": "{rname} (кОм)",
                "plot1_fixed_xlabel": "Рабочее напряжение Vin (В)",
                "plot1_ylabel": "I_lim (А)",
                "plot2_title": "{ic}: Ток срабатывания в зависимости от температуры (-40°C..+125°C)",
                "plot2_xlabel": "Температура (°C)",
                "plot2_ylabel": "I_lim (А)",
                "plot3_title": "{ic}: Тепловыделение при нагрузке 0% - 100% от Ilim_nom",
                "plot3_xlabel": "Нагрузка (%)",
                "plot3_ylabel": "Тепловыделение (Вт)",
                "leg_nom": "Номинал",
                "leg_band": "Допуск Min / Max",
                "leg_op": "Рабочая точка",
                "leg_25c": "T_J = 25 °C",
                "leg_85c": "T_J = 85 °C",
                "author_title": "Информация об авторе",
                "author_body": "VRXFILE-eFuse-IC-calc.py — Калькулятор обвязки микросхем eFuse\nПоддерживаемые ИС: AP22653QW6-7, FPF2101 (obsolete), FPF2123 (obsolete), NPS4053GV-Q100, SIPQ32433BDN-T1E3, SLG59M1707V, TPS2557QDRB, TPS2561AQDRC, TPS259824ONRGE, TPS259850RQPR\n\nАвтор: {author}\nEmail: {emails}\nВерсия: {version}",
                "pdf_dialog_title": "Сохранить отчет PDF",
                "pdf_report_title": "Отчет по расчету eFuse ИС {ic}",
                "pdf_meta_line": "Автор: {author} | Email: {emails} | Версия: {version} | Дата: {date}",
                "pdf_inputs_header": "ВХОДНЫЕ ПАРАМЕТРЫ:",
                "pdf_results_header": "РЕЗУЛЬТАТЫ РАСЧЕТА:",
                "pdf_plots_title": "Графики характеристик {ic}",
                "pdf_specs_title": "{ic} — Таблица технических характеристик",
                "pdf_saved_title": "Отчет PDF сохранен",
                "pdf_saved_msg": "Отчет PDF успешно сохранен в файл:\n{}",
                "pdf_error_title": "Ошибка экспорта PDF",
                "pdf_error_msg": "Не удалось сформировать отчет PDF:\n{}",
                "specs_win_title": "Технические характеристики ИС — {ic}",
                "specs_col_param": "Параметр",
                "specs_col_value": "Значение",
                "specs_col_details": "Примечания / Условия",
                "specs_btn_close": "ЗАКРЫТЬ",
                "schematic_win_title": "Типовая схема подключения — {ic}",
                "schematic_title": "{ic} — Типовая схема подключения eFuse",
                "schematic_btn_save": "СОХРАНИТЬ PNG",
                "schematic_btn_close": "ЗАКРЫТЬ",
                "schematic_dialog_title": "Сохранить схему подключения",
                "schematic_saved_title": "Схема сохранена",
                "schematic_saved_msg": "Картинка со схемой успешно сохранена в файл:\n{}",
                "schematic_error_title": "Ошибка сохранения схемы",
                "schematic_error_msg": "Не удалось сформировать картинку со схемой:\n{}",
                "sch_gnd_note": "Земляной полигон GND",
                "sch_ceramic": "X7R/X5R",
                "sch_unit_v": "В",
                "sch_unit_a": "А",
                "sch_unit_ms": "мс",
                "sch_unit_kohm": "кОм",
                "sch_unit_uf": "мкФ",
                "sch_unit_nf": "нФ",
                "sch_unit_w": "Вт",
                "sch_unit_mm2": "мм²",
                "sch_unit_cm2": "см²",
            },
        }

    def setup_styles(self):
        """Configure ttk widget theme and active dark/light color styling for comboboxes and tables."""
        style = ttk.Style()
        style.theme_use("clam")
        style.configure("TCombobox",
                        fieldbackground=self.entry_bg,
                        background=self.blue_color,
                        foreground=self.fg_color,
                        arrowcolor="#FFFFFF",
                        bordercolor=self.blue_color)
        style.map("TCombobox",
                  fieldbackground=[("readonly", self.entry_bg), ("disabled", self.entry_disabled_bg)],
                  foreground=[("readonly", self.fg_color), ("disabled", self.entry_disabled_fg)],
                  selectbackground=[("readonly", self.blue_color)],
                  selectforeground=[("readonly", "#FFFFFF")])
        style.configure("Specs.Treeview",
                        background=self.tree_bg,
                        fieldbackground=self.tree_bg,
                        foreground=self.tree_fg,
                        rowheight=28,
                        font=("Consolas", 9))
        style.configure("Specs.Treeview.Heading",
                        background=self.blue_color,
                        foreground="#FFFFFF",
                        font=("Segoe UI", 9, "bold"))
        style.map("Specs.Treeview",
                  background=[("selected", "#1E40AF")],
                  foreground=[("selected", "#FFFFFF")])

    def create_variables(self):
        """Initialize Tkinter state variables for IC selection, operating ranges, timers, and PCB parameters."""
        sorted_names = sorted(self.ic_profiles.keys(), key=lambda s: s.upper())
        self.ic_display_list = [
            f"{name}{self.ic_profiles[name]['display_suffix']}" for name in sorted_names
        ]
        self.ic_var = tk.StringVar(value="TPS259824ONRGE")
        self.fault_mode_var = tk.StringVar(value="auto-retry")

        self.vin_min_var = tk.DoubleVar(value=10.8)
        self.vin_nom_var = tk.DoubleVar(value=12.0)
        self.vin_max_var = tk.DoubleVar(value=13.2)

        self.ilim_min_var = tk.DoubleVar(value=9.2)
        self.ilim_nom_var = tk.DoubleVar(value=10.0)
        self.ilim_max_var = tk.DoubleVar(value=10.8)

        self.tss_var = tk.DoubleVar(value=5.0)
        self.titimer_var = tk.DoubleVar(value=5.0)
        self.tretry_var = tk.DoubleVar(value=128.0)
        self.nretry_var = tk.StringVar(value=self.translations[self.lang]["nretry_values"][0])

        self.layers_var = tk.StringVar(value=self.translations[self.lang]["layers_values"][1])
        self.copper_var = tk.StringVar(value=self.translations[self.lang]["copper_values"][2])

    def create_slider_row(self, parent, label_text, var, min_val, max_val, step, row, label_list):
        """Create a synchronized label, numeric entry box, and horizontal slider row inside a grid container."""
        lbl = tk.Label(parent, text=label_text, bg=self.bg_color, fg=self.fg_color,
                       font=("Segoe UI", 8, "bold"), anchor="w")
        lbl.grid(row=row, column=0, columnspan=2, sticky="w", padx=8, pady=(2, 0))
        label_list.append(lbl)

        entry = tk.Entry(parent, bg=self.entry_bg, fg=self.fg_color,
                         disabledbackground=self.entry_disabled_bg, disabledforeground=self.entry_disabled_fg,
                         insertbackground=self.fg_color, font=("Consolas", 9, "bold"),
                         width=8, justify="right", bd=1, relief="solid",
                         highlightbackground=self.blue_color, highlightcolor=self.blue_color, highlightthickness=1)
        entry.grid(row=row + 1, column=0, padx=8, pady=(0, 2), sticky="w")
        entry.insert(0, f"{var.get():.2f}")

        def on_scale_change(val):
            """Update the linked variable and formatted text entry when the slider moves."""
            v = float(val)
            var.set(round(v, 3))
            entry.delete(0, tk.END)
            entry.insert(0, f"{v:.2f}")

        scale = tk.Scale(parent, variable=var, from_=min_val, to=max_val, resolution=step,
                         orient=tk.HORIZONTAL, bg=self.bg_color, fg=self.fg_color,
                         troughcolor=self.entry_bg, activebackground=self.blue_color,
                         highlightthickness=0, bd=0, showvalue=False, length=230,
                         command=on_scale_change)
        scale.grid(row=row + 1, column=1, padx=8, pady=(0, 2), sticky="ew")

        def on_entry_change(event=None):
            """Parse, clamp, and synchronize manual numeric input from the entry field with the slider."""
            try:
                cur_min = float(scale.cget("from"))
                cur_max = float(scale.cget("to"))
                v = float(entry.get().replace(",", "."))
                v = max(cur_min, min(cur_max, v))
                var.set(v)
                scale.set(v)
                entry.delete(0, tk.END)
                entry.insert(0, f"{v:.2f}")
            except ValueError:
                entry.delete(0, tk.END)
                entry.insert(0, f"{var.get():.2f}")

        entry.bind("<Return>", on_entry_change)
        entry.bind("<FocusOut>", on_entry_change)
        return entry, scale

    def create_widgets(self):
        """Build the complete two-column GUI layout: parameter controls, results log, and 3 Matplotlib plots."""
        t = self.translations[self.lang]

        # Left panel: Input parameters, timers, PCB, controls, and results
        left_panel = tk.Frame(self.root, bg=self.bg_color, width=435)
        left_panel.pack(side=tk.LEFT, fill=tk.Y, padx=10, pady=8)
        left_panel.pack_propagate(False)
        self.left_panel = left_panel

        # IC & Mode selection frame
        ic_frame = tk.LabelFrame(left_panel, text=t["ic_frame"], bg=self.bg_color,
                                 fg=self.fg_color, font=("Segoe UI", 9, "bold"),
                                 bd=1, relief="solid", highlightbackground=self.blue_color)
        ic_frame.pack(fill=tk.X, pady=(0, 5))
        self.ic_frame = ic_frame

        self.lbl_ic = tk.Label(ic_frame, text=t["ic_label"], bg=self.bg_color, fg=self.fg_color,
                               font=("Segoe UI", 8, "bold"))
        self.lbl_ic.grid(row=0, column=0, sticky="w", padx=8, pady=3)
        self.cb_ic = ttk.Combobox(ic_frame, textvariable=self.ic_var,
                                  values=self.ic_display_list, state="readonly", width=27)
        self.cb_ic.grid(row=0, column=1, padx=8, pady=3, sticky="e")
        self.cb_ic.bind("<<ComboboxSelected>>", self.on_ic_change)

        self.lbl_mode = tk.Label(ic_frame, text=t["mode_label"], bg=self.bg_color, fg=self.fg_color,
                                 font=("Segoe UI", 8, "bold"))
        self.lbl_mode.grid(row=1, column=0, sticky="w", padx=8, pady=3)
        self.cb_mode = ttk.Combobox(ic_frame, textvariable=self.fault_mode_var,
                                    values=["auto-retry", "constant-current"], state="readonly", width=27)
        self.cb_mode.grid(row=1, column=1, padx=8, pady=3, sticky="e")
        self.cb_mode.bind("<<ComboboxSelected>>", self.on_mode_change)

        # Input parameters frame (Vin min/nom/max, Ilim min/nom/max)
        input_frame = tk.LabelFrame(left_panel, text=t["input_frame"], bg=self.bg_color,
                                    fg=self.fg_color, font=("Segoe UI", 9, "bold"),
                                    bd=1, relief="solid", highlightbackground=self.blue_color)
        input_frame.pack(fill=tk.X, pady=(0, 5))
        self.input_frame = input_frame

        self.entries = []
        self.slider_labels = []
        r = 0
        self.entries.append(self.create_slider_row(input_frame, t["vin_min"], self.vin_min_var, 2.7, 24.0, 0.1, r, self.slider_labels)); r += 2
        self.entries.append(self.create_slider_row(input_frame, t["vin_nom"], self.vin_nom_var, 2.7, 24.0, 0.1, r, self.slider_labels)); r += 2
        self.entries.append(self.create_slider_row(input_frame, t["vin_max"], self.vin_max_var, 2.7, 24.0, 0.1, r, self.slider_labels)); r += 2
        self.entries.append(self.create_slider_row(input_frame, t["ilim_min"], self.ilim_min_var, 2.0, 15.0, 0.05, r, self.slider_labels)); r += 2
        self.entries.append(self.create_slider_row(input_frame, t["ilim_nom"], self.ilim_nom_var, 2.0, 15.0, 0.05, r, self.slider_labels)); r += 2
        self.entries.append(self.create_slider_row(input_frame, t["ilim_max"], self.ilim_max_var, 2.0, 15.0, 0.05, r, self.slider_labels)); r += 2

        # Soft-Start & Timers frame
        timers_frame = tk.LabelFrame(left_panel, text=t["timers_frame"], bg=self.bg_color,
                                     fg=self.fg_color, font=("Segoe UI", 9, "bold"),
                                     bd=1, relief="solid", highlightbackground=self.blue_color)
        timers_frame.pack(fill=tk.X, pady=(0, 5))
        self.timers_frame = timers_frame

        self.timer_entries = []
        self.timer_labels = []
        rt = 0
        self.timer_entries.append(self.create_slider_row(timers_frame, t["tss"], self.tss_var, 0.5, 50.0, 0.1, rt, self.timer_labels)); rt += 2
        self.timer_entries.append(self.create_slider_row(timers_frame, t["titimer"], self.titimer_var, 0.5, 100.0, 0.5, rt, self.timer_labels)); rt += 2
        self.timer_entries.append(self.create_slider_row(timers_frame, t["tretry"], self.tretry_var, 10.0, 2000.0, 10.0, rt, self.timer_labels)); rt += 2

        self.lbl_nretry = tk.Label(timers_frame, text=t["nretry_label"], bg=self.bg_color, fg=self.fg_color,
                                   font=("Segoe UI", 8, "bold"))
        self.lbl_nretry.grid(row=rt, column=0, sticky="w", padx=8, pady=3)
        self.cb_nretry = ttk.Combobox(timers_frame, textvariable=self.nretry_var,
                                      values=t["nretry_values"], state="readonly", width=22)
        self.cb_nretry.grid(row=rt, column=1, padx=8, pady=3, sticky="e")

        # PCB parameters frame
        pcb_frame = tk.LabelFrame(left_panel, text=t["pcb_frame"], bg=self.bg_color,
                                  fg=self.fg_color, font=("Segoe UI", 9, "bold"),
                                  bd=1, relief="solid")
        pcb_frame.pack(fill=tk.X, pady=(0, 5))
        self.pcb_frame = pcb_frame

        self.lbl_layers = tk.Label(pcb_frame, text=t["layers_label"], bg=self.bg_color, fg=self.fg_color,
                                   font=("Segoe UI", 8, "bold"))
        self.lbl_layers.grid(row=0, column=0, sticky="w", padx=8, pady=2)
        self.cb_layers = ttk.Combobox(pcb_frame, textvariable=self.layers_var,
                                      values=t["layers_values"], state="readonly", width=18)
        self.cb_layers.grid(row=0, column=1, padx=8, pady=2, sticky="e")

        self.lbl_copper = tk.Label(pcb_frame, text=t["copper_label"], bg=self.bg_color, fg=self.fg_color,
                                   font=("Segoe UI", 8, "bold"))
        self.lbl_copper.grid(row=1, column=0, sticky="w", padx=8, pady=2)
        self.cb_copper = ttk.Combobox(pcb_frame, textvariable=self.copper_var,
                                      values=t["copper_values"], state="readonly", width=18)
        self.cb_copper.grid(row=1, column=1, padx=8, pady=2, sticky="e")

        # Primary control buttons
        btn_frame = tk.Frame(left_panel, bg=self.bg_color)
        btn_frame.pack(fill=tk.X, pady=(0, 4))
        self.btn_frame = btn_frame

        self.btn_calc = tk.Button(btn_frame, text=t["btn_calc"], bg="#38BDF8", fg="#000000",
                                  activebackground="#0EA5E9", activeforeground="#000000",
                                  font=("Segoe UI", 9, "bold"), bd=0, pady=5, cursor="hand2",
                                  command=self.calculate)
        self.btn_calc.pack(side=tk.LEFT, expand=True, fill=tk.X, padx=(0, 4))

        self.btn_clear = tk.Button(btn_frame, text=t["btn_clear"], bg="#DC2626", fg="#FFFFFF",
                                   activebackground="#B91C1C", activeforeground="#FFFFFF",
                                   font=("Segoe UI", 9, "bold"), bd=0, pady=5, cursor="hand2",
                                   command=self.clear_results)
        self.btn_clear.pack(side=tk.LEFT, expand=True, fill=tk.X, padx=4)

        self.btn_exit = tk.Button(btn_frame, text=t["btn_exit"], bg="#DC2626", fg="#FFFFFF",
                                  activebackground="#B91C1C", activeforeground="#FFFFFF",
                                  font=("Segoe UI", 9, "bold"), bd=0, pady=5, cursor="hand2",
                                  command=self.root.destroy)
        self.btn_exit.pack(side=tk.LEFT, expand=True, fill=tk.X, padx=(4, 0))

        # Secondary control buttons (Language, Theme, Author, PDF)
        btn_frame_extra = tk.Frame(left_panel, bg=self.bg_color)
        btn_frame_extra.pack(fill=tk.X, pady=(0, 4))
        self.btn_frame_extra = btn_frame_extra

        self.btn_lang = tk.Button(btn_frame_extra, text=t["btn_lang"], bg=self.blue_color, fg="#FFFFFF",
                                  activebackground=self.blue_active, activeforeground="#FFFFFF",
                                  font=("Segoe UI", 8, "bold"), bd=0, pady=5, cursor="hand2",
                                  command=self.toggle_language)
        self.btn_lang.pack(side=tk.LEFT, expand=True, fill=tk.X, padx=(0, 3))

        self.btn_theme = tk.Button(btn_frame_extra, text=self.get_theme_button_text(), bg=self.blue_color, fg="#FFFFFF",
                                   activebackground=self.blue_active, activeforeground="#FFFFFF",
                                   font=("Segoe UI", 8, "bold"), bd=0, pady=5, cursor="hand2",
                                   command=self.toggle_theme)
        self.btn_theme.pack(side=tk.LEFT, expand=True, fill=tk.X, padx=3)

        self.btn_author = tk.Button(btn_frame_extra, text=t["btn_author"], bg=self.blue_color, fg="#FFFFFF",
                                    activebackground=self.blue_active, activeforeground="#FFFFFF",
                                    font=("Segoe UI", 8, "bold"), bd=0, pady=5, cursor="hand2",
                                    command=self.show_author_info)
        self.btn_author.pack(side=tk.LEFT, expand=True, fill=tk.X, padx=3)

        self.btn_pdf = tk.Button(btn_frame_extra, text=t["btn_pdf"], bg="#00FF00", fg="#000000",
                                 activebackground="#32CD32", activeforeground="#000000",
                                 font=("Segoe UI", 8, "bold"), bd=0, pady=5, cursor="hand2",
                                 command=self.export_pdf_report)
        self.btn_pdf.pack(side=tk.LEFT, expand=True, fill=tk.X, padx=(3, 0))

        # Schematic & IC Specifications buttons
        btn_frame_schematic = tk.Frame(left_panel, bg=self.bg_color)
        btn_frame_schematic.pack(fill=tk.X, pady=(0, 5))
        self.btn_frame_schematic = btn_frame_schematic

        self.btn_schematic = tk.Button(btn_frame_schematic, text=t["btn_schematic"], bg="#FACC15", fg="#000000",
                                       activebackground="#EAB308", activeforeground="#000000",
                                       font=("Segoe UI", 9, "bold"), bd=0, pady=5, cursor="hand2",
                                       command=self.show_schematic_window)
        self.btn_schematic.pack(side=tk.LEFT, expand=True, fill=tk.X, padx=(0, 4))

        self.btn_specs = tk.Button(btn_frame_schematic, text=t["btn_specs"], bg="#38BDF8", fg="#000000",
                                   activebackground="#0EA5E9", activeforeground="#000000",
                                   font=("Segoe UI", 9, "bold"), bd=0, pady=5, cursor="hand2",
                                   command=self.show_specs_window)
        self.btn_specs.pack(side=tk.LEFT, expand=True, fill=tk.X, padx=(4, 0))

        # Results output text box
        res_frame = tk.LabelFrame(left_panel, text=t["res_frame"], bg=self.bg_color,
                                  fg=self.fg_color, font=("Segoe UI", 9, "bold"), bd=1, relief="solid")
        res_frame.pack(fill=tk.BOTH, expand=True)
        self.res_frame = res_frame

        self.res_text = tk.Text(res_frame, bg=self.entry_bg, fg=self.fg_color,
                                font=("Consolas", 8), bd=0, highlightthickness=0, wrap=tk.WORD)
        self.res_text.pack(fill=tk.BOTH, expand=True, padx=6, pady=4)

        # Right panel: 3 live plots matching active theme
        right_panel = tk.Frame(self.root, bg=self.bg_color)
        right_panel.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True, padx=(0, 10), pady=8)
        self.right_panel = right_panel

        self.fig = Figure(figsize=(8.0, 8.6), dpi=100, facecolor=self.plot_bg)
        self.ax_ilim_r = self.fig.add_subplot(311, facecolor=self.plot_bg)
        self.ax_ilim_t = self.fig.add_subplot(312, facecolor=self.plot_bg)
        self.ax_pd = self.fig.add_subplot(313, facecolor=self.plot_bg)

        self.canvas = FigureCanvasTkAgg(self.fig, master=right_panel)
        self.canvas.get_tk_widget().pack(fill=tk.BOTH, expand=True)

    def get_selected_ic_name(self):
        """Return the base IC part number stripped of any '(obsolete)' display suffix."""
        return self.ic_var.get().split(" (")[0]

    def set_slider_spec(self, entry, scale, var, lo, hi, default_val, resolution, locked):
        """Update a slider/entry pair's bounds, resolution, default value, and enabled/disabled state."""
        entry.config(state=tk.NORMAL)
        scale.config(state=tk.NORMAL)
        scale.config(from_=lo, to=hi, resolution=resolution)
        var.set(default_val)
        scale.set(default_val)
        entry.delete(0, tk.END)
        entry.insert(0, f"{default_val:.2f}")
        if locked:
            entry.config(state=tk.DISABLED)
            scale.config(state=tk.DISABLED)

    def update_timer_widget_states(self, ic_cfg):
        """Enable or disable soft-start, ITIMER, auto-retry, and NRETRY controls based on IC and fault mode."""
        is_auto_retry = (self.fault_mode_var.get() == "auto-retry")
        has_ss_or_dvdt = ic_cfg["has_ss_cap"] or ic_cfg["has_dvdt_cap"]
        has_itimer = ic_cfg["has_itimer_cap"]
        has_retry = (ic_cfg["has_retry_dly_cap"] or ic_cfg.get("has_retry_rc", False)) and is_auto_retry
        has_nretry = ic_cfg["has_nretry_cap"] and is_auto_retry

        # Tss / DVDT
        e_ss, s_ss = self.timer_entries[0]
        e_ss.config(state=tk.NORMAL if has_ss_or_dvdt else tk.DISABLED)
        s_ss.config(state=tk.NORMAL if has_ss_or_dvdt else tk.DISABLED)
        # ITIMER
        e_it, s_it = self.timer_entries[1]
        e_it.config(state=tk.NORMAL if has_itimer else tk.DISABLED)
        s_it.config(state=tk.NORMAL if has_itimer else tk.DISABLED)
        # RETRY_DLY or external RC auto-retry
        e_rt, s_rt = self.timer_entries[2]
        e_rt.config(state=tk.NORMAL if has_retry else tk.DISABLED)
        s_rt.config(state=tk.NORMAL if has_retry else tk.DISABLED)
        # NRETRY
        self.cb_nretry.config(state="readonly" if has_nretry else "disabled")

    def on_ic_change(self, event=None):
        """Handle eFuse IC selection changes by loading datasheet limits, defaults, modes, and recalculating."""
        ic_name = self.get_selected_ic_name()
        ic_cfg = self.ic_profiles[ic_name]
        t = self.translations[self.lang]
        self.root.title(t["window_title"].format(ic=self.ic_var.get()))

        # Fault mode dropdown options
        modes = ic_cfg["fault_modes"]
        self.cb_mode.config(values=modes)
        self.fault_mode_var.set(ic_cfg["def_fault_mode"])
        self.cb_mode.config(state="readonly" if len(modes) > 1 else "disabled")

        # Vin & Ilim sliders
        ilim_step = 0.01 if ic_cfg["ilim_max_lim"] <= 2.5 else (0.05 if ic_cfg["ilim_max_lim"] <= 15.0 else 0.5)
        specs = [
            (0, self.vin_min_var, ic_cfg["vin_min_lim"], ic_cfg["vin_max_lim"], ic_cfg["def_vin_min"], 0.1, False),
            (1, self.vin_nom_var, ic_cfg["vin_min_lim"], ic_cfg["vin_max_lim"], ic_cfg["def_vin_nom"], 0.1, False),
            (2, self.vin_max_var, ic_cfg["vin_min_lim"], ic_cfg["vin_max_lim"], ic_cfg["def_vin_max"], 0.1, False),
            (3, self.ilim_min_var, ic_cfg["ilim_min_lim"], ic_cfg["ilim_max_lim"], ic_cfg["def_ilim_min"], ilim_step, ic_cfg["fixed_ilim"]),
            (4, self.ilim_nom_var, ic_cfg["ilim_min_lim"], ic_cfg["ilim_max_lim"], ic_cfg["def_ilim_nom"], ilim_step, ic_cfg["fixed_ilim"]),
            (5, self.ilim_max_var, ic_cfg["ilim_min_lim"], ic_cfg["ilim_max_lim"], ic_cfg["def_ilim_max"], ilim_step, ic_cfg["fixed_ilim"]),
        ]
        for idx, var, lo, hi, default_val, step, locked in specs:
            e, s = self.entries[idx]
            self.set_slider_spec(e, s, var, lo, hi, default_val, step, locked)

        # Timer sliders
        retry_step = ic_cfg.get("retry_step_ms", 10.0)
        has_retry_ctrl = ic_cfg["has_retry_dly_cap"] or ic_cfg.get("has_retry_rc", False)
        t_specs = [
            (0, self.tss_var, ic_cfg["tss_min_lim"], ic_cfg["tss_max_lim"], ic_cfg["def_tss"], 0.1,
             not (ic_cfg["has_ss_cap"] or ic_cfg["has_dvdt_cap"])),
            (1, self.titimer_var, ic_cfg["itimer_min_lim"], ic_cfg["itimer_max_lim"], ic_cfg["def_itimer"], 0.5,
             not ic_cfg["has_itimer_cap"]),
            (2, self.tretry_var, ic_cfg["retry_min_lim"], ic_cfg["retry_max_lim"], ic_cfg["def_retry"], retry_step,
             not has_retry_ctrl),
        ]
        for idx, var, lo, hi, default_val, step, locked in t_specs:
            e, s = self.timer_entries[idx]
            self.set_slider_spec(e, s, var, lo, hi, default_val, step, locked)

        self.update_timer_widget_states(ic_cfg)
        self.calculate()

    def on_mode_change(self, event=None):
        """Update timer widget availability and recalculate when the fault response mode changes."""
        ic_cfg = self.ic_profiles[self.get_selected_ic_name()]
        self.update_timer_widget_states(ic_cfg)
        self.calculate()

    def toggle_language(self):
        """Switch UI localization between English and Russian while preserving selected dropdown indices."""
        old_lang = self.lang
        new_lang = "ru" if self.lang == "en" else "en"

        old_layers = self.translations[old_lang]["layers_values"]
        old_copper = self.translations[old_lang]["copper_values"]
        old_nretry = self.translations[old_lang]["nretry_values"]
        layer_idx = old_layers.index(self.layers_var.get()) if self.layers_var.get() in old_layers else 1
        copper_idx = old_copper.index(self.copper_var.get()) if self.copper_var.get() in old_copper else 2
        nretry_idx = old_nretry.index(self.nretry_var.get()) if self.nretry_var.get() in old_nretry else 0

        self.lang = new_lang
        t = self.translations[self.lang]

        self.root.title(t["window_title"].format(ic=self.ic_var.get()))
        self.ic_frame.config(text=t["ic_frame"])
        self.lbl_ic.config(text=t["ic_label"])
        self.lbl_mode.config(text=t["mode_label"])
        self.input_frame.config(text=t["input_frame"])
        self.timers_frame.config(text=t["timers_frame"])
        self.pcb_frame.config(text=t["pcb_frame"])
        self.res_frame.config(text=t["res_frame"])

        for lbl, key in zip(self.slider_labels, ["vin_min", "vin_nom", "vin_max", "ilim_min", "ilim_nom", "ilim_max"]):
            lbl.config(text=t[key])
        for lbl, key in zip(self.timer_labels, ["tss", "titimer", "tretry"]):
            lbl.config(text=t[key])

        self.lbl_nretry.config(text=t["nretry_label"])
        self.cb_nretry.config(values=t["nretry_values"])
        self.nretry_var.set(t["nretry_values"][nretry_idx])

        self.lbl_layers.config(text=t["layers_label"])
        self.lbl_copper.config(text=t["copper_label"])
        self.cb_layers.config(values=t["layers_values"])
        self.cb_copper.config(values=t["copper_values"])
        self.layers_var.set(t["layers_values"][layer_idx])
        self.copper_var.set(t["copper_values"][copper_idx])

        self.btn_calc.config(text=t["btn_calc"])
        self.btn_clear.config(text=t["btn_clear"])
        self.btn_exit.config(text=t["btn_exit"])
        self.btn_lang.config(text=t["btn_lang"])
        self.btn_theme.config(text=self.get_theme_button_text())
        self.btn_author.config(text=t["btn_author"])
        self.btn_pdf.config(text=t["btn_pdf"])
        self.btn_schematic.config(text=t["btn_schematic"])
        self.btn_specs.config(text=t["btn_specs"])

        if self.is_cleared:
            self.clear_results()
        else:
            self.calculate()

    def get_theme_button_text(self):
        """Return the localized theme toggle button label indicating the target theme mode."""
        t = self.translations[self.lang]
        return t["btn_theme_to_light"] if self.theme == "dark" else t["btn_theme_to_dark"]

    def apply_theme(self):
        """Apply the active dark or light theme palette across all Tkinter widgets, styles, and live plots."""
        self._load_theme_colors(self.theme)
        self.setup_styles()

        self.root.configure(bg=self.bg_color)
        for frame in (
            self.left_panel,
            self.right_panel,
            self.btn_frame,
            self.btn_frame_extra,
            self.btn_frame_schematic,
        ):
            frame.configure(bg=self.bg_color)

        for lframe in (self.ic_frame, self.input_frame, self.timers_frame, self.pcb_frame, self.res_frame):
            lframe.configure(bg=self.bg_color, fg=self.fg_color)

        for lbl in (
            [self.lbl_ic, self.lbl_mode, self.lbl_nretry, self.lbl_layers, self.lbl_copper]
            + self.slider_labels
            + self.timer_labels
        ):
            lbl.configure(bg=self.bg_color, fg=self.fg_color)

        for entry, scale in self.entries + self.timer_entries:
            entry.configure(
                bg=self.entry_bg,
                fg=self.fg_color,
                disabledbackground=self.entry_disabled_bg,
                disabledforeground=self.entry_disabled_fg,
                insertbackground=self.fg_color,
            )
            scale.configure(
                bg=self.bg_color,
                fg=self.fg_color,
                troughcolor=self.entry_bg,
                activebackground=self.blue_color,
            )

        self.res_text.configure(bg=self.entry_bg, fg=self.fg_color)
        self.btn_theme.configure(text=self.get_theme_button_text())

        self.fig.set_facecolor(self.plot_bg)
        if self.is_cleared or self.last_plot_data is None:
            self.clear_results()
        else:
            ic_name = self.get_selected_ic_name()
            ic_cfg = self.ic_profiles[ic_name]
            t = self.translations[self.lang]
            self.render_plots(self.ax_ilim_r, self.ax_ilim_t, self.ax_pd, ic_name, ic_cfg, t)
            self.fig.tight_layout(pad=2.0)
            self.canvas.draw()

    def toggle_theme(self):
        """Toggle the desktop application UI between dark and light themes."""
        self.theme = "light" if self.theme == "dark" else "dark"
        self.apply_theme()

    def show_author_info(self):
        """Display an informational dialog showing supported eFuse ICs, author details, and version."""
        t = self.translations[self.lang]
        messagebox.showinfo(
            t["author_title"],
            t["author_body"].format(
                author=self.author_name,
                emails=self.author_emails,
                version=self.app_version
            )
        )

    def calc_resistor_from_ilim(self, ic_cfg, ilim_a):
        """Calculate the programming resistor value (kOhm) required for a target trip current (A)."""
        formula = ic_cfg["res_formula"]
        ilim_a = max(0.05, ilim_a)
        if formula == "ap22653":
            r_kohm = (30.321 / ilim_a) ** (1.0 / 1.055)
        elif formula == "fpf2123":
            r_kohm = 0.460 / ilim_a
        elif formula == "nps4053":
            # Datasheet Sec. 12.3.9: I_ILIM(mA) = 23600 / R_ILIM(kOhm)
            r_kohm = 23.600 / ilim_a
        elif formula == "sipq32433":
            # Datasheet p. 15: I_LIM = (V_OCP / R_SET) * 10300, V_OCP = 0.6 V => 6.180 / R_SET(kOhm)
            r_kohm = 6.180 / ilim_a
        elif formula == "slg59m1707v":
            r_kohm = 80.0 / ilim_a
        elif formula == "tps2557":
            # Datasheet Eq. 1: I_OS(nom) = 113.849 / R^1.0049
            r_kohm = (113.849 / ilim_a) ** (1.0 / 1.0049)
        elif formula == "tps2561a":
            # Datasheet Eq. 1 (TPS2561A-Q1): I_OS(nom) = 53.098 / R^0.989
            r_kohm = (53.098 / ilim_a) ** (1.0 / 0.989)
        elif formula == "tps25982":
            r_kohm = 1.460 / max(0.10, ilim_a - 0.11)
        elif formula == "tps25985":
            # Datasheet Eq. 7 / 31: G_IMON = 18.19 uA/A, V_IREF = 1.0 V (R_IREF = 40.2 kOhm)
            r_kohm = 54.97526 / ilim_a
        else:
            return 0.0
        return max(ic_cfg["r_min_kohm"], min(ic_cfg["r_max_kohm"], r_kohm))

    def calc_ilim_from_resistor(self, ic_cfg, r_kohm):
        """Evaluate min, nominal, and max trip currents (A) for a given programming resistor (kOhm)."""
        formula = ic_cfg["res_formula"]
        r_kohm = max(1e-4, r_kohm)
        if formula == "ap22653":
            i_nom = 30.321 / (r_kohm ** 1.055)
            i_min = 28.955 / (r_kohm ** 1.075)
            i_max = 31.033 / (r_kohm ** 1.031)
            return i_min, i_nom, i_max
        elif formula == "fpf2123":
            i_nom = 0.460 / r_kohm
        elif formula == "nps4053":
            i_nom = 23.600 / r_kohm
        elif formula == "sipq32433":
            i_nom = 6.180 / r_kohm
        elif formula == "slg59m1707v":
            i_nom = 80.0 / r_kohm
        elif formula == "tps2557":
            i_min = 125.477 / (r_kohm ** 1.058)
            i_nom = 113.849 / (r_kohm ** 1.0049)
            i_max = 101.810 / (r_kohm ** 0.9538)
            return i_min, i_nom, i_max
        elif formula == "tps2561a":
            i_min = max(0.05, 50.576 / (r_kohm ** 0.987) - 0.064)
            i_nom = 53.098 / (r_kohm ** 0.989)
            i_max = max(i_nom, 49.497 / (r_kohm ** 0.933) - 0.037)
            return i_min, i_nom, i_max
        elif formula == "tps25982":
            i_nom = (1.460 / r_kohm) + 0.11
        elif formula == "tps25985":
            i_nom = 54.97526 / r_kohm
        else:
            return 0.20, 0.30, 0.40
        tol = ic_cfg["ilim_tol"]
        return i_nom * (1.0 - tol), i_nom, i_nom * (1.0 + tol)

    def clear_results(self):
        """Clear cached calculation results, reset the output text box, and blank all three plots."""
        t = self.translations[self.lang]
        self.is_cleared = True
        self.last_output_lines = []
        self.last_plot_data = None
        self.last_schematic_data = None

        self.res_text.config(state=tk.NORMAL)
        self.res_text.delete(1.0, tk.END)
        self.res_text.insert(tk.END, t["cleared_msg"])
        self.res_text.config(state=tk.DISABLED)

        self.fig.set_facecolor(self.plot_bg)
        for ax in (self.ax_ilim_r, self.ax_ilim_t, self.ax_pd):
            ax.clear()
            ax.set_facecolor(self.plot_bg)
            ax.tick_params(colors=self.plot_fg)
            for spine in ax.spines.values():
                spine.set_color(self.plot_grid)
            ax.grid(True, linestyle="--", alpha=0.5, color=self.plot_grid)
        self.fig.tight_layout(pad=2.0)
        self.canvas.draw()

    def calculate(self):
        """Validate inputs, compute all external eFuse components and thermal metrics, and update UI/plots."""
        t = self.translations[self.lang]
        ic_name = self.get_selected_ic_name()
        ic_cfg = self.ic_profiles[ic_name]
        fault_mode = self.fault_mode_var.get()

        vin_min = self.vin_min_var.get()
        vin_nom = self.vin_nom_var.get()
        vin_max = self.vin_max_var.get()

        ilim_min = ic_cfg["def_ilim_min"] if ic_cfg["fixed_ilim"] else self.ilim_min_var.get()
        ilim_nom = ic_cfg["def_ilim_nom"] if ic_cfg["fixed_ilim"] else self.ilim_nom_var.get()
        ilim_max = ic_cfg["def_ilim_max"] if ic_cfg["fixed_ilim"] else self.ilim_max_var.get()

        if vin_min > vin_max:
            messagebox.showwarning(t["err_input_title"], t["err_vin_range"])
            return
        if not (vin_min <= vin_nom <= vin_max):
            vin_nom = max(vin_min, min(vin_nom, vin_max))
            self.vin_nom_var.set(vin_nom)

        if ilim_min > ilim_max:
            messagebox.showwarning(t["err_input_title"], t["err_ilim_range"])
            return
        if not (ilim_min <= ilim_nom <= ilim_max):
            ilim_nom = max(ilim_min, min(ilim_nom, ilim_max))
            self.ilim_nom_var.set(ilim_nom)

        tss_ms = self.tss_var.get() if (ic_cfg["has_ss_cap"] or ic_cfg["has_dvdt_cap"]) else ic_cfg["def_tss"]
        titimer_ms = self.titimer_var.get() if ic_cfg["has_itimer_cap"] else ic_cfg["def_itimer"]
        has_retry_rc = ic_cfg.get("has_retry_rc", False)
        tretry_ms = self.tretry_var.get() if ((ic_cfg["has_retry_dly_cap"] or has_retry_rc) and fault_mode == "auto-retry") else ic_cfg["def_retry"]

        # 1. Current limit & monitor resistors
        r_nom_kohm = 0.0
        r_for_min_kohm = 0.0
        r_for_max_kohm = 0.0
        r_imon_kohm = 0.0
        r_startup_ilim_kohm = 0.0

        if not ic_cfg["fixed_ilim"]:
            r_nom_kohm = self.calc_resistor_from_ilim(ic_cfg, ilim_nom)
            r_for_min_kohm = self.calc_resistor_from_ilim(ic_cfg, ilim_min)
            r_for_max_kohm = self.calc_resistor_from_ilim(ic_cfg, ilim_max)

        if ic_cfg.get("imon_is_primary", False):
            # TPS259850RQPR: R_IMON sets steady-state I_OCP, R_ILIM sets startup active limit
            r_imon_kohm = r_nom_kohm
            r_startup_ilim_kohm = (1.1 / 3.0) * r_imon_kohm
        elif ic_cfg["has_imon"] and not ic_cfg.get("imon_shared_with_ilim", False):
            # TPS259824ONRGE / SLG59M1707V: separate IMON resistor sized for 2.0 V ADC full scale at Ilim_max
            g_imon = ic_cfg["g_imon_ua_per_a"] * 1e-6
            r_imon_kohm = (2.0 / max(1e-6, ilim_max * g_imon)) / 1000.0

        # 2. UVLO divider calculation
        r_uv1_kohm = 0.0
        r_uv2_kohm = ic_cfg["uvlo_r_bot_kohm"]
        if ic_cfg["has_uvlo"] and r_uv2_kohm > 0.0:
            r_uv1_kohm = max(0.0, r_uv2_kohm * ((vin_min / ic_cfg["v_uvlo_th"]) - 1.0))

        # 3. Timing & slew-rate capacitors
        slew_rate_v_ms = vin_nom / max(0.01, tss_ms)
        c_ss_nf = 0.0
        c_dvdt_nf = 0.0
        c_itimer_nf = 0.0
        c_retry_dly_nf = 0.0
        c_retry_rc_uf = 0.0
        t_retry_delay_ms = 0.0
        c_nretry_nf = 0.0
        nretry_text = self.nretry_var.get()
        nretry_idx = self.translations[self.lang]["nretry_values"].index(nretry_text) if nretry_text in self.translations[self.lang]["nretry_values"] else 0

        if ic_cfg["has_ss_cap"]:
            # SIPQ32433BDN-T1E3 (p. 14): SR(V/ms) = (I_SS / C_SS) * 9 = 45 / C_SS(nF)
            c_ss_nf = 45.0 / max(0.01, slew_rate_v_ms)
            tretry_ms = 32.0 * tss_ms
        if ic_cfg["has_dvdt_cap"]:
            c_dvdt_nf = ic_cfg["dvdt_i_ua"] / max(0.01, slew_rate_v_ms)
        if ic_cfg["has_itimer_cap"]:
            c_itimer_nf = titimer_ms * ic_cfg["itimer_nf_per_ms"]
        if ic_cfg["has_retry_dly_cap"] and fault_mode == "auto-retry":
            # TPS259824ONRGE (Eq. 10 / 27): t_RETRY_DLY(us) = 46.83 * (C_RETRY_DLY(pF) + 4)
            c_retry_dly_nf = max(0.0, (tretry_ms / ic_cfg["retry_ms_per_nf"]) - 0.004)
        if has_retry_rc and fault_mode == "auto-retry":
            # External RC auto-retry (NPS4053 Fig.24, TPS2557 Fig.8-1, TPS2561A Fig.14):
            # tau = R_RETRY * C_RETRY => C_RETRY(uF) = tretry_ms / R_RETRY(kOhm)
            r_rc_kohm = ic_cfg["retry_r_kohm"]
            v_ih = ic_cfg["retry_v_ih"]
            c_retry_rc_uf = tretry_ms / max(0.1, r_rc_kohm)
            t_retry_delay_ms = tretry_ms * math.log(max(1.05, vin_nom / max(0.1, vin_nom - v_ih)))
        if ic_cfg["has_nretry_cap"] and fault_mode == "auto-retry":
            n_map = {0: 4, 1: 16, 2: 64, 3: 256, 4: -1}
            n_val = n_map.get(nretry_idx, 4)
            if n_val > 4:
                c_nretry_nf = (n_val / 4.0) * (c_retry_dly_nf + 0.004)

        # 4. Input & output capacitors
        std_voltages = [6.3, 10, 16, 25, 35, 50, 63, 100]
        cin_uf = max(ic_cfg["cin_min_floor"], 0.47 * ilim_nom)
        cout_uf = max(ic_cfg["cout_min_floor"], 1.0 * ilim_nom)
        cin_v_rating = next((v for v in std_voltages if v >= vin_max * 1.25), 100)
        cout_v_rating = next((v for v in std_voltages if v >= vin_max * 1.25), 100)
        i_inrush_a = (cout_uf * 1e-6) * (vin_nom / max(1e-5, tss_ms * 1e-3))
        cout_max_uf = 0.0
        if ic_cfg.get("has_cout_max_check", False):
            i_ref_cout = ilim_max if ic_cfg.get("cout_max_mode") == "max" else ilim_min
            cout_max_uf = (i_ref_cout * 5000.0) / max(0.5, vin_nom)

        # 5. Power dissipation & thermal calculation
        rds_25 = ic_cfg["rds_on"]
        rds_85 = rds_25 * (1.0 + ic_cfg["rds_tc"] * (85.0 - 25.0))
        ch_mult = ic_cfg.get("channels", 1)
        v_drop_mv = ilim_nom * rds_25 * 1000.0
        pd_25_w = ch_mult * (ilim_nom ** 2) * rds_25 + vin_nom * ic_cfg["i_q"]
        pd_85_w = ch_mult * (ilim_nom ** 2) * rds_85 + vin_nom * ic_cfg["i_q"]

        layers_factor = {
            "1 layer": 1.35, "2 layers": 1.0, "4 layers": 0.72, "6 layers": 0.60,
            "8 layers": 0.54, "12 layers": 0.48, "14 layers": 0.46, "16 layers": 0.44, "20 layers": 0.41,
            "1 слой": 1.35, "2 слоя": 1.0, "4 слоя": 0.72, "6 слоев": 0.60,
            "8 слоев": 0.54, "12 слоев": 0.48, "14 слоев": 0.46, "16 слоев": 0.44, "20 слоев": 0.41
        }[self.layers_var.get()]
        copper_factor = {
            "0.5 oz (18 um)": 1.30, "1 oz (35 um)": 1.0, "2 oz (70 um)": 0.78, "3 oz (105 um)": 0.65,
            "0.5 oz (18 мкм)": 1.30, "1 oz (35 мкм)": 1.0, "2 oz (70 мкм)": 0.78, "3 oz (105 мкм)": 0.65
        }[self.copper_var.get()]

        base_area_mm2 = ic_cfg["base_area_ref"] * (pd_85_w / ic_cfg["pd_ref"]) * layers_factor * copper_factor
        polygon_area_mm2 = max(100.0, base_area_mm2)
        polygon_area_cm2 = polygon_area_mm2 / 100.0
        r_theta_eff = ic_cfg["r_theta_base"] * layers_factor * copper_factor
        tj_est = 25.0 + pd_25_w * r_theta_eff

        # Compose text results
        output_lines = [t["sec1"], t["fault_mode_line"].format(fault_mode)]
        if ic_cfg["fixed_ilim"]:
            output_lines.append(t["res_fixed_line"])
        else:
            r_lo = min(r_for_min_kohm, r_for_max_kohm)
            r_hi = max(r_for_min_kohm, r_for_max_kohm)
            output_lines.append(t["res_nom_line"].format(ic_cfg["res_name"], r_nom_kohm, r_nom_kohm * 1000.0))
            output_lines.append(t["res_range_line"].format(ic_cfg["res_name"], r_lo, r_hi))
            if ic_cfg.get("imon_is_primary", False):
                output_lines.append(t["res_startup_ilim"].format(r_startup_ilim_kohm, r_startup_ilim_kohm * 1000.0))
            elif ic_cfg["has_imon"] and ic_cfg.get("imon_shared_with_ilim", False):
                output_lines.append(t["res_imon_shared"])
            elif ic_cfg["has_imon"]:
                output_lines.append(t["res_imon_line"].format(r_imon_kohm, ic_cfg["g_imon_ua_per_a"]))

        output_lines.extend(["", t["sec2"]])
        if ic_cfg["has_uvlo"]:
            output_lines.append(t["uvlo_div_line"].format(r_uv1_kohm))
            output_lines.append(t["uvlo_bot_line"].format(r_uv2_kohm, ic_cfg["v_uvlo_th"]))
        else:
            output_lines.append(t["uvlo_int_line"].format(ic_cfg["v_uvlo_th"]))

        output_lines.extend(["", t["sec3"]])
        if ic_cfg["has_ss_cap"]:
            output_lines.append(t["cap_ss_line"].format(c_ss_nf, slew_rate_v_ms))
            if fault_mode == "auto-retry":
                output_lines.append(t["cap_int_retry_line"].format(tretry_ms))
        elif ic_cfg["has_dvdt_cap"]:
            output_lines.append(t["cap_dvdt_line"].format(c_dvdt_nf, slew_rate_v_ms))
        else:
            output_lines.append(t["cap_int_ss_line"].format(tss_ms))
            if fault_mode == "auto-retry" and not has_retry_rc and ic_cfg["def_retry"] > 0.0:
                output_lines.append(t["cap_int_retry_line"].format(ic_cfg["def_retry"]))

        if has_retry_rc:
            if fault_mode == "auto-retry":
                ch_pref = "2x " if ic_cfg.get("channels", 1) == 2 else ""
                output_lines.append(t["cap_retry_rc_line"].format(
                    ic_cfg["retry_pin_flt"], ic_cfg["retry_pin_en"],
                    ch_pref, ic_cfg["retry_r_kohm"], ch_pref, c_retry_rc_uf, c_retry_rc_uf * 1000.0
                ))
                if ic_cfg.get("retry_dis_kohm", 0.0) > 0.0:
                    output_lines.append(t["cap_retry_rc_dis"].format(
                        ic_cfg["retry_dis_kohm"], ic_cfg["retry_pin_flt"], ic_cfg["retry_pin_en"]
                    ))
                output_lines.append(t["cap_retry_rc_delay"].format(
                    tretry_ms, t_retry_delay_ms, ic_cfg["retry_degl_ms"]
                ))
            else:
                output_lines.append(t["cap_retry_rc_cc"].format(
                    ic_cfg["retry_pin_flt"], ic_cfg.get("fault_pullup_kohm", 100.0)
                ))

        if ic_cfg["has_itimer_cap"]:
            output_lines.append(t["cap_itimer_line"].format(c_itimer_nf, titimer_ms))
        if ic_cfg["has_retry_dly_cap"]:
            if fault_mode == "auto-retry":
                output_lines.append(t["cap_retry_line"].format(c_retry_dly_nf, tretry_ms))
            else:
                output_lines.append(t["cap_retry_latch"])
        if ic_cfg["has_nretry_cap"] and fault_mode == "auto-retry":
            if c_nretry_nf > 0.0:
                output_lines.append(t["cap_nretry_line"].format(c_nretry_nf, nretry_text))
            else:
                output_lines.append(t["cap_nretry_str"].format(nretry_text))

        output_lines.extend([
            "",
            t["sec4"],
            t["cin_line"].format(cin_uf, cin_v_rating, t["dielectric"]),
            t["cout_line"].format(cout_uf, cout_v_rating, t["dielectric"]),
        ])
        if cout_max_uf > 0.0:
            output_lines.append(t["cout_max_line"].format(cout_max_uf))
        output_lines.extend([
            t["inrush_line"].format(i_inrush_a),
            "",
            t["sec5"],
            t["vdrop_line"].format(v_drop_mv, rds_25 * 1000.0),
            t["pd_line"].format(pd_25_w, pd_85_w),
            t["pcb_line"].format(self.layers_var.get(), self.copper_var.get()),
            t["poly_area"].format(polygon_area_mm2, polygon_area_cm2),
            t["tj_line"].format(tj_est),
        ])
        wiring_note = ic_cfg.get("wiring_note_ru" if self.lang == "ru" else "wiring_note_en", "")
        if wiring_note:
            output_lines.append(t["wiring_note_line"].format(wiring_note))

        self.res_text.config(state=tk.NORMAL)
        self.res_text.delete(1.0, tk.END)
        self.res_text.insert(tk.END, "\n".join(output_lines))
        self.res_text.config(state=tk.DISABLED)

        # Build datasets for all 3 plots
        # Plot 1: Trip current vs Resistor (or vs Vin for fixed-limit FPF2101)
        if ic_cfg["fixed_ilim"]:
            p1_x = np.linspace(ic_cfg["vin_min_lim"], ic_cfg["vin_max_lim"], 80)
            p1_min = np.full_like(p1_x, 0.20)
            p1_nom = 0.30 * (1.0 + 0.015 * (p1_x - 3.3))
            p1_max = np.full_like(p1_x, 0.40)
            op_x, op_y = vin_nom, ilim_nom
        else:
            p1_x = np.linspace(ic_cfg["r_min_kohm"], ic_cfg["r_max_kohm"], 120)
            p1_min, p1_nom, p1_max = [], [], []
            for rx in p1_x:
                imn, inm, imx = self.calc_ilim_from_resistor(ic_cfg, rx)
                p1_min.append(imn)
                p1_nom.append(inm)
                p1_max.append(imx)
            p1_min = np.array(p1_min)
            p1_nom = np.array(p1_nom)
            p1_max = np.array(p1_max)
            op_x, op_y = r_nom_kohm, ilim_nom

        # Plot 2: Trip current vs Junction Temperature (-40 C to +125 C)
        temp_c = np.linspace(-40.0, 125.0, 100)
        drift = 1.0 + ic_cfg["ilim_tc"] * (temp_c - 25.0)
        p2_nom = ilim_nom * drift
        p2_min = ilim_min * drift
        p2_max = ilim_max * drift

        # Plot 3: IC power dissipation vs Load (0% to 100% of Ilim_nom)
        load_pct = np.linspace(0.0, 100.0, 101)
        i_load_arr = (load_pct / 100.0) * ilim_nom
        pd_25_arr = ch_mult * (i_load_arr ** 2) * rds_25 + vin_nom * ic_cfg["i_q"]
        pd_85_arr = ch_mult * (i_load_arr ** 2) * rds_85 + vin_nom * ic_cfg["i_q"]

        self.is_cleared = False
        self.last_output_lines = output_lines
        self.last_plot_data = (
            p1_x, p1_min, p1_nom, p1_max, op_x, op_y,
            temp_c, p2_min, p2_nom, p2_max,
            load_pct, pd_25_arr, pd_85_arr
        )
        self.last_schematic_data = {
            "ic_name": ic_name,
            "ic_label_full": self.ic_var.get(),
            "ic_cfg": ic_cfg,
            "fault_mode": fault_mode,
            "vin_min": vin_min,
            "vin_nom": vin_nom,
            "vin_max": vin_max,
            "ilim_min": ilim_min,
            "ilim_nom": ilim_nom,
            "ilim_max": ilim_max,
            "tss_ms": tss_ms,
            "titimer_ms": titimer_ms,
            "tretry_ms": tretry_ms,
            "nretry_text": nretry_text,
            "r_nom_kohm": r_nom_kohm,
            "r_imon_kohm": r_imon_kohm,
            "r_startup_ilim_kohm": r_startup_ilim_kohm,
            "r_uv1_kohm": r_uv1_kohm,
            "r_uv2_kohm": r_uv2_kohm,
            "c_ss_nf": c_ss_nf,
            "c_dvdt_nf": c_dvdt_nf,
            "c_itimer_nf": c_itimer_nf,
            "c_retry_dly_nf": c_retry_dly_nf,
            "c_retry_rc_uf": c_retry_rc_uf,
            "t_retry_delay_ms": t_retry_delay_ms,
            "c_nretry_nf": c_nretry_nf,
            "cin_uf": cin_uf,
            "cin_v_rating": cin_v_rating,
            "cout_uf": cout_uf,
            "cout_v_rating": cout_v_rating,
            "cout_max_uf": cout_max_uf,
            "pd_25_w": pd_25_w,
            "pd_85_w": pd_85_w,
            "polygon_area_mm2": polygon_area_mm2,
            "polygon_area_cm2": polygon_area_cm2,
            "tj_est": tj_est,
            "layers_text": self.layers_var.get(),
            "copper_text": self.copper_var.get(),
        }

        self.render_plots(self.ax_ilim_r, self.ax_ilim_t, self.ax_pd, ic_name, ic_cfg, t)
        self.fig.tight_layout(pad=2.0)
        self.canvas.draw()

    def render_plots(self, ax1, ax2, ax3, ic_name, ic_cfg, t, force_light=False):
        """Plot Ilim vs. resistor, Ilim vs. junction temperature, and power dissipation vs. load on given axes."""
        (p1_x, p1_min, p1_nom, p1_max, op_x, op_y,
         temp_c, p2_min, p2_nom, p2_max,
         load_pct, pd_25_arr, pd_85_arr) = self.last_plot_data

        use_dark = (self.theme == "dark") and not force_light
        bg = self.plot_bg if use_dark else "#FFFFFF"
        fg = self.plot_fg if use_dark else "#000000"
        grid_c = self.plot_grid if use_dark else "#AAAAAA"
        leg_bg = self.plot_legend_bg if use_dark else "#FFFFFF"
        line_blue = "#60A5FA" if use_dark else self.blue_color
        band_blue = "#3B82F6" if use_dark else "#93C5FD"
        line_green = "#34D399" if use_dark else "#16A34A"
        band_green = "#10B981" if use_dark else "#86EFAC"
        line_p25 = "#60A5FA" if use_dark else "#2563EB"
        line_p85 = "#F87171" if use_dark else "#DC2626"

        def style_axes(ax, loc):
            """Apply consistent dark/light spine, tick, grid, and legend styling to a Matplotlib axis."""
            ax.set_facecolor(bg)
            ax.tick_params(colors=fg, labelsize=8)
            for spine in ax.spines.values():
                spine.set_color(grid_c)
            ax.grid(True, linestyle="--", alpha=0.55, color=grid_c)
            leg = ax.legend(fontsize=7.5, loc=loc, facecolor=leg_bg, edgecolor=grid_c)
            if leg is not None:
                for text in leg.get_texts():
                    text.set_color(fg)

        # Plot 1: Trip current vs R (ILIM/IMON/ISET/RSET)
        ax1.clear()
        ax1.fill_between(p1_x, p1_min, p1_max, color=band_blue, alpha=0.35 if use_dark else 0.45, label=t["leg_band"])
        ax1.plot(p1_x, p1_nom, color=line_blue, linewidth=2.2, label=t["leg_nom"])
        ax1.scatter([op_x], [op_y], color="#DC2626", s=45, zorder=5, label=t["leg_op"])
        if ic_cfg["fixed_ilim"]:
            ax1.set_title(t["plot1_fixed_title"].format(ic=ic_name), fontsize=9.5, fontweight="bold", color=fg)
            ax1.set_xlabel(t["plot1_fixed_xlabel"], fontsize=8.5, color=fg)
        else:
            ax1.set_title(t["plot1_title"].format(ic=ic_name, rname=ic_cfg["res_name"]), fontsize=9.5, fontweight="bold", color=fg)
            ax1.set_xlabel(t["plot1_xlabel"].format(rname=ic_cfg["res_name"]), fontsize=8.5, color=fg)
        ax1.set_ylabel(t["plot1_ylabel"], fontsize=8.5, color=fg)
        style_axes(ax1, "upper right")

        # Plot 2: Trip current vs Temperature
        ax2.clear()
        ax2.fill_between(temp_c, p2_min, p2_max, color=band_green, alpha=0.30 if use_dark else 0.45, label=t["leg_band"])
        ax2.plot(temp_c, p2_nom, color=line_green, linewidth=2.2, label=t["leg_nom"])
        ax2.axvline(25.0, color="#94A3B8" if use_dark else "#64748B", linestyle=":", linewidth=1.2)
        ax2.set_title(t["plot2_title"].format(ic=ic_name), fontsize=9.5, fontweight="bold", color=fg)
        ax2.set_xlabel(t["plot2_xlabel"], fontsize=8.5, color=fg)
        ax2.set_ylabel(t["plot2_ylabel"], fontsize=8.5, color=fg)
        ax2.set_xlim(-40, 125)
        style_axes(ax2, "upper right")

        # Plot 3: IC Power dissipation vs Load (0% - 100%)
        ax3.clear()
        ax3.plot(load_pct, pd_25_arr, color=line_p25, linewidth=2.0, label=t["leg_25c"])
        ax3.plot(load_pct, pd_85_arr, color=line_p85, linewidth=2.2, linestyle="--", label=t["leg_85c"])
        ax3.set_title(t["plot3_title"].format(ic=ic_name), fontsize=9.5, fontweight="bold", color=fg)
        ax3.set_xlabel(t["plot3_xlabel"], fontsize=8.5, color=fg)
        ax3.set_ylabel(t["plot3_ylabel"], fontsize=8.5, color=fg)
        ax3.set_xlim(0, 100)
        style_axes(ax3, "upper left")

    def build_ic_spec_rows(self, ic_name, ic_cfg, t):
        """Return structured (parameter, value, notes) tuples of datasheet technical specifications for an eFuse IC."""
        is_ru = (self.lang == "ru")
        uv = t["sch_unit_v"]
        ua = t["sch_unit_a"]
        ukohm = t["sch_unit_kohm"]
        uuf = t["sch_unit_uf"]
        ums = t["sch_unit_ms"]
        umohm = "мОм" if is_ru else "mOhm"
        uua = "мкА" if is_ru else "uA"

        status_val = ("Устаревшая (Obsolete)" if is_ru else "Obsolete") if ic_cfg["obsolete"] else ("Актуальная (Active)" if is_ru else "Active")
        manufacturer = ic_cfg.get("manufacturer", "—")
        channels = ic_cfg.get("channels", 1)

        if ic_cfg["fixed_ilim"]:
            res_val = "Встроенный фикс. (без резистора)" if is_ru else "Internal fixed (no resistor)"
            res_det = "Фиксированный порог 0.20–0.40 А (тип. 0.30 А)" if is_ru else "Fixed 0.20–0.40 A threshold (0.30 A typ)"
        else:
            res_val = f"{ic_cfg['res_name']} ({ic_cfg['r_min_kohm']}–{ic_cfg['r_max_kohm']} {ukohm})"
            res_det = (
                f"Вывод {ic_cfg['res_pin']}, точность ±{ic_cfg['ilim_tol'] * 100:.0f}%"
                if is_ru else
                f"Pin {ic_cfg['res_pin']}, typical accuracy ±{ic_cfg['ilim_tol'] * 100:.0f}%"
            )

        if ic_cfg.get("imon_is_primary", False):
            imon_val = f"Да ({ic_cfg['g_imon_ua_per_a']} {uua}/{ua}, осн.)" if is_ru else f"Yes ({ic_cfg['g_imon_ua_per_a']} {uua}/{ua}, primary)"
            imon_det = "R_IMON задает OCP, R_ILIM — пуск, R_IREF = 40.2 кОм" if is_ru else "R_IMON sets OCP, R_ILIM sets startup, R_IREF = 40.2 kOhm"
        elif ic_cfg["has_imon"]:
            if ic_cfg.get("imon_shared_with_ilim", False):
                imon_val = "Да (совмещен с ILIM)" if is_ru else "Yes (shared with ILIM)"
                imon_det = "V_ILIM = 0.60 В при Ilim_nom" if is_ru else "V_ILIM = 0.60 V at programmed I_LIM"
            else:
                imon_val = f"Да ({ic_cfg['g_imon_ua_per_a']} {uua}/{ua})" if is_ru else f"Yes ({ic_cfg['g_imon_ua_per_a']} {uua}/{ua})"
                if ic_cfg.get("imon_cap_nf", 0.0) > 0.0:
                    imon_det = f"Вывод IOUT, конденсатор {ic_cfg['imon_cap_nf']:.0f} нФ || R_IMON" if is_ru else f"IOUT pin, {ic_cfg['imon_cap_nf']:.0f} nF bypass || R_IMON"
                else:
                    imon_det = "Пропорциональный токовый выход на резистор к GND" if is_ru else "Proportional current output to ground-referenced resistor"
        else:
            imon_val = "Нет" if is_ru else "None"
            imon_det = "—"

        if ic_cfg["has_uvlo"]:
            uvlo_val = f"Настраиваемый (Vth={ic_cfg['v_uvlo_th']:.2f} {uv})" if is_ru else f"Adjustable (Vth={ic_cfg['v_uvlo_th']:.2f} {uv})"
            uvlo_det = f"Делитель R_UV1/R_UV2 (R_UV2={ic_cfg['uvlo_r_bot_kohm']:.0f} {ukohm})" if is_ru else f"External R_UV1/R_UV2 divider (R_UV2={ic_cfg['uvlo_r_bot_kohm']:.0f} {ukohm})"
        else:
            uvlo_val = f"Встроенный (~{ic_cfg['v_uvlo_th']:.2f} {uv})" if is_ru else f"Internal (~{ic_cfg['v_uvlo_th']:.2f} {uv})"
            uvlo_det = "Внешний делитель не требуется" if is_ru else "No external UVLO divider required"

        if ic_cfg["has_ss_cap"]:
            ss_val = f"Внешний C_SS ({ic_cfg['tss_min_lim']}–{ic_cfg['tss_max_lim']} {ums})" if is_ru else f"External C_SS ({ic_cfg['tss_min_lim']}–{ic_cfg['tss_max_lim']} {ums})"
            ss_det = "SR (В/мс) = 45 / C_SS (нФ)" if is_ru else "SR (V/ms) = 45 / C_SS (nF)"
        elif ic_cfg["has_dvdt_cap"]:
            ss_val = f"Внешний C_DVDT ({ic_cfg['tss_min_lim']}–{ic_cfg['tss_max_lim']} {ums})" if is_ru else f"External C_DVDT ({ic_cfg['tss_min_lim']}–{ic_cfg['tss_max_lim']} {ums})"
            ss_det = f"Ток заряда DVDT: {ic_cfg['dvdt_i_ua']:.2f} {uua}" if is_ru else f"DVDT charge current: {ic_cfg['dvdt_i_ua']:.2f} {uua}"
        else:
            ss_val = f"Встроенный (~{ic_cfg['def_tss']} {ums})" if is_ru else f"Internal (~{ic_cfg['def_tss']} {ums})"
            ss_det = "Фиксированное внутреннее время нарастания" if is_ru else "Fixed internal output rise time"

        timer_parts = []
        if ic_cfg["has_itimer_cap"]:
            timer_parts.append(f"ITIMER ({ic_cfg['itimer_min_lim']}–{ic_cfg['itimer_max_lim']} {ums})")
        if ic_cfg["has_retry_dly_cap"]:
            timer_parts.append(f"RETRY_DLY ({ic_cfg['retry_min_lim']}–{ic_cfg['retry_max_lim']} {ums})")
        if ic_cfg["has_nretry_cap"]:
            timer_parts.append("NRETRY (4/16/64/256/inf)")
        if ic_cfg.get("has_retry_rc", False):
            timer_parts.append(
                f"RC ({ic_cfg['retry_pin_flt']}->{ic_cfg['retry_pin_en']}, R={ic_cfg['retry_r_kohm']:.0f} {ukohm})"
            )
        if not timer_parts:
            if ic_cfg["def_retry"] > 0.0:
                timer_parts.append(f"Встроенный авто-повтор (~{ic_cfg['def_retry']:.0f} {ums})" if is_ru else f"Internal auto-retry (~{ic_cfg['def_retry']:.0f} {ums})")
            else:
                timer_parts.append("Встроенная тепловая/токовая защита" if is_ru else "Internal thermal/current protection")

        en_pol = "Active-Low (ON# -> GND)" if ic_cfg.get("en_active_low", False) else f"Active-High ({ic_cfg.get('retry_pin_en', 'EN/UVLO' if ic_cfg['has_uvlo'] else 'EN/ON')})"
        fault_pin = ic_cfg.get("fault_pin")
        if fault_pin:
            flt_txt = f"{fault_pin} ({ic_cfg.get('fault_pullup_kohm', 100):.0f} {ukohm})"
        else:
            flt_txt = "Нет / см. схему" if is_ru else "None / see schematic"

        ch_suffix = " / ch" if channels == 2 else ""
        return [
            ("Микросхема / Статус" if is_ru else "Part Number / Status", ic_name, status_val),
            ("Производитель" if is_ru else "Manufacturer", manufacturer, ic_cfg["mode_note_ru" if is_ru else "mode_note_en"]),
            ("Корпус и каналы" if is_ru else "Package & Channels", f"{ic_cfg['package']} ({channels} ch)",
             ("Двухканальный ключ" if is_ru else "Dual-channel power switch") if channels == 2 else ("Одноканальная ИС eFuse" if is_ru else "Single-channel eFuse / load switch")),
            ("Диапазон напряжений Vin" if is_ru else "Operating Voltage (Vin)",
             f"{ic_cfg['vin_min_lim']:.1f} – {ic_cfg['vin_max_lim']:.1f} {uv}",
             f"Номинал по умолч.: {ic_cfg['def_vin_nom']:.1f} {uv}" if is_ru else f"Default nominal: {ic_cfg['def_vin_nom']:.1f} {uv}"),
            ("Диапазон тока Ilim" if is_ru else "Trip Current Range (Ilim)",
             f"{ic_cfg['ilim_min_lim']:g} – {ic_cfg['ilim_max_lim']:g} {ua}{ch_suffix}",
             f"Точность ±{ic_cfg['ilim_tol'] * 100:.0f}%, ТК {ic_cfg['ilim_tc'] * 100:.3f}%/°C" if is_ru else f"Accuracy ±{ic_cfg['ilim_tol'] * 100:.0f}%, tempco {ic_cfg['ilim_tc'] * 100:.3f}%/°C"),
            ("Сопротивление Rds(on) @ 25°C" if is_ru else "On-Resistance Rds(on) @ 25°C",
             f"{ic_cfg['rds_on'] * 1000.0:.2f} {umohm}{ch_suffix}",
             f"ТК Rds(on): +{ic_cfg['rds_tc'] * 100:.2f}%/°C" if is_ru else f"Rds(on) tempco: +{ic_cfg['rds_tc'] * 100:.2f}%/°C"),
            ("Ток потребления Iq" if is_ru else "Quiescent Current (Iq)",
             f"{ic_cfg['i_q'] * 1e6:.0f} {uua}",
             "Типовой рабочий ток" if is_ru else "Typical enabled operating current"),
            ("Тепловое сопр. RthetaJA (баз.)" if is_ru else "Thermal Resistance RthetaJA",
             f"{ic_cfg['r_theta_base']:.1f} °C/W",
             f"Опорн. P={ic_cfg['pd_ref']:.1f} Вт, GND={ic_cfg['base_area_ref']:.0f} мм²" if is_ru else f"Ref P={ic_cfg['pd_ref']:.1f} W, base GND={ic_cfg['base_area_ref']:.0f} mm²"),
            ("Режимы срабатывания" if is_ru else "Supported Fault Modes",
             ", ".join(ic_cfg["fault_modes"]),
             f"По умолчанию: {ic_cfg['def_fault_mode']}" if is_ru else f"Default: {ic_cfg['def_fault_mode']}"),
            ("Программирование тока" if is_ru else "Current-Limit Programming", res_val, res_det),
            ("Мониторинг тока (IMON)" if is_ru else "Current Monitor (IMON)", imon_val, imon_det),
            ("Блокировка UVLO" if is_ru else "Undervoltage Lockout (UVLO)", uvlo_val, uvlo_det),
            ("Софт-старт / Slew-Rate" if is_ru else "Soft-Start / Slew-Rate", ss_val, ss_det),
            ("Таймеры и флаги" if is_ru else "Protection & Retry Timers", "; ".join(timer_parts),
             f"Вкл.: {en_pol} | Флаг: {flt_txt}" if is_ru else f"Enable: {en_pol} | Flag: {flt_txt}"),
            ("Мин. емкости Cin / Cout" if is_ru else "Minimum Cin / Cout Floors",
             f"{ic_cfg['cin_min_floor']:.1f} {uuf} / {ic_cfg['cout_min_floor']:.1f} {uuf}",
             ("Рек. Cin > Cout, проверка Cout(max)" if is_ru else "Cin > Cout rec., verify Cout(max)") if ic_cfg.get("has_cout_max_check", False) else ("Керамика X7R / X5R" if is_ru else "Ceramic X7R / X5R near VIN/VOUT")),
            ("Примечание из даташита" if is_ru else "Key Datasheet Wiring Notes",
             ic_cfg.get("wiring_note_ru" if is_ru else "wiring_note_en", "—"),
             "Проверено по даташиту" if is_ru else "Verified from official datasheet"),
        ]

    def draw_specs_table_on_axes(self, ax, ic_name, ic_label_full, ic_cfg, t):
        """Render the formatted IC technical specifications table onto Matplotlib axes for PDF report export."""
        ax.clear()
        ax.axis("off")
        ax.set_facecolor("#FFFFFF")

        rows = self.build_ic_spec_rows(ic_name, ic_cfg, t)
        wrapped_rows = [
            [
                textwrap.fill(p, width=26),
                textwrap.fill(v, width=28),
                textwrap.fill(d, width=42),
            ]
            for p, v, d in rows
        ]
        col_labels = [t["specs_col_param"], t["specs_col_value"], t["specs_col_details"]]
        table = ax.table(
            cellText=wrapped_rows,
            colLabels=col_labels,
            colWidths=[0.27, 0.29, 0.44],
            cellLoc="left",
            colLoc="left",
            loc="center",
            bbox=[0.0, 0.0, 1.0, 1.0],
        )
        table.auto_set_font_size(False)
        table.set_fontsize(7.6)

        for (row_idx, col_idx), cell in table.get_celld().items():
            cell.set_edgecolor("#CBD5E1")
            cell.set_linewidth(0.7)
            cell.PAD = 0.04
            if row_idx == 0:
                cell.set_facecolor("#0B1120")
                cell.set_text_props(color="#FFFFFF", fontweight="bold", family="DejaVu Sans")
            else:
                cell.set_facecolor("#F8FAFC" if row_idx % 2 == 0 else "#FFFFFF")
                if col_idx == 0:
                    cell.set_text_props(color="#0F172A", fontweight="bold", family="DejaVu Sans")
                elif col_idx == 1:
                    cell.set_text_props(color="#0044CC", fontweight="bold", family="DejaVu Sans Mono")
                else:
                    cell.set_text_props(color="#334155", family="DejaVu Sans")

    def show_specs_window(self):
        """Open a modal Tkinter window displaying the selected eFuse IC technical specifications table."""
        t = self.translations[self.lang]
        ic_name = self.get_selected_ic_name()
        ic_cfg = self.ic_profiles[ic_name]
        ic_label_full = self.ic_var.get()

        win = tk.Toplevel(self.root)
        win.title(t["specs_win_title"].format(ic=ic_label_full))
        win.geometry("1040x610")
        win.configure(bg=self.bg_color)
        win.transient(self.root)

        header = tk.Frame(win, bg=self.header_bg, pady=10, padx=14)
        header.pack(fill=tk.X)
        tk.Label(
            header,
            text=t["specs_win_title"].format(ic=ic_label_full),
            bg=self.header_bg,
            fg="#FFFFFF",
            font=("Segoe UI", 11, "bold"),
            anchor="w",
        ).pack(fill=tk.X)
        tk.Label(
            header,
            text=f"{ic_cfg.get('manufacturer', '')} | {ic_cfg['package']} | {ic_cfg['vin_min_lim']:.1f}–{ic_cfg['vin_max_lim']:.1f} {t['sch_unit_v']}",
            bg=self.header_bg,
            fg=self.header_sub,
            font=("Consolas", 9),
            anchor="w",
        ).pack(fill=tk.X)

        table_frame = tk.Frame(win, bg=self.bg_color)
        table_frame.pack(fill=tk.BOTH, expand=True, padx=12, pady=10)

        cols = ("param", "value", "details")
        tree = ttk.Treeview(table_frame, columns=cols, show="headings", style="Specs.Treeview")
        tree.heading("param", text=t["specs_col_param"], anchor="w")
        tree.heading("value", text=t["specs_col_value"], anchor="w")
        tree.heading("details", text=t["specs_col_details"], anchor="w")
        tree.column("param", width=250, minwidth=180, anchor="w")
        tree.column("value", width=300, minwidth=200, anchor="w")
        tree.column("details", width=430, minwidth=240, anchor="w")

        vsb = ttk.Scrollbar(table_frame, orient="vertical", command=tree.yview)
        hsb = ttk.Scrollbar(table_frame, orient="horizontal", command=tree.xview)
        tree.configure(yscrollcommand=vsb.set, xscrollcommand=hsb.set)

        tree.grid(row=0, column=0, sticky="nsew")
        vsb.grid(row=0, column=1, sticky="ns")
        hsb.grid(row=1, column=0, sticky="ew")
        table_frame.grid_rowconfigure(0, weight=1)
        table_frame.grid_columnconfigure(0, weight=1)

        tree.tag_configure("odd", background=self.tree_odd, foreground=self.tree_fg)
        tree.tag_configure("even", background=self.tree_even, foreground=self.tree_fg)
        for idx, (param, val, det) in enumerate(self.build_ic_spec_rows(ic_name, ic_cfg, t)):
            tree.insert("", tk.END, values=(param, val, det), tags=("even" if idx % 2 == 1 else "odd",))

        btn_bar = tk.Frame(win, bg=self.bg_color)
        btn_bar.pack(fill=tk.X, padx=12, pady=(0, 10))
        tk.Button(
            btn_bar,
            text=t["specs_btn_close"],
            bg=self.blue_color,
            fg="#FFFFFF",
            activebackground=self.blue_active,
            activeforeground="#FFFFFF",
            font=("Segoe UI", 9, "bold"),
            bd=0,
            padx=18,
            pady=7,
            cursor="hand2",
            command=win.destroy,
        ).pack(side=tk.RIGHT)

    def export_pdf_report(self):
        """Generate and save a 4-page PDF engineering report containing results, IC technical specs, plots, and the schematic."""
        t = self.translations[self.lang]
        if self.is_cleared or not self.last_output_lines or self.last_plot_data is None:
            self.calculate()
            if self.is_cleared or not self.last_output_lines or self.last_plot_data is None:
                return

        ic_name = self.get_selected_ic_name()
        ic_cfg = self.ic_profiles[ic_name]
        ic_label_full = self.ic_var.get()
        file_path = filedialog.asksaveasfilename(
            title=t["pdf_dialog_title"],
            defaultextension=".pdf",
            filetypes=[("PDF files", "*.pdf")],
            initialfile=f"{ic_name}_eFuse_Report.pdf"
        )
        if not file_path:
            return

        try:
            timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            input_summary = [
                f"   • {t['ic_label']} {ic_label_full}",
                f"   • {t['mode_label']} {self.fault_mode_var.get()}",
                f"   • {t['vin_min']} {self.vin_min_var.get():.2f}",
                f"   • {t['vin_nom']} {self.vin_nom_var.get():.2f}",
                f"   • {t['vin_max']} {self.vin_max_var.get():.2f}",
                f"   • {t['ilim_min']} {self.ilim_min_var.get():.2f}",
                f"   • {t['ilim_nom']} {self.ilim_nom_var.get():.2f}",
                f"   • {t['ilim_max']} {self.ilim_max_var.get():.2f}",
                f"   • {t['tss']} {self.tss_var.get():.2f}",
                f"   • {t['layers_label']} {self.layers_var.get()} | {t['copper_label']} {self.copper_var.get()}",
            ]

            with PdfPages(file_path) as pdf:
                # Page 1: Summary & Calculation Results
                fig_page1 = Figure(figsize=(8.27, 11.69), dpi=150, facecolor="#FFFFFF")
                fig_page1.text(0.06, 0.95, t["pdf_report_title"].format(ic=ic_name), fontsize=13, fontweight="bold",
                               color="#000000", family="DejaVu Sans")
                fig_page1.text(
                    0.06, 0.925,
                    t["pdf_meta_line"].format(
                        author=self.author_name,
                        emails=self.author_emails,
                        version=self.app_version,
                        date=timestamp
                    ),
                    fontsize=8, color="#333333", family="DejaVu Sans"
                )
                body_text = (
                    t["pdf_inputs_header"] + "\n"
                    + "\n".join(input_summary) + "\n\n"
                    + t["pdf_results_header"] + "\n"
                    + "\n".join(self.last_output_lines)
                )
                fig_page1.text(0.06, 0.895, body_text, fontsize=8.5, color="#000000",
                               family="DejaVu Sans Mono", va="top")
                pdf.savefig(fig_page1)

                # Page 2: IC Technical Specifications Table
                fig_page2 = Figure(figsize=(8.27, 11.69), dpi=150, facecolor="#FFFFFF")
                fig_page2.text(0.05, 0.955, t["pdf_specs_title"].format(ic=ic_label_full), fontsize=12.5, fontweight="bold",
                               color="#000000", family="DejaVu Sans")
                fig_page2.text(
                    0.05, 0.932,
                    f"{ic_cfg.get('manufacturer', '')} | {ic_cfg['package']} | {t['mode_label']} {self.fault_mode_var.get()}",
                    fontsize=8.5, color="#334155", family="DejaVu Sans"
                )
                ax_tbl = fig_page2.add_axes([0.05, 0.05, 0.90, 0.86])
                self.draw_specs_table_on_axes(ax_tbl, ic_name, ic_label_full, ic_cfg, t)
                pdf.savefig(fig_page2)

                # Page 3: 3 Characteristic Plots
                fig_page3 = Figure(figsize=(8.27, 11.69), dpi=150, facecolor="#FFFFFF")
                fig_page3.suptitle(t["pdf_plots_title"].format(ic=ic_name), fontsize=12, fontweight="bold",
                                   color="#000000", y=0.97, family="DejaVu Sans")
                ax1 = fig_page3.add_subplot(311, facecolor="#FFFFFF")
                ax2 = fig_page3.add_subplot(312, facecolor="#FFFFFF")
                ax3 = fig_page3.add_subplot(313, facecolor="#FFFFFF")
                self.render_plots(ax1, ax2, ax3, ic_name, ic_cfg, t, force_light=True)
                fig_page3.tight_layout(rect=[0.03, 0.03, 0.97, 0.94], pad=2.0)
                pdf.savefig(fig_page3)

                # Page 4: Typical eFuse Schematic
                if self.last_schematic_data is not None:
                    fig_page4 = Figure(figsize=(11.69, 8.27), dpi=150, facecolor="#FFFFFF")
                    ax_sch = fig_page4.add_axes([0.02, 0.03, 0.96, 0.94])
                    self.draw_schematic_on_axes(ax_sch, self.last_schematic_data, t)
                    pdf.savefig(fig_page4)

            messagebox.showinfo(t["pdf_saved_title"], t["pdf_saved_msg"].format(file_path))
        except Exception as exc:
            messagebox.showerror(t["pdf_error_title"], t["pdf_error_msg"].format(exc))

    def draw_schematic_on_axes(self, ax, data, t):
        """Render the complete typical application schematic with calculated component values onto Matplotlib axes."""
        ax.clear()
        ax.set_xlim(0, 1600)
        ax.set_ylim(0, 960)
        ax.invert_yaxis()
        ax.axis("off")
        ax.set_facecolor("#FFFFFF")

        ic_name = data["ic_name"]
        ic_label_full = data["ic_label_full"]
        ic_cfg = data["ic_cfg"]

        c_wire = "#0F172A"
        c_power = "#0055FF"
        c_ic_fill = "#F1F5F9"
        c_value = "#0044CC"
        c_muted = "#475569"

        def wire(pts, color=c_wire, lw=2.0):
            """Draw a polyline schematic wire connecting the given (x, y) coordinate tuples."""
            ax.plot([p[0] for p in pts], [p[1] for p in pts], color=color, linewidth=lw,
                    solid_capstyle="round", solid_joinstyle="round", zorder=2)

        def junction(x, y, color=c_wire):
            """Draw a filled circular solder dot at a schematic wire intersection."""
            ax.add_patch(patches.Circle((x, y), 5.5, facecolor=color, edgecolor=color, zorder=5))

        def port(x, y, color=c_power):
            """Draw an external terminal port ring marker at (x, y)."""
            ax.add_patch(patches.Circle((x, y), 8.5, facecolor="#FFFFFF", edgecolor=color, linewidth=2.2, zorder=6))

        def gnd(x, y):
            """Draw a standard three-bar schematic ground symbol anchored below (x, y)."""
            wire([(x, y), (x, y + 14)], c_wire, 1.8)
            wire([(x - 18, y + 14), (x + 18, y + 14)], c_wire, 1.8)
            wire([(x - 12, y + 22), (x + 12, y + 22)], c_wire, 1.8)
            wire([(x - 6, y + 30), (x + 6, y + 30)], c_wire, 1.8)

        def cap_v(x, y_top, y_bot, side, des, val1, val2=None, y_center=None):
            """Draw a vertical capacitor symbol with designator and value labels on the specified side."""
            ym = y_center if y_center is not None else (y_top + y_bot) / 2.0
            gap, ph = 8.0, 20.0
            wire([(x, y_top), (x, ym - gap)], c_wire, 1.8)
            wire([(x, ym + gap), (x, y_bot)], c_wire, 1.8)
            wire([(x - ph, ym - gap), (x + ph, ym - gap)], c_wire, 2.3)
            wire([(x - ph, ym + gap), (x + ph, ym + gap)], c_wire, 2.3)
            tx = x - 26 if side == "left" else x + 26
            ha = "right" if side == "left" else "left"
            ax.text(tx, ym - 14, des, fontsize=8.5, fontweight="bold", color=c_wire, ha=ha, va="center", family="DejaVu Sans")
            ax.text(tx, ym + 6, val1, fontsize=8.0, fontweight="bold", color=c_value, ha=ha, va="center", family="DejaVu Sans Mono")
            if val2:
                ax.text(tx, ym + 26, val2, fontsize=7.2, color=c_muted, ha=ha, va="center", family="DejaVu Sans Mono")

        def res_v(x, y_top, y_bot, side, des, val1, val2=None, body_h=56.0, y_center=None):
            """Draw a vertical rectangular resistor symbol with designator and value annotations."""
            ym = y_center if y_center is not None else (y_top + y_bot) / 2.0
            bw = 22.0
            wire([(x, y_top), (x, ym - body_h / 2.0)], c_wire, 1.8)
            wire([(x, ym + body_h / 2.0), (x, y_bot)], c_wire, 1.8)
            ax.add_patch(patches.Rectangle((x - bw / 2.0, ym - body_h / 2.0), bw, body_h,
                                           facecolor="#FFFFFF", edgecolor=c_wire, linewidth=1.8, zorder=3))
            tx = x - 18 if side == "left" else x + 18
            ha = "right" if side == "left" else "left"
            ax.text(tx, ym - 10, des, fontsize=8.3, fontweight="bold", color=c_wire, ha=ha, va="center", family="DejaVu Sans")
            ax.text(tx, ym + 10, val1, fontsize=7.9, fontweight="bold", color=c_value, ha=ha, va="center", family="DejaVu Sans Mono")
            if val2:
                ax.text(tx, ym + 28, val2, fontsize=7.0, color=c_muted, ha=ha, va="center", family="DejaVu Sans Mono")

        def res_h(x_left, x_right, y, des, val1, body_w=46.0):
            """Draw a horizontal inline resistor symbol between x_left and x_right at vertical level y."""
            xm = (x_left + x_right) / 2.0
            bh = 18.0
            wire([(x_left, y), (xm - body_w / 2.0, y)], c_wire, 1.8)
            wire([(xm + body_w / 2.0, y), (x_right, y)], c_wire, 1.8)
            ax.add_patch(patches.Rectangle((xm - body_w / 2.0, y - bh / 2.0), body_w, bh,
                                           facecolor="#FFFFFF", edgecolor=c_wire, linewidth=1.8, zorder=3))
            ax.text(xm, y - 16, des, fontsize=7.2, fontweight="bold", color=c_wire, ha="center", va="center", family="DejaVu Sans")
            ax.text(xm, y + 18, val1, fontsize=7.0, fontweight="bold", color=c_value, ha="center", va="center", family="DejaVu Sans Mono")

        # Drafting grid and outer frame
        for gx in range(40, 1600, 40):
            ax.plot([gx, gx], [96, 858], color="#EEF2F7", linewidth=0.6, zorder=0)
        for gy in range(120, 860, 40):
            ax.plot([20, 1580], [gy, gy], color="#EEF2F7", linewidth=0.6, zorder=0)
        ax.add_patch(patches.Rectangle((20, 20), 1560, 920, facecolor="none", edgecolor="#CBD5E1", linewidth=1.6, zorder=1))

        # Header bar
        ax.add_patch(patches.Rectangle((20, 20), 1560, 72, facecolor="#0B1120", edgecolor="none", zorder=2))
        ax.add_patch(patches.Rectangle((20, 92), 1560, 5, facecolor=c_power, edgecolor="none", zorder=2))
        ax.text(44, 56, t["schematic_title"].format(ic=ic_label_full), fontsize=11.5, fontweight="bold",
                color="#FFFFFF", ha="left", va="center", family="DejaVu Sans", zorder=3)
        ax.text(1556, 56, f"{t['mode_label']} {data['fault_mode']} | {ic_cfg['package']}", fontsize=8.8, fontweight="bold",
                color="#93C5FD", ha="right", va="center", family="DejaVu Sans Mono", zorder=3)

        uv, ua, ukohm, uuf, unf, uw = t["sch_unit_v"], t["sch_unit_a"], t["sch_unit_kohm"], t["sch_unit_uf"], t["sch_unit_nf"], t["sch_unit_w"]
        umm2, ucm2 = t["sch_unit_mm2"], t["sch_unit_cm2"]

        y_rail = 260
        y_gnd = 755
        ic_x, ic_y, ic_w, ic_h = 450, 180, 365, 445
        x_gnd_ic = ic_x + ic_w / 2.0

        # Input port & Cin
        x_vin, x_cin = 68, 175
        port(x_vin, y_rail, c_power)
        ax.text(x_vin - 12, y_rail - 42, "VIN", fontsize=9.5, fontweight="bold", color=c_power, ha="left", va="center", family="DejaVu Sans Mono")
        ax.text(x_vin - 12, y_rail - 18, f"{data['vin_min']:.1f}-{data['vin_max']:.1f} {uv}", fontsize=8.0, color=c_wire, ha="left", va="center", family="DejaVu Sans Mono")
        wire([(x_vin + 8, y_rail), (ic_x, y_rail)], c_power, 2.3)
        junction(x_cin, y_rail, c_power)
        cap_v(x_cin, y_rail, y_gnd, "left", "Cin", f"{data['cin_uf']:.1f} {uuf}", f">={data['cin_v_rating']}{uv} {t['sch_ceramic']}", 505)
        gnd(x_cin, y_gnd)

        # Left-side pins: UVLO / RC Auto-Retry / EN / ON# and DVDT / SS
        left_pins = [("VIN", y_rail)]
        y_en = 415
        is_rc_auto_retry = ic_cfg.get("has_retry_rc", False) and (data["fault_mode"] == "auto-retry")
        if ic_cfg["has_uvlo"]:
            x_uv = 335
            junction(x_uv, y_rail, c_power)
            res_v(x_uv, y_rail, y_en, "left", "R_UV1", f"{data['r_uv1_kohm']:.2f} {ukohm}", "1%", 52.0, 337.0)
            junction(x_uv, y_en, c_wire)
            wire([(x_uv, y_en), (ic_x, y_en)], c_wire, 1.8)
            res_v(x_uv, y_en, y_gnd, "left", "R_UV2", f"{data['r_uv2_kohm']:.2f} {ukohm}", "1%", 52.0, 535.0)
            gnd(x_uv, y_gnd)
            left_pins.append(("EN/UVLO", y_en))
        elif is_rc_auto_retry:
            # External RC auto-retry (NPS4053 Fig.24, TPS2557 Fig.8-1, TPS2561A Fig.14)
            x_rc = 335
            y_flt = 495
            ch_pref = "2x " if ic_cfg.get("channels", 1) == 2 else ""
            r_rc_lbl = "R_RETRY" if ic_name == "NPS4053GV-Q100" else "R_FAULT"
            junction(x_rc, y_rail, c_power)
            res_v(x_rc, y_rail, y_en, "left", r_rc_lbl, f"{ch_pref}{ic_cfg['retry_r_kohm']:.0f} {ukohm}", "to VIN", 52.0, 337.0)
            junction(x_rc, y_en, c_wire)
            wire([(x_rc, y_en), (ic_x, y_en)], c_wire, 1.8)
            # Feedback from FLT / FAULT# to ON / EN RC node
            junction(x_rc, y_flt, c_wire)
            if ic_cfg.get("retry_dis_kohm", 0.0) > 0.0:
                res_h(x_rc, ic_x, y_flt, "R_DIS", f"{ic_cfg['retry_dis_kohm']:.0f} {ukohm}", 46.0)
            else:
                wire([(x_rc, y_flt), (ic_x, y_flt)], c_wire, 1.8)
            cap_v(x_rc, y_en, y_gnd, "left", "C_RETRY", f"{ch_pref}{data['c_retry_rc_uf']:.3f} {uuf}",
                  f"tau={data['tretry_ms']:.1f} {t['sch_unit_ms']}", 625)
            gnd(x_rc, y_gnd)
            left_pins.append((ic_cfg["retry_pin_en"], y_en))
            left_pins.append((ic_cfg["retry_pin_flt"], y_flt))
        elif ic_cfg.get("en_active_low", False):
            # FPF2101: Active-Low ON# tied to GND
            x_en = 350
            wire([(ic_x, y_en), (x_en, y_en), (x_en, y_gnd)], c_wire, 1.8)
            gnd(x_en, y_gnd)
            ax.text(x_en - 10, y_en + 60, "Active-Low", fontsize=7.2, fontweight="bold", color=c_muted,
                    ha="right", va="center", family="DejaVu Sans Mono")
            left_pins.append(("ON#", y_en))
        else:
            x_en = 350
            junction(x_en, y_rail, c_power)
            wire([(x_en, y_rail), (x_en, y_en), (ic_x, y_en)], c_wire, 1.7)
            en_pin_lbl = ic_cfg.get("retry_pin_en", "EN") if ic_cfg.get("has_retry_rc", False) else ("ON" if ic_name in ("FPF2123", "SLG59M1707V") else "EN")
            left_pins.append((en_pin_lbl, y_en))

        if ic_cfg["has_ss_cap"] or ic_cfg["has_dvdt_cap"]:
            y_ss = 560
            x_ss = 400
            pin_lbl = "SS" if ic_cfg["has_ss_cap"] else "DVDT"
            cap_lbl = "C_SS" if ic_cfg["has_ss_cap"] else "C_DVDT"
            cap_val = data["c_ss_nf"] if ic_cfg["has_ss_cap"] else data["c_dvdt_nf"]
            wire([(ic_x, y_ss), (x_ss, y_ss)], c_wire, 1.8)
            cap_v(x_ss, y_ss, y_gnd, "right", cap_lbl, f"{cap_val:.2f} {unf}", f"{data['tss_ms']:.1f} {t['sch_unit_ms']}", 665)
            gnd(x_ss, y_gnd)
            left_pins.append((pin_lbl, y_ss))

        # Output port & Cout
        x_vout, x_cout = 1545, 1445
        wire([(ic_x + ic_w, y_rail), (x_vout - 8, y_rail)], c_power, 2.3)
        junction(x_cout, y_rail, c_power)
        cap_v(x_cout, y_rail, y_gnd, "right", "Cout", f"{data['cout_uf']:.1f} {uuf}", f">={data['cout_v_rating']}{uv} {t['sch_ceramic']}", 505)
        gnd(x_cout, y_gnd)
        port(x_vout, y_rail, c_power)
        vout_lbl = "VOUT1/2" if ic_cfg.get("channels", 1) == 2 else "VOUT"
        ax.text(x_vout + 10, y_rail - 42, vout_lbl, fontsize=9.5, fontweight="bold", color=c_power, ha="right", va="center", family="DejaVu Sans Mono")
        ax.text(x_vout + 10, y_rail - 18, f"Ilim={data['ilim_nom']:.2f} {ua}", fontsize=8.0, color=c_wire, ha="right", va="center", family="DejaVu Sans Mono")

        # Right-side waterfall routing (upper pins furthest right => zero wire crossings)
        right_pins = [(vout_lbl, y_rail)]
        y_curr = 330
        x_r1 = 1275
        if not ic_cfg["fixed_ilim"]:
            wire([(ic_x + ic_w, y_curr), (x_r1, y_curr)], c_wire, 1.8)
            res_v(x_r1, y_curr, y_gnd, "right", ic_cfg["res_name"], f"{data['r_nom_kohm']:.3f} {ukohm}", "1%", 52.0, 415.0)
            gnd(x_r1, y_gnd)
            right_pins.append((ic_cfg["res_pin"], y_curr))

        if ic_cfg.get("imon_is_primary", False):
            y_st = 405
            x_st = 1150
            wire([(ic_x + ic_w, y_st), (x_st, y_st)], c_wire, 1.8)
            res_v(x_st, y_st, y_gnd, "right", "R_ILIM", f"{data['r_startup_ilim_kohm']:.3f} {ukohm}", "1%", 52.0, 490.0)
            gnd(x_st, y_gnd)
            right_pins.append(("ILIM", y_st))
        elif ic_cfg["has_imon"] and not ic_cfg.get("imon_shared_with_ilim", False):
            y_im = 405
            x_im = 1150
            wire([(ic_x + ic_w, y_im), (x_im, y_im)], c_wire, 1.8)
            im_pin_lbl = "IOUT" if ic_name == "SLG59M1707V" else "IMON"
            im_sub = "2V FS || 10nF" if ic_cfg.get("imon_cap_nf", 0.0) > 0.0 else "2V FS"
            res_v(x_im, y_im, y_gnd, "right", "R_IMON", f"{data['r_imon_kohm']:.2f} {ukohm}", im_sub, 52.0, 490.0)
            gnd(x_im, y_gnd)
            right_pins.append((im_pin_lbl, y_im))

        if ic_cfg["has_itimer_cap"]:
            y_it = 480
            x_it = 1030
            wire([(ic_x + ic_w, y_it), (x_it, y_it)], c_wire, 1.8)
            cap_v(x_it, y_it, y_gnd, "right", "C_ITIMER", f"{data['c_itimer_nf']:.1f} {unf}", f"{data['titimer_ms']:.1f} {t['sch_unit_ms']}", 565)
            gnd(x_it, y_gnd)
            right_pins.append(("ITIMER", y_it))

        if ic_cfg["has_retry_dly_cap"]:
            y_rd = 550
            x_rd = 925
            if data["fault_mode"] == "auto-retry":
                wire([(ic_x + ic_w, y_rd), (x_rd, y_rd)], c_wire, 1.8)
                cap_v(x_rd, y_rd, y_gnd, "right", "C_RETRY", f"{data['c_retry_dly_nf']:.2f} {unf}", f"{data['tretry_ms']:.0f} {t['sch_unit_ms']}", 640)
                gnd(x_rd, y_gnd)
            else:
                wire([(ic_x + ic_w, y_rd), (x_rd, y_rd), (x_rd, y_gnd)], c_wire, 1.8)
                gnd(x_rd, y_gnd)
            right_pins.append(("RETRY_DLY", y_rd))

        if ic_cfg["has_nretry_cap"]:
            y_nr = 605
            x_nr = 865
            if data["fault_mode"] == "auto-retry" and data["c_nretry_nf"] > 0.0:
                wire([(ic_x + ic_w, y_nr), (x_nr, y_nr)], c_wire, 1.8)
                cap_v(x_nr, y_nr, y_gnd, "left", "C_NRETRY", f"{data['c_nretry_nf']:.2f} {unf}", data["nretry_text"], 685)
                gnd(x_nr, y_gnd)
            elif data["fault_mode"] == "auto-retry" and "GND" in data["nretry_text"]:
                wire([(ic_x + ic_w, y_nr), (x_nr, y_nr), (x_nr, y_gnd)], c_wire, 1.8)
                gnd(x_nr, y_gnd)
            else:
                wire([(ic_x + ic_w, y_nr), (850, y_nr)], c_wire, 1.8)
                ax.add_patch(patches.Circle((854, y_nr), 4.0, facecolor="#FFFFFF", edgecolor=c_wire, linewidth=1.6, zorder=5))
                ax.text(846, 665, f"NRETRY: {data['nretry_text'] if data['fault_mode'] == 'auto-retry' else 'NC'}",
                        fontsize=7.0, fontweight="bold", color=c_muted, ha="right", va="center", family="DejaVu Sans Mono", zorder=5)
            right_pins.append(("NRETRY", y_nr))

        # Additional IC-specific right-side pins (no overlap with above)
        if ic_cfg.get("has_ovp_gnd", False):
            y_ovp = 470
            x_ovp = 1030
            wire([(ic_x + ic_w, y_ovp), (x_ovp, y_ovp), (x_ovp, y_gnd)], c_wire, 1.8)
            gnd(x_ovp, y_gnd)
            ax.text(x_ovp + 12, y_ovp + 45, "GND (24V int.)", fontsize=7.2, fontweight="bold", color=c_muted,
                    ha="left", va="center", family="DejaVu Sans Mono")
            right_pins.append(("OVP", y_ovp))

        if ic_cfg.get("has_iref_pin", False):
            y_ir = 545
            x_ir = 925
            wire([(ic_x + ic_w, y_ir), (x_ir, y_ir)], c_wire, 1.8)
            res_v(x_ir, y_ir, y_gnd, "right", "R_IREF", f"40.2 {ukohm}", "0.1% || 1nF", 50.0, 635.0)
            gnd(x_ir, y_gnd)
            right_pins.append(("IREF", y_ir))

        if ic_cfg.get("has_swen_pullup", False):
            y_sw = 600
            wire([(ic_x + ic_w, y_sw), (860, y_sw)], c_wire, 1.8)
            port(866, y_sw, c_wire)
            ax.text(880, y_sw, f"100 {ukohm} -> V_STBY (3.3-5V)", fontsize=7.0, fontweight="bold", color=c_muted,
                    ha="left", va="center", family="DejaVu Sans Mono")
            right_pins.append(("SWEN", y_sw))

        if ic_cfg.get("fault_pin") and not is_rc_auto_retry:
            y_fp = 535 if ic_cfg.get("has_ovp_gnd", False) else (490 if ic_name == "SLG59M1707V" else 425)
            wire([(ic_x + ic_w, y_fp), (885, y_fp)], c_wire, 1.8)
            port(891, y_fp, c_wire)
            ch_p = "2x " if ic_cfg.get("channels", 1) == 2 else ""
            ax.text(906, y_fp, f"{ch_p}{ic_cfg['fault_pullup_kohm']:.0f} {ukohm} pull-up", fontsize=7.2,
                    fontweight="bold", color=c_muted, ha="left", va="center", family="DejaVu Sans Mono")
            right_pins.append((ic_cfg["fault_pin"], y_fp))

        # IC GND & optional bottom LDSTRT tie
        wire([(x_gnd_ic, ic_y + ic_h), (x_gnd_ic, y_gnd)], c_wire, 1.9)
        gnd(x_gnd_ic, y_gnd)
        if ic_cfg.get("has_ldstrt_gnd", False):
            x_ld = ic_x + 82
            wire([(x_ld, ic_y + ic_h), (x_ld, y_gnd)], c_wire, 1.8)
            gnd(x_ld, y_gnd)

        # IC Box
        ax.add_patch(patches.Rectangle((ic_x, ic_y), ic_w, ic_h, facecolor=c_ic_fill, edgecolor=c_wire, linewidth=2.2, zorder=3))
        ax.add_patch(patches.Rectangle((ic_x, ic_y), ic_w, 54, facecolor="#0B1120", edgecolor=c_wire, linewidth=1.0, zorder=4))
        ax.text(ic_x + ic_w / 2.0, ic_y + 27, ic_label_full, fontsize=9.2, fontweight="bold", color="#FFFFFF",
                ha="center", va="center", family="DejaVu Sans Mono", zorder=5)
        ax.text(ic_x + ic_w / 2.0, ic_y + 76, f"Smart eFuse ({ic_cfg['package']})", fontsize=7.8, color=c_muted,
                ha="center", va="center", family="DejaVu Sans", zorder=5)

        badges = [
            f"Rds_on = {ic_cfg['rds_on'] * 1000.0:.2f} mOhm",
            f"Ilim = {data['ilim_min']:.2f}/{data['ilim_nom']:.2f}/{data['ilim_max']:.2f} {ua}",
            f"{t['mode_label']} {data['fault_mode']}",
        ]
        if ic_name == "SLG59M1707V":
            badges.append("VDD (2.5-5.5V) + 0.1 uF")
        elif ic_name == "TPS259850RQPR":
            badges.append("VDD: 10 Ohm + 2.2 uF RC")
        bx, bw, by = ic_x + 48, ic_w - 96, ic_y + 106
        bh = len(badges) * 30 + 18
        ax.add_patch(patches.Rectangle((bx, by), bw, bh, facecolor="#FFFFFF", edgecolor="#94A3B8",
                                       linewidth=1.2, linestyle="--", zorder=4))
        for idx_b, line_b in enumerate(badges):
            ax.text(ic_x + ic_w / 2.0, by + 23 + idx_b * 30, line_b, fontsize=7.4, fontweight="bold",
                    color=c_value, ha="center", va="center", family="DejaVu Sans Mono", zorder=5)

        for lbl, py in left_pins:
            ax.text(ic_x + 10, py, lbl, fontsize=7.5, fontweight="bold", color=c_wire, ha="left", va="center", family="DejaVu Sans Mono", zorder=5)
        for lbl, py in right_pins:
            ax.text(ic_x + ic_w - 10, py, lbl, fontsize=7.5, fontweight="bold", color=c_wire, ha="right", va="center", family="DejaVu Sans Mono", zorder=5)
        if ic_cfg.get("has_ldstrt_gnd", False):
            ax.text(ic_x + 82, ic_y + ic_h - 14, "LDSTRT", fontsize=7.2, fontweight="bold", color=c_wire, ha="center", va="center", family="DejaVu Sans Mono", zorder=5)
        ax.text(x_gnd_ic, ic_y + ic_h - 14, "GND / EPAD", fontsize=7.5, fontweight="bold", color=c_wire, ha="center", va="center", family="DejaVu Sans Mono", zorder=5)

        # Bottom engineering summary strip
        ax.add_patch(patches.Rectangle((21, 858), 1558, 81, facecolor="#F8FAFC", edgecolor="#CBD5E1", linewidth=1.2, zorder=2))
        gnd_line = (
            f"{t['sch_gnd_note']}: >= {data['polygon_area_mm2']:.0f} {umm2} ({data['polygon_area_cm2']:.2f} {ucm2}), "
            f"{data['layers_text']}, {data['copper_text']} | Tj~{data['tj_est']:.1f} °C"
        )
        summary_line = (
            f"VIN={data['vin_min']:.1f}..{data['vin_max']:.1f} {uv} (Nom {data['vin_nom']:.1f} {uv}) | "
            f"Ilim={data['ilim_nom']:.2f} {ua} | P_loss(25/85°C)={data['pd_25_w']:.3f}/{data['pd_85_w']:.3f} {uw}"
        )
        ax.text(44, 886, gnd_line, fontsize=7.8, fontweight="bold", color=c_wire, ha="left", va="center", family="DejaVu Sans Mono", zorder=3)
        ax.text(44, 918, summary_line, fontsize=7.5, color=c_muted, ha="left", va="center", family="DejaVu Sans Mono", zorder=3)
        ax.text(1556, 886, f"VRXFILE-eFuse-IC-calc v{self.app_version}", fontsize=7.4, fontweight="bold", color=c_muted, ha="right", va="center", family="DejaVu Sans Mono", zorder=3)
        ax.text(1556, 918, self.author_name, fontsize=7.4, color=c_muted, ha="right", va="center", family="DejaVu Sans Mono", zorder=3)

    def export_schematic_image(self, parent_window=None):
        """Prompt for a file path and export the current eFuse schematic as a high-resolution PNG or SVG image."""
        t = self.translations[self.lang]
        if self.is_cleared or self.last_schematic_data is None:
            self.calculate()
            if self.is_cleared or self.last_schematic_data is None:
                return

        ic_name = self.last_schematic_data["ic_name"]
        file_path = filedialog.asksaveasfilename(
            parent=parent_window if parent_window is not None else self.root,
            title=t["schematic_dialog_title"],
            defaultextension=".png",
            filetypes=[("PNG image", "*.png"), ("SVG vector", "*.svg")],
            initialfile=f"{ic_name}_eFuse_Schematic.png"
        )
        if not file_path:
            return

        try:
            fig_sch = Figure(figsize=(12.0, 7.2), dpi=200, facecolor="#FFFFFF")
            ax_sch = fig_sch.add_axes([0.0, 0.0, 1.0, 1.0])
            self.draw_schematic_on_axes(ax_sch, self.last_schematic_data, t)
            fig_sch.savefig(file_path, dpi=200, facecolor="#FFFFFF")
            messagebox.showinfo(t["schematic_saved_title"], t["schematic_saved_msg"].format(file_path),
                                parent=parent_window if parent_window is not None else self.root)
        except Exception as exc:
            messagebox.showerror(t["schematic_error_title"], t["schematic_error_msg"].format(exc),
                                 parent=parent_window if parent_window is not None else self.root)

    def show_schematic_window(self):
        """Open a modal Tkinter window displaying the interactive eFuse schematic with a save button."""
        t = self.translations[self.lang]
        if self.is_cleared or self.last_schematic_data is None:
            self.calculate()
            if self.is_cleared or self.last_schematic_data is None:
                return

        win = tk.Toplevel(self.root)
        win.title(t["schematic_win_title"].format(ic=self.last_schematic_data["ic_label_full"]))
        win.geometry("1120x730")
        win.configure(bg=self.bg_color)
        win.transient(self.root)

        fig_sch = Figure(figsize=(11.0, 6.6), dpi=100, facecolor="#FFFFFF")
        ax_sch = fig_sch.add_axes([0.0, 0.0, 1.0, 1.0])
        self.draw_schematic_on_axes(ax_sch, self.last_schematic_data, t)

        canvas_sch = FigureCanvasTkAgg(fig_sch, master=win)
        canvas_sch.draw()
        canvas_sch.get_tk_widget().pack(fill=tk.BOTH, expand=True, padx=10, pady=(10, 6))

        btn_bar = tk.Frame(win, bg=self.bg_color)
        btn_bar.pack(fill=tk.X, padx=10, pady=(0, 10))

        btn_save = tk.Button(btn_bar, text=t["schematic_btn_save"], bg=self.blue_color, fg="#FFFFFF",
                             activebackground=self.blue_active, activeforeground="#FFFFFF",
                             font=("Segoe UI", 9, "bold"), bd=0, padx=16, pady=7, cursor="hand2",
                             command=lambda: self.export_schematic_image(win))
        btn_save.pack(side=tk.LEFT, padx=(0, 8))

        btn_close = tk.Button(btn_bar, text=t["schematic_btn_close"], bg=self.btn_close_bg, fg=self.btn_close_fg,
                              activebackground=self.btn_close_active, activeforeground=self.btn_close_fg,
                              font=("Segoe UI", 9, "bold"), bd=0, padx=16, pady=7, cursor="hand2",
                              command=win.destroy)
        btn_close.pack(side=tk.RIGHT)


if __name__ == "__main__":
    root = tk.Tk()
    app = EFuseCalculatorApp(root)
    root.mainloop()
