"""Central configuration: every path, URL, color and tunable lives here."""

import os
from pathlib import Path

PROJECT_DIR = Path(__file__).resolve().parents[1]
ASSETS_DIR = PROJECT_DIR / "assets"
OUTPUT_DIR = PROJECT_DIR / "output"
DATA_DIR = Path(os.environ.get("XDG_CONFIG_HOME") or Path.home() / ".config") / "qr-code-designer"
SETTINGS_FILE = DATA_DIR / "settings.json"
LOG_FILE = PROJECT_DIR / "logs" / "qr_designer.log"
LOG_MAX_BYTES = 500_000
LOG_BACKUPS = 2

# --- QR rendering ---
QR_BORDER = 4                 # quiet zone, in modules
EXPORT_BOX_SIZE = 12          # pixels per module in saved files
LOGO_MIN_PERCENT = 15
LOGO_MAX_PERCENT = 40
LOGO_DECODE_LIMIT = 1024      # logos are downscaled to this many pixels
LOGO_BUFFER = 0.20            # cleared ring around the logo, relative to its width
LOGO_SAFETY_MARGIN = 0.42     # share of the recoverable modules a logo may cover
LOGO_SHRINK_STEP = 0.96       # how fast an oversized logo is reduced
MIN_CONTRAST = 2.5            # below this, warn that scanning may fail
DEFAULT_COLORS = ((130, 40, 210), (80, 230, 60))

# --- Starting design ---
DEFAULT_TEXT = "https://github.com"
DEFAULT_MODULE_STYLE = "Rounded"
DEFAULT_FILL_STYLE = "Solid Color"
DEFAULT_ERROR_LEVEL = "High (30%)"
DEFAULT_PRIMARY = (31, 31, 36)
DEFAULT_SECONDARY = (139, 92, 246)
DEFAULT_BACKGROUND = (255, 255, 255)
DEFAULT_LOGO_PERCENT = 28

# --- Export ---
EXPORT_SIZES = (512, 1024, 2048, 4096)
DEFAULT_EXPORT_SIZE = 1024
MIN_PIXELS_PER_MODULE = 4     # dense codes are exported larger than asked
EXPORT_FORMATS = {"PNG": ".png", "SVG": ".svg", "JPEG": ".jpg"}
DEFAULT_EXPORT_FORMAT = "PNG"
CHECKER_COLORS = ((255, 255, 255), (214, 214, 222))   # behind transparent previews
CHECKER_SIZE = 12
CLIPBOARD_TIMEOUT = 5

# --- Window ---
WINDOW_TITLE = "QR Code Designer"
WINDOW_WIDTH = 1100
WINDOW_HEIGHT = 900
WINDOW_MIN_SIZE = (900, 620)
SCREEN_MARGIN = 100           # leave room for the taskbar on short screens
SETTINGS_WIDTH = 420
DEBOUNCE_MS = 120
IMAGE_FILE_TYPES = [("Image files", "*.png *.jpg *.jpeg *.webp *.bmp *.gif"), ("All files", "*.*")]

# --- Theme ---
FONT_FAMILIES = ("Segoe UI", "Inter", "Cantarell", "Noto Sans", "Helvetica")
BG = "#0f0f13"
CARD = "#18181f"
FIELD = "#23232d"
HOVER = "#2e2e3a"
BORDER = "#2a2a35"
TEXT = "#ececf1"
MUTED = "#9494a6"
ACCENT = "#8b5cf6"
ACCENT_HOVER = "#7c3aed"
WARNING = "#fbbf24"
ERROR = "#f87171"
ON_ACCENT = "#ffffff"

# --- Command line generator (QR_GEN.py) ---
CLI_URL = "https://habitify-server.tail3823a2.ts.net/"
CLI_LOGO = ASSETS_DIR / "habitify logo.webp"
CLI_OUTPUT = OUTPUT_DIR / "habitify_dynamic_gradient_qr.png"
CLI_LOGO_PERCENT = 35
CLI_FILL_STYLE = "Radial Gradient"

# --- App menu launcher (scripts/install_launcher.py) ---
LAUNCHER_FILE = (Path(os.environ.get("XDG_DATA_HOME") or Path.home() / ".local" / "share")
                 / "applications" / "qr-code-designer.desktop")
