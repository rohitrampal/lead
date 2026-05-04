from __future__ import annotations

import re
from dataclasses import dataclass

from leadflow.data_layer import DataRepository, hash_email


EMAIL_RE = re.compile(r"^[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}$")
COMMON_TYPO_DOMAINS = {"gnail.com", "yahooo.com", "outllok.com"}


@dataclass
class ValidationResult:
    accepted: bool
    notes: str
    lead_ref: str | None = None


def _validate_phone(phone: str, country_code: str = "91") -> str | None:
    digits = re.sub(r"\D", "", phone)
    if digits.startswith(country_code):
        digits = digits[len(country_code) :]
    if len(digits) != 10 or digits[0] not in {"6", "7", "8", "9"}:
        return "Invalid phone format"
    return None


def validate_lead(
    repo: DataRepository,
    client_id: str,
    email: str,
    phone: str,
    do_whois: bool = False,
) -> ValidationResult:
    notes: list[str] = []
    if not EMAIL_RE.match(email.strip()):
        notes.append("Invalid email format")
    elif email.split("@", 1)[1].lower() in COMMON_TYPO_DOMAINS:
        notes.append("Domain misspelling")

    phone_issue = _validate_phone(phone)
    if phone_issue:
        notes.append(phone_issue)

    lead_ref = hash_email(email)
    existing = repo.get_lead(client_id, lead_ref)
    if existing and existing.get("unsubscribed"):
        notes.append("Previously unsubscribed — do not contact")
    elif existing:
        notes.append("Duplicate — already in system")

    accepted = not notes
    return ValidationResult(accepted=accepted, notes=" | ".join(notes), lead_ref=lead_ref)

