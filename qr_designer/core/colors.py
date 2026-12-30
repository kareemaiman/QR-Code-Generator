"""Logo color extraction and contrast checks."""

import math

from PIL import Image

from qr_designer import config
from qr_designer.core.design import Color
from qr_designer.core.logo import load_logo


def _group_vivid_colors(image: Image.Image) -> list[Color]:
    """Average color of each group of similar vivid pixels, most common first."""
    groups: dict[tuple[int, int, int], list[int]] = {}
    for count, (r, g, b, alpha) in image.getcolors(image.width * image.height):
        value = max(r, g, b)
        if alpha > 127 and value > 90 and (value - min(r, g, b)) / value > 0.35:
            total = groups.setdefault((r >> 6, g >> 6, b >> 6), [0, 0, 0, 0])
            for i, amount in enumerate((1, r, g, b)):
                total[i] += count * amount
    return [(r // n, g // n, b // n) for n, r, g, b in sorted(groups.values(), reverse=True)]


def _darken_for_scanning(color: Color) -> Color:
    """Darken `color` until it scans reliably on a white background."""
    while is_low_contrast([color], (255, 255, 255)):
        color = tuple(int(c * 0.9) for c in color)
    return color


def _companion_color(color: Color) -> Color:
    """A related but clearly different shade, for logos with only one color."""
    return tuple(c - 60 if c > 127 else c + 60 for c in color)


def extract_dominant_colors(image_path: str, num_colors: int = 2) -> list[Color]:
    """Main vivid colors of an image, padded out to `num_colors`."""
    sample = load_logo(image_path).copy()
    sample.thumbnail((100, 100))

    colors: list[Color] = []
    for candidate in map(_darken_for_scanning, _group_vivid_colors(sample)):
        if len(colors) < num_colors and all(math.dist(candidate, c) > 90 for c in colors):
            colors.append(candidate)

    if not colors:
        return list(config.DEFAULT_COLORS[:num_colors])
    while len(colors) < num_colors:
        colors.append(_darken_for_scanning(_companion_color(colors[-1])))
    return colors


def _luminance(color: Color) -> float:
    """Relative luminance as defined by WCAG."""
    r, g, b = (
        c / 255 / 12.92 if c / 255 <= 0.04045 else ((c / 255 + 0.055) / 1.055) ** 2.4
        for c in color
    )
    return 0.2126 * r + 0.7152 * g + 0.0722 * b


def is_low_contrast(colors: list[Color], background: Color) -> bool:
    """True if any module color is too close to, or lighter than, the background."""
    back = _luminance(background)
    return any((back + 0.05) / (_luminance(c) + 0.05) < config.MIN_CONTRAST for c in colors)
