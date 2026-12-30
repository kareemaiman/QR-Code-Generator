"""Logging configuration shared by the entry points."""

import logging
from logging.handlers import RotatingFileHandler

from qr_designer import config


def setup_logging() -> None:
    """Log to the console and to a small rotating file.

    A read-only project folder is not fatal: logging falls back to the console.
    """
    handlers: list[logging.Handler] = [logging.StreamHandler()]
    file_error = None
    try:
        config.LOG_FILE.parent.mkdir(parents=True, exist_ok=True)
        handlers.append(RotatingFileHandler(
            config.LOG_FILE, maxBytes=config.LOG_MAX_BYTES,
            backupCount=config.LOG_BACKUPS, encoding="utf-8"))
    except OSError as error:
        file_error = error
    logging.basicConfig(
        level=logging.INFO, handlers=handlers,
        format="%(asctime)s %(levelname)s %(name)s: %(message)s")
    if file_error:
        logging.getLogger(__name__).warning("Logging to console only: %s", file_error)
