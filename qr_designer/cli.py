"""Command line generator for the preset design in config.py."""

import logging

from PIL import Image

from qr_designer import config
from qr_designer.core import colors, encode, export
from qr_designer.core.design import Design
from qr_designer.log_setup import setup_logging

log = logging.getLogger(__name__)


def preset_design() -> Design:
    """The logo design, colored from the logo itself."""
    primary, secondary = colors.extract_dominant_colors(str(config.CLI_LOGO), 2)
    return Design(
        fill_style=config.CLI_FILL_STYLE,
        primary=primary,
        secondary=secondary,
        logo_path=str(config.CLI_LOGO),
        logo_ratio=config.CLI_LOGO_PERCENT / 100,
    )


def main() -> int:
    """Generate the file and return a process exit code."""
    setup_logging()
    try:
        design = preset_design()
        qr = encode.build_matrix(config.CLI_URL, design.error_level)
        config.CLI_OUTPUT.parent.mkdir(parents=True, exist_ok=True)
        export.save(qr, design, config.CLI_OUTPUT, config.DEFAULT_EXPORT_SIZE)
    except FileNotFoundError:
        log.error("Logo not found: %s. Set CLI_LOGO in qr_designer/config.py.", config.CLI_LOGO)
        return 1
    except (OSError, ValueError, Image.DecompressionBombError):
        log.exception("Could not generate the QR code")
        return 1
    log.info("Generated %s", config.CLI_OUTPUT)
    return 0
