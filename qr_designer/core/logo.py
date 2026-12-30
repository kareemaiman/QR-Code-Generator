"""Loading the logo and deciding which modules to clear for it."""

import math
import os
from dataclasses import dataclass
from functools import lru_cache

import qrcode
from PIL import Image

from qr_designer import config
from qr_designer.core.design import ERROR_LEVELS, Design


@lru_cache(maxsize=1)
def _decode_logo(path: str, mtime: float) -> Image.Image:
    """Decode a logo file; `mtime` makes the cache notice edited files."""
    with Image.open(path) as source:
        logo = source.convert("RGBA")
    limit = config.LOGO_DECODE_LIMIT
    logo.thumbnail((limit, limit), Image.Resampling.LANCZOS)
    return logo


def load_logo(path: str) -> Image.Image:
    """Return the logo as RGBA.

    Raises OSError, ValueError or Image.DecompressionBombError if it is unreadable.
    """
    return _decode_logo(str(path), os.path.getmtime(path))


@dataclass(frozen=True)
class LogoLayout:
    """Where the logo goes, measured in modules so it fits any output size."""

    cleared: frozenset[tuple[int, int]]  # (row, column) of modules to leave out
    width: float
    height: float
    ratio: float                         # logo size actually used


def _has_solid_corners(logo: Image.Image) -> bool:
    """True if the logo is an opaque rectangle and needs a rectangular clearing."""
    alpha = logo.getchannel("A")
    right, bottom = logo.width - 1, logo.height - 1
    return any(alpha.getpixel(p) > 127 for p in ((0, 0), (right, 0), (0, bottom), (right, bottom)))


def _covered(count: int, half_w: float, half_h: float,
             rectangle: bool) -> frozenset[tuple[int, int]]:
    """Every module touched by the centered clearing, so none is cut in half."""
    center = count / 2
    hit = []
    for row in range(count):
        dy = max(row - center, 0.0, center - row - 1) / half_h
        for column in range(count):
            dx = max(column - center, 0.0, center - column - 1) / half_w
            if (max(dx, dy) if rectangle else math.hypot(dx, dy)) < 1:
                hit.append((row, column))
    return frozenset(hit)


def layout_logo(qr: qrcode.QRCode, design: Design) -> LogoLayout:
    """Size the logo, shrinking it until the cleared modules are recoverable."""
    logo = load_logo(design.logo_path)
    rectangle = _has_solid_corners(logo)
    count = qr.modules_count
    total = count + 2 * qr.border
    budget = ERROR_LEVELS[design.error_level][1] * config.LOGO_SAFETY_MARGIN * count * count
    longest = max(logo.width, logo.height)
    ratio = design.logo_ratio
    while True:
        width = ratio * total * logo.width / longest
        height = ratio * total * logo.height / longest
        grow = (1 + config.LOGO_BUFFER) / 2
        cleared = _covered(count, width * grow, height * grow, rectangle)
        if len(cleared) <= budget or ratio < 0.02:
            return LogoLayout(cleared, width, height, ratio)
        ratio *= config.LOGO_SHRINK_STEP
