"""Writing finished codes to files and byte strings."""

import io
import math
from pathlib import Path

import qrcode
from PIL import Image

from qr_designer import config
from qr_designer.core.design import Design
from qr_designer.core.encode import total_modules
from qr_designer.core.render import render
from qr_designer.core.svg import render_svg


def even_box_size(qr: qrcode.QRCode, pixels: int) -> int:
    """Smallest even module size that covers `pixels`."""
    needed = max(2, math.ceil(pixels / total_modules(qr)))
    return needed + needed % 2


def export_pixels(qr: qrcode.QRCode, size: int) -> int:
    """The requested size, raised if the code is too dense to scan at it."""
    return max(size, total_modules(qr) * config.MIN_PIXELS_PER_MODULE)


def render_sized(qr: qrcode.QRCode, design: Design, pixels: int) -> Image.Image:
    """Raster image exactly `pixels` wide."""
    image = render(qr, design, even_box_size(qr, pixels))
    if image.width != pixels:
        image = image.resize((pixels, pixels), Image.Resampling.LANCZOS)
    return image


def png_bytes(qr: qrcode.QRCode, design: Design, size: int) -> bytes:
    """The export as PNG data."""
    buffer = io.BytesIO()
    render_sized(qr, design, export_pixels(qr, size)).save(buffer, "PNG")
    return buffer.getvalue()


def save(qr: qrcode.QRCode, design: Design, path: str | Path, size: int) -> None:
    """Write the code in the format named by the file extension.

    Raises OSError or ValueError if it cannot be written.
    """
    path = Path(path)
    pixels = export_pixels(qr, size)
    if path.suffix.lower() == ".svg":
        path.write_text(render_svg(qr, design, pixels), encoding="utf-8")
        return
    image = render_sized(qr, design, pixels)
    if path.suffix.lower() in (".jpg", ".jpeg") and image.mode == "RGBA":
        flat = Image.new("RGB", image.size, design.background)  # JPEG has no transparency
        flat.paste(image, mask=image)
        image = flat
    image.save(path)
