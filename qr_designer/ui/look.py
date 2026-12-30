"""Tk variables holding the current look, convertible to and from plain data."""

import tkinter as tk

from qr_designer.core.design import Design

COLOR_KEYS = ("primary", "secondary", "background")


class LookState:
    """The current choices for everything except the content."""

    def __init__(self, look: dict) -> None:
        """Create the variables from a complete look (see core.store)."""
        self.module_style = tk.StringVar()
        self.fill_style = tk.StringVar()
        self.error_level = tk.StringVar()
        self.auto_color = tk.BooleanVar()
        self.enable_logo = tk.BooleanVar()
        self.logo_size = tk.DoubleVar()
        self.transparent = tk.BooleanVar()
        self.export_size = tk.IntVar()
        self.export_format = tk.StringVar()
        self.colors: dict[str, tuple] = {}
        self.logo_path = ""
        self.apply(look)

    def _variables(self) -> dict[str, tk.Variable]:
        """Look keys that map straight onto a Tk variable."""
        return {
            "module_style": self.module_style, "fill_style": self.fill_style,
            "error_level": self.error_level, "auto_color": self.auto_color,
            "enable_logo": self.enable_logo, "logo_size": self.logo_size,
            "transparent": self.transparent, "export_size": self.export_size,
            "export_format": self.export_format,
        }

    def apply(self, look: dict) -> None:
        """Set every choice from a complete look."""
        for key, variable in self._variables().items():
            variable.set(look[key])
        self.colors = {key: tuple(look[key]) for key in COLOR_KEYS}
        self.logo_path = look["logo_path"]

    def snapshot(self) -> dict:
        """The choices as data that can be saved."""
        look = {key: variable.get() for key, variable in self._variables().items()}
        look.update({key: list(color) for key, color in self.colors.items()})
        look["logo_path"] = self.logo_path
        return look

    def design(self) -> Design:
        """The choices as the renderer wants them."""
        return Design(
            module_style=self.module_style.get(),
            fill_style=self.fill_style.get(),
            error_level=self.error_level.get(),
            logo_path=self.logo_path if self.enable_logo.get() and self.logo_path else None,
            logo_ratio=self.logo_size.get() / 100,
            transparent=self.transparent.get(),
            **self.colors,
        )
