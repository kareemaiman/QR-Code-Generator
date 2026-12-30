"""Fonts and ttk styles for the dark theme."""

import tkinter as tk
from dataclasses import dataclass
from tkinter import font as tkfont
from tkinter import ttk

from qr_designer import config


@dataclass(frozen=True)
class Fonts:
    """The fonts used across the window."""

    body: tuple
    small: tuple
    heading: tuple
    title: tuple


def _pick_fonts(root: tk.Tk) -> Fonts:
    """Use the first preferred font family that is installed."""
    installed = set(tkfont.families(root))
    family = next((f for f in config.FONT_FAMILIES if f in installed), "TkDefaultFont")
    return Fonts((family, 10), (family, 9), (family, 11, "bold"), (family, 15, "bold"))


def _style_base(style: ttk.Style, fonts: Fonts) -> None:
    """Colors shared by every ttk widget, plus label variants."""
    style.theme_use("clam")
    style.configure(".", background=config.CARD, foreground=config.TEXT, font=fonts.body,
                    bordercolor=config.BORDER, lightcolor=config.CARD, darkcolor=config.CARD,
                    troughcolor=config.FIELD, focuscolor=config.ACCENT)
    style.configure("Muted.TLabel", foreground=config.MUTED, font=fonts.small)
    style.configure("Heading.TLabel", font=fonts.heading)


def _style_combobox(root: tk.Tk, style: ttk.Style, fonts: Fonts) -> None:
    """Drop-down menus, including their pop-up list."""
    field = config.FIELD
    style.configure("TCombobox", fieldbackground=field, background=field,
                    foreground=config.TEXT, arrowcolor=config.TEXT, bordercolor=config.BORDER,
                    lightcolor=field, darkcolor=field, padding=6)
    style.map("TCombobox",
              fieldbackground=[("readonly", field)], foreground=[("readonly", config.TEXT)],
              selectbackground=[("readonly", field)],
              selectforeground=[("readonly", config.TEXT)],
              bordercolor=[("focus", config.ACCENT)])
    root.option_add("*TCombobox.font", fonts.body)
    for option, value in (("background", field), ("foreground", config.TEXT),
                          ("selectBackground", config.ACCENT),
                          ("selectForeground", config.ON_ACCENT), ("font", fonts.body)):
        root.option_add(f"*TCombobox*Listbox.{option}", value)


def _style_controls(style: ttk.Style) -> None:
    """Check boxes, the slider and the scroll bar."""
    style.configure("TCheckbutton", indicatorbackground=config.FIELD,
                    indicatorforeground=config.ON_ACCENT, padding=2)
    style.map("TCheckbutton", background=[("active", config.CARD)],
              indicatorbackground=[("selected", config.ACCENT), ("active", config.HOVER)])

    accent = config.ACCENT
    style.configure("Horizontal.TScale", background=accent, troughcolor=config.FIELD,
                    lightcolor=accent, darkcolor=accent, bordercolor=config.CARD)
    style.map("Horizontal.TScale", background=[("active", config.ACCENT_HOVER)])

    style.configure("Vertical.TScrollbar", background=config.HOVER, troughcolor=config.CARD,
                    arrowcolor=config.MUTED, bordercolor=config.CARD,
                    lightcolor=config.HOVER, darkcolor=config.HOVER)
    style.map("Vertical.TScrollbar", background=[("active", accent)])


def _style_button(style: ttk.Style, name: str, back: str, hover: str) -> None:
    """One flat button style with hover and disabled states."""
    states = [("disabled", config.FIELD), ("active", hover)]
    style.configure(name, background=back, foreground=config.ON_ACCENT, borderwidth=0,
                    bordercolor=back, lightcolor=back, darkcolor=back, padding=9)
    style.map(name, background=states, lightcolor=states, darkcolor=states,
              bordercolor=states, foreground=[("disabled", config.MUTED)])


def apply_theme(root: tk.Tk) -> Fonts:
    """Style the whole application and return the fonts it uses."""
    fonts = _pick_fonts(root)
    style = ttk.Style(root)
    _style_base(style, fonts)
    _style_combobox(root, style, fonts)
    _style_controls(style)
    _style_button(style, "Accent.TButton", config.ACCENT, config.ACCENT_HOVER)
    _style_button(style, "Secondary.TButton", config.FIELD, config.HOVER)
    return fonts
