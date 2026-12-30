"""Shared helpers for the tests."""

import tempfile
import unittest
from pathlib import Path

from PIL import Image, ImageDraw

try:
    import zxingcpp
except ImportError:  # development dependency, see requirements-dev.txt
    zxingcpp = None

needs_decoder = unittest.skipIf(zxingcpp is None, "zxing-cpp is not installed")


def decode(image: Image.Image, background: tuple = (255, 255, 255)) -> str | None:
    """Read the QR code in `image`, or None if it cannot be read."""
    if image.mode == "RGBA":
        flat = Image.new("RGB", image.size, background)
        flat.paste(image, mask=image)
        image = flat
    result = zxingcpp.read_barcode(image)
    return result.text if result else None


class TempDirTestCase(unittest.TestCase):
    """A test case with a scratch folder and two sample logos."""

    def setUp(self) -> None:
        """Create the folder and logos."""
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.folder = Path(folder.name)
        self.round_logo = self.folder / "round.png"
        logo = Image.new("RGBA", (200, 200), (0, 0, 0, 0))
        ImageDraw.Draw(logo).ellipse((0, 0, 199, 199), fill=(130, 40, 210, 255))
        logo.save(self.round_logo)
        self.square_logo = self.folder / "square.png"
        Image.new("RGB", (300, 200), (200, 30, 30)).save(self.square_logo)
