"""Preset and last-look handling for the controller."""

import logging
from tkinter import messagebox

log = logging.getLogger(__name__)


class PresetActions:
    """Mixin: needs `store`, `look`, `settings` and `refresh_all()`."""

    def _write_store(self) -> bool:
        """Save the settings file, telling the user if that fails."""
        try:
            self.store.write()
        except OSError as error:
            log.exception("Could not save settings")
            messagebox.showerror(
                "Settings", f"Could not save to {self.store.path}. Check its permissions.\n\n{error}")
            return False
        return True

    def load_preset(self, name: str) -> None:
        """Apply a saved look."""
        if name in self.store.presets:
            self.look.apply(self.store.presets[name])
            self.refresh_all()

    def save_preset(self, name: str) -> None:
        """Store the current look under `name`, asking before replacing one."""
        if not name:
            messagebox.showinfo("Presets", "Type a name for this look first.")
            return
        if name in self.store.presets and not messagebox.askyesno(
                "Presets", f"Replace the saved look “{name}”?"):
            return
        self.store.presets[name] = self.look.snapshot()
        if self._write_store():
            self.settings.show_presets(sorted(self.store.presets), name)

    def delete_preset(self, name: str) -> None:
        """Remove a saved look after confirmation."""
        if name not in self.store.presets:
            return
        if not messagebox.askyesno("Presets", f"Delete the saved look “{name}”?"):
            return
        del self.store.presets[name]
        if self._write_store():
            self.settings.show_presets(sorted(self.store.presets))

    def close(self) -> None:
        """Remember the look for next time, then quit."""
        self.store.last = self.look.snapshot()
        self._write_store()
        self.root.destroy()
