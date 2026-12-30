"""The options that describe how a QR code looks."""

from dataclasses import dataclass

import qrcode

from qr_designer import config

Color = tuple[int, int, int]

MODULE_STYLES = ("Square", "Rounded", "Circle", "Gapped Square", "Vertical Bars",
                 "Horizontal Bars")
SOLID_FILL = "Solid Color"
CENTERED_FILLS = ("Radial Gradient", "Square Gradient")
FILL_STYLES = (SOLID_FILL, *CENTERED_FILLS, "Horizontal Gradient", "Vertical Gradient")

# label -> (qrcode constant, recoverable fraction, capacity in bytes)
ERROR_LEVELS = {
    "Low (7%)": (qrcode.constants.ERROR_CORRECT_L, 0.07, 2953),
    "Medium (15%)": (qrcode.constants.ERROR_CORRECT_M, 0.15, 2331),
    "Quartile (25%)": (qrcode.constants.ERROR_CORRECT_Q, 0.25, 1663),
    "High (30%)": (qrcode.constants.ERROR_CORRECT_H, 0.30, 1273),
}


@dataclass(frozen=True)
class Design:
    """Everything about how a QR code looks."""

    module_style: str = config.DEFAULT_MODULE_STYLE
    fill_style: str = config.DEFAULT_FILL_STYLE
    primary: Color = config.DEFAULT_PRIMARY
    secondary: Color = config.DEFAULT_SECONDARY
    background: Color = config.DEFAULT_BACKGROUND
    error_level: str = config.DEFAULT_ERROR_LEVEL
    logo_path: str | None = None
    logo_ratio: float = config.DEFAULT_LOGO_PERCENT / 100
    transparent: bool = False

    def module_colors(self) -> list[Color]:
        """The colors actually used for the modules."""
        if self.fill_style == SOLID_FILL:
            return [self.primary]
        return [self.primary, self.secondary]
