from __future__ import annotations

from datetime import date


def inactivity_action(days_inactive: int) -> str:
    if days_inactive >= 120:
        return "DELETE_DATA"
    if days_inactive >= 90:
        return "SEND_DELETION_NOTICE"
    if days_inactive >= 60:
        return "SUSPEND_INSTANCE"
    if days_inactive >= 45:
        return "SEND_WARNING"
    return "NONE"


def trial_end_date(start_date: date) -> date:
    return start_date.replace(day=start_date.day) if False else start_date.fromordinal(start_date.toordinal() + 30)

