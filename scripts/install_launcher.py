"""Add QR Code Designer to the desktop's application menu (Linux)."""

import logging
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from qr_designer import config  # noqa: E402
from qr_designer.log_setup import setup_logging  # noqa: E402

log = logging.getLogger(__name__)


def quote(path: Path) -> str:
    """Quote a path for the Exec line of a desktop file."""
    escaped = str(path)
    for char in ("\\", '"', "`", "$"):
        escaped = escaped.replace(char, "\\" + char)
    return f'"{escaped}"'


def interpreter() -> Path:
    """The project's virtual environment if there is one, else this Python."""
    venv = config.PROJECT_DIR / ".venv" / "bin" / "python"
    return venv if venv.exists() else Path(sys.executable)


def desktop_entry() -> str:
    """Contents of the .desktop file."""
    return "\n".join([
        "[Desktop Entry]",
        "Type=Application",
        f"Name={config.WINDOW_TITLE}",
        "Comment=Design styled QR codes",
        f"Exec={quote(interpreter())} {quote(config.PROJECT_DIR / 'app.py')}",
        f"Icon={config.ASSETS_DIR / 'icon.svg'}",
        "StartupWMClass=Qr-code-designer",
        "Categories=Graphics;Utility;",
        "Terminal=false",
        "",
    ])


def main() -> int:
    """Write the launcher and return a process exit code."""
    setup_logging()
    try:
        config.LAUNCHER_FILE.parent.mkdir(parents=True, exist_ok=True)
        config.LAUNCHER_FILE.write_text(desktop_entry(), encoding="utf-8")
    except OSError:
        log.exception("Could not write %s", config.LAUNCHER_FILE)
        return 1
    log.info("Installed %s", config.LAUNCHER_FILE)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
