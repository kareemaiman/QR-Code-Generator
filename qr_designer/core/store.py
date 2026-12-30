"""Saving the last used look and named presets as JSON.

Only the look is stored. Encoded content and Wi-Fi passwords are never written.
"""

import json
import logging
import os
from pathlib import Path

from qr_designer import config
from qr_designer.core.design import ERROR_LEVELS, FILL_STYLES, MODULE_STYLES

log = logging.getLogger(__name__)

DEFAULT_LOOK = {
    "module_style": config.DEFAULT_MODULE_STYLE,
    "fill_style": config.DEFAULT_FILL_STYLE,
    "error_level": config.DEFAULT_ERROR_LEVEL,
    "primary": list(config.DEFAULT_PRIMARY),
    "secondary": list(config.DEFAULT_SECONDARY),
    "background": list(config.DEFAULT_BACKGROUND),
    "auto_color": False,
    "enable_logo": False,
    "logo_path": "",
    "logo_size": config.DEFAULT_LOGO_PERCENT,
    "transparent": False,
    "export_size": config.DEFAULT_EXPORT_SIZE,
    "export_format": config.DEFAULT_EXPORT_FORMAT,
}
_CHOICES = {
    "module_style": MODULE_STYLES, "fill_style": FILL_STYLES, "error_level": tuple(ERROR_LEVELS),
    "export_size": config.EXPORT_SIZES, "export_format": tuple(config.EXPORT_FORMATS),
}


def _valid(key: str, value: object) -> bool:
    """True if a stored value is usable for `key`."""
    default = DEFAULT_LOOK[key]
    if key in _CHOICES:
        return value in _CHOICES[key]
    if isinstance(default, list):
        return (isinstance(value, list) and len(value) == 3
                and all(isinstance(c, int) and 0 <= c <= 255 for c in value))
    if isinstance(default, bool):
        return isinstance(value, bool)
    if key == "logo_size":
        return (isinstance(value, (int, float))
                and config.LOGO_MIN_PERCENT <= value <= config.LOGO_MAX_PERCENT)
    return isinstance(value, str)


def clean_look(raw: object) -> dict:
    """A complete look, with defaults replacing anything missing or invalid."""
    raw = raw if isinstance(raw, dict) else {}
    return {key: raw[key] if key in raw and _valid(key, raw[key]) else default
            for key, default in DEFAULT_LOOK.items()}


class Store:
    """The settings file: the last look and the named presets."""

    def __init__(self, path: Path | None = None) -> None:
        """Read the file if it exists; a damaged file is set aside, not lost."""
        self.path = path or config.SETTINGS_FILE
        data = self._read()
        self.last = clean_look(data.get("last"))
        presets = data.get("presets")
        presets = presets if isinstance(presets, dict) else {}
        self.presets = {name: clean_look(look) for name, look in presets.items()}

    def _read(self) -> dict:
        """The file's contents, or an empty dict."""
        try:
            data = json.loads(self.path.read_text(encoding="utf-8"))
            if isinstance(data, dict):
                return data
            raise ValueError("settings file is not a JSON object")
        except FileNotFoundError:
            return {}
        except (OSError, ValueError):
            log.exception("Could not read %s; starting with defaults", self.path)
            try:
                os.replace(self.path, self.path.with_suffix(".bad"))
            except OSError:
                log.warning("Could not set the damaged settings file aside", exc_info=True)
            return {}

    def write(self) -> None:
        """Save atomically. Raises OSError if the folder is not writable."""
        self.path.parent.mkdir(parents=True, exist_ok=True)
        temporary = self.path.with_suffix(".tmp")
        temporary.write_text(
            json.dumps({"last": self.last, "presets": self.presets}, indent=2), encoding="utf-8")
        os.replace(temporary, self.path)
