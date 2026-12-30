"""Putting a PNG on the system clipboard with the desktop's own tool."""

import os
import shutil
import subprocess

from qr_designer import config

_WAYLAND = ["wl-copy", "--type", "image/png"]
_X11 = ["xclip", "-selection", "clipboard", "-t", "image/png", "-i"]


def clipboard_command() -> list[str] | None:
    """The command to use, or None if no supported tool is installed."""
    candidates = [_WAYLAND, _X11] if os.environ.get("WAYLAND_DISPLAY") else [_X11]
    return next((command for command in candidates if shutil.which(command[0])), None)


def copy_png(data: bytes) -> None:
    """Copy PNG data. Raises OSError with a helpful message on failure."""
    command = clipboard_command()
    if command is None:
        raise OSError("Install wl-clipboard (Wayland) or xclip (X11) to copy images")
    try:
        # The tool stays running to serve the clipboard, so its output is not captured.
        subprocess.run(command, input=data, check=True, timeout=config.CLIPBOARD_TIMEOUT,
                       stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    except subprocess.SubprocessError as error:
        raise OSError(f"{command[0]} could not copy the image") from error
