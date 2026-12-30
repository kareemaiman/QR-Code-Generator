"""The left column of options. It draws widgets and reports events."""

import tkinter as tk
from dataclasses import dataclass
from tkinter import ttk
from typing import Callable

from qr_designer import config
from qr_designer.core.design import ERROR_LEVELS, FILL_STYLES, MODULE_STYLES
from qr_designer.ui.content_card import ContentCard
from qr_designer.ui.look import LookState
from qr_designer.ui.theme import Fonts
from qr_designer.ui.widgets import ScrollArea, card, columns, combo, entry

SWATCHES = (("primary", "Primary"), ("secondary", "Secondary"), ("background", "Background"))


@dataclass(frozen=True)
class Callbacks:
    """What the controller wants to hear about."""

    content_changed: Callable[[], None]
    design_changed: Callable[[], None]
    error_level_changed: Callable[[], None]
    fill_style_changed: Callable[[], None]
    auto_color_changed: Callable[[], None]
    logo_size_changed: Callable[[], None]
    pick_color: Callable[[str], None]
    upload_logo: Callable[[], None]
    load_preset: Callable[[str], None]
    save_preset: Callable[[str], None]
    delete_preset: Callable[[str], None]


class SettingsPanel(tk.Frame):
    """All the option cards."""

    def __init__(self, parent: tk.Widget, fonts: Fonts, look: LookState,
                 callbacks: Callbacks) -> None:
        """Build the title and the cards."""
        super().__init__(parent, bg=config.BG)
        self.fonts = fonts
        self.look = look
        self.callbacks = callbacks
        tk.Label(self, text=config.WINDOW_TITLE, bg=config.BG, fg=config.TEXT,
                 font=fonts.title).pack(anchor="w", pady=(0, 8))
        area = ScrollArea(self)
        area.pack(fill="both", expand=True)
        self.content = ContentCard(area.body, fonts, callbacks.content_changed)
        self._build_style_card(area.body)
        self._build_color_card(area.body)
        self._build_logo_card(area.body)
        self._build_export_card(area.body)
        self._build_preset_card(area.body)

    def _build_style_card(self, parent: tk.Widget) -> None:
        """Module shape and error correction, side by side."""
        left, right = columns(card(parent, "Style"), 2)
        combo(left, "Module shape", self.look.module_style, MODULE_STYLES,
              self.callbacks.design_changed)
        combo(right, "Error correction", self.look.error_level, ERROR_LEVELS,
              self.callbacks.error_level_changed)

    def _build_color_card(self, parent: tk.Widget) -> None:
        """Fill style, color swatches and color options."""
        inner = card(parent, "Colors")
        combo(inner, "Fill", self.look.fill_style, FILL_STYLES, self.callbacks.fill_style_changed)
        self.swatches: dict[str, tk.Button] = {}
        for cell, (key, label) in zip(columns(inner, len(SWATCHES)), SWATCHES):
            ttk.Label(cell, text=label, style="Muted.TLabel").pack(anchor="w")
            swatch = tk.Button(
                cell, font=self.fonts.small, relief="flat", bd=0, pady=8,
                highlightthickness=1, highlightbackground=config.BORDER,
                command=lambda k=key: self.callbacks.pick_color(k))
            swatch.pack(fill="x", pady=(3, 8))
            self.swatches[key] = swatch
        ttk.Checkbutton(inner, text="Take colors from the logo", variable=self.look.auto_color,
                        command=self.callbacks.auto_color_changed).pack(anchor="w")
        ttk.Checkbutton(inner, text="Transparent background", variable=self.look.transparent,
                        command=self.callbacks.design_changed).pack(anchor="w")

    def _build_logo_card(self, parent: tk.Widget) -> None:
        """Logo file, on/off switch and size slider."""
        inner = card(parent, "Logo")
        ttk.Button(inner, text="Choose image…", style="Secondary.TButton",
                   command=self.callbacks.upload_logo).pack(fill="x")
        self.logo_name_lbl = ttk.Label(inner, text="No file selected", style="Muted.TLabel")
        self.logo_name_lbl.pack(anchor="w", pady=(4, 6))
        ttk.Checkbutton(inner, text="Show logo in the center", variable=self.look.enable_logo,
                        command=self.callbacks.design_changed).pack(anchor="w")
        header = ttk.Frame(inner)
        header.pack(fill="x", pady=(8, 2))
        ttk.Label(header, text="Logo size", style="Muted.TLabel").pack(side="left")
        self.size_lbl = ttk.Label(header, style="Muted.TLabel")
        self.size_lbl.pack(side="right")
        ttk.Scale(inner, from_=config.LOGO_MIN_PERCENT, to=config.LOGO_MAX_PERCENT,
                  variable=self.look.logo_size,
                  command=lambda value: self.callbacks.logo_size_changed()).pack(fill="x")

    def _build_export_card(self, parent: tk.Widget) -> None:
        """File format and pixel size."""
        left, right = columns(card(parent, "Export"), 2)
        combo(left, "Format", self.look.export_format, config.EXPORT_FORMATS,
              self.callbacks.design_changed)
        combo(right, "Size in pixels", self.look.export_size, config.EXPORT_SIZES,
              self.callbacks.design_changed)

    def _build_preset_card(self, parent: tk.Widget) -> None:
        """Save, load and delete named looks."""
        inner = card(parent, "Presets")
        self.preset_name = tk.StringVar()
        self.preset_box = combo(inner, "Saved looks", self.preset_name, (),
                                lambda: self.callbacks.load_preset(self.preset_name.get()))
        ttk.Label(inner, text="Name", style="Muted.TLabel").pack(anchor="w", pady=(0, 2))
        name = tk.StringVar()
        entry(inner, name, self.fonts.body)
        save_cell, delete_cell = columns(inner, 2)
        ttk.Button(save_cell, text="Save look", style="Secondary.TButton",
                   command=lambda: self.callbacks.save_preset(
                       name.get().strip() or self.preset_name.get())).pack(fill="x", pady=(8, 0))
        ttk.Button(delete_cell, text="Delete", style="Secondary.TButton",
                   command=lambda: self.callbacks.delete_preset(
                       self.preset_name.get())).pack(fill="x", pady=(8, 0))

    def show_presets(self, names: list[str], selected: str = "") -> None:
        """Refresh the preset menu."""
        self.preset_box.configure(values=names)
        self.preset_name.set(selected)

    def show_logo_name(self, name: str) -> None:
        """Show which logo file is in use."""
        self.logo_name_lbl.configure(text=name or "No file selected")

    def show_logo_size(self) -> None:
        """Show the slider's value."""
        self.size_lbl.configure(text=f"{self.look.logo_size.get():.0f}%")

    def show_swatch(self, key: str, color: str | None, text_color: str, editable: bool) -> None:
        """Paint one swatch. A `color` of None means it is not used."""
        swatch = self.swatches[key]
        if color is None:
            swatch.configure(state="disabled", text="—", bg=config.FIELD,
                             disabledforeground=config.MUTED, cursor="")
            return
        swatch.configure(
            state="normal" if editable else "disabled", text=color.upper(), bg=color,
            fg=text_color, activebackground=color, activeforeground=text_color,
            disabledforeground=text_color, cursor="hand2" if editable else "")
