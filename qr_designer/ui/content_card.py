"""The content card: free text or a template form."""

import tkinter as tk
from tkinter import ttk
from typing import Callable

from qr_designer import config
from qr_designer.core import templates
from qr_designer.ui.theme import Fonts
from qr_designer.ui.widgets import card, combo, entry


class ContentCard:
    """Lets the user pick a content type and fill it in."""

    def __init__(self, parent: tk.Widget, fonts: Fonts, on_change: Callable[[], None]) -> None:
        """Build the type menu, the text box and one form per template."""
        self.fonts = fonts
        self.on_change = on_change
        self.content_type = tk.StringVar(value=templates.TEXT)
        self.values: dict[str, dict[str, tk.StringVar]] = {}
        self.forms: dict[str, ttk.Frame] = {}
        self._secrets: list[tk.Entry] = []

        inner = card(parent, "Content")
        combo(inner, "Type", self.content_type, templates.CONTENT_TYPES, self._switch)
        self.holder = ttk.Frame(inner)
        self.holder.pack(fill="x")
        self.forms[templates.TEXT] = self._build_text()
        for name, fields in templates.FIELDS.items():
            self.forms[name] = self._build_form(name, fields)
        self.count_lbl = ttk.Label(inner, style="Muted.TLabel")
        self.count_lbl.pack(anchor="e", pady=(4, 0))
        self.forms[templates.TEXT].pack(fill="x")

    def _build_text(self) -> ttk.Frame:
        """The free text box."""
        frame = ttk.Frame(self.holder)
        self.text_input = tk.Text(
            frame, height=2, width=1, wrap="char", undo=True, bg=config.FIELD, fg=config.TEXT,
            insertbackground=config.TEXT, selectbackground=config.ACCENT, relief="flat", bd=0,
            padx=10, pady=8, font=self.fonts.body, highlightthickness=1,
            highlightbackground=config.BORDER, highlightcolor=config.ACCENT)
        self.text_input.insert("1.0", config.DEFAULT_TEXT)
        self.text_input.edit_reset()
        self.text_input.edit_modified(False)
        self.text_input.pack(fill="x")
        self.text_input.bind("<<Modified>>", self._on_text_modified)
        return frame

    def _build_form(self, name: str, fields: tuple[templates.Field, ...]) -> ttk.Frame:
        """Inputs for one template."""
        frame = ttk.Frame(self.holder)
        self.values[name] = {}
        for field in fields:
            variable = tk.StringVar(value=field.choices[0] if field.choices else "")
            self.values[name][field.key] = variable
            if field.choices:
                combo(frame, field.label, variable, field.choices, self.on_change)
                continue
            ttk.Label(frame, text=field.label, style="Muted.TLabel").pack(anchor="w", pady=(4, 2))
            widget = entry(frame, variable, self.fonts.body, field.secret)
            variable.trace_add("write", lambda *args: self.on_change())
            if field.secret:
                self._secrets.append(widget)
                self._add_reveal(frame)
        return frame

    def _add_reveal(self, frame: ttk.Frame) -> None:
        """A check box that shows the password."""
        shown = tk.BooleanVar(value=False)
        ttk.Checkbutton(
            frame, text="Show password", variable=shown,
            command=lambda: [w.configure(show="" if shown.get() else "•") for w in self._secrets]
        ).pack(anchor="w", pady=(2, 0))

    def _switch(self) -> None:
        """Show the form for the chosen type."""
        for frame in self.forms.values():
            frame.pack_forget()
        self.forms[self.content_type.get()].pack(fill="x")
        self.on_change()

    def _on_text_modified(self, _event: tk.Event) -> None:
        """Report real edits and re-arm Tk's modified flag."""
        if self.text_input.edit_modified():
            self.text_input.edit_modified(False)
            self.on_change()

    def payload(self) -> str:
        """The text to encode. Raises ValueError if a form is incomplete."""
        kind = self.content_type.get()
        if kind == templates.TEXT:
            return self.text_input.get("1.0", "end-1c").strip()
        values = {key: variable.get() for key, variable in self.values[kind].items()}
        return templates.build_payload(kind, values)

    def show_count(self, used: int, limit: int) -> None:
        """Update the byte counter, red when over the limit."""
        self.count_lbl.configure(text=f"{used} / {limit} bytes",
                                 foreground=config.ERROR if used > limit else config.MUTED)
