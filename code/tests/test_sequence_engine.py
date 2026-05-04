from datetime import date

from leadflow.sequence_engine import build_email_dates, skip_remaining


def test_build_email_dates_skip_weekends() -> None:
    dates = build_email_dates(date(2026, 5, 1), 3, True)
    assert len(dates) == 6
    assert all(d.weekday() < 5 for d in dates)


def test_skip_remaining_preserves_sent() -> None:
    statuses = ["Sent", "Bounced", "Queued", "Queued"]
    assert skip_remaining(statuses) == ["Sent", "Bounced", "Skipped", "Skipped"]

