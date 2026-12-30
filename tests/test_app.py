"""The window, driven without user input. Skipped without a display."""

import tkinter as tk
import unittest
from unittest import mock

from qr_designer.core import templates
from qr_designer.core.store import Store
from qr_designer.ui.app import QRGeneratorApp
from tests.helpers import TempDirTestCase


class AppTests(TempDirTestCase):
    """Basic behaviour of the controller."""

    def setUp(self) -> None:
        """Open the window with a throwaway settings file."""
        super().setUp()
        try:
            self.root = tk.Tk()
        except tk.TclError:
            self.skipTest("no display")
        self.addCleanup(self._destroy)
        self.settings_file = self.folder / "settings.json"
        self.app = QRGeneratorApp(self.root, Store(self.settings_file))
        self.root.update()
        self.app.render_preview()

    def _destroy(self) -> None:
        """Close the window if a test did not."""
        try:
            self.root.destroy()
        except tk.TclError:
            pass

    def test_templates_drive_the_preview(self) -> None:
        """An incomplete form blocks output; a complete one allows it."""
        content = self.app.settings.content
        content.content_type.set(templates.WIFI)
        content._switch()
        self.app.render_preview()
        self.assertFalse(self.app.has_preview)
        content.values[templates.WIFI]["ssid"].set("home")
        content.values[templates.WIFI]["password"].set("secret-pass")
        self.app.render_preview()
        self.assertTrue(self.app.has_preview)

    def test_presets_and_last_look_are_saved_without_content(self) -> None:
        """The look persists; the text and passwords never do."""
        self.app.settings.content.values[templates.WIFI]["password"].set("secret-pass")
        self.app.look.module_style.set("Circle")
        self.app.save_preset("mine")
        self.app.look.module_style.set("Square")
        self.app.load_preset("mine")
        self.assertEqual(self.app.look.module_style.get(), "Circle")
        self.app.close()
        saved = self.settings_file.read_text(encoding="utf-8")
        self.assertIn("Circle", saved)
        self.assertNotIn("secret-pass", saved)
        self.assertNotIn("github.com", saved)

    def test_bad_logo_is_reported(self) -> None:
        """A non-image shows a dialog and changes nothing."""
        bad = self.folder / "bad.png"
        bad.write_text("not an image", encoding="utf-8")
        with mock.patch("qr_designer.ui.app.messagebox.showerror") as dialog, \
                self.assertLogs("qr_designer.ui.app", "ERROR"):
            self.app.set_logo(str(bad))
        dialog.assert_called_once()
        self.assertEqual(self.app.look.logo_path, "")


if __name__ == "__main__":
    unittest.main()
