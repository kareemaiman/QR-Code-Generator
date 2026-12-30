"""Encoding, export, colors, templates and saved settings."""

import unittest
from xml.etree import ElementTree

from PIL import Image

from qr_designer.core import colors, encode, export, store, templates
from qr_designer.core.design import Design
from tests.helpers import TempDirTestCase

HIGH = "High (30%)"


class EncodeAndExportTests(TempDirTestCase):
    """Matrix building and files."""

    def test_empty_and_oversized_text(self) -> None:
        """Both are reported as ValueError."""
        for text in ("", "x" * 3000):
            with self.assertRaises(ValueError):
                encode.build_matrix(text, HIGH)

    def test_formats_and_sizes(self) -> None:
        """Every format is written at the requested size."""
        qr = encode.build_matrix("hello", HIGH)
        for name in ("a.png", "a.jpg"):
            export.save(qr, Design(transparent=True), self.folder / name, 1024)
            with Image.open(self.folder / name) as image:
                self.assertEqual(image.size, (1024, 1024))
        export.save(qr, Design(), self.folder / "a.svg", 2048)
        root = ElementTree.parse(self.folder / "a.svg").getroot()
        self.assertEqual(root.get("width"), "2048")

    def test_transparency(self) -> None:
        """The corner is see-through only when asked."""
        qr = encode.build_matrix("hello", HIGH)
        self.assertEqual(export.render_sized(qr, Design(transparent=True), 300)
                         .getpixel((0, 0))[3], 0)
        self.assertEqual(export.render_sized(qr, Design(), 300).mode, "RGB")

    def test_dense_code_is_not_shrunk_too_far(self) -> None:
        """A very long text is exported larger than a small request."""
        qr = encode.build_matrix("x" * 1200, HIGH)
        self.assertGreater(export.export_pixels(qr, 512), 512)


class ColorTests(TempDirTestCase):
    """Logo colors and contrast."""

    def test_extracted_colors_contrast_with_white(self) -> None:
        """Pale logo colors are darkened."""
        path = self.folder / "pale.png"
        Image.new("RGB", (50, 50), (255, 240, 80)).save(path)
        found = colors.extract_dominant_colors(str(path), 2)
        self.assertEqual(len(found), 2)
        self.assertFalse(colors.is_low_contrast(found, (255, 255, 255)))


class TemplateTests(unittest.TestCase):
    """Wi-Fi, contact and email payloads."""

    def test_wifi_escapes_special_characters(self) -> None:
        """Separators inside values are escaped."""
        payload = templates.build_payload(
            templates.WIFI, {"ssid": "My;Net", "password": 'a:b\\c"d'})
        self.assertEqual(payload, 'WIFI:T:WPA;S:My\\;Net;P:a\\:b\\\\c\\"d;;')

    def test_open_wifi(self) -> None:
        """No password is needed without security."""
        self.assertEqual(
            templates.build_payload(templates.WIFI, {"ssid": "cafe", "security": "None"}),
            "WIFI:T:nopass;S:cafe;;")

    def test_contact(self) -> None:
        """Name is split and empty fields are left out."""
        card = templates.build_payload(templates.CONTACT, {"name": "Ada Lovelace", "phone": "123"})
        self.assertIn("N:Lovelace;Ada;;;", card)
        self.assertIn("TEL:123", card)
        self.assertNotIn("EMAIL", card)

    def test_email(self) -> None:
        """Subject is percent-encoded."""
        link = templates.build_payload(
            templates.EMAIL, {"address": "a@b.co", "subject": "Hi & bye"})
        self.assertEqual(link, "mailto:a@b.co?subject=Hi%20%26%20bye")

    def test_missing_required_fields(self) -> None:
        """Incomplete forms explain themselves."""
        for kind in templates.FIELDS:
            with self.assertRaises(ValueError):
                templates.build_payload(kind, {})


class StoreTests(TempDirTestCase):
    """The settings file."""

    def test_round_trip(self) -> None:
        """Presets survive a restart."""
        path = self.folder / "settings.json"
        first = store.Store(path)
        first.presets["night"] = store.clean_look({"module_style": "Circle"})
        first.write()
        self.assertEqual(store.Store(path).presets["night"]["module_style"], "Circle")

    def test_damaged_file_is_set_aside(self) -> None:
        """Bad JSON does not stop the app or get overwritten silently."""
        path = self.folder / "settings.json"
        path.write_text("{not json", encoding="utf-8")
        with self.assertLogs("qr_designer.core.store", "ERROR"):
            loaded = store.Store(path)
        self.assertEqual(loaded.last, store.DEFAULT_LOOK)
        self.assertTrue(path.with_suffix(".bad").exists())

    def test_invalid_values_are_replaced(self) -> None:
        """Hand-edited nonsense falls back to defaults."""
        look = store.clean_look({"primary": [999, 0, 0], "logo_size": "big", "fill_style": 3})
        self.assertEqual(look, store.DEFAULT_LOOK)
