#!/usr/bin/env python3
"""
Dry-run sandbox for the daily cycle logic.

This connects to the real configured workbook (via `.env`) but does NOT:
- push intake rows
- send emails
- update timestamps/status fields

It prints counts of eligible rows based on current sheet values.
"""

from __future__ import annotations

import sys
from datetime import date
from pathlib import Path

_ROOT = Path(__file__).resolve().parents[1]
if str(_ROOT) not in sys.path:
    sys.path.insert(0, str(_ROOT))

from leadflow.config import google_service_account_info, load_settings  # noqa: E402
from leadflow.sheet_reader import GoogleSheetGateway, MicrosoftSheetGateway  # noqa: E402


def _gateway(settings):
    if settings.platform == "google":
        return GoogleSheetGateway(
            service_account_info=google_service_account_info(settings),
            sheet_id=settings.sheet_id,
        )
    return MicrosoftSheetGateway(
        tenant_id=settings.ms_tenant_id,
        client_id=settings.ms_client_id,
        client_secret=settings.ms_client_secret,
        site_id=settings.ms_site_id,
        drive_id=settings.ms_drive_id,
        item_id=settings.excel_file_id,
    )


def _parse_iso_date(value: str) -> date | None:
    value = (value or "").strip()
    if not value:
        return None
    try:
        return date.fromisoformat(value)
    except ValueError:
        return None


def main() -> int:
    settings = load_settings()
    gateway = _gateway(settings)
    today = date.today()

    intake = gateway.read_table("Lead Intake")
    intake_candidates = [
        r
        for r in intake.rows
        if r.get("Lead Status") == "Accepted" and r.get("Lead Stage") == "New"
    ]

    campaign = gateway.read_table("Campaign Engine")
    e1_due = 0
    e2_due = 0
    e3_due = 0
    e4_due = 0
    for r in campaign.rows:
        e1d = _parse_iso_date(r.get("E1 Date", ""))
        if r.get("E1 Status", "") == "Queued" and e1d and e1d <= today:
            e1_due += 1

        if r.get("E1 Status", "") == "Sent":
            e2d = _parse_iso_date(r.get("E2 Date", ""))
            if r.get("E2 Status", "") == "Queued" and e2d and e2d <= today:
                e2_due += 1

        if r.get("E2 Status", "") == "Sent":
            e3d = _parse_iso_date(r.get("E3 Date", ""))
            if r.get("E3 Status", "") == "Queued" and e3d and e3d <= today:
                e3_due += 1

        if r.get("E3 Status", "") == "Sent":
            e4d = _parse_iso_date(r.get("E4 Date", ""))
            if r.get("E4 Status", "") == "Queued" and e4d and e4d <= today:
                e4_due += 1

    print(f"platform={settings.platform}")
    print(f"today={today.isoformat()}")
    print(f"intake_accepted_new={len(intake_candidates)}")
    print(f"campaign_e1_due_queued={e1_due}")
    print(f"campaign_e2_due_queued={e2_due}")
    print(f"campaign_e3_due_queued={e3_due}")
    print(f"campaign_e4_due_queued={e4_due}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
