from __future__ import annotations

from datetime import date, timedelta


def build_email_dates(
    start_date: date, days_between: int, skip_weekends: bool, total_emails: int = 6
) -> list[date]:
    dates: list[date] = [start_date]
    while len(dates) < total_emails:
        candidate = dates[-1] + timedelta(days=days_between)
        if skip_weekends:
            while candidate.weekday() >= 5:
                candidate += timedelta(days=1)
        dates.append(candidate)
    return dates


def skip_remaining(statuses: list[str]) -> list[str]:
    out = statuses[:]
    terminal_seen = False
    for i, s in enumerate(out):
        if s in {"Bounced", "Unsubscribed"}:
            terminal_seen = True
            continue
        if terminal_seen and s == "Queued":
            out[i] = "Skipped"
    return out

