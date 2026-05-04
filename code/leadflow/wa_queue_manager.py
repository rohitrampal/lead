from __future__ import annotations

from urllib.parse import quote


def build_wa_link(country_code: str, phone: str, message: str) -> str:
    digits = "".join(ch for ch in phone if ch.isdigit())
    if digits.startswith(country_code):
        msisdn = digits
    else:
        msisdn = f"{country_code}{digits}"
    return f"https://wa.me/{msisdn}?text={quote(message)}"

