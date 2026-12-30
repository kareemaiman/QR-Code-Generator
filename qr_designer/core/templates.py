"""Ready-made content types: Wi-Fi, contact card and email."""

from dataclasses import dataclass
from urllib.parse import quote

TEXT = "Text or link"
WIFI = "Wi-Fi"
CONTACT = "Contact card"
EMAIL = "Email"

WIFI_SECURITY = ("WPA/WPA2/WPA3", "WEP", "None")


@dataclass(frozen=True)
class Field:
    """One input of a template form."""

    key: str
    label: str
    secret: bool = False
    choices: tuple[str, ...] = ()


FIELDS = {
    WIFI: (Field("ssid", "Network name"), Field("password", "Password", secret=True),
           Field("security", "Security", choices=WIFI_SECURITY)),
    CONTACT: (Field("name", "Full name"), Field("phone", "Phone"), Field("email", "Email"),
              Field("organization", "Organization"), Field("website", "Website")),
    EMAIL: (Field("address", "To"), Field("subject", "Subject"), Field("body", "Message")),
}
CONTENT_TYPES = (TEXT, *FIELDS)


def _escape(value: str, special: str) -> str:
    """Backslash-escape the characters that have a meaning in a payload."""
    for char in "\\" + special:
        value = value.replace(char, "\\" + char)
    return value.replace("\r", "").replace("\n", "\\n")


def _wifi(values: dict[str, str]) -> str:
    """The WIFI: payload phones use to join a network."""
    ssid, password = values.get("ssid", ""), values.get("password", "")
    if not ssid:
        raise ValueError("Enter the network name")
    security = values.get("security") or WIFI_SECURITY[0]
    if security == "None":
        return f"WIFI:T:nopass;S:{_escape(ssid, ';,:\"')};;"
    if not password:
        raise ValueError("Enter the password, or set Security to None")
    kind = "WEP" if security == "WEP" else "WPA"
    return f"WIFI:T:{kind};S:{_escape(ssid, ';,:\"')};P:{_escape(password, ';,:\"')};;"


def _contact(values: dict[str, str]) -> str:
    """A vCard 3.0 contact."""
    name = values.get("name", "").strip()
    if not name:
        raise ValueError("Enter a name for the contact")
    first, _, last = name.rpartition(" ") if " " in name else (name, "", "")
    lines = ["BEGIN:VCARD", "VERSION:3.0",
             f"N:{_escape(last, ';,')};{_escape(first, ';,')};;;", f"FN:{_escape(name, ';,')}"]
    for key, tag in (("phone", "TEL"), ("email", "EMAIL"), ("organization", "ORG"),
                     ("website", "URL")):
        value = values.get(key, "").strip()
        if value:
            lines.append(f"{tag}:{value if tag == 'URL' else _escape(value, ';,')}")
    return "\r\n".join([*lines, "END:VCARD"])


def _email(values: dict[str, str]) -> str:
    """A mailto: link with optional subject and message."""
    address = values.get("address", "").strip()
    if "@" not in address:
        raise ValueError("Enter an email address")
    query = "&".join(f"{key}={quote(values[key], safe='')}"
                     for key in ("subject", "body") if values.get(key))
    return f"mailto:{quote(address, safe='@+.')}" + (f"?{query}" if query else "")


def build_payload(content_type: str, values: dict[str, str]) -> str:
    """Text to encode for a filled-in form. Raises ValueError if incomplete."""
    return {WIFI: _wifi, CONTACT: _contact, EMAIL: _email}[content_type](values)
