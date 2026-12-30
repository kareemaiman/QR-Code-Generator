"""Turning text into a QR matrix."""

from functools import lru_cache

import qrcode

from qr_designer import config
from qr_designer.core.design import ERROR_LEVELS


@lru_cache(maxsize=4)
def build_matrix(data: str, error_level: str) -> qrcode.QRCode:
    """Encode `data`. Raises ValueError if it is empty or does not fit."""
    if not data:
        raise ValueError("Type some text or a link to encode")
    qr = qrcode.QRCode(error_correction=ERROR_LEVELS[error_level][0], border=config.QR_BORDER)
    qr.add_data(data)
    try:
        qr.make(fit=True)
    except qrcode.exceptions.DataOverflowError as error:
        raise ValueError("Too much text for this error correction level") from error
    return qr


def total_modules(qr: qrcode.QRCode) -> int:
    """Width of the code in modules, including the quiet zone."""
    return qr.modules_count + 2 * qr.border
