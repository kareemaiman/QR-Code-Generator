"""The preview area, status line and output buttons."""

import tkinter as tk
from tkinter import ttk
from typing import Callable

from qr_designer import config
from qr_designer.ui.theme import Fonts


class PreviewPanel(tk.Frame):
    """Shows the code and the Copy and Export buttons."""

    def __init__(self, parent: tk.Widget, fonts: Fonts, on_resize: Callable[[], None],
                 on_export: Callable[[], None], on_copy: Callable[[], None]) -> None:
        """Build the panel."""
        super().__init__(parent, bg=config.CARD, highlightbackground=config.BORDER,
                         highlightthickness=1)
        self.fonts = fonts
        self._photo: tk.PhotoImage | None = None  # Tk drops images without a reference
        inner = ttk.Frame(self, padding=16)
        inner.pack(fill="both", expand=True)
        ttk.Label(inner, text="Preview", style="Heading.TLabel").pack(anchor="w")

        # Packed from the bottom so the buttons never get squeezed out.
        buttons = ttk.Frame(inner)
        buttons.pack(side="bottom", fill="x")
        self.copy_btn = ttk.Button(buttons, text="Copy   (Ctrl+Shift+C)",
                                   style="Secondary.TButton", command=on_copy)
        self.copy_btn.pack(side="left", padx=(0, 8))
        self.export_btn = ttk.Button(buttons, text="Export QR code   (Ctrl+S)",
                                     style="Accent.TButton", command=on_export)
        self.export_btn.pack(side="left", fill="x", expand=True)
        self.status_lbl = ttk.Label(inner, style="Muted.TLabel", anchor="center")
        self.status_lbl.pack(side="bottom", fill="x", pady=(0, 10))

        self.canvas = tk.Canvas(inner, bg=config.CARD, highlightthickness=0,
                                width=100, height=100)
        self.canvas.pack(expand=True, fill="both", pady=10)
        self.canvas.bind("<Configure>", lambda e: on_resize())

    def available_side(self) -> int:
        """Side of the largest square preview that fits."""
        return max(100, min(self.canvas.winfo_width(), self.canvas.winfo_height()) - 16)

    def _center(self) -> tuple[int, int]:
        """Middle of the canvas."""
        return self.canvas.winfo_width() // 2, self.canvas.winfo_height() // 2

    def _enable_output(self, enabled: bool) -> None:
        """Enable or disable both output buttons."""
        for button in (self.export_btn, self.copy_btn):
            button.state(["!disabled" if enabled else "disabled"])

    def show_image(self, ppm_data: bytes) -> None:
        """Display a PPM image, which Tk reads without Pillow's ImageTk."""
        self.canvas.delete("all")
        self._photo = tk.PhotoImage(data=ppm_data, format="PPM")
        self.canvas.create_image(*self._center(), image=self._photo)
        self._enable_output(True)

    def show_message(self, message: str) -> None:
        """Replace the preview with an explanation and disable output."""
        self.canvas.delete("all")
        self._photo = None
        self._enable_output(False)
        self.show_status("")
        width = max(100, self.canvas.winfo_width() - 40)
        self.canvas.create_text(*self._center(), text=message, fill=config.MUTED,
                                font=self.fonts.body, width=width, justify="center")

    def show_status(self, message: str, color: str = config.MUTED) -> None:
        """Set the line under the preview."""
        self.status_lbl.configure(text=message, foreground=color)
