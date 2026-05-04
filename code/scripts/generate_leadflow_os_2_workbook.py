#!/usr/bin/env python3
"""
Generate the canonical LeadFlow OS workbook (`LeadFlow-OS-2.xlsx`).

This is intended to be copied by each client as the starting workbook.

Notes:
- Uses `openpyxl` (install via `pip install -e .[dev]` or `pip install openpyxl`).
- Writes the 7 required sheets with header row 1 matching `leadflow.constants.REQUIRED_HEADERS`.
- Adds a helpful (non-authoritative) `Schema` sheet layout for operators.
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

_ROOT = Path(__file__).resolve().parents[1]
if str(_ROOT) not in sys.path:
    sys.path.insert(0, str(_ROOT))

from openpyxl import Workbook  # noqa: E402
from openpyxl.styles import Font  # noqa: E402

from leadflow.constants import REQUIRED_HEADERS, SHEET_NAMES  # noqa: E402


def _write_headers(ws, headers: list[str]) -> None:
    for col_idx, header in enumerate(headers, start=1):
        cell = ws.cell(row=1, column=col_idx, value=header)
        cell.font = Font(bold=True)


def _populate_schema(ws) -> None:
    """
    Human-friendly reference sheet. Automation does not require specific Schema columns,
    but clients benefit from a readable mapping.
    """
    ws.append(["Sheet", "Column", "AllowedValues", "Notes"])

    sources = "DB / Exhibition / Manual / Meta / Organic / Referral"
    intents = "High / Medium / Low"
    lead_status = "Accepted / Rejected"
    lead_stage = "New / Triggered / Archived"
    email_status = "Queued / Sent / Failed / Bounced / Unsubscribed / Skipped"
    wa_status = "Sent / Skipped"
    priority = "Burning / Hot / Warm / Cold"
    archive_status = "Ready / Archived"

    for sheet, cols in REQUIRED_HEADERS.items():
        for col in cols:
            allowed = ""
            if sheet == "Lead Intake":
                if col == "Source":
                    allowed = sources
                elif col == "Lead Intent":
                    allowed = intents
                elif col == "Lead Status":
                    allowed = lead_status
                elif col == "Lead Stage":
                    allowed = lead_stage
            elif sheet in {"Campaign Engine", "Archive"}:
                if col.startswith("E") and col.endswith("Status"):
                    allowed = email_status
                elif col.startswith("WA") and col.endswith("Status"):
                    allowed = wa_status
                elif col == "Lead Priority":
                    allowed = priority
                elif col == "Archive Status":
                    allowed = archive_status
            elif sheet == "Templates":
                if col == "Track Preset":
                    allowed = "A / B / C / D / E / F"
                elif col == "Email #":
                    allowed = "E1 / E2 / E3 / E4 / E5 / E6"
                elif col == "Email Type":
                    allowed = (
                        "Introduction / Product-Service / Case Study / "
                        "Social Proof / Direct CTA / Breakup"
                    )
                elif col == "Status":
                    allowed = "Active / Watch / Paused"
                elif col == "Action Required":
                    allowed = "Running / Check Copy / Change Copy / Stop"

            ws.append([sheet, col, allowed, ""])

    for col in range(1, 5):
        ws.cell(row=1, column=col).font = Font(bold=True)


def _populate_system_control(ws) -> None:
    _write_headers(ws, REQUIRED_HEADERS["System Control"])

    rows: list[tuple[str, str, str]] = [
        ("SenderEmail", "hello@twelfthkey.com", "Email used for sending"),
        ("ReplyToEmail", "enquiry@twelfthkey.com", "Reply-to address"),
        ("SenderName", "Mrunal M", "Name in email signature"),
        ("SenderTitle", "Ops & Delivery Partner @ TwelfthKey", "Signature title"),
        ("SenderPhone", "9967193526", "Contact in signature"),
        ("TriggerTime", "09:00", "Daily trigger time (IST)"),
        ("WorkStartHour", "10:00", "Start hour for sending"),
        ("WorkEndHour", "20:00", "End hour for sending"),
        ("Timezone", "Asia/Kolkata", "Scheduling timezone"),
        ("SkipWeekends", "TRUE", "Skip Saturday & Sunday"),
        ("EmailsPerLead", "6", "Total emails per lead"),
        ("DaysBetweenEmails", "3", "Gap between emails (days)"),
        ("MaxLeadsPerDay", "5", "New leads processed per day"),
        ("DailySendLimit", "20", "Max emails sent per day"),
        ("SystemActive", "YES", "Master switch"),
        ("TestMode", "TRUE", "Sends only to SenderEmail"),
        ("LastRunTimestamp", "", "Updated after each run"),
        ("TotalEmailsSent", "", "Running cumulative total"),
        ("CalendarLink", "[client URL]", "CTA booking link"),
        ("OperationalHealthLink", "[client URL]", "Template variable"),
        ("ToolsHubLink", "[client URL]", "Template variable"),
        ("WebAppURL", "[unsubscribe endpoint]", "Unsubscribe server URL"),
        ("AlertEmail", "aditya.m@twelfthkey.com", "System alerts receiver"),
        ("SpamRateWarning", "0.10", "Spam % → reduce batch by 50%"),
        ("SpamRateCritical", "0.30", "Spam % → stop all sends today"),
        ("BounceRateWatch", "2.0", "Bounce % → monitor zone"),
        ("BounceRateCritical", "5.0", "Bounce % → pause new leads"),
        ("RetryAttempts", "1", "Retries on Failed / Bounced"),
        ("WhatsAppTriggerPriority", "HOT,BURNING", "Priorities that generate WA link"),
        ("WAMessageTemplate", "", "Pre-filled wa.me message text"),
        ("WACountryCode", "91", "Default phone country code"),
        ("ArchiveTrigger", "EMAIL+WA", "Archive after both cycles complete"),
        ("ClientPlatform", "Google", "Google or Microsoft"),
        ("ReplyForwardEmail", "", "Forward Reply-To replies here"),
        ("PostmasterDomain", "", "Domain in Google Postmaster"),
        ("DeveloperEmail", "", "Dual OTP — developer"),
        ("OwnerEmail", "", "Dual OTP — owner (mandatory)"),
        ("TrialStartDate", "", "Set on first run"),
        ("TrialEndDate", "", "TrialStartDate + 30 days"),
        ("LicenseStatus", "trial", "trial / active / expired / suspended (TwelfthKey only)"),
    ]

    for key, value, desc in rows:
        ws.append([key, value, desc])


def _populate_templates(ws) -> None:
    _write_headers(ws, REQUIRED_HEADERS["Templates"])
    # Example rows only — operator replaces copy.
    examples = [
        (
            "T-AE1",
            "A",
            "E1",
            "Introduction",
            "Subject for E1",
            "Body for E1 with {{FirstName}}",
            "0",
            "",
            "0",
            "0",
            "Active",
            "Running",
        ),
        (
            "T-BE2",
            "B",
            "E2",
            "Product-Service",
            "Subject for E2",
            "Body for E2",
            "0",
            "",
            "0",
            "0",
            "Active",
            "Running",
        ),
    ]
    for row in examples:
        ws.append(list(row))


def _populate_dashboard(ws) -> None:
    ws.append(["Section", "Metric", "Value"])
    for col in range(1, 4):
        ws.cell(row=1, column=col).font = Font(bold=True)
    ws.append(["Pipeline Summary", "Active leads", ""])
    ws.append(["Pipeline Summary", "Archived leads", ""])
    ws.append(["Pipeline Summary", "Total leads", ""])


def build_workbook() -> Workbook:
    wb = Workbook()
    # remove default sheet; we'll recreate explicitly
    default = wb.active
    wb.remove(default)

    for name in SHEET_NAMES:
        wb.create_sheet(title=name)

    sheets = {ws.title: ws for ws in wb.worksheets}

    _populate_schema(sheets["Schema"])

    for sheet_name in ("Lead Intake", "Campaign Engine", "Archive"):
        ws = sheets[sheet_name]
        _write_headers(ws, REQUIRED_HEADERS[sheet_name])

    _populate_templates(sheets["Templates"])
    _populate_system_control(sheets["System Control"])
    _populate_dashboard(sheets["Dashboard"])

    return wb


def main() -> int:
    parser = argparse.ArgumentParser(description="Generate LeadFlow-OS-2.xlsx template workbook.")
    parser.add_argument(
        "--out",
        type=Path,
        default=_ROOT / "templates" / "LeadFlow-OS-2.xlsx",
        help="Output path (default: code/templates/LeadFlow-OS-2.xlsx)",
    )
    args = parser.parse_args()

    args.out.parent.mkdir(parents=True, exist_ok=True)
    wb = build_workbook()
    wb.save(args.out)
    print(str(args.out.resolve()))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
