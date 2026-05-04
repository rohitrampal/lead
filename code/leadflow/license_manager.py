from __future__ import annotations

from datetime import date


def effective_system_mode(system_active: str, license_status: str, trial_end: date) -> str:
    if system_active.upper() == "NO":
        return "DISABLED"
    today = date.today()
    if license_status.lower() in {"expired", "suspended"}:
        return "READ_ONLY"
    if license_status.lower() != "active" and today > trial_end:
        return "READ_ONLY"
    return "ACTIVE"

