"""Raster rendering.

Module shapes come from the `qrcode` drawers. Coloring is done with whole image
Pillow operations, far faster than the library's per-pixel color masks.
"""

import copy
import math
from functools import lru_cache

import qrcode
from PIL import Image, ImageChops
from qrcode.image.styledpil import StyledPilImage
from qrcode.image.styles import moduledrawers
from qrcode.image.styles.moduledrawers import pil

from qr_designer.core.design import CENTERED_FILLS, SOLID_FILL, Design
from qr_designer.core.logo import LogoLayout, layout_logo, load_logo

DRAWERS = {
    "Square": pil.SquareModuleDrawer,
    "Rounded": pil.RoundedModuleDrawer,
    "Circle": pil.CircleModuleDrawer,
    "Gapped Square": pil.GappedSquareModuleDrawer,
    "Vertical Bars": pil.VerticalBarsDrawer,
    "Horizontal Bars": pil.HorizontalBarsDrawer,
}


@lru_cache(maxsize=4)
def _gradient(fill_style: str) -> Image.Image:
    """A small grayscale ramp: 0 is the start color, 255 the end color."""
    if fill_style not in CENTERED_FILLS:
        ramp = Image.linear_gradient("L")  # top to bottom
        if fill_style == "Horizontal Gradient":
            return ramp.transpose(Image.Transpose.ROTATE_90)
        return ramp

    size, half = 128, 63.5

    def distance(x: int, y: int) -> float:
        """Distance from the center as a fraction of the distance to the edge."""
        if fill_style == "Radial Gradient":
            return math.hypot(x - half, y - half) / math.hypot(half, half)
        return max(abs(x - half), abs(y - half)) / half

    ramp = Image.new("L", (size, size))
    ramp.putdata([round(255 * distance(x, y)) for y in range(size) for x in range(size)])
    return ramp


def _color_layer(size: tuple[int, int], design: Design) -> Image.Image:
    """An image of the solid color or gradient that the modules are cut from."""
    start = Image.new("RGB", size, design.primary)
    if design.fill_style == SOLID_FILL:
        return start
    ramp = _gradient(design.fill_style).resize(size, Image.Resampling.BILINEAR)
    # Centered gradients run from the middle (secondary) outwards (primary).
    if design.fill_style in CENTERED_FILLS:
        ramp = ImageChops.invert(ramp)
    return Image.composite(Image.new("RGB", size, design.secondary), start, ramp)


def without_cleared(qr: qrcode.QRCode, layout: LogoLayout | None) -> qrcode.QRCode:
    """A copy of `qr` with the modules under the logo switched off."""
    result = copy.copy(qr)
    if layout:
        result.modules = [
            [on and (row, column) not in layout.cleared for column, on in enumerate(line)]
            for row, line in enumerate(qr.modules)
        ]
    return result


def _draw_modules(qr: qrcode.QRCode, box_size: int, module_style: str) -> Image.Image:
    """Grayscale mask that is 255 wherever a module shape is."""
    qr.box_size = box_size
    drawer: moduledrawers.base.QRModuleDrawer = DRAWERS[module_style]()
    shapes = qr.make_image(image_factory=StyledPilImage, module_drawer=drawer).get_image()
    return ImageChops.invert(shapes.getchannel(0))


def _add_logo(image: Image.Image, design: Design, layout: LogoLayout, box_size: int) -> None:
    """Paste the logo into the middle of `image`."""
    size = (max(1, round(layout.width * box_size)), max(1, round(layout.height * box_size)))
    logo = load_logo(design.logo_path).resize(size, Image.Resampling.LANCZOS)
    position = ((image.width - size[0]) // 2, (image.height - size[1]) // 2)
    if image.mode == "RGBA":
        image.alpha_composite(logo, position)
    else:
        image.paste(logo, position, logo)


def render(qr: qrcode.QRCode, design: Design, box_size: int) -> Image.Image:
    """Draw an encoded QR code, RGBA if the background is transparent.

    `box_size` is pixels per module and should be even.
    """
    layout = layout_logo(qr, design) if design.logo_path else None
    coverage = _draw_modules(without_cleared(qr, layout), box_size, design.module_style)
    colors = _color_layer(coverage.size, design)
    if design.transparent:
        image = colors.convert("RGBA")
        image.putalpha(coverage)
    else:
        image = Image.composite(
            colors, Image.new("RGB", coverage.size, design.background), coverage)
    if layout:
        _add_logo(image, design, layout, box_size)
    return image
