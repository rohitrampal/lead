from leadflow.orchestrator import LeadflowOrchestrator
from leadflow.sheet_reader import InMemorySheetGateway, SheetTable


def _build_gateway() -> InMemorySheetGateway:
    return InMemorySheetGateway(
        [
            SheetTable("Schema", ["Field"], []),
            SheetTable(
                "Lead Intake",
                [
                    "Created Time",
                    "Name",
                    "Email",
                    "Phone",
                    "Source",
                    "Lead Intent",
                    "Lead Status",
                    "Lead Stage",
                    "Triggered Time",
                    "Last Checked Timestamp",
                    "Validation Notes",
                ],
                [
                    {
                        "Created Time": "",
                        "Name": "A",
                        "Email": "a@example.com",
                        "Phone": "9876543210",
                        "Source": "Manual",
                        "Lead Intent": "High",
                        "Lead Status": "Accepted",
                        "Lead Stage": "New",
                        "Triggered Time": "",
                        "Last Checked Timestamp": "",
                        "Validation Notes": "",
                    },
                    {
                        "Created Time": "",
                        "Name": "B",
                        "Email": "b@example.com",
                        "Phone": "9876543211",
                        "Source": "Manual",
                        "Lead Intent": "Low",
                        "Lead Status": "Accepted",
                        "Lead Stage": "New",
                        "Triggered Time": "",
                        "Last Checked Timestamp": "",
                        "Validation Notes": "",
                    },
                ],
            ),
            SheetTable(
                "Campaign Engine",
                [
                    "Lead ID",
                    "Email",
                    "E1 Date",
                    "E1 Status",
                    "E1 Time",
                    "E2 Date",
                    "E2 Status",
                    "E2 Time",
                    "E3 Date",
                    "E3 Status",
                    "E3 Time",
                    "E4 Date",
                    "E4 Status",
                    "E4 Time",
                    "Lead Priority",
                    "Archive Status",
                ],
                [],
            ),
            SheetTable("Templates", ["Template ID"], []),
            SheetTable(
                "System Control",
                ["Config Key", "Value", "Description"],
                [
                    {"Config Key": "MaxLeadsPerDay", "Value": "1", "Description": ""},
                    {"Config Key": "DaysBetweenEmails", "Value": "3", "Description": ""},
                    {"Config Key": "SkipWeekends", "Value": "TRUE", "Description": ""},
                    {"Config Key": "DailySendLimit", "Value": "1", "Description": ""},
                    {"Config Key": "BounceRateCritical", "Value": "5.0", "Description": ""},
                    {"Config Key": "LastRunTimestamp", "Value": "", "Description": ""},
                ],
            ),
            SheetTable("Archive", ["Lead ID"], []),
            SheetTable("Dashboard", ["Metric"], []),
        ]
    )


def test_push_intake_to_campaign_respects_daily_cap() -> None:
    gateway = _build_gateway()
    orchestrator = LeadflowOrchestrator(gateway)
    pushed = orchestrator.push_intake_to_campaign()
    assert pushed == 1
    campaign = gateway.read_table("Campaign Engine")
    assert len(campaign.rows) == 1
    assert campaign.rows[0]["E1 Status"] == "Queued"

    intake = gateway.read_table("Lead Intake")
    triggered_rows = [row for row in intake.rows if row["Lead Stage"] == "Triggered"]
    assert len(triggered_rows) == 1


def test_send_due_e1_emails_updates_status_with_cap() -> None:
    gateway = _build_gateway()
    campaign = gateway.read_table("Campaign Engine")
    campaign.rows.extend(
        [
            {
                "Lead ID": "LF-A",
                "Email": "a@example.com",
                "E1 Date": "2026-01-01",
                "E1 Status": "Queued",
                "E1 Time": "",
                "E3 Date": "",
                "E3 Status": "",
                "E3 Time": "",
                "E4 Date": "",
                "E4 Status": "",
                "E4 Time": "",
            },
            {
                "Lead ID": "LF-B",
                "Email": "b@example.com",
                "E1 Date": "2026-01-01",
                "E1 Status": "Queued",
                "E1 Time": "",
                "E3 Date": "",
                "E3 Status": "",
                "E3 Time": "",
                "E4 Date": "",
                "E4 Status": "",
                "E4 Time": "",
            },
        ]
    )

    sender_calls: list[str] = []

    def sender(to_email: str, lead_id: str) -> bool:
        sender_calls.append(f"{lead_id}:{to_email}")
        return True

    orchestrator = LeadflowOrchestrator(gateway, email_sender=sender)
    sent = orchestrator.send_due_e1_emails()
    assert sent == 1
    assert len(sender_calls) == 1
    updated = gateway.read_table("Campaign Engine").rows
    statuses = [row["E1 Status"] for row in updated]
    assert statuses.count("Sent") == 1
    assert statuses.count("Queued") == 1


