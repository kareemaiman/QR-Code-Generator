"""Export and clipboard handling for the controller."""

import logging
import os
from tkinter import filedialog, messagebox

from qr_designer import config
from qr_designer.core import clipboard, encode, export

log = logging.getLogger(__name__)


class OutputActions:
    """Mixin: needs `look`, `settings`, `preview`, `has_preview` and `flush_render()`."""

    def save_qr(self) -> None:
        """Ask where to save, then export in the chosen format."""
        self.flush_render()
        if not self.has_preview:
            return
        extension = config.EXPORT_FORMATS[self.look.export_format.get()]
        path = filedialog.asksaveasfilename(
            defaultextension=extension, initialfile=f"qr-code{extension}",
            filetypes=[(f"{self.look.export_format.get()} file", f"*{extension}"),
                       ("All files", "*.*")])
        if path:
            self.write_file(path)

    def write_file(self, path: str) -> None:
        """Export the current design to `path`."""
        design = self.look.design()
        try:
            qr = encode.build_matrix(self.settings.content.payload(), design.error_level)
            export.save(qr, design, path, self.look.export_size.get())
        except (OSError, ValueError) as error:
            log.exception("Export failed")
            messagebox.showerror(
                "Export", f"Could not save the image. Check the folder and file type.\n\n{error}")
            return
        self.preview.show_status(f"Saved {os.path.basename(path)}", config.TEXT)

    def copy_qr(self) -> None:
        """Put the code on the clipboard as a PNG."""
        self.flush_render()
        if not self.has_preview:
            return
        design = self.look.design()
        try:
            qr = encode.build_matrix(self.settings.content.payload(), design.error_level)
            clipboard.copy_png(export.png_bytes(qr, design, self.look.export_size.get()))
        except (OSError, ValueError) as error:
            log.exception("Copy failed")
            messagebox.showerror("Copy", str(error))
            return
        self.preview.show_status("Copied to the clipboard", config.TEXT)
