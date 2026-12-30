"""Finished codes must decode back to the original text."""

import shutil
import subprocess

from PIL import Image

from qr_designer.core import encode, export, logo
from qr_designer.core.design import ERROR_LEVELS, FILL_STYLES, MODULE_STYLES, Design
from tests.helpers import TempDirTestCase, decode, needs_decoder

TEXT = "https://github.com/kareemaiman/QR-Code-Generator"
HIGH = "High (30%)"


@needs_decoder
class RasterScanTests(TempDirTestCase):
    """PNG output."""

    def assert_scans(self, design: Design, text: str = TEXT, size: int = 600) -> None:
        """Render and decode one design."""
        qr = encode.build_matrix(text, design.error_level)
        self.assertEqual(decode(export.render_sized(qr, design, size)), text, design)

    def test_every_shape_and_fill(self) -> None:
        """All module shapes work with all fills."""
        for style in MODULE_STYLES:
            for fill in FILL_STYLES:
                with self.subTest(style=style, fill=fill):
                    self.assert_scans(Design(module_style=style, fill_style=fill))

    def test_logo_at_every_error_level(self) -> None:
        """The largest logo stays scannable at each level, for short and long text."""
        for level in ERROR_LEVELS:
            for path in (self.round_logo, self.square_logo):
                for text in (TEXT, TEXT * 6):
                    with self.subTest(level=level, logo=path.name, length=len(text)):
                        design = Design(error_level=level, logo_path=str(path), logo_ratio=0.40)
                        self.assert_scans(design, text, 900)

    def test_every_shape_with_logo(self) -> None:
        """Logos work with every module shape."""
        for style in MODULE_STYLES:
            with self.subTest(style=style):
                self.assert_scans(Design(module_style=style, logo_path=str(self.round_logo),
                                         logo_ratio=0.40))

    def test_transparent_on_white(self) -> None:
        """A transparent code scans when placed on a light surface."""
        self.assert_scans(Design(transparent=True, logo_path=str(self.round_logo)))


@needs_decoder
class SvgScanTests(TempDirTestCase):
    """SVG output, rasterized with whatever converter the system has."""

    def rasterize(self, svg_path, png_path) -> None:
        """Convert with rsvg-convert or ImageMagick, or skip."""
        if shutil.which("rsvg-convert"):
            command = ["rsvg-convert", str(svg_path), "-o", str(png_path)]
        elif shutil.which("magick"):
            command = ["magick", str(svg_path), str(png_path)]
        else:
            self.skipTest("no SVG converter installed")
        subprocess.run(command, check=True, timeout=60)

    def test_svg_scans(self) -> None:
        """Each shape and fill survives the round trip."""
        qr = encode.build_matrix(TEXT, HIGH)
        svg, png = self.folder / "code.svg", self.folder / "code.png"
        pairs = [(style, "Solid Color") for style in MODULE_STYLES]
        pairs += [("Rounded", fill) for fill in FILL_STYLES]
        for style, fill in pairs:
            with self.subTest(style=style, fill=fill):
                design = Design(module_style=style, fill_style=fill,
                                logo_path=str(self.round_logo))
                export.save(qr, design, svg, 600)
                self.rasterize(svg, png)
                with Image.open(png) as image:
                    self.assertEqual(decode(image.convert("RGBA")), TEXT)


class LogoLayoutTests(TempDirTestCase):
    """The logo never covers more than error correction can recover."""

    def test_cleared_modules_within_budget(self) -> None:
        """Cleared share stays below the recoverable fraction."""
        for level, (_, recoverable, _) in ERROR_LEVELS.items():
            qr = encode.build_matrix(TEXT, level)
            design = Design(error_level=level, logo_path=str(self.square_logo), logo_ratio=0.40)
            layout = logo.layout_logo(qr, design)
            self.assertLess(len(layout.cleared) / qr.modules_count ** 2, recoverable)
            self.assertLessEqual(layout.ratio, design.logo_ratio)

    def test_cached_matrix_is_not_modified(self) -> None:
        """Rendering with a logo leaves the shared matrix alone."""
        qr = encode.build_matrix(TEXT, HIGH)
        before = [list(row) for row in qr.modules]
        export.render_sized(qr, Design(logo_path=str(self.round_logo)), 500)
        self.assertEqual(qr.modules, before)
