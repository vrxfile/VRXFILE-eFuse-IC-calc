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
if hasattr(matplotlib, "rcParams"):
    matplotlib.rcParams["font.sans-serif"] = [
        "DejaVu Sans",
        "Microsoft YaHei",
        "SimHei",
        "PingFang SC",
        "Noto Sans CJK SC",
        "Noto Sans Arabic",
        "Noto Sans Hebrew",
        "Arial",
        "Tahoma",
    ]
    matplotlib.rcParams["axes.unicode_minus"] = False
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
        self.lang_order = ["en", "ru", "de", "fr", "it", "es", "he", "pl", "zh", "ar", "fa"]
        self.lang_names = {
            "en": "English",
            "ru": "Русский",
            "de": "Deutsch",
            "fr": "Français",
            "it": "Italiano",
            "es": "Español",
            "he": "עברית",
            "pl": "Polski",
            "zh": "简体中文",
            "ar": "العربية",
            "fa": "فارسی",
        }
        self.lang = "en"
        self.layer_factors = [1.35, 1.0, 0.72, 0.60, 0.54, 0.48, 0.46, 0.44, 0.41]
        self.copper_factors = [1.30, 1.0, 0.78, 0.65]
        self.theme_order = ["dark", "light", "gta-miami", "fallout-pipboy", "umbrella-corp", "metro-2033"]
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
        """Return color palettes for all 6 UI themes (Dark, Light, GTA Miami, Fallout Pip-Boy, Umbrella Corporation, Metro 2033)."""
        return {
            "dark": {
                "bg_color": "#000000",
                "fg_color": "#FFFFFF",
                "blue_color": "#0055FF",
                "blue_active": "#0033AA",
                "accent_fg": "#FFFFFF",
                "entry_bg": "#111122",
                "entry_disabled_bg": "#1E293B",
                "entry_disabled_fg": "#94A3B8",
                "plot_bg": "#0F172A",
                "plot_fg": "#F8FAFC",
                "plot_grid": "#334155",
                "plot_legend_bg": "#1E293B",
                "plot_line1": "#60A5FA",
                "plot_band1": "#3B82F6",
                "plot_line2": "#34D399",
                "plot_band2": "#10B981",
                "plot_p25": "#60A5FA",
                "plot_p85": "#F87171",
                "plot_op": "#EF4444",
                "plot_ref": "#94A3B8",
                "tree_bg": "#0F172A",
                "tree_odd": "#111827",
                "tree_even": "#1E293B",
                "tree_fg": "#F8FAFC",
                "tree_select_bg": "#1E40AF",
                "tree_select_fg": "#FFFFFF",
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
                "accent_fg": "#FFFFFF",
                "entry_bg": "#FFFFFF",
                "entry_disabled_bg": "#E2E8F0",
                "entry_disabled_fg": "#64748B",
                "plot_bg": "#FFFFFF",
                "plot_fg": "#0F172A",
                "plot_grid": "#AAAAAA",
                "plot_legend_bg": "#FFFFFF",
                "plot_line1": "#0055FF",
                "plot_band1": "#93C5FD",
                "plot_line2": "#16A34A",
                "plot_band2": "#86EFAC",
                "plot_p25": "#2563EB",
                "plot_p85": "#DC2626",
                "plot_op": "#DC2626",
                "plot_ref": "#64748B",
                "tree_bg": "#FFFFFF",
                "tree_odd": "#FFFFFF",
                "tree_even": "#F8FAFC",
                "tree_fg": "#0F172A",
                "tree_select_bg": "#1D4ED8",
                "tree_select_fg": "#FFFFFF",
                "header_bg": "#1E293B",
                "header_sub": "#93C5FD",
                "btn_close_bg": "#CBD5E1",
                "btn_close_active": "#94A3B8",
                "btn_close_fg": "#0F172A",
            },
            "gta-miami": {
                "bg_color": "#120422",
                "fg_color": "#FDF4FF",
                "blue_color": "#FF2E97",
                "blue_active": "#DB2777",
                "accent_fg": "#FFFFFF",
                "entry_bg": "#240C42",
                "entry_disabled_bg": "#2E1252",
                "entry_disabled_fg": "#C4B5FD",
                "plot_bg": "#1D0A36",
                "plot_fg": "#FDF4FF",
                "plot_grid": "#5C1F8A",
                "plot_legend_bg": "#2B104D",
                "plot_line1": "#00F5D4",
                "plot_band1": "#00B4D8",
                "plot_line2": "#FF2E97",
                "plot_band2": "#D946EF",
                "plot_p25": "#00F5D4",
                "plot_p85": "#FFB703",
                "plot_op": "#FFB703",
                "plot_ref": "#F472B6",
                "tree_bg": "#1D0A36",
                "tree_odd": "#1D0A36",
                "tree_even": "#2B104D",
                "tree_fg": "#FDF4FF",
                "tree_select_bg": "#FF2E97",
                "tree_select_fg": "#FFFFFF",
                "header_bg": "#2B104D",
                "header_sub": "#00F5D4",
                "btn_close_bg": "#3B1366",
                "btn_close_active": "#581C87",
                "btn_close_fg": "#FDF4FF",
            },
            "fallout-pipboy": {
                "bg_color": "#040D06",
                "fg_color": "#4AF626",
                "blue_color": "#2FD64B",
                "blue_active": "#22C55E",
                "accent_fg": "#031205",
                "entry_bg": "#081C0D",
                "entry_disabled_bg": "#0C2412",
                "entry_disabled_fg": "#2E8B3C",
                "plot_bg": "#07170B",
                "plot_fg": "#4AF626",
                "plot_grid": "#1B5C29",
                "plot_legend_bg": "#0C2613",
                "plot_line1": "#4AF626",
                "plot_band1": "#22C55E",
                "plot_line2": "#86FF70",
                "plot_band2": "#34D399",
                "plot_p25": "#4AF626",
                "plot_p85": "#FACC15",
                "plot_op": "#FACC15",
                "plot_ref": "#34B847",
                "tree_bg": "#07170B",
                "tree_odd": "#07170B",
                "tree_even": "#0C2613",
                "tree_fg": "#4AF626",
                "tree_select_bg": "#2FD64B",
                "tree_select_fg": "#031205",
                "header_bg": "#0C2613",
                "header_sub": "#86FF70",
                "btn_close_bg": "#133B1C",
                "btn_close_active": "#1B5C29",
                "btn_close_fg": "#86FF70",
            },
            "umbrella-corp": {
                "bg_color": "#0B0D10",
                "fg_color": "#F8FAFC",
                "blue_color": "#DC2626",
                "blue_active": "#B91C1C",
                "accent_fg": "#FFFFFF",
                "entry_bg": "#181C23",
                "entry_disabled_bg": "#1E222A",
                "entry_disabled_fg": "#94A3B8",
                "plot_bg": "#14171C",
                "plot_fg": "#F8FAFC",
                "plot_grid": "#323842",
                "plot_legend_bg": "#1E222A",
                "plot_line1": "#EF4444",
                "plot_band1": "#991B1B",
                "plot_line2": "#E2E8F0",
                "plot_band2": "#64748B",
                "plot_p25": "#E2E8F0",
                "plot_p85": "#EF4444",
                "plot_op": "#FFFFFF",
                "plot_ref": "#F87171",
                "tree_bg": "#14171C",
                "tree_odd": "#14171C",
                "tree_even": "#1E222A",
                "tree_fg": "#F8FAFC",
                "tree_select_bg": "#DC2626",
                "tree_select_fg": "#FFFFFF",
                "header_bg": "#1E222A",
                "header_sub": "#F87171",
                "btn_close_bg": "#2A1216",
                "btn_close_active": "#7F1D1D",
                "btn_close_fg": "#F8FAFC",
            },
            "metro-2033": {
                "bg_color": "#11100E",
                "fg_color": "#E7DED5",
                "blue_color": "#D9531E",
                "blue_active": "#EA580C",
                "accent_fg": "#FFF7ED",
                "entry_bg": "#241F1C",
                "entry_disabled_bg": "#2C2521",
                "entry_disabled_fg": "#9A8878",
                "plot_bg": "#1C1917",
                "plot_fg": "#E7DED5",
                "plot_grid": "#4A3B31",
                "plot_legend_bg": "#282320",
                "plot_line1": "#F97316",
                "plot_band1": "#C2410C",
                "plot_line2": "#EAB308",
                "plot_band2": "#A16207",
                "plot_p25": "#FB923C",
                "plot_p85": "#EF4444",
                "plot_op": "#EF4444",
                "plot_ref": "#A69584",
                "tree_bg": "#1C1917",
                "tree_odd": "#1C1917",
                "tree_even": "#282320",
                "tree_fg": "#E7DED5",
                "tree_select_bg": "#D9531E",
                "tree_select_fg": "#FFF7ED",
                "header_bg": "#282320",
                "header_sub": "#FB923C",
                "btn_close_bg": "#362921",
                "btn_close_active": "#4A3B31",
                "btn_close_fg": "#E7DED5",
            },
        }

    def _load_theme_colors(self, theme_name):
        """Populate instance color attributes from the specified theme palette."""
        palette = self.themes[theme_name]
        self.bg_color = palette["bg_color"]
        self.fg_color = palette["fg_color"]
        self.blue_color = palette["blue_color"]
        self.blue_active = palette["blue_active"]
        self.accent_fg = palette["accent_fg"]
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
        self.tree_select_bg = palette["tree_select_bg"]
        self.tree_select_fg = palette["tree_select_fg"]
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
            "LTC4368HDD-2#PBF": {
                "display_suffix": "",
                "obsolete": False,
                "vin_min_lim": 2.5,
                "vin_max_lim": 60.0,
                "def_vin_min": 7.0,
                "def_vin_nom": 24.0,
                "def_vin_max": 36.0,
                "ilim_min_lim": 0.50,
                "ilim_max_lim": 50.00,
                "def_ilim_min": 8.00,
                "def_ilim_nom": 10.00,
                "def_ilim_max": 12.00,
                "fixed_ilim": False,
                "fault_modes": ["auto-retry", "latch-off"],
                "def_fault_mode": "auto-retry",
                "res_pin": "SENSE-VOUT",
                "res_name": "R_SENSE",
                "res_formula": "ltc4368",
                "r_min_kohm": 0.000001,
                "r_max_kohm": 0.000100,
                "ilim_tol": 0.20,
                "has_imon": False,
                "imon_shared_with_ilim": False,
                "imon_is_primary": False,
                "g_imon_ua_per_a": 0.0,
                "has_uvlo": True,
                "v_uvlo_th": 0.50,
                "uvlo_r_bot_kohm": 150.0,
                "has_ss_cap": False,
                "has_dvdt_cap": True,
                "dvdt_i_ua": 35.0,
                "has_itimer_cap": False,
                "itimer_nf_per_ms": 0.0,
                "has_retry_dly_cap": True,
                "retry_ms_per_nf": 5.5,
                "retry_offset_nf": 0.0,
                "retry_step_ms": 50.0,
                "has_nretry_cap": False,
                "tss_min_lim": 0.5,
                "tss_max_lim": 50.0,
                "def_tss": 2.5,
                "itimer_min_lim": 0.0,
                "itimer_max_lim": 0.0,
                "def_itimer": 0.0,
                "retry_min_lim": 55.0,
                "retry_max_lim": 5500.0,
                "def_retry": 1200.0,
                "rds_on": 0.010,
                "rds_tc": 0.0050,
                "ilim_tc": 0.0001,
                "i_q": 80e-6,
                "cin_min_floor": 1.0,
                "cout_min_floor": 10.0,
                "r_theta_base": 43.0,
                "pd_ref": 1.0,
                "base_area_ref": 400.0,
                "manufacturer": "Analog Devices",
                "package": "DFN-10 (3x3 mm)",
                "channels": 1,
                "fault_pin": "FAULT#",
                "fault_pullup_kohm": 100.0,
                "res_unit_mohm": True,
                "is_external_fet": True,
                "has_ov_divider": True,
                "has_gate_rc": True,
                "wiring_note_en": "External back-to-back N-MOSFETs (M1/M2); R_GATE=22 kOhm+C_GATE; VOUT>=1 uF; RETRY->GND latch-off; 32 ms UV/OV delay",
                "wiring_note_ru": "Внешние встречные N-MOSFET (M1/M2); R_GATE=22 кОм+C_GATE; VOUT>=1 мкФ; RETRY->GND latch-off; задержка UV/OV 32 мс",
                "mode_note_en": "2.5-60 V (-40..+100 V prot.) controller, ext. N-MOSFETs, +50 mV fwd / -3 mV rev CB, UV/OV window, C_RETRY",
                "mode_note_ru": "2.5-60 В (защита -40..+100 В) контроллер, внеш. N-MOSFET, порог +50 мВ / -3 мВ, окно UV/OV, C_RETRY",
            },
            "TPS25990ARQPR": {
                "display_suffix": "",
                "obsolete": False,
                "vin_min_lim": 2.9,
                "vin_max_lim": 16.0,
                "def_vin_min": 10.8,
                "def_vin_nom": 12.0,
                "def_vin_max": 13.2,
                "ilim_min_lim": 7.00,
                "ilim_max_lim": 50.00,
                "def_ilim_min": 28.50,
                "def_ilim_nom": 30.00,
                "def_ilim_max": 31.50,
                "fixed_ilim": False,
                "fault_modes": ["latch-off", "auto-retry"],
                "def_fault_mode": "latch-off",
                "res_pin": "IMON",
                "res_name": "R_IMON",
                "res_formula": "tps25990",
                "r_min_kohm": 1.100,
                "r_max_kohm": 7.860,
                "ilim_tol": 0.05,
                "has_imon": True,
                "imon_shared_with_ilim": False,
                "imon_is_primary": True,
                "g_imon_ua_per_a": 18.18,
                "has_uvlo": True,
                "v_uvlo_th": 1.20,
                "uvlo_r_bot_kohm": 100.0,
                "has_ss_cap": False,
                "has_dvdt_cap": True,
                "dvdt_i_ua": 42.0,
                "has_itimer_cap": False,
                "itimer_nf_per_ms": 0.0,
                "has_retry_dly_cap": False,
                "retry_ms_per_nf": 0.0,
                "has_nretry_cap": False,
                "tss_min_lim": 5.0,
                "tss_max_lim": 120.0,
                "def_tss": 10.0,
                "itimer_min_lim": 0.0,
                "itimer_max_lim": 27.8,
                "def_itimer": 2.18,
                "retry_min_lim": 55.0,
                "retry_max_lim": 7000.0,
                "def_retry": 870.0,
                "rds_on": 0.00079,
                "rds_tc": 0.0038,
                "ilim_tc": -0.0002,
                "i_q": 6.3e-3,
                "cin_min_floor": 1.0,
                "cout_min_floor": 2.2,
                "r_theta_base": 19.9,
                "pd_ref": 2.0,
                "base_area_ref": 750.0,
                "manufacturer": "Texas Instruments",
                "package": "VQFN-HR-26 (RQP)",
                "channels": 1,
                "fault_pin": "FLT#/PG",
                "fault_pullup_kohm": 10.0,
                "has_swen_pullup": True,
                "has_iref_pin": False,
                "has_iref_cap_only": True,
                "has_pmbus": True,
                "wiring_note_en": "PMBus 1.3 (SCL/SDA/SMBA# 10 kOhm, ADDR=0x40); VDD RC 10 Ohm+2.2 uF; IREF/DAC2=1 nF; IMON||22 pF; SWEN 100 kOhm->V_STBY",
                "wiring_note_ru": "PMBus 1.3 (SCL/SDA/SMBA# 10 кОм, ADDR=0x40); VDD RC 10 Ом+2.2 мкФ; IREF/DAC2=1 нФ; IMON||22 пФ; SWEN 100 кОм->V_STBY",
                "mode_note_en": "2.9-16 V, 7-50 A (60 A pk) PMBus 1.3 eFuse (0.79 mOhm), Blackbox, IMON/ILIM/DVDT, PMBus OC_TIMER & RETRY",
                "mode_note_ru": "2.9-16 В, 7-50 А (60 А пик) PMBus 1.3 eFuse (0.79 мОм), Blackbox, IMON/ILIM/DVDT, PMBus OC_TIMER и RETRY",
            },
        }

    def build_translations(self):
        """Return localization dictionaries for all 6 UI languages (en, ru, de, fr, it, es)."""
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
                "btn_lang": "LANG: EN",
                "btn_theme": "THEME",
                "theme_names": {
                    "dark": "Dark",
                    "light": "Light",
                    "gta-miami": "GTA (Miami)",
                    "fallout-pipboy": "Fallout (Pip-Boy)",
                    "umbrella-corp": "Umbrella Corporation",
                    "metro-2033": "Metro 2033",
                },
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
                "btn_lang": "ЯЗЫК: RU",
                "btn_theme": "ТЕМА",
                "theme_names": {
                    "dark": "Тёмная",
                    "light": "Светлая",
                    "gta-miami": "GTA (Майами)",
                    "fallout-pipboy": "Fallout (Пип-Бой)",
                    "umbrella-corp": "Umbrella Corporation",
                    "metro-2033": "Метро 2033",
                },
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
            "de": {
                "window_title": "eFuse-IC-Rechner — {ic}",
                "ic_frame": " eFuse-IC auswählen ",
                "ic_label": "eFuse-IC:",
                "mode_label": "Fehlermodus:",
                "input_frame": " Eingabeparameter ",
                "timers_frame": " Soft-Start & Schutz-Timer ",
                "pcb_frame": " Leiterplatten-Parameter (PCB) ",
                "res_frame": " Berechnungsergebnisse ",
                "vin_min": "Min. Betriebsspannung Vin_min (V):",
                "vin_nom": "Nennspannung Vin_nom (V):",
                "vin_max": "Max. Betriebsspannung Vin_max (V):",
                "ilim_min": "Min. Auslösestrom Ilim_min (A):",
                "ilim_nom": "Nenn-Auslösestrom Ilim_nom (A):",
                "ilim_max": "Max. Auslösestrom Ilim_max (A):",
                "tss": "Soft-Start / Rampe Tss (ms):",
                "titimer": "Überstrom-Timer T_ITIMER (ms):",
                "tretry": "Auto-Retry-Pause T_RETRY (ms):",
                "nretry_label": "Wiederholungen (NRETRY):",
                "layers_label": "Anzahl Lagen:",
                "copper_label": "Kupferdicke:",
                "layers_values": [
                    "1 Lage", "2 Lagen", "4 Lagen", "6 Lagen",
                    "8 Lagen", "12 Lagen", "14 Lagen", "16 Lagen", "20 Lagen"
                ],
                "copper_values": ["0.5 oz (18 um)", "1 oz (35 um)", "2 oz (70 um)", "3 oz (105 um)"],
                "nretry_values": ["4 Versuche (Open)", "16 Versuche", "64 Versuche", "256 Versuche", "Unendlich (GND)"],
                "btn_calc": "BERECHNEN",
                "btn_clear": "LEEREN",
                "btn_exit": "BEENDEN",
                "btn_lang": "SPRACHE: DE",
                "btn_theme": "THEMA",
                "theme_names": {
                    "dark": "Dunkel",
                    "light": "Hell",
                    "gta-miami": "GTA (Miami)",
                    "fallout-pipboy": "Fallout (Pip-Boy)",
                    "umbrella-corp": "Umbrella Corporation",
                    "metro-2033": "Metro 2033",
                },
                "btn_author": "AUTOR",
                "btn_pdf": "PDF-BERICHT",
                "btn_schematic": "SCHALTPLAN (PNG)",
                "btn_specs": "IC-DATENBLATT",
                "cleared_msg": "Ergebnisse und Diagramme wurden gelöscht.\nDrücken Sie „BERECHNEN“, um die Berechnung erneut auszuführen.",
                "err_input_title": "Eingabefehler",
                "err_vin_range": "Die minimale Betriebsspannung (Vin_min) darf Vin_max nicht überschreiten!",
                "err_ilim_range": "Der minimale Auslösestrom (Ilim_min) darf Ilim_max nicht überschreiten!",
                "dielectric": "X7R oder X5R (Keramik)",
                "sec1": "1. STROMBEGRENZUNGS- & MONITORWIDERSTÄNDE:",
                "sec2": "2. UNTERSPANNUNGSABSCHALTUNG (UVLO):",
                "sec3": "3. TIMER- & SLEW-RATE-KONDENSATOREN:",
                "sec4": "4. EINGANGS- & AUSGANGSKONDENSATOREN (Cin / Cout):",
                "sec5": "5. VERLUSTLEISTUNG & GND-POLYGON:",
                "fault_mode_line": "   • Fehlerreaktionsmodus:     {}",
                "res_nom_line": "   • {} (für Ilim_nom):     {:.3f} kOhm ({:.1f} Ohm, 1%)",
                "res_range_line": "   • {} Bereich [min..max]: {:.3f} .. {:.3f} kOhm",
                "res_fixed_line": "   • Internes festes Limit:    0.20..0.40 A (typ. 0.30 A, ohne Wid.)",
                "res_imon_line": "   • R_IMON (2.0 V FS @ Imax): {:.3f} kOhm (G={:.1f} uA/A)",
                "res_imon_shared": "   • IMON-Ausgang (Pin ILIM):  V_ILIM = 0.60 V bei Ilim_nom",
                "res_startup_ilim": "   • Anlauf-R_ILIM (N=1):      {:.3f} kOhm ({:.1f} Ohm, 1%; R_IREF=40.2 kOhm)",
                "uvlo_div_line": "   • R_UV1 (oben, VIN-UVLO):   {:.2f} kOhm (1%)",
                "uvlo_bot_line": "   • R_UV2 (unten, UVLO-GND):  {:.2f} kOhm (1%, Vth={:.2f} V)",
                "uvlo_int_line": "   • Nicht erforderlich (internes UVLO ~{:.2f} V typ.)",
                "cap_ss_line": "   • Soft-Start (C_SS):        {:.2f} nF (SR={:.2f} V/ms)",
                "cap_dvdt_line": "   • Anstiegsrate (C_DVDT):    {:.2f} nF (SR={:.2f} V/ms)",
                "cap_itimer_line": "   • Blanking (C_ITIMER):      {:.2f} nF (T={:.1f} ms)",
                "cap_retry_line": "   • Pause (C_RETRY_DLY):      {:.2f} nF (T={:.0f} ms)",
                "cap_retry_latch": "   • Pin RETRY_DLY:            An GND legen (kein Auto-Retry)",
                "cap_nretry_line": "   • Zähler (C_NRETRY):        {:.2f} nF ({})",
                "cap_nretry_str": "   • Pin NRETRY:               {}",
                "cap_int_ss_line": "   • Interner Soft-Start:      ~{:.2f} ms (kein externer Kond.)",
                "cap_int_retry_line": "   • Auto-Retry-Intervall:     ~{:.0f} ms (interner Timer)",
                "cap_retry_rc_line": "   • RC-Auto-Retry ({}->{}):   R_RETRY={}{:.0f} kOhm (an VIN), C_RETRY={}{:.3f} uF ({:.0f} nF)",
                "cap_retry_rc_dis": "   • Entladewiderstand:        R_DIS={:.1f} kOhm (Reihe {} -> {})",
                "cap_retry_rc_delay": "   • RC-Timing:                tau={:.2f} ms, t_delay~{:.2f} ms (+ {:.1f} ms Filter)",
                "cap_retry_rc_cc": "   • Pin {} (CC-Modus):        Open-Drain mit {:.0f} kOhm Pull-up an VIN",
                "cin_line": "   • Eingang Cin:              >= {:.1f} uF, >= {} V ({})",
                "cout_line": "   • Ausgang Cout:             >= {:.1f} uF, >= {} V ({})",
                "cout_max_line": "   • Max. Cout (kein Fehler):  <= {:.0f} uF (t_blank=5 ms @ Vin_nom)",
                "inrush_line": "   • Geschätzter Anlaufstrom:  {:.3f} A (Cout * Vin_nom / Tss)",
                "vdrop_line": "   • Spannungsabfall @ 100%:   {:.1f} mV (Rds_on={:.2f} mOhm @ 25°C)",
                "pd_line": "   • Verlustleistung (25/85°C): {:.3f} W / {:.3f} W",
                "pcb_line": "   • Leiterplatte: {}, Kupfer {}",
                "poly_area": "   • Empfohlenes GND-Polygon:  {:.0f} mm² ({:.2f} cm²)",
                "tj_line": "   • Geschätzte T_j:           {:.1f} °C (bei T_A=25°C)",
                "wiring_note_line": "   • Datenblatthinweis:        {}",
                "plot1_title": "{ic}: Auslösestrom über {rname}",
                "plot1_fixed_title": "{ic}: Internes festes Auslösestromband (ohne Widerstand)",
                "plot1_xlabel": "{rname} (kOhm)",
                "plot1_fixed_xlabel": "Betriebsspannung Vin (V)",
                "plot1_ylabel": "I_lim (A)",
                "plot2_title": "{ic}: Auslösestrom über Sperrschichttemperatur (-40°C bis +125°C)",
                "plot2_xlabel": "Temperatur (°C)",
                "plot2_ylabel": "I_lim (A)",
                "plot3_title": "{ic}: IC-Verlustleistung über Last (0% - 100% von Ilim_nom)",
                "plot3_xlabel": "Last (%)",
                "plot3_ylabel": "Verlustleistung (W)",
                "leg_nom": "Nennwert",
                "leg_band": "Min / Max Band",
                "leg_op": "Arbeitspunkt",
                "leg_25c": "T_J = 25 °C",
                "leg_85c": "T_J = 85 °C",
                "author_title": "Autoreninformationen",
                "author_body": "VRXFILE-eFuse-IC-calc.py — Rechner für externe Bauteile von eFuse-ICs\nUnterstützte ICs: AP22653QW6-7, FPF2101 (obsolete), FPF2123 (obsolete), NPS4053GV-Q100, SIPQ32433BDN-T1E3, SLG59M1707V, TPS2557QDRB, TPS2561AQDRC, TPS259824ONRGE, TPS259850RQPR\n\nAutor: {author}\nEmail: {emails}\nVersion: {version}",
                "pdf_dialog_title": "PDF-Bericht speichern",
                "pdf_report_title": "{ic} eFuse-IC Berechnungsbericht",
                "pdf_meta_line": "Autor: {author} | Email: {emails} | Version: {version} | Datum: {date}",
                "pdf_inputs_header": "EINGABEPARAMETER:",
                "pdf_results_header": "BERECHNUNGSERGEBNISSE:",
                "pdf_plots_title": "{ic} Kennlinien",
                "pdf_specs_title": "{ic} — Tabelle der technischen Daten",
                "pdf_saved_title": "PDF-Bericht gespeichert",
                "pdf_saved_msg": "PDF-Bericht erfolgreich gespeichert unter:\n{}",
                "pdf_error_title": "PDF-Exportfehler",
                "pdf_error_msg": "PDF-Bericht konnte nicht erstellt werden:\n{}",
                "specs_win_title": "Technische Daten des IC — {ic}",
                "specs_col_param": "Parameter",
                "specs_col_value": "Spezifikation",
                "specs_col_details": "Hinweise / Bedingungen",
                "specs_btn_close": "SCHLIESSEN",
                "schematic_win_title": "Typischer Applikationsschaltplan — {ic}",
                "schematic_title": "{ic} — Typischer eFuse-Applikationsschaltplan",
                "schematic_btn_save": "BILD SPEICHERN (PNG)",
                "schematic_btn_close": "SCHLIESSEN",
                "schematic_dialog_title": "Schaltplanbild speichern",
                "schematic_saved_title": "Schaltplan gespeichert",
                "schematic_saved_msg": "Schaltplanbild erfolgreich gespeichert unter:\n{}",
                "schematic_error_title": "Schaltplan-Exportfehler",
                "schematic_error_msg": "Schaltplanbild konnte nicht erstellt werden:\n{}",
                "sch_gnd_note": "GND-Kühlfläche",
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
            "fr": {
                "window_title": "Calculateur CI eFuse — {ic}",
                "ic_frame": " Sélection du circuit eFuse ",
                "ic_label": "Circuit eFuse :",
                "mode_label": "Mode défaut :",
                "input_frame": " Paramètres d'entrée ",
                "timers_frame": " Démarrage progressif & timers ",
                "pcb_frame": " Paramètres PCB ",
                "res_frame": " Résultats du calcul ",
                "vin_min": "Tension min. Vin_min (V) :",
                "vin_nom": "Tension nom. Vin_nom (V) :",
                "vin_max": "Tension max. Vin_max (V) :",
                "ilim_min": "Courant limite min. Ilim_min (A) :",
                "ilim_nom": "Courant limite nom. Ilim_nom (A) :",
                "ilim_max": "Courant limite max. Ilim_max (A) :",
                "tss": "Démarrage doux Tss (ms) :",
                "titimer": "Timer surcharge T_ITIMER (ms) :",
                "tretry": "Délai relance T_RETRY (ms) :",
                "nretry_label": "Nombre d'essais (NRETRY) :",
                "layers_label": "Nombre de couches :",
                "copper_label": "Épaisseur cuivre :",
                "layers_values": [
                    "1 couche", "2 couches", "4 couches", "6 couches",
                    "8 couches", "12 couches", "14 couches", "16 couches", "20 couches"
                ],
                "copper_values": ["0.5 oz (18 um)", "1 oz (35 um)", "2 oz (70 um)", "3 oz (105 um)"],
                "nretry_values": ["4 essais (Open)", "16 essais", "64 essais", "256 essais", "Infini (GND)"],
                "btn_calc": "CALCULER",
                "btn_clear": "EFFACER",
                "btn_exit": "QUITTER",
                "btn_lang": "LANGUE: FR",
                "btn_theme": "THÈME",
                "theme_names": {
                    "dark": "Sombre",
                    "light": "Clair",
                    "gta-miami": "GTA (Miami)",
                    "fallout-pipboy": "Fallout (Pip-Boy)",
                    "umbrella-corp": "Umbrella Corporation",
                    "metro-2033": "Metro 2033",
                },
                "btn_author": "AUTEUR",
                "btn_pdf": "RAPPORT PDF",
                "btn_schematic": "SCHÉMA (PNG)",
                "btn_specs": "SPECS DU CI",
                "cleared_msg": "Résultats et graphiques effacés.\nAppuyez sur « CALCULER » pour relancer le calcul.",
                "err_input_title": "Erreur de saisie",
                "err_vin_range": "La tension minimale (Vin_min) ne peut pas dépasser Vin_max !",
                "err_ilim_range": "Le courant limite minimal (Ilim_min) ne peut pas dépasser Ilim_max !",
                "dielectric": "X7R ou X5R (céramique)",
                "sec1": "1. RÉSISTANCES DE COURANT LIMITE & MESURE :",
                "sec2": "2. VERROUILLAGE SOUS-TENSION (UVLO) :",
                "sec3": "3. CONDENSATEURS DE TEMPORISATION & dV/dt :",
                "sec4": "4. CONDENSATEURS D'ENTRÉE ET DE SORTIE (Cin / Cout) :",
                "sec5": "5. DISSIPATION THERMIQUE & PLAN GND :",
                "fault_mode_line": "   • Mode de réponse défaut :  {}",
                "res_nom_line": "   • {} (pour Ilim_nom) :   {:.3f} kOhm ({:.1f} Ohm, 1%)",
                "res_range_line": "   • Plage {} [min..max] :  {:.3f} .. {:.3f} kOhm",
                "res_fixed_line": "   • Seuil fixe interne :      0.20..0.40 A (0.30 A typ., sans rés.)",
                "res_imon_line": "   • R_IMON (2.0 V PE @ Imax): {:.3f} kOhm (G={:.1f} uA/A)",
                "res_imon_shared": "   • Sortie IMON (broche ILIM): V_ILIM = 0.60 V à Ilim_nom",
                "res_startup_ilim": "   • R_ILIM démarrage (N=1) :  {:.3f} kOhm ({:.1f} Ohm, 1%; R_IREF=40.2 kOhm)",
                "uvlo_div_line": "   • R_UV1 (haut, VIN-UVLO) :  {:.2f} kOhm (1%)",
                "uvlo_bot_line": "   • R_UV2 (bas, UVLO-GND) :   {:.2f} kOhm (1%, Vth={:.2f} V)",
                "uvlo_int_line": "   • Non requis (UVLO interne ~{:.2f} V typ.)",
                "cap_ss_line": "   • Démarrage doux (C_SS) :   {:.2f} nF (SR={:.2f} V/ms)",
                "cap_dvdt_line": "   • Contrôle pente (C_DVDT) : {:.2f} nF (SR={:.2f} V/ms)",
                "cap_itimer_line": "   • Timer surch. (C_ITIMER) : {:.2f} nF (T={:.1f} ms)",
                "cap_retry_line": "   • Délai relance (C_RETRY) : {:.2f} nF (T={:.0f} ms)",
                "cap_retry_latch": "   • Broche RETRY_DLY :        Relier à GND (sans auto-retry)",
                "cap_nretry_line": "   • Compteur (C_NRETRY) :     {:.2f} nF ({})",
                "cap_nretry_str": "   • Broche NRETRY :           {}",
                "cap_int_ss_line": "   • Démarrage doux interne :  ~{:.2f} ms (sans condensateur)",
                "cap_int_retry_line": "   • Intervalle auto-retry :   ~{:.0f} ms (timer interne)",
                "cap_retry_rc_line": "   • Auto-retry RC ({}->{}):   R_RETRY={}{:.0f} kOhm (à VIN), C_RETRY={}{:.3f} uF ({:.0f} nF)",
                "cap_retry_rc_dis": "   • Résistance de décharge :  R_DIS={:.1f} kOhm (série {} -> {})",
                "cap_retry_rc_delay": "   • Temporisation RC :        tau={:.2f} ms, t_delay~{:.2f} ms (+ {:.1f} ms filtre)",
                "cap_retry_rc_cc": "   • Broche {} (mode CC) :     Drain ouvert, pull-up {:.0f} kOhm vers VIN",
                "cin_line": "   • Entrée Cin :              >= {:.1f} uF, >= {} V ({})",
                "cout_line": "   • Sortie Cout :             >= {:.1f} uF, >= {} V ({})",
                "cout_max_line": "   • Cout max (sans faux tr.): <= {:.0f} uF (t_blank=5 ms @ Vin_nom)",
                "inrush_line": "   • Courant d'appel estimé :  {:.3f} A (Cout * Vin_nom / Tss)",
                "vdrop_line": "   • Chute tension @ 100% :    {:.1f} mV (Rds_on={:.2f} mOhm @ 25°C)",
                "pd_line": "   • Pertes @ 100% (25/85°C) : {:.3f} W / {:.3f} W",
                "pcb_line": "   • PCB : {}, cuivre {}",
                "poly_area": "   • Plan GND recommandé :     {:.0f} mm² ({:.2f} cm²)",
                "tj_line": "   • Temp. jonction T_j est. : {:.1f} °C (à T_A=25°C)",
                "wiring_note_line": "   • Note technique :          {}",
                "plot1_title": "{ic} : Courant limite selon {rname}",
                "plot1_fixed_title": "{ic} : Bande de courant limite interne fixe (sans résistance)",
                "plot1_xlabel": "{rname} (kOhm)",
                "plot1_fixed_xlabel": "Tension de service Vin (V)",
                "plot1_ylabel": "I_lim (A)",
                "plot2_title": "{ic} : Courant limite selon la température (-40°C à +125°C)",
                "plot2_xlabel": "Température (°C)",
                "plot2_ylabel": "I_lim (A)",
                "plot3_title": "{ic} : Dissipation du CI selon la charge (0% - 100% de Ilim_nom)",
                "plot3_xlabel": "Charge (%)",
                "plot3_ylabel": "Puissance dissipée (W)",
                "leg_nom": "Nominal",
                "leg_band": "Bande Min / Max",
                "leg_op": "Point de fonct.",
                "leg_25c": "T_J = 25 °C",
                "leg_85c": "T_J = 85 °C",
                "author_title": "Informations sur l'auteur",
                "author_body": "VRXFILE-eFuse-IC-calc.py — Calculateur de composants externes pour circuits eFuse\nCI pris en charge : AP22653QW6-7, FPF2101 (obsolete), FPF2123 (obsolete), NPS4053GV-Q100, SIPQ32433BDN-T1E3, SLG59M1707V, TPS2557QDRB, TPS2561AQDRC, TPS259824ONRGE, TPS259850RQPR\n\nAuteur : {author}\nEmail : {emails}\nVersion : {version}",
                "pdf_dialog_title": "Enregistrer le rapport PDF",
                "pdf_report_title": "Rapport de calcul CI eFuse {ic}",
                "pdf_meta_line": "Auteur : {author} | Email : {emails} | Version : {version} | Date : {date}",
                "pdf_inputs_header": "PARAMÈTRES D'ENTRÉE :",
                "pdf_results_header": "RÉSULTATS DU CALCUL :",
                "pdf_plots_title": "Courbes caractéristiques {ic}",
                "pdf_specs_title": "{ic} — Tableau des caractéristiques techniques",
                "pdf_saved_title": "Rapport PDF enregistré",
                "pdf_saved_msg": "Rapport PDF enregistré avec succès dans :\n{}",
                "pdf_error_title": "Erreur d'export PDF",
                "pdf_error_msg": "Impossible de générer le rapport PDF :\n{}",
                "specs_win_title": "Caractéristiques techniques du CI — {ic}",
                "specs_col_param": "Paramètre",
                "specs_col_value": "Spécification",
                "specs_col_details": "Notes / Conditions",
                "specs_btn_close": "FERMER",
                "schematic_win_title": "Schéma d'application typique — {ic}",
                "schematic_title": "{ic} — Schéma d'application eFuse typique",
                "schematic_btn_save": "ENREGISTRER (PNG)",
                "schematic_btn_close": "FERMER",
                "schematic_dialog_title": "Enregistrer l'image du schéma",
                "schematic_saved_title": "Schéma enregistré",
                "schematic_saved_msg": "Image du schéma enregistrée avec succès dans :\n{}",
                "schematic_error_title": "Erreur d'export du schéma",
                "schematic_error_msg": "Impossible de générer l'image du schéma :\n{}",
                "sch_gnd_note": "Plan thermique GND",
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
            "it": {
                "window_title": "Calcolatore CI eFuse — {ic}",
                "ic_frame": " Selezione CI eFuse ",
                "ic_label": "CI eFuse:",
                "mode_label": "Modalità guasto:",
                "input_frame": " Parametri di ingresso ",
                "timers_frame": " Soft-Start & timer protezione ",
                "pcb_frame": " Parametri PCB ",
                "res_frame": " Risultati del calcolo ",
                "vin_min": "Tensione min. Vin_min (V):",
                "vin_nom": "Tensione nom. Vin_nom (V):",
                "vin_max": "Tensione max. Vin_max (V):",
                "ilim_min": "Corrente limite min. Ilim_min (A):",
                "ilim_nom": "Corrente limite nom. Ilim_nom (A):",
                "ilim_max": "Corrente limite max. Ilim_max (A):",
                "tss": "Soft-Start / Rampa Tss (ms):",
                "titimer": "Timer sovraccarico T_ITIMER (ms):",
                "tretry": "Ritardo riavvio T_RETRY (ms):",
                "nretry_label": "Numero tentativi (NRETRY):",
                "layers_label": "Numero di strati:",
                "copper_label": "Spessore rame:",
                "layers_values": [
                    "1 strato", "2 strati", "4 strati", "6 strati",
                    "8 strati", "12 strati", "14 strati", "16 strati", "20 strati"
                ],
                "copper_values": ["0.5 oz (18 um)", "1 oz (35 um)", "2 oz (70 um)", "3 oz (105 um)"],
                "nretry_values": ["4 tentativi (Open)", "16 tentativi", "64 tentativi", "256 tentativi", "Infinito (GND)"],
                "btn_calc": "CALCOLA",
                "btn_clear": "PULISCI",
                "btn_exit": "ESCI",
                "btn_lang": "LINGUA: IT",
                "btn_theme": "TEMA",
                "theme_names": {
                    "dark": "Scuro",
                    "light": "Chiaro",
                    "gta-miami": "GTA (Miami)",
                    "fallout-pipboy": "Fallout (Pip-Boy)",
                    "umbrella-corp": "Umbrella Corporation",
                    "metro-2033": "Metro 2033",
                },
                "btn_author": "AUTORE",
                "btn_pdf": "REPORT PDF",
                "btn_schematic": "SCHEMA (PNG)",
                "btn_specs": "SPECIFICHE CI",
                "cleared_msg": "Risultati e grafici azzerati.\nPremere «CALCOLA» per eseguire nuovamente il calcolo.",
                "err_input_title": "Errore di inserimento",
                "err_vin_range": "La tensione minima (Vin_min) non può superare quella massima (Vin_max)!",
                "err_ilim_range": "La corrente minima (Ilim_min) non può superare quella massima (Ilim_max)!",
                "dielectric": "X7R o X5R (ceramico)",
                "sec1": "1. RESISTORI LIMITE CORRENTE E MONITORAGGIO:",
                "sec2": "2. BLOCCO SOTTOTENSIONE (UVLO):",
                "sec3": "3. CONDENSATORI TIMER E SLEW-RATE:",
                "sec4": "4. CONDENSATORI INGRESSO E USCITA (Cin / Cout):",
                "sec5": "5. DISSIPAZIONE TERMICA E POLIGONO GND:",
                "fault_mode_line": "   • Modalità risposta guasto: {}",
                "res_nom_line": "   • {} (per Ilim_nom):     {:.3f} kOhm ({:.1f} Ohm, 1%)",
                "res_range_line": "   • Gamma {} [min..max]:   {:.3f} .. {:.3f} kOhm",
                "res_fixed_line": "   • Limite fisso interno:     0.20..0.40 A (0.30 A tip., senza res.)",
                "res_imon_line": "   • R_IMON (2.0 V FS @ Imax): {:.3f} kOhm (G={:.1f} uA/A)",
                "res_imon_shared": "   • Uscita IMON (pin ILIM):   V_ILIM = 0.60 V a Ilim_nom",
                "res_startup_ilim": "   • R_ILIM avvio (N=1):       {:.3f} kOhm ({:.1f} Ohm, 1%; R_IREF=40.2 kOhm)",
                "uvlo_div_line": "   • R_UV1 (sup., VIN-UVLO):   {:.2f} kOhm (1%)",
                "uvlo_bot_line": "   • R_UV2 (inf., UVLO-GND):   {:.2f} kOhm (1%, Vth={:.2f} V)",
                "uvlo_int_line": "   • Non richiesto (UVLO interno ~{:.2f} V tip.)",
                "cap_ss_line": "   • Soft-start (C_SS):        {:.2f} nF (SR={:.2f} V/ms)",
                "cap_dvdt_line": "   • Slew-rate (C_DVDT):       {:.2f} nF (SR={:.2f} V/ms)",
                "cap_itimer_line": "   • Blanking (C_ITIMER):      {:.2f} nF (T={:.1f} ms)",
                "cap_retry_line": "   • Ritardo (C_RETRY_DLY):    {:.2f} nF (T={:.0f} ms)",
                "cap_retry_latch": "   • Pin RETRY_DLY:            Collegare a GND (no auto-retry)",
                "cap_nretry_line": "   • Contatore (C_NRETRY):     {:.2f} nF ({})",
                "cap_nretry_str": "   • Pin NRETRY:               {}",
                "cap_int_ss_line": "   • Soft-start interno:       ~{:.2f} ms (senza condensatore)",
                "cap_int_retry_line": "   • Intervallo auto-retry:    ~{:.0f} ms (timer interno)",
                "cap_retry_rc_line": "   • Auto-retry RC ({}->{}):   R_RETRY={}{:.0f} kOhm (a VIN), C_RETRY={}{:.3f} uF ({:.0f} nF)",
                "cap_retry_rc_dis": "   • Resistore di scarica:     R_DIS={:.1f} kOhm (serie {} -> {})",
                "cap_retry_rc_delay": "   • Temporizzazione RC:       tau={:.2f} ms, t_delay~{:.2f} ms (+ {:.1f} ms filtro)",
                "cap_retry_rc_cc": "   • Pin {} (modo CC):         Open-drain con pull-up {:.0f} kOhm a VIN",
                "cin_line": "   • Ingresso Cin:             >= {:.1f} uF, >= {} V ({})",
                "cout_line": "   • Uscita Cout:              >= {:.1f} uF, >= {} V ({})",
                "cout_max_line": "   • Cout max (no falso int.): <= {:.0f} uF (t_blank=5 ms @ Vin_nom)",
                "inrush_line": "   • Corrente di spunto stim.: {:.3f} A (Cout * Vin_nom / Tss)",
                "vdrop_line": "   • Caduta tensione @ 100%:   {:.1f} mV (Rds_on={:.2f} mOhm @ 25°C)",
                "pd_line": "   • Dissipazione (25/85°C):   {:.3f} W / {:.3f} W",
                "pcb_line": "   • PCB: {}, rame {}",
                "poly_area": "   • Poligono GND consigliato: {:.0f} mm² ({:.2f} cm²)",
                "tj_line": "   • Temp. giunzione T_j stim.: {:.1f} °C (a T_A=25°C)",
                "wiring_note_line": "   • Nota datasheet:           {}",
                "plot1_title": "{ic}: Corrente limite vs. {rname}",
                "plot1_fixed_title": "{ic}: Banda corrente limite interna fissa (senza resistore)",
                "plot1_xlabel": "{rname} (kOhm)",
                "plot1_fixed_xlabel": "Tensione di ingresso Vin (V)",
                "plot1_ylabel": "I_lim (A)",
                "plot2_title": "{ic}: Corrente limite vs. temperatura giunzione (-40°C a +125°C)",
                "plot2_xlabel": "Temperatura (°C)",
                "plot2_ylabel": "I_lim (A)",
                "plot3_title": "{ic}: Dissipazione CI vs. carico (0% - 100% di Ilim_nom)",
                "plot3_xlabel": "Carico (%)",
                "plot3_ylabel": "Potenza dissipata (W)",
                "leg_nom": "Nominale",
                "leg_band": "Banda Min / Max",
                "leg_op": "Punto di lavoro",
                "leg_25c": "T_J = 25 °C",
                "leg_85c": "T_J = 85 °C",
                "author_title": "Informazioni sull'autore",
                "author_body": "VRXFILE-eFuse-IC-calc.py — Calcolatore di componenti esterni per CI eFuse\nCI supportati: AP22653QW6-7, FPF2101 (obsolete), FPF2123 (obsolete), NPS4053GV-Q100, SIPQ32433BDN-T1E3, SLG59M1707V, TPS2557QDRB, TPS2561AQDRC, TPS259824ONRGE, TPS259850RQPR\n\nAutore: {author}\nEmail: {emails}\nVersione: {version}",
                "pdf_dialog_title": "Salva report PDF",
                "pdf_report_title": "Report di calcolo CI eFuse {ic}",
                "pdf_meta_line": "Autore: {author} | Email: {emails} | Versione: {version} | Data: {date}",
                "pdf_inputs_header": "PARAMETRI DI INGRESSO:",
                "pdf_results_header": "RISULTATI DEL CALCOLO:",
                "pdf_plots_title": "Curve caratteristiche {ic}",
                "pdf_specs_title": "{ic} — Tabella specifiche tecniche",
                "pdf_saved_title": "Report PDF salvato",
                "pdf_saved_msg": "Report PDF salvato correttamente in:\n{}",
                "pdf_error_title": "Errore esportazione PDF",
                "pdf_error_msg": "Impossibile generare il report PDF:\n{}",
                "specs_win_title": "Specifiche tecniche CI — {ic}",
                "specs_col_param": "Parametro",
                "specs_col_value": "Specifica",
                "specs_col_details": "Note / Condizioni",
                "specs_btn_close": "CHIUDI",
                "schematic_win_title": "Schema applicativo tipico — {ic}",
                "schematic_title": "{ic} — Schema applicativo tipico eFuse",
                "schematic_btn_save": "SALVA IMMAGINE (PNG)",
                "schematic_btn_close": "CHIUDI",
                "schematic_dialog_title": "Salva immagine dello schema",
                "schematic_saved_title": "Schema salvato",
                "schematic_saved_msg": "Immagine dello schema salvata correttamente in:\n{}",
                "schematic_error_title": "Errore esportazione schema",
                "schematic_error_msg": "Impossibile generare l'immagine dello schema:\n{}",
                "sch_gnd_note": "Poligono termico GND",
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
            "es": {
                "window_title": "Calculadora CI eFuse — {ic}",
                "ic_frame": " Seleccionar CI eFuse ",
                "ic_label": "CI eFuse:",
                "mode_label": "Modo fallo:",
                "input_frame": " Parámetros de entrada ",
                "timers_frame": " Arranque suave y temporizadores ",
                "pcb_frame": " Parámetros PCB ",
                "res_frame": " Resultados del cálculo ",
                "vin_min": "Tensión mín. Vin_min (V):",
                "vin_nom": "Tensión nom. Vin_nom (V):",
                "vin_max": "Tensión máx. Vin_max (V):",
                "ilim_min": "Corriente límite mín. Ilim_min (A):",
                "ilim_nom": "Corriente límite nom. Ilim_nom (A):",
                "ilim_max": "Corriente límite máx. Ilim_max (A):",
                "tss": "Arranque suave Tss (ms):",
                "titimer": "Timer sobrecarga T_ITIMER (ms):",
                "tretry": "Retardo reintento T_RETRY (ms):",
                "nretry_label": "N.º de reintentos (NRETRY):",
                "layers_label": "Número de capas:",
                "copper_label": "Espesor cobre:",
                "layers_values": [
                    "1 capa", "2 capas", "4 capas", "6 capas",
                    "8 capas", "12 capas", "14 capas", "16 capas", "20 capas"
                ],
                "copper_values": ["0.5 oz (18 um)", "1 oz (35 um)", "2 oz (70 um)", "3 oz (105 um)"],
                "nretry_values": ["4 intentos (Open)", "16 intentos", "64 intentos", "256 intentos", "Infinito (GND)"],
                "btn_calc": "CALCULAR",
                "btn_clear": "LIMPIAR",
                "btn_exit": "SALIR",
                "btn_lang": "IDIOMA: ES",
                "btn_theme": "TEMA",
                "theme_names": {
                    "dark": "Oscuro",
                    "light": "Claro",
                    "gta-miami": "GTA (Miami)",
                    "fallout-pipboy": "Fallout (Pip-Boy)",
                    "umbrella-corp": "Umbrella Corporation",
                    "metro-2033": "Metro 2033",
                },
                "btn_author": "AUTOR",
                "btn_pdf": "INFORME PDF",
                "btn_schematic": "ESQUEMA (PNG)",
                "btn_specs": "SPECS DEL CI",
                "cleared_msg": "Resultados y gráficos limpiados.\nPulsa «CALCULAR» para ejecutar el cálculo.",
                "err_input_title": "Error de entrada",
                "err_vin_range": "La tensión mínima (Vin_min) no puede superar a la máxima (Vin_max)!",
                "err_ilim_range": "La corriente mínima (Ilim_min) no puede superar a la máxima (Ilim_max)!",
                "dielectric": "X7R o X5R (cerámico)",
                "sec1": "1. RESISTENCIAS DE LÍMITE Y MONITOR:",
                "sec2": "2. BLOQUEO POR SUBTENSIÓN (UVLO):",
                "sec3": "3. CONDENSADORES DE TIEMPO Y SLEW-RATE:",
                "sec4": "4. CONDENSADORES DE ENTRADA Y SALIDA (Cin / Cout):",
                "sec5": "5. DISIPACIÓN TÉRMICA Y POLÍGONO GND:",
                "fault_mode_line": "   • Modo de respuesta fallo:  {}",
                "res_nom_line": "   • {} (para Ilim_nom):    {:.3f} kOhm ({:.1f} Ohm, 1%)",
                "res_range_line": "   • Rango {} [min..max]:   {:.3f} .. {:.3f} kOhm",
                "res_fixed_line": "   • Límite fijo interno:      0.20..0.40 A (0.30 A típ., sin res.)",
                "res_imon_line": "   • R_IMON (2.0 V FS @ Imax): {:.3f} kOhm (G={:.1f} uA/A)",
                "res_imon_shared": "   • Salida IMON (pin ILIM):   V_ILIM = 0.60 V en Ilim_nom",
                "res_startup_ilim": "   • R_ILIM arranque (N=1):    {:.3f} kOhm ({:.1f} Ohm, 1%; R_IREF=40.2 kOhm)",
                "uvlo_div_line": "   • R_UV1 (sup., VIN-UVLO):   {:.2f} kOhm (1%)",
                "uvlo_bot_line": "   • R_UV2 (inf., UVLO-GND):   {:.2f} kOhm (1%, Vth={:.2f} V)",
                "uvlo_int_line": "   • No requerido (UVLO interno ~{:.2f} V típ.)",
                "cap_ss_line": "   • Arranque suave (C_SS):    {:.2f} nF (SR={:.2f} V/ms)",
                "cap_dvdt_line": "   • Slew-rate (C_DVDT):       {:.2f} nF (SR={:.2f} V/ms)",
                "cap_itimer_line": "   • Blanking (C_ITIMER):      {:.2f} nF (T={:.1f} ms)",
                "cap_retry_line": "   • Retardo (C_RETRY_DLY):    {:.2f} nF (T={:.0f} ms)",
                "cap_retry_latch": "   • Pin RETRY_DLY:            Conectar a GND (sin auto-retry)",
                "cap_nretry_line": "   • Contador (C_NRETRY):      {:.2f} nF ({})",
                "cap_nretry_str": "   • Pin NRETRY:               {}",
                "cap_int_ss_line": "   • Arranque suave interno:   ~{:.2f} ms (sin condensador)",
                "cap_int_retry_line": "   • Intervalo auto-retry:     ~{:.0f} ms (timer interno)",
                "cap_retry_rc_line": "   • Auto-retry RC ({}->{}):   R_RETRY={}{:.0f} kOhm (a VIN), C_RETRY={}{:.3f} uF ({:.0f} nF)",
                "cap_retry_rc_dis": "   • Resistencia descarga:     R_DIS={:.1f} kOhm (serie {} -> {})",
                "cap_retry_rc_delay": "   • Temporización RC:         tau={:.2f} ms, t_delay~{:.2f} ms (+ {:.1f} ms filtro)",
                "cap_retry_rc_cc": "   • Pin {} (modo CC):         Drenador abierto, pull-up {:.0f} kOhm a VIN",
                "cin_line": "   • Entrada Cin:              >= {:.1f} uF, >= {} V ({})",
                "cout_line": "   • Salida Cout:              >= {:.1f} uF, >= {} V ({})",
                "cout_max_line": "   • Cout máx (sin falso dis.): <= {:.0f} uF (t_blank=5 ms @ Vin_nom)",
                "inrush_line": "   • Corriente arranque est.:  {:.3f} A (Cout * Vin_nom / Tss)",
                "vdrop_line": "   • Caída tensión @ 100%:     {:.1f} mV (Rds_on={:.2f} mOhm @ 25°C)",
                "pd_line": "   • Disipación (25/85°C):     {:.3f} W / {:.3f} W",
                "pcb_line": "   • PCB: {}, cobre {}",
                "poly_area": "   • Polígono GND recomendado: {:.0f} mm² ({:.2f} cm²)",
                "tj_line": "   • Temp. unión T_j est.:     {:.1f} °C (a T_A=25°C)",
                "wiring_note_line": "   • Nota hoja de datos:       {}",
                "plot1_title": "{ic}: Corriente límite vs. {rname}",
                "plot1_fixed_title": "{ic}: Banda fija interna de corriente límite (sin resistencia)",
                "plot1_xlabel": "{rname} (kOhm)",
                "plot1_fixed_xlabel": "Tensión de operación Vin (V)",
                "plot1_ylabel": "I_lim (A)",
                "plot2_title": "{ic}: Corriente límite vs. temperatura de unión (-40°C a +125°C)",
                "plot2_xlabel": "Temperatura (°C)",
                "plot2_ylabel": "I_lim (A)",
                "plot3_title": "{ic}: Disipación del CI vs. carga (0% - 100% de Ilim_nom)",
                "plot3_xlabel": "Carga (%)",
                "plot3_ylabel": "Potencia disipada (W)",
                "leg_nom": "Nominal",
                "leg_band": "Banda Mín / Máx",
                "leg_op": "Punto de operación",
                "leg_25c": "T_J = 25 °C",
                "leg_85c": "T_J = 85 °C",
                "author_title": "Información del autor",
                "author_body": "VRXFILE-eFuse-IC-calc.py — Calculadora de componentes externos para CI eFuse\nCI compatibles: AP22653QW6-7, FPF2101 (obsolete), FPF2123 (obsolete), NPS4053GV-Q100, SIPQ32433BDN-T1E3, SLG59M1707V, TPS2557QDRB, TPS2561AQDRC, TPS259824ONRGE, TPS259850RQPR\n\nAutor: {author}\nEmail: {emails}\nVersión: {version}",
                "pdf_dialog_title": "Guardar informe PDF",
                "pdf_report_title": "Informe de cálculo CI eFuse {ic}",
                "pdf_meta_line": "Autor: {author} | Email: {emails} | Versión: {version} | Fecha: {date}",
                "pdf_inputs_header": "PARÁMETROS DE ENTRADA:",
                "pdf_results_header": "RESULTADOS DEL CÁLCULO:",
                "pdf_plots_title": "Curvas características {ic}",
                "pdf_specs_title": "{ic} — Tabla de especificaciones técnicas",
                "pdf_saved_title": "Informe PDF guardado",
                "pdf_saved_msg": "Informe PDF guardado correctamente en:\n{}",
                "pdf_error_title": "Error de exportación PDF",
                "pdf_error_msg": "No se pudo generar el informe PDF:\n{}",
                "specs_win_title": "Especificaciones técnicas CI — {ic}",
                "specs_col_param": "Parámetro",
                "specs_col_value": "Especificación",
                "specs_col_details": "Notas / Condiciones",
                "specs_btn_close": "CERRAR",
                "schematic_win_title": "Esquema típico de aplicación — {ic}",
                "schematic_title": "{ic} — Esquema típico de aplicación eFuse",
                "schematic_btn_save": "GUARDAR IMAGEN (PNG)",
                "schematic_btn_close": "CERRAR",
                "schematic_dialog_title": "Guardar imagen del esquema",
                "schematic_saved_title": "Esquema guardado",
                "schematic_saved_msg": "Imagen del esquema guardada correctamente en:\n{}",
                "schematic_error_title": "Error al exportar esquema",
                "schematic_error_msg": "No se pudo generar la imagen del esquema:\n{}",
                "sch_gnd_note": "Polígono térmico GND",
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
            "he": {
                "window_title": "מחשבון רכיבי eFuse — {ic}",
                "ic_frame": " בחירת רכיב eFuse ",
                "ic_label": "רכיב eFuse:",
                "mode_label": "מצב תקלה:",
                "input_frame": " פרמטרי כניסה ",
                "timers_frame": " התנעה רכה וטיימרים ",
                "pcb_frame": " פרמטרי PCB ",
                "res_frame": " תוצאות חישוב ",
                "vin_min": "מתח מינימלי Vin_min (V):",
                "vin_nom": "מתח נומינלי Vin_nom (V):",
                "vin_max": "מתח מקסימלי Vin_max (V):",
                "ilim_min": "זרם ניתוק מינ׳ Ilim_min (A):",
                "ilim_nom": "זרם ניתוק נומ׳ Ilim_nom (A):",
                "ilim_max": "זרם ניתוק מקס׳ Ilim_max (A):",
                "tss": "התנעה רכה Tss (ms):",
                "titimer": "טיימר עומס יתר T_ITIMER (ms):",
                "tretry": "השהיית ניסיון חוזר T_RETRY (ms):",
                "nretry_label": "מספר ניסיונות (NRETRY):",
                "layers_label": "מספר שכבות:",
                "copper_label": "עובי נחושת:",
                "layers_values": [
                    "שכבה 1", "2 שכבות", "4 שכבות", "6 שכבות",
                    "8 שכבות", "12 שכבות", "14 שכבות", "16 שכבות", "20 שכבות"
                ],
                "copper_values": ["0.5 oz (18 um)", "1 oz (35 um)", "2 oz (70 um)", "3 oz (105 um)"],
                "nretry_values": ["4 ניסיונות (Open)", "16 ניסיונות", "64 ניסיונות", "256 ניסיונות", "אינסוף (GND)"],
                "btn_calc": "חשב",
                "btn_clear": "נקה",
                "btn_exit": "יציאה",
                "btn_lang": "שפה: HE",
                "btn_theme": "ערכה",
                "theme_names": {
                    "dark": "כהה",
                    "light": "בהיר",
                    "gta-miami": "GTA (מיאמי)",
                    "fallout-pipboy": "Fallout (פיפ-בוי)",
                    "umbrella-corp": "Umbrella Corporation",
                    "metro-2033": "Metro 2033",
                },
                "btn_author": "מחבר",
                "btn_pdf": "דוח PDF",
                "btn_schematic": "סכמה (PNG)",
                "btn_specs": "מפרט IC",
                "cleared_msg": "התוצאות והגרפים נוקו.\nלחץ על «חשב» להרצת חישוב חדש.",
                "err_input_title": "שגיאת קלט",
                "err_vin_range": "המתח המינימלי (Vin_min) אינו יכול לעלות על המתח המקסימלי (Vin_max)!",
                "err_ilim_range": "הזרם המינימלי (Ilim_min) אינו יכול לעלות על הזרם המקסימלי (Ilim_max)!",
                "dielectric": "X7R או X5R (קרמי)",
                "sec1": "1. נגדי הגבלת זרם וניטור:",
                "sec2": "2. ניתוק תת-מתח (UVLO):",
                "sec3": "3. קבלי תזמון וקצב עלייה:",
                "sec4": "4. קבלי כניסה ויציאה (Cin / Cout):",
                "sec5": "5. פיזור חום ומשטח GND:",
                "fault_mode_line": "   • מצב תגובה לתקלה:        {}",
                "res_nom_line": "   • {} (עבור Ilim_nom):     {:.3f} kOhm ({:.1f} Ohm, 1%)",
                "res_range_line": "   • טווח {} [min..max]:     {:.3f} .. {:.3f} kOhm",
                "res_fixed_line": "   • סף פנימי קבוע:          0.20..0.40 A (0.30 A טיפ׳, ללא נגד)",
                "res_imon_line": "   • R_IMON (2.0 V FS @ Imax): {:.3f} kOhm (G={:.1f} uA/A)",
                "res_imon_shared": "   • יציאת IMON (פין ILIM):  V_ILIM = 0.60 V ב-Ilim_nom",
                "res_startup_ilim": "   • R_ILIM התנעה (N=1):     {:.3f} kOhm ({:.1f} Ohm, 1%; R_IREF=40.2 kOhm)",
                "uvlo_div_line": "   • R_UV1 (עליון, VIN-UVLO): {:.2f} kOhm (1%)",
                "uvlo_bot_line": "   • R_UV2 (תחתון, UVLO-GND): {:.2f} kOhm (1%, Vth={:.2f} V)",
                "uvlo_int_line": "   • לא נדרש (UVLO פנימי ~{:.2f} V טיפ׳)",
                "cap_ss_line": "   • התנעה רכה (C_SS):       {:.2f} nF (SR={:.2f} V/ms)",
                "cap_dvdt_line": "   • קצב עלייה (C_DVDT):     {:.2f} nF (SR={:.2f} V/ms)",
                "cap_itimer_line": "   • השהיה (C_ITIMER):       {:.2f} nF (T={:.1f} ms)",
                "cap_retry_line": "   • השהיית ניסיון (C_RETRY_DLY): {:.2f} nF (T={:.0f} ms)",
                "cap_retry_latch": "   • פין RETRY_DLY:          קצר ל-GND (ללא ניסיון חוזר)",
                "cap_nretry_line": "   • מונה ניסיונות (C_NRETRY): {:.2f} nF ({})",
                "cap_nretry_str": "   • פין NRETRY:             {}",
                "cap_int_ss_line": "   • התנעה רכה פנימית:      ~{:.2f} ms (ללא קבל)",
                "cap_int_retry_line": "   • מרווח ניסיון חוזר:      ~{:.0f} ms (טיימר פנימי)",
                "cap_retry_rc_line": "   • ניסיון חוזר RC ({}->{}): R_RETRY={}{:.0f} kOhm (ל-VIN), C_RETRY={}{:.3f} uF ({:.0f} nF)",
                "cap_retry_rc_dis": "   • נגד פריקה:              R_DIS={:.1f} kOhm (בטור {} -> {})",
                "cap_retry_rc_delay": "   • תזמון RC:               tau={:.2f} ms, t_delay~{:.2f} ms (+ {:.1f} ms סינון)",
                "cap_retry_rc_cc": "   • פין {} (מצב CC):        ניקוז פתוח, משיכה {:.0f} kOhm ל-VIN",
                "cin_line": "   • קבל כניסה Cin:          >= {:.1f} uF, >= {} V ({})",
                "cout_line": "   • קבל יציאה Cout:         >= {:.1f} uF, >= {} V ({})",
                "cout_max_line": "   • Cout מקס׳ (ללא שווא):   <= {:.0f} uF (t_blank=5 ms @ Vin_nom)",
                "inrush_line": "   • זרם התנעה משוער:        {:.3f} A (Cout * Vin_nom / Tss)",
                "vdrop_line": "   • מפל מתח @ 100%:         {:.1f} mV (Rds_on={:.2f} mOhm @ 25°C)",
                "pd_line": "   • פיזור הספק (25/85°C):   {:.3f} W / {:.3f} W",
                "pcb_line": "   • PCB: {}, נחושת {}",
                "poly_area": "   • משטח GND מומלץ:         {:.0f} mm² ({:.2f} cm²)",
                "tj_line": "   • טמפ׳ צומת T_j משוערת:   {:.1f} °C (ב-T_A=25°C)",
                "wiring_note_line": "   • הערת דף נתונים:         {}",
                "plot1_title": "{ic}: זרם ניתוק מול {rname}",
                "plot1_fixed_title": "{ic}: תחום זרם ניתוק פנימי קבוע (ללא נגד)",
                "plot1_xlabel": "{rname} (kOhm)",
                "plot1_fixed_xlabel": "מתח עבודה Vin (V)",
                "plot1_ylabel": "I_lim (A)",
                "plot2_title": "{ic}: זרם ניתוק מול טמפרטורת צומת (-40°C עד +125°C)",
                "plot2_xlabel": "טמפרטורה (°C)",
                "plot2_ylabel": "I_lim (A)",
                "plot3_title": "{ic}: פיזור הספק מול עומס (0% - 100% מ-Ilim_nom)",
                "plot3_xlabel": "עומס (%)",
                "plot3_ylabel": "פיזור הספק (W)",
                "leg_nom": "נומינלי",
                "leg_band": "תחום מינ׳ / מקס׳",
                "leg_op": "נקודת עבודה",
                "leg_25c": "T_J = 25 °C",
                "leg_85c": "T_J = 85 °C",
                "author_title": "פרטי המחבר",
                "author_body": "VRXFILE-eFuse-IC-calc.py — מחשבון רכיבים חיצוניים ל-eFuse IC\nרכיבים נתמכים: AP22653QW6-7, FPF2101 (obsolete), FPF2123 (obsolete), NPS4053GV-Q100, SIPQ32433BDN-T1E3, SLG59M1707V, TPS2557QDRB, TPS2561AQDRC, TPS259824ONRGE, TPS259850RQPR\n\nמחבר: {author}\nדוא״ל: {emails}\nגרסה: {version}",
                "pdf_dialog_title": "שמירת דוח PDF",
                "pdf_report_title": "דוח חישוב eFuse IC — {ic}",
                "pdf_meta_line": "מחבר: {author} | דוא״ל: {emails} | גרסה: {version} | תאריך: {date}",
                "pdf_inputs_header": "פרמטרי כניסה:",
                "pdf_results_header": "תוצאות חישוב:",
                "pdf_plots_title": "עקומות אופייניות {ic}",
                "pdf_specs_title": "{ic} — טבלת מפרט טכני",
                "pdf_saved_title": "דוח PDF נשמר",
                "pdf_saved_msg": "דוח ה-PDF נשמר בהצלחה בנתיב:\n{}",
                "pdf_error_title": "שגיאת ייצוא PDF",
                "pdf_error_msg": "לא ניתן ליצור את דוח ה-PDF:\n{}",
                "specs_win_title": "מפרט טכני של הרכיב — {ic}",
                "specs_col_param": "פרמטר",
                "specs_col_value": "מפרט",
                "specs_col_details": "הערות / תנאים",
                "specs_btn_close": "סגור",
                "schematic_win_title": "סכמת יישום טיפוסית — {ic}",
                "schematic_title": "{ic} — סכמת יישום טיפוסית ל-eFuse",
                "schematic_btn_save": "שמור תמונה (PNG)",
                "schematic_btn_close": "סגור",
                "schematic_dialog_title": "שמירת תמונת סכמה",
                "schematic_saved_title": "הסכמה נשמרה",
                "schematic_saved_msg": "תמונת הסכמה נשמרה בהצלחה בנתיב:\n{}",
                "schematic_error_title": "שגיאת ייצוא סכמה",
                "schematic_error_msg": "לא ניתן ליצור את תמונת הסכמה:\n{}",
                "sch_gnd_note": "משטח GND תרמי",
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
            "pl": {
                "window_title": "Kalkulator układów eFuse — {ic}",
                "ic_frame": " Wybór układu eFuse ",
                "ic_label": "Układ eFuse:",
                "mode_label": "Tryb awarii:",
                "input_frame": " Parametry wejściowe ",
                "timers_frame": " Miękki start i timery ",
                "pcb_frame": " Parametry PCB ",
                "res_frame": " Wyniki obliczeń ",
                "vin_min": "Napięcie min. Vin_min (V):",
                "vin_nom": "Napięcie nom. Vin_nom (V):",
                "vin_max": "Napięcie maks. Vin_max (V):",
                "ilim_min": "Prąd limitu min. Ilim_min (A):",
                "ilim_nom": "Prąd limitu nom. Ilim_nom (A):",
                "ilim_max": "Prąd limitu maks. Ilim_max (A):",
                "tss": "Miękki start Tss (ms):",
                "titimer": "Timer przeciążenia T_ITIMER (ms):",
                "tretry": "Opóźnienie restartu T_RETRY (ms):",
                "nretry_label": "Liczba prób (NRETRY):",
                "layers_label": "Liczba warstw:",
                "copper_label": "Grubość miedzi:",
                "layers_values": [
                    "1 warstwa", "2 warstwy", "4 warstwy", "6 warstw",
                    "8 warstw", "12 warstw", "14 warstw", "16 warstw", "20 warstw"
                ],
                "copper_values": ["0.5 oz (18 um)", "1 oz (35 um)", "2 oz (70 um)", "3 oz (105 um)"],
                "nretry_values": ["4 próby (Open)", "16 prób", "64 próby", "256 prób", "Bez limitu (GND)"],
                "btn_calc": "OBLICZ",
                "btn_clear": "WYCZYŚĆ",
                "btn_exit": "WYJŚCIE",
                "btn_lang": "JĘZYK: PL",
                "btn_theme": "MOTYW",
                "theme_names": {
                    "dark": "Ciemny",
                    "light": "Jasny",
                    "gta-miami": "GTA (Miami)",
                    "fallout-pipboy": "Fallout (Pip-Boy)",
                    "umbrella-corp": "Umbrella Corporation",
                    "metro-2033": "Metro 2033",
                },
                "btn_author": "AUTOR",
                "btn_pdf": "RAPORT PDF",
                "btn_schematic": "SCHEMAT (PNG)",
                "btn_specs": "SPECYFIKACJA IC",
                "cleared_msg": "Wyniki i wykresy wyczyszczone.\nKliknij «OBLICZ», aby wykonać obliczenia.",
                "err_input_title": "Błąd danych wejściowych",
                "err_vin_range": "Napięcie minimalne (Vin_min) nie może przekraczać maksymalnego (Vin_max)!",
                "err_ilim_range": "Prąd minimalny (Ilim_min) nie może przekraczać maksymalnego (Ilim_max)!",
                "dielectric": "X7R lub X5R (ceramiczny)",
                "sec1": "1. REZYSTORY LIMITU PRĄDU I MONITORA:",
                "sec2": "2. BLOKADA PODNAPIĘCIOWA (UVLO):",
                "sec3": "3. KONDENSATORY CZASOWE I dV/dt:",
                "sec4": "4. KONDENSATORY WEJŚCIOWE I WYJŚCIOWE (Cin / Cout):",
                "sec5": "5. ROZPRASZANIE CIEPŁA I POLIGON GND:",
                "fault_mode_line": "   • Tryb reakcji na awarię:   {}",
                "res_nom_line": "   • {} (dla Ilim_nom):        {:.3f} kOhm ({:.1f} Ohm, 1%)",
                "res_range_line": "   • Zakres {} [min..max]:     {:.3f} .. {:.3f} kOhm",
                "res_fixed_line": "   • Stały limit wewnętrzny:   0.20..0.40 A (0.30 A typ., bez rez.)",
                "res_imon_line": "   • R_IMON (2.0 V FS @ Imax): {:.3f} kOhm (G={:.1f} uA/A)",
                "res_imon_shared": "   • Wyjście IMON (pin ILIM):  V_ILIM = 0.60 V przy Ilim_nom",
                "res_startup_ilim": "   • R_ILIM rozruchu (N=1):    {:.3f} kOhm ({:.1f} Ohm, 1%; R_IREF=40.2 kOhm)",
                "uvlo_div_line": "   • R_UV1 (górny, VIN-UVLO):  {:.2f} kOhm (1%)",
                "uvlo_bot_line": "   • R_UV2 (dolny, UVLO-GND):  {:.2f} kOhm (1%, Vth={:.2f} V)",
                "uvlo_int_line": "   • Niewymagany (wewn. UVLO ~{:.2f} V typ.)",
                "cap_ss_line": "   • Miękki start (C_SS):      {:.2f} nF (SR={:.2f} V/ms)",
                "cap_dvdt_line": "   • Slew-rate (C_DVDT):       {:.2f} nF (SR={:.2f} V/ms)",
                "cap_itimer_line": "   • Blanking (C_ITIMER):      {:.2f} nF (T={:.1f} ms)",
                "cap_retry_line": "   • Opóźnienie (C_RETRY_DLY): {:.2f} nF (T={:.0f} ms)",
                "cap_retry_latch": "   • Pin RETRY_DLY:            Zewrzeć do GND (bez auto-retry)",
                "cap_nretry_line": "   • Licznik (C_NRETRY):       {:.2f} nF ({})",
                "cap_nretry_str": "   • Pin NRETRY:               {}",
                "cap_int_ss_line": "   • Wewnętrzny miękki start:  ~{:.2f} ms (bez kondensatora)",
                "cap_int_retry_line": "   • Okres auto-retry:         ~{:.0f} ms (wewn. timer)",
                "cap_retry_rc_line": "   • Auto-retry RC ({}->{}):   R_RETRY={}{:.0f} kOhm (do VIN), C_RETRY={}{:.3f} uF ({:.0f} nF)",
                "cap_retry_rc_dis": "   • Rezystor rozładowujący:   R_DIS={:.1f} kOhm (szereg {} -> {})",
                "cap_retry_rc_delay": "   • Czasy sieci RC:           tau={:.2f} ms, t_delay~{:.2f} ms (+ {:.1f} ms filtr)",
                "cap_retry_rc_cc": "   • Pin {} (tryb CC):         Otwarty dren, podciąganie {:.0f} kOhm do VIN",
                "cin_line": "   • Wejście Cin:              >= {:.1f} uF, >= {} V ({})",
                "cout_line": "   • Wyjście Cout:             >= {:.1f} uF, >= {} V ({})",
                "cout_max_line": "   • Maks. Cout (bez wył.):    <= {:.0f} uF (t_blank=5 ms @ Vin_nom)",
                "inrush_line": "   • Szac. prąd rozruchowy:    {:.3f} A (Cout * Vin_nom / Tss)",
                "vdrop_line": "   • Spadek napięcia @ 100%:   {:.1f} mV (Rds_on={:.2f} mOhm @ 25°C)",
                "pd_line": "   • Moc strat (25/85°C):      {:.3f} W / {:.3f} W",
                "pcb_line": "   • PCB: {}, miedź {}",
                "poly_area": "   • Zalecany poligon GND:     {:.0f} mm² ({:.2f} cm²)",
                "tj_line": "   • Szac. temp. złącza T_j:   {:.1f} °C (przy T_A=25°C)",
                "wiring_note_line": "   • Uwaga katalogowa:         {}",
                "plot1_title": "{ic}: Prąd zadziałania vs. {rname}",
                "plot1_fixed_title": "{ic}: Wewnętrzny stały zakres prądu (bez rezystora)",
                "plot1_xlabel": "{rname} (kOhm)",
                "plot1_fixed_xlabel": "Napięcie pracy Vin (V)",
                "plot1_ylabel": "I_lim (A)",
                "plot2_title": "{ic}: Prąd zadziałania vs. temperatura złącza (-40°C do +125°C)",
                "plot2_xlabel": "Temperatura (°C)",
                "plot2_ylabel": "I_lim (A)",
                "plot3_title": "{ic}: Moc strat układu vs. obciążenie (0% - 100% Ilim_nom)",
                "plot3_xlabel": "Obciążenie (%)",
                "plot3_ylabel": "Moc strat (W)",
                "leg_nom": "Nominalna",
                "leg_band": "Pasmo Min / Maks",
                "leg_op": "Punkt pracy",
                "leg_25c": "T_J = 25 °C",
                "leg_85c": "T_J = 85 °C",
                "author_title": "Informacje o autorze",
                "author_body": "VRXFILE-eFuse-IC-calc.py — Kalkulator elementów zewnętrznych układów eFuse\nObsługiwane układy: AP22653QW6-7, FPF2101 (obsolete), FPF2123 (obsolete), NPS4053GV-Q100, SIPQ32433BDN-T1E3, SLG59M1707V, TPS2557QDRB, TPS2561AQDRC, TPS259824ONRGE, TPS259850RQPR\n\nAutor: {author}\nEmail: {emails}\nWersja: {version}",
                "pdf_dialog_title": "Zapisz raport PDF",
                "pdf_report_title": "Raport obliczeń układu eFuse {ic}",
                "pdf_meta_line": "Autor: {author} | Email: {emails} | Wersja: {version} | Data: {date}",
                "pdf_inputs_header": "PARAMETRY WEJŚCIOWE:",
                "pdf_results_header": "WYNIKI OBLICZEŃ:",
                "pdf_plots_title": "Krzywe charakterystyczne {ic}",
                "pdf_specs_title": "{ic} — Tabela specyfikacji technicznych",
                "pdf_saved_title": "Raport PDF zapisany",
                "pdf_saved_msg": "Raport PDF został zapisany pomyślnie w:\n{}",
                "pdf_error_title": "Błąd eksportu PDF",
                "pdf_error_msg": "Nie udało się wygenerować raportu PDF:\n{}",
                "specs_win_title": "Specyfikacja techniczna IC — {ic}",
                "specs_col_param": "Parametr",
                "specs_col_value": "Specyfikacja",
                "specs_col_details": "Uwagi / Warunki",
                "specs_btn_close": "ZAMKNIJ",
                "schematic_win_title": "Typowy schemat aplikacyjny — {ic}",
                "schematic_title": "{ic} — Typowy schemat aplikacyjny eFuse",
                "schematic_btn_save": "ZAPISZ OBRAZ (PNG)",
                "schematic_btn_close": "ZAMKNIJ",
                "schematic_dialog_title": "Zapisz obraz schematu",
                "schematic_saved_title": "Schemat zapisany",
                "schematic_saved_msg": "Obraz schematu został zapisany pomyślnie w:\n{}",
                "schematic_error_title": "Błąd eksportu schematu",
                "schematic_error_msg": "Nie udało się wygenerować obrazu schematu:\n{}",
                "sch_gnd_note": "Termiczny poligon GND",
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
            "zh": {
                "window_title": "eFuse 芯片外围计算器 — {ic}",
                "ic_frame": " 选择 eFuse 芯片 ",
                "ic_label": "eFuse 芯片：",
                "mode_label": "故障模式：",
                "input_frame": " 输入参数 ",
                "timers_frame": " 软启动与定时器 ",
                "pcb_frame": " PCB 参数 ",
                "res_frame": " 计算结果 ",
                "vin_min": "最小输入电压 Vin_min (V)：",
                "vin_nom": "标称输入电压 Vin_nom (V)：",
                "vin_max": "最大输入电压 Vin_max (V)：",
                "ilim_min": "最小限流值 Ilim_min (A)：",
                "ilim_nom": "标称限流值 Ilim_nom (A)：",
                "ilim_max": "最大限流值 Ilim_max (A)：",
                "tss": "软启动时间 Tss (ms)：",
                "titimer": "过流消隐 T_ITIMER (ms)：",
                "tretry": "自动重试延时 T_RETRY (ms)：",
                "nretry_label": "重试次数 (NRETRY)：",
                "layers_label": "PCB 层数：",
                "copper_label": "铜箔厚度：",
                "layers_values": [
                    "1 层", "2 层", "4 层", "6 层",
                    "8 层", "12 层", "14 层", "16 层", "20 层"
                ],
                "copper_values": ["0.5 oz (18 um)", "1 oz (35 um)", "2 oz (70 um)", "3 oz (105 um)"],
                "nretry_values": ["4 次重试 (Open)", "16 次重试", "64 次重试", "256 次重试", "无限次 (GND)"],
                "btn_calc": "计算",
                "btn_clear": "清除",
                "btn_exit": "退出",
                "btn_lang": "语言: ZH",
                "btn_theme": "主题",
                "theme_names": {
                    "dark": "深色",
                    "light": "浅色",
                    "gta-miami": "GTA (迈阿密)",
                    "fallout-pipboy": "辐射 (哔哔小子)",
                    "umbrella-corp": "保护伞公司",
                    "metro-2033": "地铁 2033",
                },
                "btn_author": "作者",
                "btn_pdf": "PDF 报告",
                "btn_schematic": "原理图 (PNG)",
                "btn_specs": "芯片规格表",
                "cleared_msg": "结果与曲线已清除。\n点击“计算”重新生成计算结果。",
                "err_input_title": "输入错误",
                "err_vin_range": "最小电压 (Vin_min) 不能大于最大电压 (Vin_max)！",
                "err_ilim_range": "最小限流值 (Ilim_min) 不能大于最大限流值 (Ilim_max)！",
                "dielectric": "X7R 或 X5R（陶瓷）",
                "sec1": "1. 限流与电流监测电阻：",
                "sec2": "2. 欠压锁定 (UVLO)：",
                "sec3": "3. 定时与压摆率电容：",
                "sec4": "4. 输入与输出电容 (Cin / Cout)：",
                "sec5": "5. 散热功耗与 GND 铜皮：",
                "fault_mode_line": "   • 故障响应模式：            {}",
                "res_nom_line": "   • {} (对应 Ilim_nom)：      {:.3f} kOhm ({:.1f} Ohm, 1%)",
                "res_range_line": "   • {} 范围 [min..max]：      {:.3f} .. {:.3f} kOhm",
                "res_fixed_line": "   • 内部固定限流：            0.20..0.40 A (典型 0.30 A，无需电阻)",
                "res_imon_line": "   • R_IMON (2.0 V FS @ Imax)：{:.3f} kOhm (G={:.1f} uA/A)",
                "res_imon_shared": "   • IMON 输出 (ILIM 引脚)：   Ilim_nom 时 V_ILIM = 0.60 V",
                "res_startup_ilim": "   • 启动 R_ILIM (N=1)：       {:.3f} kOhm ({:.1f} Ohm, 1%; R_IREF=40.2 kOhm)",
                "uvlo_div_line": "   • R_UV1 (上拉，VIN-UVLO)：  {:.2f} kOhm (1%)",
                "uvlo_bot_line": "   • R_UV2 (下拉，UVLO-GND)：  {:.2f} kOhm (1%, Vth={:.2f} V)",
                "uvlo_int_line": "   • 无需外接（内部 UVLO 约 {:.2f} V 典型）",
                "cap_ss_line": "   • 软启动电容 (C_SS)：       {:.2f} nF (SR={:.2f} V/ms)",
                "cap_dvdt_line": "   • 压摆率电容 (C_DVDT)：     {:.2f} nF (SR={:.2f} V/ms)",
                "cap_itimer_line": "   • 消隐定时 (C_ITIMER)：     {:.2f} nF (T={:.1f} ms)",
                "cap_retry_line": "   • 重试延时 (C_RETRY_DLY)：  {:.2f} nF (T={:.0f} ms)",
                "cap_retry_latch": "   • RETRY_DLY 引脚：          短接至 GND（禁用自动重试）",
                "cap_nretry_line": "   • 重试计数 (C_NRETRY)：     {:.2f} nF ({})",
                "cap_nretry_str": "   • NRETRY 引脚：             {}",
                "cap_int_ss_line": "   • 内部软启动时间：          ~{:.2f} ms（无需外接电容）",
                "cap_int_retry_line": "   • 自动重试周期：            ~{:.0f} ms（内部定时）",
                "cap_retry_rc_line": "   • RC 自动重试 ({}->{})：    R_RETRY={}{:.0f} kOhm (至 VIN), C_RETRY={}{:.3f} uF ({:.0f} nF)",
                "cap_retry_rc_dis": "   • 放电限流电阻：            R_DIS={:.1f} kOhm (串联 {} -> {})",
                "cap_retry_rc_delay": "   • RC 定时参数：             tau={:.2f} ms, t_delay~{:.2f} ms (+ {:.1f} ms 消抖)",
                "cap_retry_rc_cc": "   • {} 引脚（恒流模式）：     开漏输出，{:.0f} kOhm 上拉至 VIN",
                "cin_line": "   • 输入电容 Cin：            >= {:.1f} uF, >= {} V ({})",
                "cout_line": "   • 输出电容 Cout：           >= {:.1f} uF, >= {} V ({})",
                "cout_max_line": "   • 最大允许 Cout（防误触发）：<= {:.0f} uF (t_blank=5 ms @ Vin_nom)",
                "inrush_line": "   • 估算浪涌电流：            {:.3f} A (Cout * Vin_nom / Tss)",
                "vdrop_line": "   • 满载压降 @ 100%：         {:.1f} mV (Rds_on={:.2f} mOhm @ 25°C)",
                "pd_line": "   • 功耗 (25/85°C)：          {:.3f} W / {:.3f} W",
                "pcb_line": "   • PCB：{}，铜厚 {}",
                "poly_area": "   • 建议 GND 散热铜皮面积：   {:.0f} mm² ({:.2f} cm²)",
                "tj_line": "   • 估算结温 T_j：            {:.1f} °C (T_A=25°C)",
                "wiring_note_line": "   • 手册接线提示：            {}",
                "plot1_title": "{ic}: 限流阈值 vs. {rname}",
                "plot1_fixed_title": "{ic}: 内部固定限流范围（无外部电阻）",
                "plot1_xlabel": "{rname} (kOhm)",
                "plot1_fixed_xlabel": "工作电压 Vin (V)",
                "plot1_ylabel": "I_lim (A)",
                "plot2_title": "{ic}: 限流阈值 vs. 结温 (-40°C 至 +125°C)",
                "plot2_xlabel": "温度 (°C)",
                "plot2_ylabel": "I_lim (A)",
                "plot3_title": "{ic}: 芯片功耗 vs. 负载 (0% - 100% Ilim_nom)",
                "plot3_xlabel": "负载 (%)",
                "plot3_ylabel": "功耗 (W)",
                "leg_nom": "标称值",
                "leg_band": "最小 / 最大范围",
                "leg_op": "当前工作点",
                "leg_25c": "T_J = 25 °C",
                "leg_85c": "T_J = 85 °C",
                "author_title": "作者信息",
                "author_body": "VRXFILE-eFuse-IC-calc.py — eFuse 芯片外围元件计算器\n支持芯片：AP22653QW6-7, FPF2101 (obsolete), FPF2123 (obsolete), NPS4053GV-Q100, SIPQ32433BDN-T1E3, SLG59M1707V, TPS2557QDRB, TPS2561AQDRC, TPS259824ONRGE, TPS259850RQPR\n\n作者：{author}\n邮箱：{emails}\n版本：{version}",
                "pdf_dialog_title": "保存 PDF 报告",
                "pdf_report_title": "eFuse 芯片计算报告 {ic}",
                "pdf_meta_line": "作者：{author} | 邮箱：{emails} | 版本：{version} | 日期：{date}",
                "pdf_inputs_header": "输入参数：",
                "pdf_results_header": "计算结果：",
                "pdf_plots_title": "{ic} 特性曲线",
                "pdf_specs_title": "{ic} — 技术规格表",
                "pdf_saved_title": "PDF 报告已保存",
                "pdf_saved_msg": "PDF 报告已成功保存至：\n{}",
                "pdf_error_title": "PDF 导出错误",
                "pdf_error_msg": "无法生成 PDF 报告：\n{}",
                "specs_win_title": "芯片技术规格表 — {ic}",
                "specs_col_param": "参数",
                "specs_col_value": "规格",
                "specs_col_details": "说明 / 条件",
                "specs_btn_close": "关闭",
                "schematic_win_title": "典型应用原理图 — {ic}",
                "schematic_title": "{ic} — eFuse 典型应用原理图",
                "schematic_btn_save": "保存图片 (PNG)",
                "schematic_btn_close": "关闭",
                "schematic_dialog_title": "保存原理图图片",
                "schematic_saved_title": "原理图已保存",
                "schematic_saved_msg": "原理图图片已成功保存至：\n{}",
                "schematic_error_title": "原理图导出错误",
                "schematic_error_msg": "无法生成原理图图片：\n{}",
                "sch_gnd_note": "GND 散热铜皮",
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
            "ar": {
                "window_title": "حاسبة شرائح eFuse — {ic}",
                "ic_frame": " اختيار شريحة eFuse ",
                "ic_label": "شريحة eFuse:",
                "mode_label": "وضع العطل:",
                "input_frame": " معاملات الإدخال ",
                "timers_frame": " البدء الناعم والمؤقتات ",
                "pcb_frame": " معاملات لوحة PCB ",
                "res_frame": " نتائج الحساب ",
                "vin_min": "أدنى جهد Vin_min (V):",
                "vin_nom": "الجهد الاسمي Vin_nom (V):",
                "vin_max": "أقصى جهد Vin_max (V):",
                "ilim_min": "أدنى تيار فصل Ilim_min (A):",
                "ilim_nom": "تيار الفصل الاسمي Ilim_nom (A):",
                "ilim_max": "أقصى تيار فصل Ilim_max (A):",
                "tss": "البدء الناعم Tss (ms):",
                "titimer": "مؤقت الحجب T_ITIMER (ms):",
                "tretry": "تأخير الإعادة T_RETRY (ms):",
                "nretry_label": "عدد المحاولات (NRETRY):",
                "layers_label": "عدد الطبقات:",
                "copper_label": "سماكة النحاس:",
                "layers_values": [
                    "طبقة 1", "طبقتان", "4 طبقات", "6 طبقات",
                    "8 طبقات", "12 طبقة", "14 طبقة", "16 طبقة", "20 طبقة"
                ],
                "copper_values": ["0.5 oz (18 um)", "1 oz (35 um)", "2 oz (70 um)", "3 oz (105 um)"],
                "nretry_values": ["4 محاولات (Open)", "16 محاولة", "64 محاولة", "256 محاولة", "لا نهائي (GND)"],
                "btn_calc": "احسب",
                "btn_clear": "مسح",
                "btn_exit": "خروج",
                "btn_lang": "اللغة: AR",
                "btn_theme": "السمة",
                "theme_names": {
                    "dark": "داكن",
                    "light": "فاتح",
                    "gta-miami": "GTA (ميامي)",
                    "fallout-pipboy": "Fallout (بيب-بوي)",
                    "umbrella-corp": "Umbrella Corporation",
                    "metro-2033": "Metro 2033",
                },
                "btn_author": "المؤلف",
                "btn_pdf": "تقرير PDF",
                "btn_schematic": "المخطط (PNG)",
                "btn_specs": "مواصفات IC",
                "cleared_msg": "تم مسح النتائج والمنحنيات.\nاضغط على «احسب» لإجراء الحساب من جديد.",
                "err_input_title": "خطأ في الإدخال",
                "err_vin_range": "لا يمكن أن يتجاوز الجهد الأدنى (Vin_min) الجهد الأقصى (Vin_max)!",
                "err_ilim_range": "لا يمكن أن يتجاوز التيار الأدنى (Ilim_min) التيار الأقصى (Ilim_max)!",
                "dielectric": "X7R أو X5R (سيراميك)",
                "sec1": "1. مقاومات حد التيار والمراقبة:",
                "sec2": "2. قفل انخفاض الجهد (UVLO):",
                "sec3": "3. مكثفات التوقيت ومعدل الصعود:",
                "sec4": "4. مكثفات الدخل والخرج (Cin / Cout):",
                "sec5": "5. تبديد الحرارة ومساحة GND:",
                "fault_mode_line": "   • وضع الاستجابة للعطل:      {}",
                "res_nom_line": "   • {} (عند Ilim_nom):        {:.3f} kOhm ({:.1f} Ohm, 1%)",
                "res_range_line": "   • نطاق {} [min..max]:       {:.3f} .. {:.3f} kOhm",
                "res_fixed_line": "   • حد داخلي ثابت:            0.20..0.40 A (0.30 A نموذجي، بدون مقاومة)",
                "res_imon_line": "   • R_IMON (2.0 V FS @ Imax): {:.3f} kOhm (G={:.1f} uA/A)",
                "res_imon_shared": "   • خرج IMON (طرف ILIM):      V_ILIM = 0.60 V عند Ilim_nom",
                "res_startup_ilim": "   • R_ILIM للبدء (N=1):       {:.3f} kOhm ({:.1f} Ohm, 1%; R_IREF=40.2 kOhm)",
                "uvlo_div_line": "   • R_UV1 (علوي، VIN-UVLO):   {:.2f} kOhm (1%)",
                "uvlo_bot_line": "   • R_UV2 (سفلي، UVLO-GND):   {:.2f} kOhm (1%, Vth={:.2f} V)",
                "uvlo_int_line": "   • غير مطلوب (UVLO داخلي ~{:.2f} V نموذجي)",
                "cap_ss_line": "   • البدء الناعم (C_SS):      {:.2f} nF (SR={:.2f} V/ms)",
                "cap_dvdt_line": "   • معدل الصعود (C_DVDT):     {:.2f} nF (SR={:.2f} V/ms)",
                "cap_itimer_line": "   • الحجب (C_ITIMER):         {:.2f} nF (T={:.1f} ms)",
                "cap_retry_line": "   • التأخير (C_RETRY_DLY):    {:.2f} nF (T={:.0f} ms)",
                "cap_retry_latch": "   • طرف RETRY_DLY:            وصل إلى GND (بدون إعادة تلقائية)",
                "cap_nretry_line": "   • العداد (C_NRETRY):        {:.2f} nF ({})",
                "cap_nretry_str": "   • طرف NRETRY:               {}",
                "cap_int_ss_line": "   • بدء ناعم داخلي:           ~{:.2f} ms (بدون مكثف)",
                "cap_int_retry_line": "   • فاصل الإعادة التلقائية:   ~{:.0f} ms (مؤقت داخلي)",
                "cap_retry_rc_line": "   • إعادة RC ({}->{}):        R_RETRY={}{:.0f} kOhm (إلى VIN), C_RETRY={}{:.3f} uF ({:.0f} nF)",
                "cap_retry_rc_dis": "   • مقاومة التفريغ:           R_DIS={:.1f} kOhm (تسلسل {} -> {})",
                "cap_retry_rc_delay": "   • توقيت RC:                 tau={:.2f} ms, t_delay~{:.2f} ms (+ {:.1f} ms تصفية)",
                "cap_retry_rc_cc": "   • طرف {} (وضع CC):          مصرف مفتوح، رفع {:.0f} kOhm إلى VIN",
                "cin_line": "   • مكثف الدخل Cin:           >= {:.1f} uF, >= {} V ({})",
                "cout_line": "   • مكثف الخرج Cout:          >= {:.1f} uF, >= {} V ({})",
                "cout_max_line": "   • أقصى Cout (دون فصل خاطئ): <= {:.0f} uF (t_blank=5 ms @ Vin_nom)",
                "inrush_line": "   • تيار البدء المقدر:        {:.3f} A (Cout * Vin_nom / Tss)",
                "vdrop_line": "   • هبوط الجهد @ 100%:        {:.1f} mV (Rds_on={:.2f} mOhm @ 25°C)",
                "pd_line": "   • القدرة المبددة (25/85°C): {:.3f} W / {:.3f} W",
                "pcb_line": "   • PCB: {}, نحاس {}",
                "poly_area": "   • مساحة GND الموصى بها:     {:.0f} mm² ({:.2f} cm²)",
                "tj_line": "   • حرارة الوصلة T_j المقدرة: {:.1f} °C (عند T_A=25°C)",
                "wiring_note_line": "   • ملاحظة ورقة البيانات:     {}",
                "plot1_title": "{ic}: تيار الفصل مقابل {rname}",
                "plot1_fixed_title": "{ic}: نطاق تيار الفصل الداخلي الثابت (بدون مقاومة)",
                "plot1_xlabel": "{rname} (kOhm)",
                "plot1_fixed_xlabel": "جهد التشغيل Vin (V)",
                "plot1_ylabel": "I_lim (A)",
                "plot2_title": "{ic}: تيار الفصل مقابل حرارة الوصلة (-40°C إلى +125°C)",
                "plot2_xlabel": "درجة الحرارة (°C)",
                "plot2_ylabel": "I_lim (A)",
                "plot3_title": "{ic}: القدرة المبددة مقابل الحمل (0% - 100% من Ilim_nom)",
                "plot3_xlabel": "الحمل (%)",
                "plot3_ylabel": "القدرة المبددة (W)",
                "leg_nom": "اسمي",
                "leg_band": "نطاق أدنى / أقصى",
                "leg_op": "نقطة التشغيل",
                "leg_25c": "T_J = 25 °C",
                "leg_85c": "T_J = 85 °C",
                "author_title": "معلومات المؤلف",
                "author_body": "VRXFILE-eFuse-IC-calc.py — حاسبة المكونات الخارجية لشرائح eFuse\nالشرائح المدعومة: AP22653QW6-7, FPF2101 (obsolete), FPF2123 (obsolete), NPS4053GV-Q100, SIPQ32433BDN-T1E3, SLG59M1707V, TPS2557QDRB, TPS2561AQDRC, TPS259824ONRGE, TPS259850RQPR\n\nالمؤلف: {author}\nالبريد الإلكتروني: {emails}\nالإصدار: {version}",
                "pdf_dialog_title": "حفظ تقرير PDF",
                "pdf_report_title": "تقرير حساب شريحة eFuse {ic}",
                "pdf_meta_line": "المؤلف: {author} | البريد: {emails} | الإصدار: {version} | التاريخ: {date}",
                "pdf_inputs_header": "معاملات الإدخال:",
                "pdf_results_header": "نتائج الحساب:",
                "pdf_plots_title": "المنحنيات المميزة {ic}",
                "pdf_specs_title": "{ic} — جدول المواصفات الفنية",
                "pdf_saved_title": "تم حفظ تقرير PDF",
                "pdf_saved_msg": "تم حفظ تقرير PDF بنجاح في:\n{}",
                "pdf_error_title": "خطأ في تصدير PDF",
                "pdf_error_msg": "تعذر إنشاء تقرير PDF:\n{}",
                "specs_win_title": "المواصفات الفنية للشريحة — {ic}",
                "specs_col_param": "المعامل",
                "specs_col_value": "المواصفة",
                "specs_col_details": "الملاحظات / الشروط",
                "specs_btn_close": "إغلاق",
                "schematic_win_title": "المخطط التطبيقي النموذجي — {ic}",
                "schematic_title": "{ic} — المخطط التطبيقي النموذجي لـ eFuse",
                "schematic_btn_save": "حفظ الصورة (PNG)",
                "schematic_btn_close": "إغلاق",
                "schematic_dialog_title": "حفظ صورة المخطط",
                "schematic_saved_title": "تم حفظ المخطط",
                "schematic_saved_msg": "تم حفظ صورة المخطط بنجاح في:\n{}",
                "schematic_error_title": "خطأ في تصدير المخطط",
                "schematic_error_msg": "تعذر إنشاء صورة المخطط:\n{}",
                "sch_gnd_note": "مساحة GND الحرارية",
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
            "fa": {
                "window_title": "ماشین‌حساب تراشه eFuse — {ic}",
                "ic_frame": " انتخاب تراشه eFuse ",
                "ic_label": "تراشه eFuse:",
                "mode_label": "حالت خطا:",
                "input_frame": " پارامترهای ورودی ",
                "timers_frame": " راه‌اندازی نرم و تایمرها ",
                "pcb_frame": " پارامترهای PCB ",
                "res_frame": " نتایج محاسبه ",
                "vin_min": "حداقل ولتاژ Vin_min (V):",
                "vin_nom": "ولتاژ نامی Vin_nom (V):",
                "vin_max": "حداکثر ولتاژ Vin_max (V):",
                "ilim_min": "حداقل جریان قطع Ilim_min (A):",
                "ilim_nom": "جریان قطع نامی Ilim_nom (A):",
                "ilim_max": "حداکثر جریان قطع Ilim_max (A):",
                "tss": "راه‌اندازی نرم Tss (ms):",
                "titimer": "تایمر اضافه‌جریان T_ITIMER (ms):",
                "tretry": "تأخیر تلاش مجدد T_RETRY (ms):",
                "nretry_label": "تعداد تلاش (NRETRY):",
                "layers_label": "تعداد لایه‌ها:",
                "copper_label": "ضخامت مس:",
                "layers_values": [
                    "1 لایه", "2 لایه", "4 لایه", "6 لایه",
                    "8 لایه", "12 لایه", "14 لایه", "16 لایه", "20 لایه"
                ],
                "copper_values": ["0.5 oz (18 um)", "1 oz (35 um)", "2 oz (70 um)", "3 oz (105 um)"],
                "nretry_values": ["4 تلاش (Open)", "16 تلاش", "64 تلاش", "256 تلاش", "نامحدود (GND)"],
                "btn_calc": "محاسبه",
                "btn_clear": "پاک کردن",
                "btn_exit": "خروج",
                "btn_lang": "زبان: FA",
                "btn_theme": "پوسته",
                "theme_names": {
                    "dark": "تیره",
                    "light": "روشن",
                    "gta-miami": "GTA (میامی)",
                    "fallout-pipboy": "Fallout (پیپ-بوی)",
                    "umbrella-corp": "Umbrella Corporation",
                    "metro-2033": "Metro 2033",
                },
                "btn_author": "نویسنده",
                "btn_pdf": "گزارش PDF",
                "btn_schematic": "شماتیک (PNG)",
                "btn_specs": "مشخصات IC",
                "cleared_msg": "نتایج و نمودارها پاک شدند.\nبرای انجام محاسبه روی «محاسبه» کلیک کنید.",
                "err_input_title": "خطای ورودی",
                "err_vin_range": "حداقل ولتاژ (Vin_min) نمی‌تواند از حداکثر ولتاژ (Vin_max) بیشتر باشد!",
                "err_ilim_range": "حداقل جریان (Ilim_min) نمی‌تواند از حداکثر جریان (Ilim_max) بیشتر باشد!",
                "dielectric": "X7R یا X5R (سرامیکی)",
                "sec1": "1. مقاومت‌های حد جریان و پایش:",
                "sec2": "2. قفل افت ولتاژ (UVLO):",
                "sec3": "3. خازن‌های زمان‌بندی و شیب:",
                "sec4": "4. خازن‌های ورودی و خروجی (Cin / Cout):",
                "sec5": "5. تلفات حرارتی و سطح GND:",
                "fault_mode_line": "   • حالت پاسخ به خطا:        {}",
                "res_nom_line": "   • {} (برای Ilim_nom):       {:.3f} kOhm ({:.1f} Ohm, 1%)",
                "res_range_line": "   • بازه {} [min..max]:       {:.3f} .. {:.3f} kOhm",
                "res_fixed_line": "   • محدودیت ثابت داخلی:       0.20..0.40 A (0.30 A معمول، بدون مقاومت)",
                "res_imon_line": "   • R_IMON (2.0 V FS @ Imax): {:.3f} kOhm (G={:.1f} uA/A)",
                "res_imon_shared": "   • خروجی IMON (پایه ILIM):   V_ILIM = 0.60 V در Ilim_nom",
                "res_startup_ilim": "   • R_ILIM راه‌اندازی (N=1):  {:.3f} kOhm ({:.1f} Ohm, 1%; R_IREF=40.2 kOhm)",
                "uvlo_div_line": "   • R_UV1 (بالا، VIN-UVLO):   {:.2f} kOhm (1%)",
                "uvlo_bot_line": "   • R_UV2 (پایین، UVLO-GND):  {:.2f} kOhm (1%, Vth={:.2f} V)",
                "uvlo_int_line": "   • غیرضروری (UVLO داخلی ~{:.2f} V معمول)",
                "cap_ss_line": "   • راه‌اندازی نرم (C_SS):    {:.2f} nF (SR={:.2f} V/ms)",
                "cap_dvdt_line": "   • کنترل شیب (C_DVDT):       {:.2f} nF (SR={:.2f} V/ms)",
                "cap_itimer_line": "   • تایمر اضافه‌جریان (C_ITIMER): {:.2f} nF (T={:.1f} ms)",
                "cap_retry_line": "   • تأخیر تلاش مجدد (C_RETRY_DLY): {:.2f} nF (T={:.0f} ms)",
                "cap_retry_latch": "   • پایه RETRY_DLY:           اتصال به GND (بدون تلاش مجدد)",
                "cap_nretry_line": "   • شمارنده (C_NRETRY):       {:.2f} nF ({})",
                "cap_nretry_str": "   • پایه NRETRY:              {}",
                "cap_int_ss_line": "   • راه‌اندازی نرم داخلی:     ~{:.2f} ms (بدون خازن)",
                "cap_int_retry_line": "   • بازه تلاش مجدد خودکار:    ~{:.0f} ms (تایمر داخلی)",
                "cap_retry_rc_line": "   • تلاش مجدد RC ({}->{}):    R_RETRY={}{:.0f} kOhm (به VIN), C_RETRY={}{:.3f} uF ({:.0f} nF)",
                "cap_retry_rc_dis": "   • مقاومت تخلیه:             R_DIS={:.1f} kOhm (سری {} -> {})",
                "cap_retry_rc_delay": "   • زمان‌بندی RC:             tau={:.2f} ms, t_delay~{:.2f} ms (+ {:.1f} ms فیلتر)",
                "cap_retry_rc_cc": "   • پایه {} (حالت CC):        درین باز، بالاکش {:.0f} kOhm به VIN",
                "cin_line": "   • خازن ورودی Cin:           >= {:.1f} uF, >= {} V ({})",
                "cout_line": "   • خازن خروجی Cout:          >= {:.1f} uF, >= {} V ({})",
                "cout_max_line": "   • حداکثر Cout (بدون قطع کاذب): <= {:.0f} uF (t_blank=5 ms @ Vin_nom)",
                "inrush_line": "   • جریان هجومی تخمینی:       {:.3f} A (Cout * Vin_nom / Tss)",
                "vdrop_line": "   • افت ولتاژ @ 100%:         {:.1f} mV (Rds_on={:.2f} mOhm @ 25°C)",
                "pd_line": "   • تلفات توان (25/85°C):     {:.3f} W / {:.3f} W",
                "pcb_line": "   • PCB: {}, مس {}",
                "poly_area": "   • سطح مس GND پیشنهادی:      {:.0f} mm² ({:.2f} cm²)",
                "tj_line": "   • دمای پیوند T_j تخمینی:    {:.1f} °C (در T_A=25°C)",
                "wiring_note_line": "   • نکته دیتاشیت:             {}",
                "plot1_title": "{ic}: جریان قطع بر حسب {rname}",
                "plot1_fixed_title": "{ic}: بازه ثابت داخلی جریان قطع (بدون مقاومت)",
                "plot1_xlabel": "{rname} (kOhm)",
                "plot1_fixed_xlabel": "ولتاژ کاری Vin (V)",
                "plot1_ylabel": "I_lim (A)",
                "plot2_title": "{ic}: جریان قطع بر حسب دمای پیوند (-40°C تا +125°C)",
                "plot2_xlabel": "دما (°C)",
                "plot2_ylabel": "I_lim (A)",
                "plot3_title": "{ic}: تلفات توان بر حسب بار (0% - 100% از Ilim_nom)",
                "plot3_xlabel": "بار (%)",
                "plot3_ylabel": "تلفات توان (W)",
                "leg_nom": "نامی",
                "leg_band": "باند حداقل / حداکثر",
                "leg_op": "نقطه کاری",
                "leg_25c": "T_J = 25 °C",
                "leg_85c": "T_J = 85 °C",
                "author_title": "اطلاعات نویسنده",
                "author_body": "VRXFILE-eFuse-IC-calc.py — ماشین‌حساب قطعات خارجی تراشه‌های eFuse\nتراشه‌های پشتیبانی‌شده: AP22653QW6-7, FPF2101 (obsolete), FPF2123 (obsolete), NPS4053GV-Q100, SIPQ32433BDN-T1E3, SLG59M1707V, TPS2557QDRB, TPS2561AQDRC, TPS259824ONRGE, TPS259850RQPR\n\nنویسنده: {author}\nایمیل: {emails}\nنسخه: {version}",
                "pdf_dialog_title": "ذخیره گزارش PDF",
                "pdf_report_title": "گزارش محاسبه تراشه eFuse {ic}",
                "pdf_meta_line": "نویسنده: {author} | ایمیل: {emails} | نسخه: {version} | تاریخ: {date}",
                "pdf_inputs_header": "پارامترهای ورودی:",
                "pdf_results_header": "نتایج محاسبه:",
                "pdf_plots_title": "نمودارهای مشخصه {ic}",
                "pdf_specs_title": "{ic} — جدول مشخصات فنی",
                "pdf_saved_title": "گزارش PDF ذخیره شد",
                "pdf_saved_msg": "گزارش PDF با موفقیت در مسیر زیر ذخیره شد:\n{}",
                "pdf_error_title": "خطای خروجی PDF",
                "pdf_error_msg": "تولید گزارش PDF ممکن نشد:\n{}",
                "specs_win_title": "مشخصات فنی تراشه — {ic}",
                "specs_col_param": "پارامتر",
                "specs_col_value": "مشخصه",
                "specs_col_details": "توضیحات / شرایط",
                "specs_btn_close": "بستن",
                "schematic_win_title": "شماتیک کاربردی استاندارد — {ic}",
                "schematic_title": "{ic} — شماتیک کاربردی استاندارد eFuse",
                "schematic_btn_save": "ذخیره تصویر (PNG)",
                "schematic_btn_close": "بستن",
                "schematic_dialog_title": "ذخیره تصویر شماتیک",
                "schematic_saved_title": "شماتیک ذخیره شد",
                "schematic_saved_msg": "تصویر شماتیک با موفقیت در مسیر زیر ذخیره شد:\n{}",
                "schematic_error_title": "خطای خروجی شماتیک",
                "schematic_error_msg": "تولید تصویر شماتیک ممکن نشد:\n{}",
                "sch_gnd_note": "سطح مس حرارتی GND",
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
        }

    def setup_styles(self):
        """Configure ttk widget theme and active theme color styling for comboboxes and tables."""
        style = ttk.Style()
        style.theme_use("clam")
        style.configure("TCombobox",
                        fieldbackground=self.entry_bg,
                        background=self.blue_color,
                        foreground=self.fg_color,
                        arrowcolor=self.accent_fg,
                        bordercolor=self.blue_color)
        style.map("TCombobox",
                  fieldbackground=[("readonly", self.entry_bg), ("disabled", self.entry_disabled_bg)],
                  foreground=[("readonly", self.fg_color), ("disabled", self.entry_disabled_fg)],
                  selectbackground=[("readonly", self.blue_color)],
                  selectforeground=[("readonly", self.accent_fg)])
        style.configure("Specs.Treeview",
                        background=self.tree_bg,
                        fieldbackground=self.tree_bg,
                        foreground=self.tree_fg,
                        rowheight=28,
                        font=("Consolas", 9))
        style.configure("Specs.Treeview.Heading",
                        background=self.blue_color,
                        foreground=self.accent_fg,
                        font=("Segoe UI", 9, "bold"))
        style.map("Specs.Treeview",
                  background=[("selected", self.tree_select_bg)],
                  foreground=[("selected", self.tree_select_fg)])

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

        self.btn_lang = tk.Button(btn_frame_extra, text=self.get_lang_button_text(), bg=self.blue_color, fg=self.accent_fg,
                                  activebackground=self.blue_active, activeforeground=self.accent_fg,
                                  font=("Segoe UI", 8, "bold"), bd=0, pady=5, cursor="hand2",
                                  command=self.show_lang_menu)
        self.btn_lang.pack(side=tk.LEFT, expand=True, fill=tk.X, padx=(0, 3))

        self.btn_theme = tk.Button(btn_frame_extra, text=self.get_theme_button_text(), bg=self.blue_color, fg=self.accent_fg,
                                   activebackground=self.blue_active, activeforeground=self.accent_fg,
                                   font=("Segoe UI", 8, "bold"), bd=0, pady=5, cursor="hand2",
                                   command=self.show_theme_menu)
        self.btn_theme.pack(side=tk.LEFT, expand=True, fill=tk.X, padx=3)

        self.btn_author = tk.Button(btn_frame_extra, text=t["btn_author"], bg=self.blue_color, fg=self.accent_fg,
                                    activebackground=self.blue_active, activeforeground=self.accent_fg,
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

    def get_lang_button_text(self):
        """Return the localized language selector button label with dropdown indicator."""
        t = self.translations[self.lang]
        return f"{t['btn_lang']} ▾"

    def show_lang_menu(self):
        """Display a popup menu below the Language button allowing direct selection of any of the 6 UI languages."""
        menu = tk.Menu(
            self.root,
            tearoff=0,
            bg=self.entry_bg,
            fg=self.fg_color,
            activebackground=self.blue_color,
            activeforeground=self.accent_fg,
            font=("Segoe UI", 9, "bold"),
        )
        for lang_code in self.lang_order:
            label = self.lang_names[lang_code]
            prefix = "✓ " if lang_code == self.lang else "   "
            menu.add_command(
                label=f"{prefix}{label}",
                command=lambda code=lang_code: self.set_language(code),
            )
        x = self.btn_lang.winfo_rootx()
        y = self.btn_lang.winfo_rooty() + self.btn_lang.winfo_height()
        menu.tk_popup(x, y)

    def set_language(self, new_lang):
        """Switch UI localization to the specified language code while preserving selected dropdown indices."""
        if new_lang not in self.translations or new_lang == self.lang:
            return
        old_lang = self.lang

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
        self.btn_lang.config(text=self.get_lang_button_text())
        self.btn_theme.config(text=self.get_theme_button_text())
        self.btn_author.config(text=t["btn_author"])
        self.btn_pdf.config(text=t["btn_pdf"])
        self.btn_schematic.config(text=t["btn_schematic"])
        self.btn_specs.config(text=t["btn_specs"])

        if self.is_cleared:
            self.clear_results()
        else:
            self.calculate()

    def toggle_language(self):
        """Cycle UI localization to the next language in the supported 6-language order."""
        idx = self.lang_order.index(self.lang) if self.lang in self.lang_order else 0
        next_lang = self.lang_order[(idx + 1) % len(self.lang_order)]
        self.set_language(next_lang)

    def get_theme_button_text(self):
        """Return the localized theme selector button label."""
        t = self.translations[self.lang]
        return f"{t['btn_theme']} ▾"

    def show_theme_menu(self):
        """Display a popup menu below the Theme button allowing direct selection of any of the 6 UI themes."""
        t = self.translations[self.lang]
        menu = tk.Menu(
            self.root,
            tearoff=0,
            bg=self.entry_bg,
            fg=self.fg_color,
            activebackground=self.blue_color,
            activeforeground=self.accent_fg,
            font=("Segoe UI", 9, "bold"),
        )
        for theme_key in self.theme_order:
            label = t["theme_names"][theme_key]
            prefix = "✓ " if theme_key == self.theme else "   "
            menu.add_command(
                label=f"{prefix}{label}",
                command=lambda k=theme_key: self.set_theme(k),
            )
        x = self.btn_theme.winfo_rootx()
        y = self.btn_theme.winfo_rooty() + self.btn_theme.winfo_height()
        menu.tk_popup(x, y)

    def set_theme(self, theme_name):
        """Switch the desktop application UI to the requested theme key and refresh all widgets and plots."""
        if theme_name in self.themes:
            self.theme = theme_name
            self.apply_theme()

    def apply_theme(self):
        """Apply the active UI theme palette across all Tkinter widgets, styles, and live plots."""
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
            lframe.configure(bg=self.bg_color, fg=self.fg_color, highlightbackground=self.blue_color)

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
                highlightbackground=self.blue_color,
                highlightcolor=self.blue_color,
            )
            scale.configure(
                bg=self.bg_color,
                fg=self.fg_color,
                troughcolor=self.entry_bg,
                activebackground=self.blue_color,
            )

        for accent_btn in (self.btn_lang, self.btn_theme, self.btn_author):
            accent_btn.configure(
                bg=self.blue_color,
                fg=self.accent_fg,
                activebackground=self.blue_active,
                activeforeground=self.accent_fg,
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
        """Cycle the desktop application UI to the next theme in the configured theme order."""
        idx = self.theme_order.index(self.theme) if self.theme in self.theme_order else 0
        self.theme = self.theme_order[(idx + 1) % len(self.theme_order)]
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
        elif formula == "ltc4368":
            # Datasheet p. 13: I_OC,FWD = 50 mV / R_SENSE => R_SENSE(kOhm) = 0.00005 / I_LIM(A)
            r_kohm = 0.00005 / ilim_a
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
        elif formula == "tps25990":
            # Datasheet Eq. 6 (SLVSGG4C p. 33): G_IMON = 18.18 uA/A, V_IREF = 1.0 V => R_IMON = 55.0055 / I_OCP
            r_kohm = 55.0055 / ilim_a
        else:
            return 0.0
        return max(ic_cfg["r_min_kohm"], min(ic_cfg["r_max_kohm"], r_kohm))

    def calc_ilim_from_resistor(self, ic_cfg, r_kohm):
        """Evaluate min, nominal, and max trip currents (A) for a given programming resistor (kOhm)."""
        formula = ic_cfg["res_formula"]
        r_kohm = max(1e-9, r_kohm)
        if formula == "ap22653":
            i_nom = 30.321 / (r_kohm ** 1.055)
            i_min = 28.955 / (r_kohm ** 1.075)
            i_max = 31.033 / (r_kohm ** 1.031)
            return i_min, i_nom, i_max
        elif formula == "fpf2123":
            i_nom = 0.460 / r_kohm
        elif formula == "ltc4368":
            i_nom = 0.00005 / r_kohm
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
        elif formula == "tps25990":
            i_nom = 55.0055 / r_kohm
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

        # 2. UVLO / UV-OV window divider calculation
        r_uv1_kohm = 0.0
        r_uv2_kohm = ic_cfg["uvlo_r_bot_kohm"]
        r_ov1_kohm = 0.0
        r_ov2_kohm = 0.0
        if ic_cfg["has_uvlo"] and r_uv2_kohm > 0.0:
            r_uv1_kohm = max(0.0, r_uv2_kohm * ((vin_min / ic_cfg["v_uvlo_th"]) - 1.0))
        if ic_cfg.get("has_ov_divider", False) and r_uv2_kohm > 0.0:
            r_ov1_kohm = ((r_uv2_kohm + r_uv1_kohm) * ic_cfg["v_uvlo_th"]) / max(0.5, vin_max)
            r_ov2_kohm = max(0.0, r_uv2_kohm - r_ov1_kohm)
        i_rev_a = (-0.003 / (r_nom_kohm * 1000.0)) if (ic_cfg["res_formula"] == "ltc4368" and r_nom_kohm > 0.0) else 0.0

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
            # TPS259824ONRGE (Eq. 10 / 27): 4 pF parasitic offset; LTC4368-2: 5.5 ms/nF (0 offset)
            retry_offset_nf = ic_cfg.get("retry_offset_nf", 0.004 if ic_cfg["has_nretry_cap"] else 0.0)
            c_retry_dly_nf = max(0.0, (tretry_ms / ic_cfg["retry_ms_per_nf"]) - retry_offset_nf)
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

        layers_list = t["layers_values"]
        copper_list = t["copper_values"]
        layer_idx = layers_list.index(self.layers_var.get()) if self.layers_var.get() in layers_list else 1
        copper_idx = copper_list.index(self.copper_var.get()) if self.copper_var.get() in copper_list else 2
        layers_factor = self.layer_factors[layer_idx]
        copper_factor = self.copper_factors[copper_idx]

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
            if ic_cfg.get("res_unit_mohm", False):
                umohm = "мОм" if self.lang == "ru" else "mOhm"
                uohm = "Ом" if self.lang == "ru" else "Ohm"
                output_lines.append(f"  {ic_cfg['res_name']} (Nom): {r_nom_kohm * 1e6:.2f} {umohm} ({r_nom_kohm * 1000.0:.4f} {uohm}, 1%)")
                output_lines.append(f"  {ic_cfg['res_name']} [min..max]: {r_lo * 1e6:.2f} .. {r_hi * 1e6:.2f} {umohm}")
                if i_rev_a != 0.0:
                    output_lines.append(f"  I_OC,REV (-3 mV): {i_rev_a:.2f} {t['sch_unit_a']} (+50 mV fwd / -3 mV rev)")
            else:
                output_lines.append(t["res_nom_line"].format(ic_cfg["res_name"], r_nom_kohm, r_nom_kohm * 1000.0))
                output_lines.append(t["res_range_line"].format(ic_cfg["res_name"], r_lo, r_hi))
            if ic_cfg.get("imon_is_primary", False):
                if ic_cfg.get("has_iref_cap_only", False):
                    output_lines.append(
                        f"  Startup R_ILIM: {r_startup_ilim_kohm:.3f} {t['sch_unit_kohm']} ({r_startup_ilim_kohm * 1000.0:.1f} Ohm) | IREF/DAC2 = 1 nF (1.0 V PMBus)"
                    )
                else:
                    output_lines.append(t["res_startup_ilim"].format(r_startup_ilim_kohm, r_startup_ilim_kohm * 1000.0))
            elif ic_cfg["has_imon"] and ic_cfg.get("imon_shared_with_ilim", False):
                output_lines.append(t["res_imon_shared"])
            elif ic_cfg["has_imon"]:
                output_lines.append(t["res_imon_line"].format(r_imon_kohm, ic_cfg["g_imon_ua_per_a"]))

        output_lines.extend(["", t["sec2"]])
        if ic_cfg.get("has_ov_divider", False):
            output_lines.append(f"  R3 (VIN-UV): {r_uv1_kohm:.1f} {t['sch_unit_kohm']} (1%, UV = {vin_min:.1f} {t['sch_unit_v']})")
            output_lines.append(
                f"  R2 (UV-OV): {r_ov2_kohm:.1f} {t['sch_unit_kohm']} | R1 (OV-GND): {r_ov1_kohm:.2f} {t['sch_unit_kohm']} (OV = {vin_max:.1f} {t['sch_unit_v']}, Vth = {ic_cfg['v_uvlo_th']:.2f} {t['sch_unit_v']})"
            )
        elif ic_cfg["has_uvlo"]:
            output_lines.append(t["uvlo_div_line"].format(r_uv1_kohm))
            output_lines.append(t["uvlo_bot_line"].format(r_uv2_kohm, ic_cfg["v_uvlo_th"]))
        else:
            output_lines.append(t["uvlo_int_line"].format(ic_cfg["v_uvlo_th"]))

        output_lines.extend(["", t["sec3"]])
        if ic_cfg["has_ss_cap"]:
            output_lines.append(t["cap_ss_line"].format(c_ss_nf, slew_rate_v_ms))
            if fault_mode == "auto-retry":
                output_lines.append(t["cap_int_retry_line"].format(tretry_ms))
        elif ic_cfg.get("has_gate_rc", False):
            output_lines.append(
                f"  C_GATE: {c_dvdt_nf:.2f} {t['sch_unit_nf']} + R_GATE = 22 {t['sch_unit_kohm']} (SR = {slew_rate_v_ms:.2f} {t['sch_unit_v']}/{t['sch_unit_ms']})"
            )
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
        if ic_cfg.get("has_pmbus", False):
            output_lines.append(
                f"  PMBus OC_TIMER (0xE6): {ic_cfg['def_itimer']:.2f} {t['sch_unit_ms']} (0-{ic_cfg['itimer_max_lim']} {t['sch_unit_ms']})"
            )
            retry_cfg_txt = f"{ic_cfg['def_retry']:.0f} {t['sch_unit_ms']}" if fault_mode == "auto-retry" else "0 (latch-off)"
            output_lines.append(
                f"  PMBus RETRY_CONFIG (0xE7): {retry_cfg_txt} (55-7000 {t['sch_unit_ms']})"
            )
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
            x_scale = 1e6 if ic_cfg.get("res_unit_mohm", False) else 1.0
            p1_x_raw = np.linspace(ic_cfg["r_min_kohm"], ic_cfg["r_max_kohm"], 120)
            p1_min, p1_nom, p1_max = [], [], []
            for rx in p1_x_raw:
                imn, inm, imx = self.calc_ilim_from_resistor(ic_cfg, rx)
                p1_min.append(imn)
                p1_nom.append(inm)
                p1_max.append(imx)
            p1_x = p1_x_raw * x_scale
            p1_min = np.array(p1_min)
            p1_nom = np.array(p1_nom)
            p1_max = np.array(p1_max)
            op_x, op_y = r_nom_kohm * x_scale, ilim_nom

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
            "r_ov1_kohm": r_ov1_kohm,
            "r_ov2_kohm": r_ov2_kohm,
            "i_rev_a": i_rev_a,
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

        palette = self.themes["light"] if force_light else self.themes[self.theme]
        is_light = force_light or (self.theme == "light")
        bg = palette["plot_bg"]
        fg = palette["plot_fg"]
        grid_c = palette["plot_grid"]
        leg_bg = palette["plot_legend_bg"]
        line_blue = palette["plot_line1"]
        band_blue = palette["plot_band1"]
        line_green = palette["plot_line2"]
        band_green = palette["plot_band2"]
        line_p25 = palette["plot_p25"]
        line_p85 = palette["plot_p85"]
        op_color = palette["plot_op"]
        ref_color = palette["plot_ref"]

        def style_axes(ax, loc):
            """Apply consistent themed spine, tick, grid, and legend styling to a Matplotlib axis."""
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
        ax1.fill_between(p1_x, p1_min, p1_max, color=band_blue, alpha=0.45 if is_light else 0.30, label=t["leg_band"])
        ax1.plot(p1_x, p1_nom, color=line_blue, linewidth=2.2, label=t["leg_nom"])
        ax1.scatter([op_x], [op_y], color=op_color, s=45, zorder=5, label=t["leg_op"])
        if ic_cfg["fixed_ilim"]:
            ax1.set_title(t["plot1_fixed_title"].format(ic=ic_name), fontsize=9.5, fontweight="bold", color=fg)
            ax1.set_xlabel(t["plot1_fixed_xlabel"], fontsize=8.5, color=fg)
        else:
            ax1.set_title(t["plot1_title"].format(ic=ic_name, rname=ic_cfg["res_name"]), fontsize=9.5, fontweight="bold", color=fg)
            if ic_cfg.get("res_unit_mohm", False):
                umohm = "мОм" if self.lang == "ru" else "mOhm"
                ax1.set_xlabel(f"{ic_cfg['res_name']} ({umohm})", fontsize=8.5, color=fg)
            else:
                ax1.set_xlabel(t["plot1_xlabel"].format(rname=ic_cfg["res_name"]), fontsize=8.5, color=fg)
        ax1.set_ylabel(t["plot1_ylabel"], fontsize=8.5, color=fg)
        style_axes(ax1, "upper right")

        # Plot 2: Trip current vs Temperature
        ax2.clear()
        ax2.fill_between(temp_c, p2_min, p2_max, color=band_green, alpha=0.45 if is_light else 0.28, label=t["leg_band"])
        ax2.plot(temp_c, p2_nom, color=line_green, linewidth=2.2, label=t["leg_nom"])
        ax2.axvline(25.0, color=ref_color, linestyle=":", linewidth=1.2)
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
        """Return structured (parameter, value, notes) tuples of datasheet technical specifications for an eFuse IC in the active language."""
        lang = self.lang if self.lang in self.lang_order else "en"
        is_ru = (lang == "ru")
        uv = t["sch_unit_v"]
        ua = t["sch_unit_a"]
        ukohm = t["sch_unit_kohm"]
        uuf = t["sch_unit_uf"]
        ums = t["sch_unit_ms"]
        umohm = "мОм" if is_ru else "mOhm"
        uua = "мкА" if is_ru else "uA"

        spec_i18n = {
            "en": {
                "obsolete": "Obsolete",
                "active": "Active",
                "res_fixed": "Internal fixed (no resistor)",
                "res_fixed_det": "Fixed 0.20–0.40 A threshold (0.30 A typ)",
                "res_pin_det": "Pin {pin}, typical accuracy ±{tol:.0f}%",
                "imon_pri": "Yes ({g} {uua}/{ua}, primary)",
                "imon_pri_det": "R_IMON sets OCP, R_ILIM sets startup, R_IREF = 40.2 kOhm",
                "imon_shared": "Yes (shared with ILIM)",
                "imon_shared_det": "V_ILIM = 0.60 V at programmed I_LIM",
                "imon_yes": "Yes ({g} {uua}/{ua})",
                "imon_cap_det": "IOUT pin, {nf:.0f} nF bypass || R_IMON",
                "imon_prop_det": "Proportional current output to ground-referenced resistor",
                "none": "None",
                "uvlo_adj": "Adjustable (Vth={vth:.2f} {uv})",
                "uvlo_adj_det": "External R_UV1/R_UV2 divider (R_UV2={r:.0f} {ukohm})",
                "uvlo_int": "Internal (~{vth:.2f} {uv})",
                "uvlo_int_det": "No external UVLO divider required",
                "ss_css": "External C_SS ({lo}–{hi} {ums})",
                "ss_css_det": "SR (V/ms) = 45 / C_SS (nF)",
                "ss_dvdt": "External C_DVDT ({lo}–{hi} {ums})",
                "ss_dvdt_det": "DVDT charge current: {i:.2f} {uua}",
                "ss_int": "Internal (~{val} {ums})",
                "ss_int_det": "Fixed internal output rise time",
                "int_retry": "Internal auto-retry (~{ms:.0f} {ums})",
                "int_prot": "Internal thermal/current protection",
                "no_flag": "None / see schematic",
                "p_part": "Part Number / Status",
                "p_mfr": "Manufacturer",
                "p_pkg": "Package & Channels",
                "dual_ch": "Dual-channel power switch",
                "single_ch": "Single-channel eFuse / load switch",
                "p_vin": "Operating Voltage (Vin)",
                "def_nom": "Default nominal: {v:.1f} {uv}",
                "p_ilim": "Trip Current Range (Ilim)",
                "ilim_det": "Accuracy ±{tol:.0f}%, tempco {tc:.3f}%/°C",
                "p_rds": "On-Resistance Rds(on) @ 25°C",
                "rds_det": "Rds(on) tempco: +{tc:.2f}%/°C",
                "p_iq": "Quiescent Current (Iq)",
                "iq_det": "Typical enabled operating current",
                "p_rtheta": "Thermal Resistance RthetaJA",
                "rtheta_det": "Ref P={pd:.1f} W, base GND={area:.0f} mm²",
                "p_modes": "Supported Fault Modes",
                "def_mode": "Default: {m}",
                "p_prog": "Current-Limit Programming",
                "p_imon": "Current Monitor (IMON)",
                "p_uvlo": "Undervoltage Lockout (UVLO)",
                "p_ss": "Soft-Start / Slew-Rate",
                "p_timers": "Protection & Retry Timers",
                "en_flag": "Enable: {en} | Flag: {flt}",
                "p_caps": "Minimum Cin / Cout Floors",
                "cout_max": "Cin > Cout rec., verify Cout(max)",
                "caps_cer": "Ceramic X7R / X5R near VIN/VOUT",
                "p_notes": "Key Datasheet Wiring Notes",
                "verified": "Verified from official datasheet",
            },
            "ru": {
                "obsolete": "Устаревшая (Obsolete)",
                "active": "Актуальная (Active)",
                "res_fixed": "Встроенный фикс. (без резистора)",
                "res_fixed_det": "Фиксированный порог 0.20–0.40 А (тип. 0.30 А)",
                "res_pin_det": "Вывод {pin}, точность ±{tol:.0f}%",
                "imon_pri": "Да ({g} {uua}/{ua}, осн.)",
                "imon_pri_det": "R_IMON задает OCP, R_ILIM — пуск, R_IREF = 40.2 кОм",
                "imon_shared": "Да (совмещен с ILIM)",
                "imon_shared_det": "V_ILIM = 0.60 В при Ilim_nom",
                "imon_yes": "Да ({g} {uua}/{ua})",
                "imon_cap_det": "Вывод IOUT, конденсатор {nf:.0f} нФ || R_IMON",
                "imon_prop_det": "Пропорциональный токовый выход на резистор к GND",
                "none": "Нет",
                "uvlo_adj": "Настраиваемый (Vth={vth:.2f} {uv})",
                "uvlo_adj_det": "Делитель R_UV1/R_UV2 (R_UV2={r:.0f} {ukohm})",
                "uvlo_int": "Встроенный (~{vth:.2f} {uv})",
                "uvlo_int_det": "Внешний делитель не требуется",
                "ss_css": "Внешний C_SS ({lo}–{hi} {ums})",
                "ss_css_det": "SR (В/мс) = 45 / C_SS (нФ)",
                "ss_dvdt": "Внешний C_DVDT ({lo}–{hi} {ums})",
                "ss_dvdt_det": "Ток заряда DVDT: {i:.2f} {uua}",
                "ss_int": "Встроенный (~{val} {ums})",
                "ss_int_det": "Фиксированное внутреннее время нарастания",
                "int_retry": "Встроенный авто-повтор (~{ms:.0f} {ums})",
                "int_prot": "Встроенная тепловая/токовая защита",
                "no_flag": "Нет / см. схему",
                "p_part": "Микросхема / Статус",
                "p_mfr": "Производитель",
                "p_pkg": "Корпус и каналы",
                "dual_ch": "Двухканальный ключ",
                "single_ch": "Одноканальная ИС eFuse",
                "p_vin": "Диапазон напряжений Vin",
                "def_nom": "Номинал по умолч.: {v:.1f} {uv}",
                "p_ilim": "Диапазон тока Ilim",
                "ilim_det": "Точность ±{tol:.0f}%, ТК {tc:.3f}%/°C",
                "p_rds": "Сопротивление Rds(on) @ 25°C",
                "rds_det": "ТК Rds(on): +{tc:.2f}%/°C",
                "p_iq": "Ток потребления Iq",
                "iq_det": "Типовой рабочий ток",
                "p_rtheta": "Тепловое сопр. RthetaJA (баз.)",
                "rtheta_det": "Опорн. P={pd:.1f} Вт, GND={area:.0f} мм²",
                "p_modes": "Режимы срабатывания",
                "def_mode": "По умолчанию: {m}",
                "p_prog": "Программирование тока",
                "p_imon": "Мониторинг тока (IMON)",
                "p_uvlo": "Блокировка UVLO",
                "p_ss": "Софт-старт / Slew-Rate",
                "p_timers": "Таймеры и флаги",
                "en_flag": "Вкл.: {en} | Флаг: {flt}",
                "p_caps": "Мин. емкости Cin / Cout",
                "cout_max": "Рек. Cin > Cout, проверка Cout(max)",
                "caps_cer": "Керамика X7R / X5R",
                "p_notes": "Примечание из даташита",
                "verified": "Проверено по даташиту",
            },
            "de": {
                "obsolete": "Veraltet (Obsolete)",
                "active": "Aktiv (Active)",
                "res_fixed": "Intern fest (kein Widerstand)",
                "res_fixed_det": "Fester Schwellenwert 0.20–0.40 A (typ. 0.30 A)",
                "res_pin_det": "Pin {pin}, typ. Genauigkeit ±{tol:.0f}%",
                "imon_pri": "Ja ({g} {uua}/{ua}, primär)",
                "imon_pri_det": "R_IMON setzt OCP, R_ILIM Anlauf, R_IREF = 40.2 kOhm",
                "imon_shared": "Ja (gemeinsam mit ILIM)",
                "imon_shared_det": "V_ILIM = 0.60 V bei eingestelltem I_LIM",
                "imon_yes": "Ja ({g} {uua}/{ua})",
                "imon_cap_det": "Pin IOUT, {nf:.0f} nF Kondensator || R_IMON",
                "imon_prop_det": "Proportionaler Stromausgang an Widerstand nach GND",
                "none": "Keine",
                "uvlo_adj": "Einstellbar (Vth={vth:.2f} {uv})",
                "uvlo_adj_det": "Externer R_UV1/R_UV2-Teiler (R_UV2={r:.0f} {ukohm})",
                "uvlo_int": "Intern (~{vth:.2f} {uv})",
                "uvlo_int_det": "Kein externer UVLO-Teiler erforderlich",
                "ss_css": "Externer C_SS ({lo}–{hi} {ums})",
                "ss_css_det": "SR (V/ms) = 45 / C_SS (nF)",
                "ss_dvdt": "Externer C_DVDT ({lo}–{hi} {ums})",
                "ss_dvdt_det": "DVDT-Ladestrom: {i:.2f} {uua}",
                "ss_int": "Intern (~{val} {ums})",
                "ss_int_det": "Feste interne Anstiegszeit",
                "int_retry": "Interner Auto-Retry (~{ms:.0f} {ums})",
                "int_prot": "Interner Thermo-/Überstromschutz",
                "no_flag": "Keine / siehe Schaltplan",
                "p_part": "Bauteil / Status",
                "p_mfr": "Hersteller",
                "p_pkg": "Gehäuse & Kanäle",
                "dual_ch": "Zweikanal-Leistungsschalter",
                "single_ch": "Einkanal-eFuse / Lastschalter",
                "p_vin": "Betriebsspannung (Vin)",
                "def_nom": "Standard-Nennwert: {v:.1f} {uv}",
                "p_ilim": "Auslösestrombereich (Ilim)",
                "ilim_det": "Genauigkeit ±{tol:.0f}%, TK {tc:.3f}%/°C",
                "p_rds": "Einschaltwiderstand Rds(on) @ 25°C",
                "rds_det": "TK Rds(on): +{tc:.2f}%/°C",
                "p_iq": "Ruhestromaufnahme (Iq)",
                "iq_det": "Typischer Betriebsstrom im Betrieb",
                "p_rtheta": "Wärmewiderstand RthetaJA",
                "rtheta_det": "Ref. P={pd:.1f} W, Basis-GND={area:.0f} mm²",
                "p_modes": "Unterstützte Fehlermodi",
                "def_mode": "Standard: {m}",
                "p_prog": "Strombegrenzungs-Programmierung",
                "p_imon": "Stromüberwachung (IMON)",
                "p_uvlo": "Unterspannungsabschaltung (UVLO)",
                "p_ss": "Soft-Start / Slew-Rate",
                "p_timers": "Schutz- & Wiederhol-Timer",
                "en_flag": "Freigabe: {en} | Flag: {flt}",
                "p_caps": "Minimale Cin / Cout",
                "cout_max": "Cin > Cout empf., Cout(max) prüfen",
                "caps_cer": "Keramik X7R / X5R nah an VIN/VOUT",
                "p_notes": "Wichtige Schaltplanhinweise",
                "verified": "Gegen Datenblatt geprüft",
            },
            "fr": {
                "obsolete": "Obsolète (Obsolete)",
                "active": "Actif (Active)",
                "res_fixed": "Fixe interne (sans résistance)",
                "res_fixed_det": "Seuil fixe 0.20–0.40 A (0.30 A typ.)",
                "res_pin_det": "Broche {pin}, précision typ. ±{tol:.0f}%",
                "imon_pri": "Oui ({g} {uua}/{ua}, principal)",
                "imon_pri_det": "R_IMON fixe OCP, R_ILIM démarrage, R_IREF = 40.2 kOhm",
                "imon_shared": "Oui (partagé avec ILIM)",
                "imon_shared_det": "V_ILIM = 0.60 V à I_LIM programmé",
                "imon_yes": "Oui ({g} {uua}/{ua})",
                "imon_cap_det": "Broche IOUT, {nf:.0f} nF || R_IMON",
                "imon_prop_det": "Sortie courant proportionnelle vers résistance à GND",
                "none": "Aucun",
                "uvlo_adj": "Réglable (Vth={vth:.2f} {uv})",
                "uvlo_adj_det": "Diviseur externe R_UV1/R_UV2 (R_UV2={r:.0f} {ukohm})",
                "uvlo_int": "Interne (~{vth:.2f} {uv})",
                "uvlo_int_det": "Aucun diviseur UVLO externe requis",
                "ss_css": "C_SS externe ({lo}–{hi} {ums})",
                "ss_css_det": "SR (V/ms) = 45 / C_SS (nF)",
                "ss_dvdt": "C_DVDT externe ({lo}–{hi} {ums})",
                "ss_dvdt_det": "Courant de charge DVDT : {i:.2f} {uua}",
                "ss_int": "Interne (~{val} {ums})",
                "ss_int_det": "Temps de montée interne fixe",
                "int_retry": "Auto-retry interne (~{ms:.0f} {ums})",
                "int_prot": "Protection thermique / courant interne",
                "no_flag": "Aucun / voir schéma",
                "p_part": "Référence / Statut",
                "p_mfr": "Fabricant",
                "p_pkg": "Boîtier et canaux",
                "dual_ch": "Commutateur double canal",
                "single_ch": "eFuse monocanal / commutateur",
                "p_vin": "Tension d'entrée (Vin)",
                "def_nom": "Nominal par défaut : {v:.1f} {uv}",
                "p_ilim": "Plage de courant (Ilim)",
                "ilim_det": "Précision ±{tol:.0f}%, dérive {tc:.3f}%/°C",
                "p_rds": "Résistance Rds(on) @ 25°C",
                "rds_det": "Coeff. temp. Rds(on) : +{tc:.2f}%/°C",
                "p_iq": "Courant de repos (Iq)",
                "iq_det": "Courant typique activé",
                "p_rtheta": "Résistance thermique RthetaJA",
                "rtheta_det": "Réf. P={pd:.1f} W, GND base={area:.0f} mm²",
                "p_modes": "Modes de défaut supportés",
                "def_mode": "Par défaut : {m}",
                "p_prog": "Programmation du courant limite",
                "p_imon": "Mesure de courant (IMON)",
                "p_uvlo": "Verrouillage sous-tension (UVLO)",
                "p_ss": "Démarrage progressif / Slew-Rate",
                "p_timers": "Timers de protection et relance",
                "en_flag": "Actif : {en} | Drapeau : {flt}",
                "p_caps": "Capacités min. Cin / Cout",
                "cout_max": "Cin > Cout rec., vérifier Cout(max)",
                "caps_cer": "Céramique X7R / X5R près de VIN/VOUT",
                "p_notes": "Notes de câblage (fiche technique)",
                "verified": "Vérifié selon fiche technique officielle",
            },
            "it": {
                "obsolete": "Obsoleto (Obsolete)",
                "active": "Attivo (Active)",
                "res_fixed": "Fisso interno (senza resistore)",
                "res_fixed_det": "Soglia fissa 0.20–0.40 A (0.30 A tip.)",
                "res_pin_det": "Pin {pin}, precisione tip. ±{tol:.0f}%",
                "imon_pri": "Sì ({g} {uua}/{ua}, principale)",
                "imon_pri_det": "R_IMON imposta OCP, R_ILIM avvio, R_IREF = 40.2 kOhm",
                "imon_shared": "Sì (condiviso con ILIM)",
                "imon_shared_det": "V_ILIM = 0.60 V a I_LIM programmato",
                "imon_yes": "Sì ({g} {uua}/{ua})",
                "imon_cap_det": "Pin IOUT, {nf:.0f} nF || R_IMON",
                "imon_prop_det": "Uscita in corrente proporzionale verso resistore a GND",
                "none": "Nessuno",
                "uvlo_adj": "Regolabile (Vth={vth:.2f} {uv})",
                "uvlo_adj_det": "Partitore esterno R_UV1/R_UV2 (R_UV2={r:.0f} {ukohm})",
                "uvlo_int": "Interno (~{vth:.2f} {uv})",
                "uvlo_int_det": "Nessun partitore UVLO esterno richiesto",
                "ss_css": "C_SS esterno ({lo}–{hi} {ums})",
                "ss_css_det": "SR (V/ms) = 45 / C_SS (nF)",
                "ss_dvdt": "C_DVDT esterno ({lo}–{hi} {ums})",
                "ss_dvdt_det": "Corrente di carica DVDT: {i:.2f} {uua}",
                "ss_int": "Interno (~{val} {ums})",
                "ss_int_det": "Tempo di salita interno fisso",
                "int_retry": "Auto-retry interno (~{ms:.0f} {ums})",
                "int_prot": "Protezione termica / corrente interna",
                "no_flag": "Nessuno / vedi schema",
                "p_part": "Codice / Stato",
                "p_mfr": "Produttore",
                "p_pkg": "Package e canali",
                "dual_ch": "Interruttore a doppio canale",
                "single_ch": "eFuse monocanale / load switch",
                "p_vin": "Tensione di ingresso (Vin)",
                "def_nom": "Nominale predefinito: {v:.1f} {uv}",
                "p_ilim": "Intervallo corrente (Ilim)",
                "ilim_det": "Precisione ±{tol:.0f}%, coeff. {tc:.3f}%/°C",
                "p_rds": "Resistenza Rds(on) @ 25°C",
                "rds_det": "Coeff. term. Rds(on): +{tc:.2f}%/°C",
                "p_iq": "Corrente di quiescenza (Iq)",
                "iq_det": "Corrente tipica abilitato",
                "p_rtheta": "Resistenza termica RthetaJA",
                "rtheta_det": "Rif. P={pd:.1f} W, GND base={area:.0f} mm²",
                "p_modes": "Modalità guasto supportate",
                "def_mode": "Predefinito: {m}",
                "p_prog": "Programmazione limite corrente",
                "p_imon": "Monitoraggio corrente (IMON)",
                "p_uvlo": "Blocco sottotensione (UVLO)",
                "p_ss": "Soft-Start / Slew-Rate",
                "p_timers": "Timer di protezione e riavvio",
                "en_flag": "Abil.: {en} | Flag: {flt}",
                "p_caps": "Capacità min. Cin / Cout",
                "cout_max": "Cin > Cout cons., verifica Cout(max)",
                "caps_cer": "Ceramici X7R / X5R vicino VIN/VOUT",
                "p_notes": "Note circuitali (datasheet)",
                "verified": "Verificato su datasheet ufficiale",
            },
            "es": {
                "obsolete": "Obsoleto (Obsolete)",
                "active": "Activo (Active)",
                "res_fixed": "Fijo interno (sin resistencia)",
                "res_fixed_det": "Umbral fijo 0.20–0.40 A (0.30 A típ.)",
                "res_pin_det": "Pin {pin}, precisión típ. ±{tol:.0f}%",
                "imon_pri": "Sí ({g} {uua}/{ua}, principal)",
                "imon_pri_det": "R_IMON fija OCP, R_ILIM arranque, R_IREF = 40.2 kOhm",
                "imon_shared": "Sí (compartido con ILIM)",
                "imon_shared_det": "V_ILIM = 0.60 V en I_LIM programada",
                "imon_yes": "Sí ({g} {uua}/{ua})",
                "imon_cap_det": "Pin IOUT, {nf:.0f} nF || R_IMON",
                "imon_prop_det": "Salida de corriente proporcional a resistencia a GND",
                "none": "Ninguno",
                "uvlo_adj": "Ajustable (Vth={vth:.2f} {uv})",
                "uvlo_adj_det": "Divisor externo R_UV1/R_UV2 (R_UV2={r:.0f} {ukohm})",
                "uvlo_int": "Interno (~{vth:.2f} {uv})",
                "uvlo_int_det": "No requiere divisor UVLO externo",
                "ss_css": "C_SS externo ({lo}–{hi} {ums})",
                "ss_css_det": "SR (V/ms) = 45 / C_SS (nF)",
                "ss_dvdt": "C_DVDT externo ({lo}–{hi} {ums})",
                "ss_dvdt_det": "Corriente de carga DVDT: {i:.2f} {uua}",
                "ss_int": "Interno (~{val} {ums})",
                "ss_int_det": "Tiempo de subida interno fijo",
                "int_retry": "Auto-retry interno (~{ms:.0f} {ums})",
                "int_prot": "Protección térmica / sobrecorriente interna",
                "no_flag": "Ninguno / ver esquema",
                "p_part": "Referencia / Estado",
                "p_mfr": "Fabricante",
                "p_pkg": "Encapsulado y canales",
                "dual_ch": "Interruptor de doble canal",
                "single_ch": "eFuse monocanal / load switch",
                "p_vin": "Tensión de entrada (Vin)",
                "def_nom": "Nominal por defecto: {v:.1f} {uv}",
                "p_ilim": "Rango de corriente (Ilim)",
                "ilim_det": "Precisión ±{tol:.0f}%, coef. {tc:.3f}%/°C",
                "p_rds": "Resistencia Rds(on) @ 25°C",
                "rds_det": "Coef. térm. Rds(on): +{tc:.2f}%/°C",
                "p_iq": "Corriente de reposo (Iq)",
                "iq_det": "Corriente típica habilitado",
                "p_rtheta": "Resistencia térmica RthetaJA",
                "rtheta_det": "Ref. P={pd:.1f} W, GND base={area:.0f} mm²",
                "p_modes": "Modos de fallo compatibles",
                "def_mode": "Por defecto: {m}",
                "p_prog": "Programación de límite de corriente",
                "p_imon": "Monitor de corriente (IMON)",
                "p_uvlo": "Bloqueo por subtensión (UVLO)",
                "p_ss": "Arranque suave / Slew-Rate",
                "p_timers": "Temporizadores y avisos",
                "en_flag": "Habil.: {en} | Aviso: {flt}",
                "p_caps": "Capacidades mín. Cin / Cout",
                "cout_max": "Cin > Cout rec., verificar Cout(max)",
                "caps_cer": "Cerámicos X7R / X5R cerca de VIN/VOUT",
                "p_notes": "Notas de cableado (hoja de datos)",
                "verified": "Verificado con hoja de datos oficial",
            },
            "he": {
                "obsolete": "מיושן (Obsolete)",
                "active": "פעיל (Active)",
                "res_fixed": "פנימי קבוע (ללא נגד)",
                "res_fixed_det": "סף קבוע 0.20–0.40 A (0.30 A טיפ׳)",
                "res_pin_det": "פין {pin}, דיוק טיפ׳ ±{tol:.0f}%",
                "imon_pri": "כן ({g} {uua}/{ua}, ראשי)",
                "imon_pri_det": "R_IMON קובע OCP, R_ILIM התנעה, R_IREF = 40.2 kOhm",
                "imon_shared": "כן (משותף עם ILIM)",
                "imon_shared_det": "V_ILIM = 0.60 V בזרם I_LIM",
                "imon_yes": "כן ({g} {uua}/{ua})",
                "imon_cap_det": "פין IOUT, {nf:.0f} nF || R_IMON",
                "imon_prop_det": "יציאת זרם פרופורציונית לנגד ל-GND",
                "none": "ללא",
                "uvlo_adj": "מתכוונן (Vth={vth:.2f} {uv})",
                "uvlo_adj_det": "מחלק חיצוני R_UV1/R_UV2 (R_UV2={r:.0f} {ukohm})",
                "uvlo_int": "פנימי (~{vth:.2f} {uv})",
                "uvlo_int_det": "אין צורך במחלק UVLO חיצוני",
                "ss_css": "C_SS חיצוני ({lo}–{hi} {ums})",
                "ss_css_det": "SR (V/ms) = 45 / C_SS (nF)",
                "ss_dvdt": "C_DVDT חיצוני ({lo}–{hi} {ums})",
                "ss_dvdt_det": "זרם טעינת DVDT: {i:.2f} {uua}",
                "ss_int": "פנימי (~{val} {ums})",
                "ss_int_det": "זמן עלייה פנימי קבוע",
                "int_retry": "ניסיון חוזר פנימי (~{ms:.0f} {ums})",
                "int_prot": "הגנה תרמית / זרם פנימית",
                "no_flag": "ללא / ראה סכמה",
                "p_part": "מק״ט / סטטוס",
                "p_mfr": "יצרן",
                "p_pkg": "מארז וערוצים",
                "dual_ch": "מתג הספק דו-ערוצי",
                "single_ch": "eFuse חד-ערוצי / מתג עומס",
                "p_vin": "מתח כניסה (Vin)",
                "def_nom": "נומינלי ברירת מחדל: {v:.1f} {uv}",
                "p_ilim": "טווח זרם ניתוק (Ilim)",
                "ilim_det": "דיוק ±{tol:.0f}%, מקדם טמפ׳ {tc:.3f}%/°C",
                "p_rds": "התנגדות Rds(on) @ 25°C",
                "rds_det": "מקדם טמפ׳ Rds(on): +{tc:.2f}%/°C",
                "p_iq": "זרם מנוחה (Iq)",
                "iq_det": "זרם פעולה טיפוסי במצב מופעל",
                "p_rtheta": "התנגדות תרמית RthetaJA",
                "rtheta_det": "ייחוס P={pd:.1f} W, שטח GND={area:.0f} mm²",
                "p_modes": "מצבי תקלה נתמכים",
                "def_mode": "ברירת מחדל: {m}",
                "p_prog": "תכנות הגבלת זרם",
                "p_imon": "ניטור זרם (IMON)",
                "p_uvlo": "ניתוק תת-מתח (UVLO)",
                "p_ss": "התנעה רכה / Slew-Rate",
                "p_timers": "טיימרים והגנה",
                "en_flag": "הפעלה: {en} | דגל: {flt}",
                "p_caps": "קיבול מינ׳ Cin / Cout",
                "cout_max": "מומלץ Cin > Cout, בדוק Cout(max)",
                "caps_cer": "קרמי X7R / X5R ליד VIN/VOUT",
                "p_notes": "הערות חיווט (דף נתונים)",
                "verified": "מאומת לפי דף נתונים רשמי",
            },
            "pl": {
                "obsolete": "Wycofany (Obsolete)",
                "active": "Aktywny (Active)",
                "res_fixed": "Wewnętrzny stały (bez rezystora)",
                "res_fixed_det": "Stały próg 0.20–0.40 A (0.30 A typ.)",
                "res_pin_det": "Pin {pin}, dokładność typ. ±{tol:.0f}%",
                "imon_pri": "Tak ({g} {uua}/{ua}, główny)",
                "imon_pri_det": "R_IMON ustawia OCP, R_ILIM rozruch, R_IREF = 40.2 kOhm",
                "imon_shared": "Tak (wspólny z ILIM)",
                "imon_shared_det": "V_ILIM = 0.60 V przy zadanym I_LIM",
                "imon_yes": "Tak ({g} {uua}/{ua})",
                "imon_cap_det": "Pin IOUT, {nf:.0f} nF || R_IMON",
                "imon_prop_det": "Proporcjonalne wyjście prądowe na rezystor do GND",
                "none": "Brak",
                "uvlo_adj": "Regulowany (Vth={vth:.2f} {uv})",
                "uvlo_adj_det": "Zewn. dzielnik R_UV1/R_UV2 (R_UV2={r:.0f} {ukohm})",
                "uvlo_int": "Wewnętrzny (~{vth:.2f} {uv})",
                "uvlo_int_det": "Nie wymaga zewnętrznego dzielnika UVLO",
                "ss_css": "Zewnętrzny C_SS ({lo}–{hi} {ums})",
                "ss_css_det": "SR (V/ms) = 45 / C_SS (nF)",
                "ss_dvdt": "Zewnętrzny C_DVDT ({lo}–{hi} {ums})",
                "ss_dvdt_det": "Prąd ładowania DVDT: {i:.2f} {uua}",
                "ss_int": "Wewnętrzny (~{val} {ums})",
                "ss_int_det": "Stały wewnętrzny czas narastania",
                "int_retry": "Wewn. auto-retry (~{ms:.0f} {ums})",
                "int_prot": "Wewn. ochrona termiczna / prądowa",
                "no_flag": "Brak / zobacz schemat",
                "p_part": "Oznaczenie / Status",
                "p_mfr": "Producent",
                "p_pkg": "Obudowa i kanały",
                "dual_ch": "Dwukanałowy przełącznik mocy",
                "single_ch": "Jednokanałowy eFuse / load switch",
                "p_vin": "Napięcie wejściowe (Vin)",
                "def_nom": "Nominalne dom.: {v:.1f} {uv}",
                "p_ilim": "Zakres prądu (Ilim)",
                "ilim_det": "Dokładność ±{tol:.0f}%, wsp. {tc:.3f}%/°C",
                "p_rds": "Rezystancja Rds(on) @ 25°C",
                "rds_det": "Wsp. temp. Rds(on): +{tc:.2f}%/°C",
                "p_iq": "Prąd spoczynkowy (Iq)",
                "iq_det": "Typowy prąd w stanie włączonym",
                "p_rtheta": "Rezystancja termiczna RthetaJA",
                "rtheta_det": "Odn. P={pd:.1f} W, bazowe GND={area:.0f} mm²",
                "p_modes": "Obsługiwane tryby awarii",
                "def_mode": "Domyślny: {m}",
                "p_prog": "Programowanie limitu prądu",
                "p_imon": "Monitor prądu (IMON)",
                "p_uvlo": "Blokada podnapięciowa (UVLO)",
                "p_ss": "Miękki start / Slew-Rate",
                "p_timers": "Timery i sygnalizacja",
                "en_flag": "Załącz.: {en} | Flaga: {flt}",
                "p_caps": "Minimalne Cin / Cout",
                "cout_max": "Zal. Cin > Cout, sprawdź Cout(max)",
                "caps_cer": "Ceramiczne X7R / X5R przy VIN/VOUT",
                "p_notes": "Uwagi aplikacyjne (nota)",
                "verified": "Zweryfikowano z oficjalną notą",
            },
            "zh": {
                "obsolete": "已停产 (Obsolete)",
                "active": "在产 (Active)",
                "res_fixed": "内部固定（无需电阻）",
                "res_fixed_det": "固定阈值 0.20–0.40 A（典型 0.30 A）",
                "res_pin_det": "引脚 {pin}，典型精度 ±{tol:.0f}%",
                "imon_pri": "支持 ({g} {uua}/{ua}，主限流)",
                "imon_pri_det": "R_IMON 设 OCP，R_ILIM 设启动，R_IREF = 40.2 kOhm",
                "imon_shared": "支持（与 ILIM 共用）",
                "imon_shared_det": "设定 I_LIM 时 V_ILIM = 0.60 V",
                "imon_yes": "支持 ({g} {uua}/{ua})",
                "imon_cap_det": "IOUT 引脚，{nf:.0f} nF || R_IMON",
                "imon_prop_det": "按比例输出电流至接地采样电阻",
                "none": "无",
                "uvlo_adj": "可调 (Vth={vth:.2f} {uv})",
                "uvlo_adj_det": "外部 R_UV1/R_UV2 分压 (R_UV2={r:.0f} {ukohm})",
                "uvlo_int": "内部 (~{vth:.2f} {uv})",
                "uvlo_int_det": "无需外部 UVLO 分压电阻",
                "ss_css": "外部 C_SS ({lo}–{hi} {ums})",
                "ss_css_det": "SR (V/ms) = 45 / C_SS (nF)",
                "ss_dvdt": "外部 C_DVDT ({lo}–{hi} {ums})",
                "ss_dvdt_det": "DVDT 充电电流：{i:.2f} {uua}",
                "ss_int": "内部 (~{val} {ums})",
                "ss_int_det": "固定内部上升时间",
                "int_retry": "内部自动重试 (~{ms:.0f} {ums})",
                "int_prot": "内部过热/过流保护",
                "no_flag": "无 / 见原理图",
                "p_part": "型号 / 状态",
                "p_mfr": "制造商",
                "p_pkg": "封装与通道",
                "dual_ch": "双通道电源开关",
                "single_ch": "单通道 eFuse / 负载开关",
                "p_vin": "工作电压 (Vin)",
                "def_nom": "默认标称：{v:.1f} {uv}",
                "p_ilim": "限流范围 (Ilim)",
                "ilim_det": "精度 ±{tol:.0f}%，温漂 {tc:.3f}%/°C",
                "p_rds": "导通电阻 Rds(on) @ 25°C",
                "rds_det": "Rds(on) 温度系数：+{tc:.2f}%/°C",
                "p_iq": "静态电流 (Iq)",
                "iq_det": "使能态典型工作电流",
                "p_rtheta": "基准热阻 RthetaJA",
                "rtheta_det": "参考 P={pd:.1f} W，基准 GND={area:.0f} mm²",
                "p_modes": "支持的故障模式",
                "def_mode": "默认：{m}",
                "p_prog": "限流编程方式",
                "p_imon": "电流监测 (IMON)",
                "p_uvlo": "欠压锁定 (UVLO)",
                "p_ss": "软启动 / 压摆率",
                "p_timers": "保护与重试定时",
                "en_flag": "使能：{en} | 标志：{flt}",
                "p_caps": "最小 Cin / Cout",
                "cout_max": "建议 Cin > Cout，核验 Cout(max)",
                "caps_cer": "VIN/VOUT 附近 X7R / X5R 陶瓷电容",
                "p_notes": "数据手册接线说明",
                "verified": "已按官方数据手册核验",
            },
            "ar": {
                "obsolete": "متوقف الإنتاج (Obsolete)",
                "active": "نشط (Active)",
                "res_fixed": "داخلي ثابت (بدون مقاومة)",
                "res_fixed_det": "عتبة ثابتة 0.20–0.40 A (نموذجي 0.30 A)",
                "res_pin_det": "الطرف {pin}، دقة نموذجية ±{tol:.0f}%",
                "imon_pri": "نعم ({g} {uua}/{ua}، أساسي)",
                "imon_pri_det": "R_IMON لـ OCP وR_ILIM للبدء وR_IREF = 40.2 kOhm",
                "imon_shared": "نعم (مشترك مع ILIM)",
                "imon_shared_det": "V_ILIM = 0.60 V عند I_LIM المبرمج",
                "imon_yes": "نعم ({g} {uua}/{ua})",
                "imon_cap_det": "طرف IOUT، مكثف {nf:.0f} nF || R_IMON",
                "imon_prop_det": "خرج تيار متناسب نحو مقاومة إلى GND",
                "none": "لا يوجد",
                "uvlo_adj": "قابل للضبط (Vth={vth:.2f} {uv})",
                "uvlo_adj_det": "مقسم خارجي R_UV1/R_UV2 (R_UV2={r:.0f} {ukohm})",
                "uvlo_int": "داخلي (~{vth:.2f} {uv})",
                "uvlo_int_det": "لا حاجة لمقسم UVLO خارجي",
                "ss_css": "C_SS خارجي ({lo}–{hi} {ums})",
                "ss_css_det": "SR (V/ms) = 45 / C_SS (nF)",
                "ss_dvdt": "C_DVDT خارجي ({lo}–{hi} {ums})",
                "ss_dvdt_det": "تيار شحن DVDT: {i:.2f} {uua}",
                "ss_int": "داخلي (~{val} {ums})",
                "ss_int_det": "زمن صعود داخلي ثابت",
                "int_retry": "إعادة محاولة داخلية (~{ms:.0f} {ums})",
                "int_prot": "حماية حرارية / تيار داخلية",
                "no_flag": "لا يوجد / انظر المخطط",
                "p_part": "القطعة / الحالة",
                "p_mfr": "الشركة المصنعة",
                "p_pkg": "الحزمة والقنوات",
                "dual_ch": "مفتاح طاقة ثنائي القناة",
                "single_ch": "eFuse أحادي القناة / مفتاح حمل",
                "p_vin": "جهد التشغيل (Vin)",
                "def_nom": "الاسمي الافتراضي: {v:.1f} {uv}",
                "p_ilim": "نطاق تيار الفصل (Ilim)",
                "ilim_det": "الدقة ±{tol:.0f}%، المعامل {tc:.3f}%/°C",
                "p_rds": "المقاومة Rds(on) @ 25°C",
                "rds_det": "المعامل الحراري Rds(on): +{tc:.2f}%/°C",
                "p_iq": "تيار السكون (Iq)",
                "iq_det": "التيار النموذجي عند التمكين",
                "p_rtheta": "المقاومة الحرارية RthetaJA",
                "rtheta_det": "مرجع P={pd:.1f} W، مساحة GND={area:.0f} mm²",
                "p_modes": "أوضاع الأعطال المدعومة",
                "def_mode": "الافتراضي: {m}",
                "p_prog": "برمجة حد التيار",
                "p_imon": "مراقبة التيار (IMON)",
                "p_uvlo": "قفل انخفاض الجهد (UVLO)",
                "p_ss": "البدء الناعم / Slew-Rate",
                "p_timers": "المؤقتات والإنذارات",
                "en_flag": "التمكين: {en} | الإنذار: {flt}",
                "p_caps": "الحد الأدنى Cin / Cout",
                "cout_max": "يُنصح Cin > Cout، تحقق من Cout(max)",
                "caps_cer": "سيراميك X7R / X5R قرب VIN/VOUT",
                "p_notes": "ملاحظات التوصيل (ورقة البيانات)",
                "verified": "موثق وفق ورقة البيانات الرسمية",
            },
            "fa": {
                "obsolete": "منسوخ (Obsolete)",
                "active": "فعال (Active)",
                "res_fixed": "داخلی ثابت (بدون مقاومت)",
                "res_fixed_det": "آستانه ثابت 0.20–0.40 A (معمول 0.30 A)",
                "res_pin_det": "پایه {pin}، دقت معمول ±{tol:.0f}%",
                "imon_pri": "بله ({g} {uua}/{ua}، اصلی)",
                "imon_pri_det": "R_IMON برای OCP، R_ILIM راه‌اندازی، R_IREF = 40.2 kOhm",
                "imon_shared": "بله (مشترک با ILIM)",
                "imon_shared_det": "V_ILIM = 0.60 V در I_LIM تنظیم‌شده",
                "imon_yes": "بله ({g} {uua}/{ua})",
                "imon_cap_det": "پایه IOUT، خازن {nf:.0f} nF || R_IMON",
                "imon_prop_det": "خروجی جریان متناسب به مقاومت متصل به GND",
                "none": "ندارد",
                "uvlo_adj": "قابل تنظیم (Vth={vth:.2f} {uv})",
                "uvlo_adj_det": "مقسم خارجی R_UV1/R_UV2 (R_UV2={r:.0f} {ukohm})",
                "uvlo_int": "داخلی (~{vth:.2f} {uv})",
                "uvlo_int_det": "نیازی به مقسم UVLO خارجی نیست",
                "ss_css": "C_SS خارجی ({lo}–{hi} {ums})",
                "ss_css_det": "SR (V/ms) = 45 / C_SS (nF)",
                "ss_dvdt": "C_DVDT خارجی ({lo}–{hi} {ums})",
                "ss_dvdt_det": "جریان شارژ DVDT: {i:.2f} {uua}",
                "ss_int": "داخلی (~{val} {ums})",
                "ss_int_det": "زمان صعود داخلی ثابت",
                "int_retry": "تلاش مجدد داخلی (~{ms:.0f} {ums})",
                "int_prot": "حفاظت حرارتی / جریانی داخلی",
                "no_flag": "ندارد / شماتیک را ببینید",
                "p_part": "قطعه / وضعیت",
                "p_mfr": "سازنده",
                "p_pkg": "پکیج و کانال‌ها",
                "dual_ch": "کلید توان دوکاناله",
                "single_ch": "eFuse تک‌کاناله / کلید بار",
                "p_vin": "ولتاژ کاری (Vin)",
                "def_nom": "نامی پیش‌فرض: {v:.1f} {uv}",
                "p_ilim": "بازه جریان قطع (Ilim)",
                "ilim_det": "دقت ±{tol:.0f}%، ضریب دما {tc:.3f}%/°C",
                "p_rds": "مقاومت Rds(on) @ 25°C",
                "rds_det": "ضریب دمایی Rds(on): +{tc:.2f}%/°C",
                "p_iq": "جریان ساکن (Iq)",
                "iq_det": "جریان معمول در حالت فعال",
                "p_rtheta": "مقاومت حرارتی RthetaJA",
                "rtheta_det": "مرجع P={pd:.1f} W، سطح GND={area:.0f} mm²",
                "p_modes": "حالت‌های خطای پشتیبانی‌شده",
                "def_mode": "پیش‌فرض: {m}",
                "p_prog": "تنظیم محدودیت جریان",
                "p_imon": "پایش جریان (IMON)",
                "p_uvlo": "قفل افت ولتاژ (UVLO)",
                "p_ss": "راه‌اندازی نرم / Slew-Rate",
                "p_timers": "تایمرها و سیگنال خطا",
                "en_flag": "فعال‌سازی: {en} | پرچم: {flt}",
                "p_caps": "حداقل Cin / Cout",
                "cout_max": "توصیه Cin > Cout، بررسی Cout(max)",
                "caps_cer": "سرامیکی X7R / X5R نزدیک VIN/VOUT",
                "p_notes": "نکات سیم‌بندی (دیتاشیت)",
                "verified": "تأیید شده بر اساس دیتاشیت رسمی",
            },
        }
        s = spec_i18n[lang]

        status_val = s["obsolete"] if ic_cfg["obsolete"] else s["active"]
        manufacturer = ic_cfg.get("manufacturer", "—")
        channels = ic_cfg.get("channels", 1)

        if ic_cfg["fixed_ilim"]:
            res_val = s["res_fixed"]
            res_det = s["res_fixed_det"]
        elif ic_cfg.get("res_unit_mohm", False):
            res_val = f"{ic_cfg['res_name']} ({ic_cfg['r_min_kohm'] * 1e6:.0f}–{ic_cfg['r_max_kohm'] * 1e6:.0f} {umohm})"
            res_det = f"{s['res_pin_det'].format(pin=ic_cfg['res_pin'], tol=ic_cfg['ilim_tol'] * 100.0)} (+50 mV fwd / -3 mV rev)"
        else:
            res_val = f"{ic_cfg['res_name']} ({ic_cfg['r_min_kohm']}–{ic_cfg['r_max_kohm']} {ukohm})"
            res_det = s["res_pin_det"].format(pin=ic_cfg["res_pin"], tol=ic_cfg["ilim_tol"] * 100.0)

        if ic_cfg.get("imon_is_primary", False):
            imon_val = s["imon_pri"].format(g=ic_cfg["g_imon_ua_per_a"], uua=uua, ua=ua)
            imon_det = (
                "R_IMON -> OCP, R_ILIM -> startup/ACS, IREF/DAC2 = 1 nF (PMBus 1.3)"
                if ic_cfg.get("has_iref_cap_only", False)
                else s["imon_pri_det"]
            )
        elif ic_cfg["has_imon"]:
            if ic_cfg.get("imon_shared_with_ilim", False):
                imon_val = s["imon_shared"]
                imon_det = s["imon_shared_det"]
            else:
                imon_val = s["imon_yes"].format(g=ic_cfg["g_imon_ua_per_a"], uua=uua, ua=ua)
                if ic_cfg.get("imon_cap_nf", 0.0) > 0.0:
                    imon_det = s["imon_cap_det"].format(nf=ic_cfg["imon_cap_nf"])
                else:
                    imon_det = s["imon_prop_det"]
        else:
            imon_val = s["none"]
            imon_det = "—"

        if ic_cfg.get("has_ov_divider", False):
            uvlo_val = f"UV/OV (Vth = {ic_cfg['v_uvlo_th']:.2f} {uv})"
            uvlo_det = f"3-R UV/OV window (R1+R2 = {ic_cfg['uvlo_r_bot_kohm']:.0f} {ukohm}, 32 {ums} delay)"
        elif ic_cfg["has_uvlo"]:
            uvlo_val = s["uvlo_adj"].format(vth=ic_cfg["v_uvlo_th"], uv=uv)
            uvlo_det = s["uvlo_adj_det"].format(r=ic_cfg["uvlo_r_bot_kohm"], ukohm=ukohm)
        else:
            uvlo_val = s["uvlo_int"].format(vth=ic_cfg["v_uvlo_th"], uv=uv)
            uvlo_det = s["uvlo_int_det"]

        if ic_cfg["has_ss_cap"]:
            ss_val = s["ss_css"].format(lo=ic_cfg["tss_min_lim"], hi=ic_cfg["tss_max_lim"], ums=ums)
            ss_det = s["ss_css_det"]
        elif ic_cfg.get("has_gate_rc", False):
            ss_val = f"GATE RC ({ic_cfg['tss_min_lim']}–{ic_cfg['tss_max_lim']} {ums})"
            ss_det = f"I_GATE(UP) = {ic_cfg['dvdt_i_ua']:.0f} {uua}, R_GATE = 22 {ukohm} + C_GATE"
        elif ic_cfg["has_dvdt_cap"]:
            ss_val = s["ss_dvdt"].format(lo=ic_cfg["tss_min_lim"], hi=ic_cfg["tss_max_lim"], ums=ums)
            ss_det = s["ss_dvdt_det"].format(i=ic_cfg["dvdt_i_ua"], uua=uua)
        else:
            ss_val = s["ss_int"].format(val=ic_cfg["def_tss"], ums=ums)
            ss_det = s["ss_int_det"]

        timer_parts = []
        if ic_cfg["has_itimer_cap"]:
            timer_parts.append(f"ITIMER ({ic_cfg['itimer_min_lim']}–{ic_cfg['itimer_max_lim']} {ums})")
        if ic_cfg.get("has_pmbus", False):
            timer_parts.append(f"PMBus OC_TIMER (0–{ic_cfg['itimer_max_lim']} {ums})")
            timer_parts.append(f"RETRY_CONFIG ({ic_cfg['retry_min_lim']}–{ic_cfg['retry_max_lim']} {ums})")
        if ic_cfg["has_retry_dly_cap"]:
            retry_pin_name = "RETRY" if ic_cfg.get("has_ov_divider", False) else "RETRY_DLY"
            timer_parts.append(f"{retry_pin_name} ({ic_cfg['retry_min_lim']}–{ic_cfg['retry_max_lim']} {ums})")
        if ic_cfg["has_nretry_cap"]:
            timer_parts.append("NRETRY (4/16/64/256/inf)")
        if ic_cfg.get("has_retry_rc", False):
            timer_parts.append(
                f"RC ({ic_cfg['retry_pin_flt']}->{ic_cfg['retry_pin_en']}, R={ic_cfg['retry_r_kohm']:.0f} {ukohm})"
            )
        if not timer_parts:
            if ic_cfg["def_retry"] > 0.0:
                timer_parts.append(s["int_retry"].format(ms=ic_cfg["def_retry"], ums=ums))
            else:
                timer_parts.append(s["int_prot"])

        if ic_cfg.get("en_active_low", False):
            en_pol = "Active-Low (ON# -> GND)"
        elif ic_cfg.get("has_ov_divider", False):
            en_pol = "Active-High (SHDN#, Vth = 0.75 V)"
        else:
            en_pol = f"Active-High ({ic_cfg.get('retry_pin_en', 'EN/UVLO' if ic_cfg['has_uvlo'] else 'EN/ON')})"
        fault_pin = ic_cfg.get("fault_pin")
        if fault_pin:
            flt_txt = f"{fault_pin} ({ic_cfg.get('fault_pullup_kohm', 100):.0f} {ukohm})"
        else:
            flt_txt = s["no_flag"]

        ch_suffix = " / ch" if channels == 2 else ""
        rds_suffix = ch_suffix if channels == 2 else (" (ext. M1/M2)" if ic_cfg.get("is_external_fet", False) else "")
        return [
            (s["p_part"], ic_name, status_val),
            (s["p_mfr"], manufacturer, ic_cfg["mode_note_ru" if is_ru else "mode_note_en"]),
            (s["p_pkg"], f"{ic_cfg['package']} ({channels} ch)", s["dual_ch"] if channels == 2 else s["single_ch"]),
            (s["p_vin"], f"{ic_cfg['vin_min_lim']:.1f} – {ic_cfg['vin_max_lim']:.1f} {uv}",
             s["def_nom"].format(v=ic_cfg["def_vin_nom"], uv=uv)),
            (s["p_ilim"], f"{ic_cfg['ilim_min_lim']:g} – {ic_cfg['ilim_max_lim']:g} {ua}{ch_suffix}",
             s["ilim_det"].format(tol=ic_cfg["ilim_tol"] * 100.0, tc=ic_cfg["ilim_tc"] * 100.0)),
            (s["p_rds"], f"{ic_cfg['rds_on'] * 1000.0:.2f} {umohm}{rds_suffix}",
             s["rds_det"].format(tc=ic_cfg["rds_tc"] * 100.0)),
            (s["p_iq"], f"{ic_cfg['i_q'] * 1e6:.0f} {uua}", s["iq_det"]),
            (s["p_rtheta"], f"{ic_cfg['r_theta_base']:.1f} °C/W",
             s["rtheta_det"].format(pd=ic_cfg["pd_ref"], area=ic_cfg["base_area_ref"])),
            (s["p_modes"], ", ".join(ic_cfg["fault_modes"]), s["def_mode"].format(m=ic_cfg["def_fault_mode"])),
            (s["p_prog"], res_val, res_det),
            (s["p_imon"], imon_val, imon_det),
            (s["p_uvlo"], uvlo_val, uvlo_det),
            (s["p_ss"], ss_val, ss_det),
            (s["p_timers"], "; ".join(timer_parts), s["en_flag"].format(en=en_pol, flt=flt_txt)),
            (s["p_caps"], f"{ic_cfg['cin_min_floor']:.1f} {uuf} / {ic_cfg['cout_min_floor']:.1f} {uuf}",
             s["cout_max"] if ic_cfg.get("has_cout_max_check", False) else s["caps_cer"]),
            (s["p_notes"], ic_cfg.get("wiring_note_ru" if is_ru else "wiring_note_en", "—"), s["verified"]),
        ]

    def get_pdf_theme_colors(self, theme_name=None):
        """Return a cohesive, high-contrast color dictionary for PDF report pages derived from the specified UI theme."""
        active_theme = theme_name if theme_name in self.themes else self.theme
        palette = self.themes[active_theme]
        is_light = (active_theme == "light")
        muted = (
            "#334155"
            if is_light
            else (palette["plot_ref"] if active_theme in ("fallout-pipboy", "metro-2033") else palette["entry_disabled_fg"])
        )
        return {
            "is_light": is_light,
            "page_bg": "#FFFFFF" if is_light else palette["bg_color"],
            "plot_page_bg": "#FFFFFF" if is_light else palette["plot_bg"],
            "title_fg": "#0F172A" if is_light else palette["fg_color"],
            "body_fg": "#0F172A" if is_light else palette["fg_color"],
            "accent_fg": "#0044CC" if is_light else palette["header_sub"],
            "muted_fg": muted,
            "grid": "#CBD5E1" if is_light else palette["plot_grid"],
            "header_bg": "#0B1120" if is_light else palette["header_bg"],
            "header_fg": "#FFFFFF" if is_light else palette["fg_color"],
            "header_sub": "#93C5FD" if is_light else palette["header_sub"],
            "header_accent": "#0055FF" if is_light else palette["blue_color"],
            "table_odd": "#FFFFFF" if is_light else palette["tree_odd"],
            "table_even": "#F8FAFC" if is_light else palette["tree_even"],
            "table_fg": "#0F172A" if is_light else palette["tree_fg"],
            "sch_bg": "#FFFFFF" if is_light else palette["plot_bg"],
            "sch_grid": "#EEF2F7" if is_light else palette["plot_grid"],
            "sch_grid_alpha": 1.0 if is_light else 0.35,
            "sch_frame": "#CBD5E1" if is_light else palette["plot_grid"],
            "sch_wire": "#0F172A" if is_light else palette["plot_fg"],
            "sch_power": "#0055FF" if is_light else palette["plot_line1"],
            "sch_ic_fill": "#F1F5F9" if is_light else palette["tree_even"],
            "sch_comp_fill": "#FFFFFF" if is_light else palette["plot_bg"],
            "sch_value": "#0044CC" if is_light else palette["header_sub"],
            "sch_muted": "#475569" if is_light else muted,
            "sch_strip_bg": "#F8FAFC" if is_light else palette["header_bg"],
            "sch_strip_edge": "#CBD5E1" if is_light else palette["plot_grid"],
        }

    def draw_specs_table_on_axes(self, ax, ic_name, ic_label_full, ic_cfg, t, use_theme=False):
        """Render the formatted IC technical specifications table onto Matplotlib axes for PDF report export."""
        pdf_c = self.get_pdf_theme_colors() if use_theme else self.get_pdf_theme_colors("light")
        ax.clear()
        ax.axis("off")
        ax.set_facecolor(pdf_c["page_bg"])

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
            cell.set_edgecolor(pdf_c["grid"])
            cell.set_linewidth(0.7)
            cell.PAD = 0.04
            if row_idx == 0:
                cell.set_facecolor(pdf_c["header_bg"])
                cell.set_text_props(color=pdf_c["header_fg"], fontweight="bold", family="DejaVu Sans")
            else:
                cell.set_facecolor(pdf_c["table_even"] if row_idx % 2 == 0 else pdf_c["table_odd"])
                if col_idx == 0:
                    cell.set_text_props(color=pdf_c["table_fg"], fontweight="bold", family="DejaVu Sans")
                elif col_idx == 1:
                    cell.set_text_props(color=pdf_c["accent_fg"], fontweight="bold", family="DejaVu Sans Mono")
                else:
                    cell.set_text_props(color=pdf_c["muted_fg"], family="DejaVu Sans")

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
            fg=self.accent_fg,
            activebackground=self.blue_active,
            activeforeground=self.accent_fg,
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

            pdf_c = self.get_pdf_theme_colors()

            with PdfPages(file_path) as pdf:
                # Page 1: Summary & Calculation Results
                fig_page1 = Figure(figsize=(8.27, 11.69), dpi=150, facecolor=pdf_c["page_bg"])
                fig_page1.text(0.06, 0.95, t["pdf_report_title"].format(ic=ic_name), fontsize=13, fontweight="bold",
                               color=pdf_c["title_fg"], family="DejaVu Sans")
                fig_page1.text(
                    0.06, 0.925,
                    t["pdf_meta_line"].format(
                        author=self.author_name,
                        emails=self.author_emails,
                        version=self.app_version,
                        date=timestamp
                    ),
                    fontsize=8, color=pdf_c["accent_fg"], family="DejaVu Sans"
                )
                body_text = (
                    t["pdf_inputs_header"] + "\n"
                    + "\n".join(input_summary) + "\n\n"
                    + t["pdf_results_header"] + "\n"
                    + "\n".join(self.last_output_lines)
                )
                fig_page1.text(0.06, 0.895, body_text, fontsize=8.5, color=pdf_c["body_fg"],
                               family="DejaVu Sans Mono", va="top")
                pdf.savefig(fig_page1, facecolor=pdf_c["page_bg"])

                # Page 2: IC Technical Specifications Table
                fig_page2 = Figure(figsize=(8.27, 11.69), dpi=150, facecolor=pdf_c["page_bg"])
                fig_page2.text(0.05, 0.955, t["pdf_specs_title"].format(ic=ic_label_full), fontsize=12.5, fontweight="bold",
                               color=pdf_c["title_fg"], family="DejaVu Sans")
                fig_page2.text(
                    0.05, 0.932,
                    f"{ic_cfg.get('manufacturer', '')} | {ic_cfg['package']} | {t['mode_label']} {self.fault_mode_var.get()}",
                    fontsize=8.5, color=pdf_c["accent_fg"], family="DejaVu Sans"
                )
                ax_tbl = fig_page2.add_axes([0.05, 0.05, 0.90, 0.86])
                self.draw_specs_table_on_axes(ax_tbl, ic_name, ic_label_full, ic_cfg, t, use_theme=True)
                pdf.savefig(fig_page2, facecolor=pdf_c["page_bg"])

                # Page 3: 3 Characteristic Plots
                fig_page3 = Figure(figsize=(8.27, 11.69), dpi=150, facecolor=pdf_c["plot_page_bg"])
                fig_page3.suptitle(t["pdf_plots_title"].format(ic=ic_name), fontsize=12, fontweight="bold",
                                   color=pdf_c["title_fg"], y=0.97, family="DejaVu Sans")
                ax1 = fig_page3.add_subplot(311, facecolor=pdf_c["plot_page_bg"])
                ax2 = fig_page3.add_subplot(312, facecolor=pdf_c["plot_page_bg"])
                ax3 = fig_page3.add_subplot(313, facecolor=pdf_c["plot_page_bg"])
                self.render_plots(ax1, ax2, ax3, ic_name, ic_cfg, t, force_light=False)
                fig_page3.tight_layout(rect=[0.03, 0.03, 0.97, 0.94], pad=2.0)
                pdf.savefig(fig_page3, facecolor=pdf_c["plot_page_bg"])

                # Page 4: Typical eFuse Schematic
                if self.last_schematic_data is not None:
                    fig_page4 = Figure(figsize=(11.69, 8.27), dpi=150, facecolor=pdf_c["sch_bg"])
                    ax_sch = fig_page4.add_axes([0.02, 0.03, 0.96, 0.94])
                    self.draw_schematic_on_axes(ax_sch, self.last_schematic_data, t, use_theme=True)
                    pdf.savefig(fig_page4, facecolor=pdf_c["sch_bg"])

            messagebox.showinfo(t["pdf_saved_title"], t["pdf_saved_msg"].format(file_path))
        except Exception as exc:
            messagebox.showerror(t["pdf_error_title"], t["pdf_error_msg"].format(exc))

    def draw_schematic_on_axes(self, ax, data, t, use_theme=False):
        """Render the complete typical application schematic with calculated component values onto Matplotlib axes."""
        sc = self.get_pdf_theme_colors() if use_theme else self.get_pdf_theme_colors("light")
        ax.clear()
        ax.set_xlim(0, 1600)
        ax.set_ylim(0, 960)
        ax.invert_yaxis()
        ax.axis("off")
        ax.set_facecolor(sc["sch_bg"])

        ic_name = data["ic_name"]
        ic_label_full = data["ic_label_full"]
        ic_cfg = data["ic_cfg"]

        c_wire = sc["sch_wire"]
        c_power = sc["sch_power"]
        c_ic_fill = sc["sch_ic_fill"]
        c_comp_fill = sc["sch_comp_fill"]
        c_value = sc["sch_value"]
        c_muted = sc["sch_muted"]

        def wire(pts, color=c_wire, lw=2.0):
            """Draw a polyline schematic wire connecting the given (x, y) coordinate tuples."""
            ax.plot([p[0] for p in pts], [p[1] for p in pts], color=color, linewidth=lw,
                    solid_capstyle="round", solid_joinstyle="round", zorder=2)

        def junction(x, y, color=c_wire):
            """Draw a filled circular solder dot at a schematic wire intersection."""
            ax.add_patch(patches.Circle((x, y), 5.5, facecolor=color, edgecolor=color, zorder=5))

        def port(x, y, color=c_power):
            """Draw an external terminal port ring marker at (x, y)."""
            ax.add_patch(patches.Circle((x, y), 8.5, facecolor=c_comp_fill, edgecolor=color, linewidth=2.2, zorder=6))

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
                                           facecolor=c_comp_fill, edgecolor=c_wire, linewidth=1.8, zorder=3))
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
                                           facecolor=c_comp_fill, edgecolor=c_wire, linewidth=1.8, zorder=3))
            ax.text(xm, y - 16, des, fontsize=7.2, fontweight="bold", color=c_wire, ha="center", va="center", family="DejaVu Sans")
            ax.text(xm, y + 18, val1, fontsize=7.0, fontweight="bold", color=c_value, ha="center", va="center", family="DejaVu Sans Mono")

        # Drafting grid and outer frame
        for gx in range(40, 1600, 40):
            ax.plot([gx, gx], [96, 858], color=sc["sch_grid"], linewidth=0.6, alpha=sc["sch_grid_alpha"], zorder=0)
        for gy in range(120, 860, 40):
            ax.plot([20, 1580], [gy, gy], color=sc["sch_grid"], linewidth=0.6, alpha=sc["sch_grid_alpha"], zorder=0)
        ax.add_patch(patches.Rectangle((20, 20), 1560, 920, facecolor="none", edgecolor=sc["sch_frame"], linewidth=1.6, zorder=1))

        # Header bar
        ax.add_patch(patches.Rectangle((20, 20), 1560, 72, facecolor=sc["header_bg"], edgecolor="none", zorder=2))
        ax.add_patch(patches.Rectangle((20, 92), 1560, 5, facecolor=sc["header_accent"], edgecolor="none", zorder=2))
        ax.text(44, 56, t["schematic_title"].format(ic=ic_label_full), fontsize=11.5, fontweight="bold",
                color=sc["header_fg"], ha="left", va="center", family="DejaVu Sans", zorder=3)
        ax.text(1556, 56, f"{t['mode_label']} {data['fault_mode']} | {ic_cfg['package']}", fontsize=8.8, fontweight="bold",
                color=sc["header_sub"], ha="right", va="center", family="DejaVu Sans Mono", zorder=3)

        uv, ua, ukohm, uuf, unf, uw = t["sch_unit_v"], t["sch_unit_a"], t["sch_unit_kohm"], t["sch_unit_uf"], t["sch_unit_nf"], t["sch_unit_w"]
        umm2, ucm2 = t["sch_unit_mm2"], t["sch_unit_cm2"]

        y_rail = 260
        y_gnd = 755
        ic_x, ic_y, ic_w, ic_h = 450, 180, 365, 445
        x_gnd_ic = ic_x + ic_w / 2.0

        if ic_cfg.get("is_external_fet", False):
            # External Back-to-Back N-MOSFET Controller Topology (LTC4368HDD-2#PBF)
            y_top_rail = 165
            ic_x, ic_y, ic_w, ic_h = 480, 285, 360, 385
            x_gnd_ic = ic_x + ic_w / 2.0
            umohm = "мОм" if self.lang == "ru" else "mOhm"

            x_vin, x_cin = 68, 170
            port(x_vin, y_top_rail, c_power)
            ax.text(x_vin - 12, y_top_rail - 40, "VIN", fontsize=9.5, fontweight="bold", color=c_power, ha="left", va="center", family="DejaVu Sans Mono")
            ax.text(x_vin - 12, y_top_rail - 18, f"{data['vin_min']:.1f}-{data['vin_max']:.1f} {uv}", fontsize=8.0, color=c_wire, ha="left", va="center", family="DejaVu Sans Mono")
            wire([(x_vin + 8, y_top_rail), (590, y_top_rail)], c_power, 2.3)
            junction(x_cin, y_top_rail, c_power)
            cap_v(x_cin, y_top_rail, y_gnd, "left", "Cin", f"{data['cin_uf']:.1f} {uuf}", f">={data['cin_v_rating']}{uv} {t['sch_ceramic']}", 505)
            gnd(x_cin, y_gnd)

            # 3-Resistor UV/OV window divider (R3 / R2 / R1)
            x_div = 315
            junction(x_div, y_top_rail, c_power)
            res_v(x_div, y_top_rail, 465, "left", "R3", f"{data['r_uv1_kohm']:.1f} {ukohm}", f"UV={data['vin_min']:.1f}{uv}", 50.0, 315.0)
            junction(x_div, 465, c_wire)
            wire([(x_div, 465), (ic_x, 465)], c_wire, 1.8)
            res_v(x_div, 465, 585, "left", "R2", f"{data['r_ov2_kohm']:.1f} {ukohm}", "1%", 46.0, 525.0)
            junction(x_div, 585, c_wire)
            wire([(x_div, 585), (ic_x, 585)], c_wire, 1.8)
            res_v(x_div, 585, y_gnd, "left", "R1", f"{data['r_ov1_kohm']:.2f} {ukohm}", f"OV={data['vin_max']:.1f}{uv}", 48.0, 670.0)
            gnd(x_div, y_gnd)

            # VIN & SHDN# tap into IC
            x_tap = 395
            junction(x_tap, y_top_rail, c_power)
            wire([(x_tap, y_top_rail), (x_tap, 400), (ic_x, 400)], c_wire, 1.8)
            junction(x_tap, 360, c_wire)
            wire([(x_tap, 360), (ic_x, 360)], c_wire, 1.8)

            # External Back-to-Back N-MOSFET pair block (M1 / M2)
            ax.add_patch(patches.Rectangle((590, 136), 195, 58, facecolor=c_ic_fill, edgecolor=c_power, linewidth=2.0, zorder=3))
            ax.text(687.5, 156, "M1 / M2 (Back-to-Back)", fontsize=8.0, fontweight="bold", color=c_wire, ha="center", va="center", family="DejaVu Sans Mono", zorder=4)
            ax.text(687.5, 178, "Ext. N-MOSFETs (100V)", fontsize=7.2, fontweight="bold", color=c_value, ha="center", va="center", family="DejaVu Sans Mono", zorder=4)

            # Inline R_SENSE shunt
            wire([(785, y_top_rail), (915, y_top_rail)], c_power, 2.3)
            res_h(915, 1070, y_top_rail, "R_SENSE", f"{data['r_nom_kohm'] * 1e6:.2f} {umohm}", 54.0)
            x_vout, x_cout = 1545, 1445
            wire([(1070, y_top_rail), (x_vout - 8, y_top_rail)], c_power, 2.3)
            junction(x_cout, y_top_rail, c_power)
            cap_v(x_cout, y_top_rail, y_gnd, "right", "Cout", f"{data['cout_uf']:.1f} {uuf}", f">={data['cout_v_rating']}{uv} {t['sch_ceramic']}", 505)
            gnd(x_cout, y_gnd)
            port(x_vout, y_top_rail, c_power)
            ax.text(x_vout + 10, y_top_rail - 40, "VOUT", fontsize=9.5, fontweight="bold", color=c_power, ha="right", va="center", family="DejaVu Sans Mono")
            ax.text(x_vout + 10, y_top_rail - 18, f"{data['i_rev_a']:.2f}..+{data['ilim_nom']:.1f} {ua}", fontsize=8.0, color=c_wire, ha="right", va="center", family="DejaVu Sans Mono")

            # GATE drive + R_GATE (22 kOhm) + C_GATE inrush RC
            wire([(ic_x + ic_w, 355), (875, 355), (875, 236), (687.5, 236), (687.5, 194)], c_wire, 1.8)
            junction(687.5, 236, c_wire)
            res_h(575, 687.5, 236, "R_GATE", f"22 {ukohm}", 44.0)
            wire([(575, 236), (546, 236)], c_wire, 1.8)
            wire([(546, 222), (546, 250)], c_wire, 2.2)
            wire([(532, 222), (532, 250)], c_wire, 2.2)
            wire([(532, 236), (502, 236), (502, 250)], c_wire, 1.8)
            wire([(488, 250), (516, 250)], c_wire, 1.8)
            wire([(493, 257), (511, 257)], c_wire, 1.8)
            wire([(497, 264), (507, 264)], c_wire, 1.8)
            ax.text(539, 214, "C_GATE", fontsize=7.2, fontweight="bold", color=c_wire, ha="center", va="center", family="DejaVu Sans")
            ax.text(539, 268, f"{data['c_dvdt_nf']:.2f} {unf}", fontsize=7.0, fontweight="bold", color=c_value, ha="center", va="center", family="DejaVu Sans Mono")

            # SENSE & VOUT Kelvin taps (waterfall, zero crossings)
            junction(905, y_top_rail, c_power)
            wire([(ic_x + ic_w, 405), (905, 405), (905, y_top_rail)], c_wire, 1.8)
            junction(1080, y_top_rail, c_power)
            wire([(ic_x + ic_w, 455), (1080, 455), (1080, y_top_rail)], c_wire, 1.8)

            # FAULT# & RETRY
            wire([(ic_x + ic_w, 520), (925, 520)], c_wire, 1.8)
            port(931, 520, c_wire)
            ax.text(946, 520, f"100 {ukohm} pull-up", fontsize=7.2, fontweight="bold", color=c_muted, ha="left", va="center", family="DejaVu Sans Mono")

            if data["fault_mode"] == "auto-retry":
                wire([(ic_x + ic_w, 600), (975, 600)], c_wire, 1.8)
                cap_v(975, 600, y_gnd, "right", "C_RETRY", f"{data['c_retry_dly_nf']:.1f} {unf}", f"{data['tretry_ms']:.0f} {t['sch_unit_ms']}", 680)
                gnd(975, y_gnd)
            else:
                wire([(ic_x + ic_w, 600), (975, 600), (975, y_gnd)], c_wire, 1.8)
                gnd(975, y_gnd)
                ax.text(992, 650, "GND (Latch-Off)", fontsize=7.2, fontweight="bold", color=c_muted, ha="left", va="center", family="DejaVu Sans Mono")

            # IC GND & Package Box
            wire([(x_gnd_ic, ic_y + ic_h), (x_gnd_ic, y_gnd)], c_wire, 1.9)
            gnd(x_gnd_ic, y_gnd)
            ax.add_patch(patches.Rectangle((ic_x, ic_y), ic_w, ic_h, facecolor=c_ic_fill, edgecolor=c_wire, linewidth=2.2, zorder=3))
            ax.add_patch(patches.Rectangle((ic_x, ic_y), ic_w, 52, facecolor=sc["header_bg"], edgecolor=c_wire, linewidth=1.0, zorder=4))
            ax.text(x_gnd_ic, ic_y + 26, ic_label_full, fontsize=9.0, fontweight="bold", color=sc["header_fg"], ha="center", va="center", family="DejaVu Sans Mono", zorder=5)
            ax.text(x_gnd_ic, ic_y + 72, f"{ic_cfg['manufacturer']} ({ic_cfg['package']})", fontsize=7.5, color=c_muted, ha="center", va="center", family="DejaVu Sans", zorder=5)

            badges = [
                f"R_SENSE = {data['r_nom_kohm'] * 1e6:.2f} {umohm}",
                f"Fwd +{data['ilim_nom']:.1f}{ua} / Rev {data['i_rev_a']:.2f}{ua}",
                f"{t['mode_label']} {data['fault_mode']}",
                "Prot: -40V .. +100V",
            ]
            bx, bw, by = ic_x + 62, ic_w - 124, ic_y + 96
            bh = len(badges) * 30 + 18
            ax.add_patch(patches.Rectangle((bx, by), bw, bh, facecolor=c_comp_fill, edgecolor=sc["sch_frame"], linewidth=1.2, linestyle="--", zorder=4))
            for idx_b, line_b in enumerate(badges):
                ax.text(x_gnd_ic, by + 23 + idx_b * 30, line_b, fontsize=7.1, fontweight="bold", color=c_value, ha="center", va="center", family="DejaVu Sans Mono", zorder=5)

            for lbl, py in [("VIN", 360), ("SHDN#", 400), ("UV", 465), ("OV", 585)]:
                ax.text(ic_x + 10, py, lbl, fontsize=7.5, fontweight="bold", color=c_wire, ha="left", va="center", family="DejaVu Sans Mono", zorder=5)
            for lbl, py in [("GATE", 355), ("SENSE", 405), ("VOUT", 455), ("FAULT#", 520), ("RETRY", 600)]:
                ax.text(ic_x + ic_w - 10, py, lbl, fontsize=7.5, fontweight="bold", color=c_wire, ha="right", va="center", family="DejaVu Sans Mono", zorder=5)
            ax.text(x_gnd_ic, ic_y + ic_h - 14, "GND / EPAD", fontsize=7.5, fontweight="bold", color=c_wire, ha="center", va="center", family="DejaVu Sans Mono", zorder=5)
        else:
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
                res_sub = "1% || 22pF" if ic_cfg.get("has_pmbus", False) else "1%"
                res_v(x_r1, y_curr, y_gnd, "right", ic_cfg["res_name"], f"{data['r_nom_kohm']:.3f} {ukohm}", res_sub, 52.0, 415.0)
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
                    ax.add_patch(patches.Circle((854, y_nr), 4.0, facecolor=c_comp_fill, edgecolor=c_wire, linewidth=1.6, zorder=5))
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

            if ic_cfg.get("has_iref_cap_only", False):
                y_ic = 605
                x_ic = 880
                wire([(ic_x + ic_w, y_ic), (x_ic, y_ic)], c_wire, 1.8)
                cap_v(x_ic, y_ic, y_gnd, "right", "C_IREF", f"1.0 {unf}", "PMBus DAC2", 685)
                gnd(x_ic, y_gnd)
                right_pins.append(("IREF/DAC2", y_ic))

            if ic_cfg.get("has_swen_pullup", False):
                y_sw = 545 if ic_cfg.get("has_pmbus", False) else 600
                wire([(ic_x + ic_w, y_sw), (860, y_sw)], c_wire, 1.8)
                port(866, y_sw, c_wire)
                ax.text(880, y_sw, f"100 {ukohm} -> V_STBY (3.3-5V)", fontsize=7.0, fontweight="bold", color=c_muted,
                        ha="left", va="center", family="DejaVu Sans Mono")
                right_pins.append(("SWEN", y_sw))

            if ic_cfg.get("fault_pin") and not is_rc_auto_retry:
                y_fp = 480 if ic_cfg.get("has_pmbus", False) else (535 if ic_cfg.get("has_ovp_gnd", False) else (490 if ic_name == "SLG59M1707V" else 425))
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
            ax.add_patch(patches.Rectangle((ic_x, ic_y), ic_w, 54, facecolor=sc["header_bg"], edgecolor=c_wire, linewidth=1.0, zorder=4))
            ax.text(ic_x + ic_w / 2.0, ic_y + 27, ic_label_full, fontsize=9.2, fontweight="bold", color=sc["header_fg"],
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
            elif ic_name == "TPS259850RQPR" or ic_cfg.get("has_pmbus", False):
                badges.append("VDD: 10 Ohm + 2.2 uF RC")
            if ic_cfg.get("has_pmbus", False):
                badges.append("PMBus 1.3 (SCL/SDA, 0x40)")
            bx, bw, by = ic_x + 48, ic_w - 96, ic_y + 106
            bh = len(badges) * 30 + 18
            ax.add_patch(patches.Rectangle((bx, by), bw, bh, facecolor=c_comp_fill, edgecolor=sc["sch_frame"],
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
        ax.add_patch(patches.Rectangle((21, 858), 1558, 81, facecolor=sc["sch_strip_bg"], edgecolor=sc["sch_strip_edge"], linewidth=1.2, zorder=2))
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

        btn_save = tk.Button(btn_bar, text=t["schematic_btn_save"], bg=self.blue_color, fg=self.accent_fg,
                             activebackground=self.blue_active, activeforeground=self.accent_fg,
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
