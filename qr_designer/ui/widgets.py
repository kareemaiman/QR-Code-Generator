"""Small reusable widgets."""

import tkinter as tk
from tkinter import ttk
from typing import Callable

from qr_designer import config


def card(parent: tk.Widget, title: str) -> ttk.Frame:
    """A bordered, titled section."""
    frame = tk.Frame(parent, bg=config.CARD, highlightbackground=config.BORDER,
                     highlightthickness=1)
    frame.pack(fill="x", pady=(0, 8), padx=(0, 8))
    inner = ttk.Frame(frame, padding=(14, 10))
    inner.pack(fill="x")
    ttk.Label(inner, text=title, style="Heading.TLabel").pack(anchor="w", pady=(0, 6))
    return inner


def combo(parent: tk.Widget, label: str, variable: tk.Variable, values,
          command: Callable[[], None]) -> ttk.Combobox:
    """A labelled read-only drop-down."""
    ttk.Label(parent, text=label, style="Muted.TLabel").pack(anchor="w", pady=(0, 3))
    box = ttk.Combobox(parent, textvariable=variable, values=list(values), state="readonly",
                       width=1)
    box.pack(fill="x", pady=(0, 6))
    box.bind("<<ComboboxSelected>>", lambda e: (box.selection_clear(), command()))
    return box


def columns(parent: tk.Widget, count: int) -> list[ttk.Frame]:
    """`count` equal-width cells side by side."""
    row = ttk.Frame(parent)
    row.pack(fill="x")
    cells = []
    for column in range(count):
        row.columnconfigure(column, weight=1, uniform="cell")
        cell = ttk.Frame(row)
        cell.grid(row=0, column=column, sticky="ew",
                  padx=(0, 6 if column < count - 1 else 0))
        cells.append(cell)
    return cells


def entry(parent: tk.Widget, variable: tk.StringVar, font: tuple, secret: bool = False) -> tk.Entry:
    """A dark single-line input."""
    field = tk.Entry(
        parent, textvariable=variable, bg=config.FIELD, fg=config.TEXT, relief="flat", bd=0,
        insertbackground=config.TEXT, selectbackground=config.ACCENT, font=font, width=1,
        highlightthickness=1, highlightbackground=config.BORDER, highlightcolor=config.ACCENT,
        show="•" if secret else "")
    field.pack(fill="x", ipady=5)
    return field


class ScrollArea(tk.Frame):
    """A column that scrolls when its content is taller than the window."""

    def __init__(self, parent: tk.Widget) -> None:
        """Create the scrolling canvas; put widgets inside `self.body`."""
        super().__init__(parent, bg=config.BG)
        self.canvas = tk.Canvas(self, bg=config.BG, highlightthickness=0,
                                width=config.SETTINGS_WIDTH - 30, yscrollincrement=24)
        scrollbar = ttk.Scrollbar(self, orient="vertical", command=self.canvas.yview)
        self.canvas.configure(yscrollcommand=scrollbar.set)
        scrollbar.pack(side="right", fill="y")
        self.canvas.pack(side="left", fill="both", expand=True)

        self.body = tk.Frame(self.canvas, bg=config.BG)
        window = self.canvas.create_window((0, 0), window=self.body, anchor="nw")
        self.body.bind("<Configure>", lambda e: self.canvas.configure(
            scrollregion=self.canvas.bbox("all")))
        self.canvas.bind("<Configure>", lambda e: self.canvas.itemconfigure(window, width=e.width))
        for sequence in ("<MouseWheel>", "<Button-4>", "<Button-5>"):
            self.bind_all(sequence, self._on_wheel)

    def _on_wheel(self, event: tk.Event) -> None:
        """Scroll only for events inside this area, and only if it overflows."""
        if not str(event.widget).startswith(str(self)):
            return
        if self.body.winfo_height() <= self.canvas.winfo_height():
            return
        up = event.num == 4 or event.delta > 0
        self.canvas.yview_scroll(-2 if up else 2, "units")
