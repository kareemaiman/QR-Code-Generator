"""Vector (SVG) rendering. Coordinates are in modules."""

import base64
import io
import math

import qrcode

from qr_designer.core.design import SOLID_FILL, Color, Design
from qr_designer.core.encode import total_modules
from qr_designer.core.logo import LogoLayout, layout_logo, load_logo
from qr_designer.core.render import without_cleared

GAP = 0.1    # inset on each side for gapped squares and bars
FINDER = 7   # width of the three corner squares, in modules


def _hex(color: Color) -> str:
    """Format an RGB tuple as #rrggbb."""
    return "#%02x%02x%02x" % color


def _box(x: float, y: float, w: float, h: float, corners: tuple, radius: tuple) -> str:
    """Path for a rectangle whose chosen corners (nw, ne, se, sw) are rounded."""
    rx, ry = radius
    nw, ne, se, sw = corners

    def arc(to_x: float, to_y: float) -> str:
        """Quarter ellipse to the given point."""
        return f"A{rx} {ry} 0 0 1 {to_x:g} {to_y:g}"

    parts = [f"M{x + (rx if nw else 0):g} {y:g}", f"H{x + w - (rx if ne else 0):g}"]
    if ne:
        parts.append(arc(x + w, y + ry))
    parts.append(f"V{y + h - (ry if se else 0):g}")
    if se:
        parts.append(arc(x + w - rx, y + h))
    parts.append(f"H{x + (rx if sw else 0):g}")
    if sw:
        parts.append(arc(x, y + h - ry))
    parts.append(f"V{y + (ry if nw else 0):g}")
    if nw:
        parts.append(arc(x + rx, y))
    return "".join(parts) + "Z"


def _module_path(style: str, x: int, y: int, north: bool, east: bool,
                 south: bool, west: bool) -> str:
    """Path for one module; the flags say which neighbors are also filled."""
    inner = 1 - 2 * GAP
    if style == "Rounded":
        corners = (not (north or west), not (north or east),
                   not (south or east), not (south or west))
        return _box(x, y, 1, 1, corners, (0.5, 0.5))
    if style == "Circle":
        return _box(x, y, 1, 1, (True,) * 4, (0.5, 0.5))
    if style == "Gapped Square":
        return _box(x + GAP, y + GAP, inner, inner, (False,) * 4, (0, 0))
    if style == "Vertical Bars":
        corners = (not north, not north, not south, not south)
        return _box(x + GAP, y, inner, 1, corners, (inner / 2, 0.5))
    if style == "Horizontal Bars":
        corners = (not west, not east, not east, not west)
        return _box(x, y + GAP, 1, inner, corners, (0.5, inner / 2))
    return _box(x, y, 1, 1, (False,) * 4, (0, 0))


def _modules_path(qr: qrcode.QRCode, style: str) -> str:
    """One path covering every filled module."""
    grid, count, border = qr.modules, qr.modules_count, qr.border

    def filled(row: int, column: int) -> bool:
        """True for a filled module inside the matrix."""
        return 0 <= row < count and 0 <= column < count and bool(grid[row][column])

    def shape(row: int, column: int) -> str:
        """The finder squares stay solid, as in the raster output, so scanners see them."""
        finder = ((row < FINDER and (column < FINDER or column >= count - FINDER))
                  or (row >= count - FINDER and column < FINDER))
        return "Square" if finder else style

    return "".join(
        _module_path(shape(row, column), column + border, row + border, filled(row - 1, column),
                     filled(row, column + 1), filled(row + 1, column), filled(row, column - 1))
        for row in range(count) for column in range(count) if filled(row, column))


def _stops(start: Color, end: Color) -> str:
    """The two color stops of a gradient."""
    return (f'<stop offset="0" stop-color="{_hex(start)}"/>'
            f'<stop offset="1" stop-color="{_hex(end)}"/>')


def _linear(name: str, start: tuple, end: tuple, design: Design, colors: tuple) -> str:
    """A linear gradient between two points."""
    return (f'<linearGradient id="{name}" gradientUnits="userSpaceOnUse" x1="{start[0]}" '
            f'y1="{start[1]}" x2="{end[0]}" y2="{end[1]}">{_stops(*colors)}</linearGradient>')


def _square_gradient(path: str, size: int, design: Design) -> str:
    """SVG has no square gradient, so use four clipped triangles."""
    half = size / 2
    colors = (design.secondary, design.primary)
    edges = (((0, 0), (size, 0), (half, 0)), ((size, 0), (size, size), (size, half)),
             ((size, size), (0, size), (half, size)), ((0, size), (0, 0), (0, half)))
    defs = [f'<clipPath id="modules"><path d="{path}"/></clipPath>']
    shapes = []
    for index, (first, second, middle) in enumerate(edges):
        defs.append(_linear(f"side{index}", (half, half), middle, design, colors))
        points = f"{half},{half} {first[0]},{first[1]} {second[0]},{second[1]}"
        shapes.append(f'<polygon points="{points}" fill="url(#side{index})"/>')
    return f'<defs>{"".join(defs)}</defs><g clip-path="url(#modules)">{"".join(shapes)}</g>'


def _painted_modules(path: str, size: int, design: Design) -> str:
    """The module path filled with the chosen color or gradient."""
    fill = design.fill_style
    if fill == SOLID_FILL:
        return f'<path fill="{_hex(design.primary)}" d="{path}"/>'
    if fill == "Square Gradient":
        return _square_gradient(path, size, design)
    if fill == "Radial Gradient":
        gradient = (f'<radialGradient id="fill" gradientUnits="userSpaceOnUse" '
                    f'cx="{size / 2}" cy="{size / 2}" r="{size / math.sqrt(2):g}">'
                    f'{_stops(design.secondary, design.primary)}</radialGradient>')
    else:
        end = (size, 0) if fill == "Horizontal Gradient" else (0, size)
        gradient = _linear("fill", (0, 0), end, design, (design.primary, design.secondary))
    return f'<defs>{gradient}</defs><path fill="url(#fill)" d="{path}"/>'


def _logo_element(design: Design, layout: LogoLayout, size: int) -> str:
    """The logo embedded as a PNG."""
    buffer = io.BytesIO()
    load_logo(design.logo_path).save(buffer, "PNG")
    data = base64.b64encode(buffer.getvalue()).decode("ascii")
    return (f'<image x="{(size - layout.width) / 2:g}" y="{(size - layout.height) / 2:g}" '
            f'width="{layout.width:g}" height="{layout.height:g}" '
            f'href="data:image/png;base64,{data}"/>')


def render_svg(qr: qrcode.QRCode, design: Design, pixels: int) -> str:
    """The whole code as an SVG document `pixels` wide."""
    layout = layout_logo(qr, design) if design.logo_path else None
    size = total_modules(qr)
    parts = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{pixels}" height="{pixels}" '
             f'viewBox="0 0 {size} {size}">']
    if not design.transparent:
        parts.append(f'<rect width="{size}" height="{size}" fill="{_hex(design.background)}"/>')
    path = _modules_path(without_cleared(qr, layout), design.module_style)
    parts.append(_painted_modules(path, size, design))
    if layout:
        parts.append(_logo_element(design, layout, size))
    parts.append("</svg>")
    return "".join(parts)