def test_send_due_e2_emails_requires_e1_sent() -> None:
    gateway = _build_gateway()
    campaign = gateway.read_table("Campaign Engine")
    campaign.rows.extend(
        [
            {
                "Lead ID": "LF-A",
                "Email": "a@example.com",
                "E1 Status": "Sent",
                "E2 Date": "2026-01-01",
                "E2 Status": "Queued",
                "E2 Time": "",
                "E3 Date": "",
                "E3 Status": "",
                "E3 Time": "",
                "E4 Date": "",
                "E4 Status": "",
                "E4 Time": "",
            },
            {
                "Lead ID": "LF-B",
                "Email": "b@example.com",
                "E1 Status": "Queued",
                "E2 Date": "2026-01-01",
                "E2 Status": "Queued",
                "E2 Time": "",
                "E3 Date": "",
                "E3 Status": "",
                "E3 Time": "",
                "E4 Date": "",
                "E4 Status": "",
                "E4 Time": "",
            },
        ]
    )

    orchestrator = LeadflowOrchestrator(gateway, email_sender=lambda _email, _id: True)
    sent = orchestrator.send_due_e2_emails()
    assert sent == 1
    updated = gateway.read_table("Campaign Engine").rows
    row_a = next(r for r in updated if r["Lead ID"] == "LF-A")
    row_b = next(r for r in updated if r["Lead ID"] == "LF-B")
    assert row_a["E2 Status"] == "Sent"
    assert row_b["E2 Status"] == "Queued"


def test_send_due_e3_emails_requires_e2_sent() -> None:
    gateway = _build_gateway()
    campaign = gateway.read_table("Campaign Engine")
    campaign.rows.extend(
        [
            {
                "Lead ID": "LF-A",
                "Email": "a@example.com",
                "E1 Status": "Sent",
                "E2 Status": "Sent",
                "E3 Date": "2026-01-01",
                "E3 Status": "Queued",
                "E3 Time": "",
            },
            {
                "Lead ID": "LF-B",
                "Email": "b@example.com",
                "E1 Status": "Sent",
                "E2 Status": "Queued",
                "E3 Date": "2026-01-01",
                "E3 Status": "Queued",
                "E3 Time": "",
            },
        ]
    )

    orchestrator = LeadflowOrchestrator(gateway, email_sender=lambda _email, _id: True)
    sent = orchestrator.send_due_e3_emails()
    assert sent == 1
    updated = gateway.read_table("Campaign Engine").rows
    row_a = next(r for r in updated if r["Lead ID"] == "LF-A")
    row_b = next(r for r in updated if r["Lead ID"] == "LF-B")
    assert row_a["E3 Status"] == "Sent"
    assert row_b["E3 Status"] == "Queued"


def test_send_due_e4_emails_requires_e3_sent() -> None:
    gateway = _build_gateway()
    campaign = gateway.read_table("Campaign Engine")
    campaign.rows.extend(
        [
            {
                "Lead ID": "LF-A",
                "Email": "a@example.com",
                "E1 Status": "Sent",
                "E2 Status": "Sent",
                "E3 Status": "Sent",
                "E4 Date": "2026-01-01",
                "E4 Status": "Queued",
                "E4 Time": "",
            },
            {
                "Lead ID": "LF-B",
                "Email": "b@example.com",
                "E1 Status": "Sent",
                "E2 Status": "Sent",
                "E3 Status": "Queued",
                "E4 Date": "2026-01-01",
                "E4 Status": "Queued",
                "E4 Time": "",
            },
        ]
    )

    orchestrator = LeadflowOrchestrator(gateway, email_sender=lambda _email, _id: True)
    sent = orchestrator.send_due_e4_emails()
    assert sent == 1
    updated = gateway.read_table("Campaign Engine").rows
    row_a = next(r for r in updated if r["Lead ID"] == "LF-A")
    row_b = next(r for r in updated if r["Lead ID"] == "LF-B")
    assert row_a["E4 Status"] == "Sent"
    assert row_b["E4 Status"] == "Queued"

