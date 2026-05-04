from __future__ import annotations

import logging
from datetime import UTC, date, datetime
from typing import Callable
from uuid import uuid4

from leadflow.constants import REQUIRED_HEADERS
from leadflow.license_manager import effective_system_mode
from leadflow.sequence_engine import build_email_dates
from leadflow.safety_layer import can_send, evaluate_spam_rate
from leadflow.sheet_reader import SheetGateway
from leadflow.structural_guard import StructuralGuard

logger = logging.getLogger(__name__)


class LeadflowOrchestrator:
    def __init__(self, gateway: SheetGateway, email_sender: Callable[[str, str], bool] | None = None):
        self.gateway = gateway
        self.email_sender = email_sender or (lambda _to_email, _lead_id: True)

    def run_structural_guard(self) -> None:
        guard = StructuralGuard(self.gateway)
        result = guard.check({k: set(v) for k, v in REQUIRED_HEADERS.items()})
        if not result.ok:
            raise RuntimeError(f"Structural guard failed: {result.reason}")
        logger.info("Structural guard passed")

    def run_daily_cycle(self, license_status: str, system_active: str, trial_end: date) -> None:
        mode = effective_system_mode(system_active=system_active, license_status=license_status, trial_end=trial_end)
        if mode != "ACTIVE":
            logger.warning("Instance mode=%s, daily cycle will not send emails", mode)
            return

        # Placeholder spam check values until Postmaster integration is wired.
        spam_policy = evaluate_spam_rate(spam_rate=0.0, warning=0.10, critical=0.30)
        logger.info("Spam policy action=%s", spam_policy["action"])
        self.push_intake_to_campaign()
        e1_sent = self.send_due_e1_emails()
        e2_sent = self.send_due_e2_emails()
        e3_sent = self.send_due_e3_emails()
        e4_sent = self.send_due_e4_emails()
        logger.info(
            "Daily send slice completed: e1_sent=%s e2_sent=%s e3_sent=%s e4_sent=%s",
            e1_sent,
            e2_sent,
            e3_sent,
            e4_sent,
        )

        now = datetime.now(UTC).isoformat()
        self.gateway.update_rows(
            "System Control",
            lambda row: row.get("Config Key", "") == "LastRunTimestamp",
            {"Value": now},
        )
        logger.info("Daily cycle completed")

    def run_wa_digest_cycle(self) -> None:
        logger.info("WA digest cycle executed")

    def run_template_health_cycle(self) -> None:
        logger.info("Template health cycle executed")

    def push_intake_to_campaign(self) -> int:
        controls = self._load_system_control()
        max_leads_per_day = int(controls.get("MaxLeadsPerDay", "5"))
        days_between_emails = int(controls.get("DaysBetweenEmails", "3"))
        skip_weekends = controls.get("SkipWeekends", "TRUE").upper() == "TRUE"
        today = date.today()

        intake_table = self.gateway.read_table("Lead Intake")
        candidates = [
            row
            for row in intake_table.rows
            if row.get("Lead Status") == "Accepted" and row.get("Lead Stage") == "New"
        ]
        intent_rank = {"High": 0, "Medium": 1, "Low": 2}
        candidates.sort(key=lambda r: intent_rank.get(r.get("Lead Intent", "Low"), 3))
        selected = candidates[:max_leads_per_day]

        pushed = 0
        for row in selected:
            created_time = row.get("Created Time") or datetime.now(UTC).isoformat()
            lead_id = f"LF-{today.strftime('%Y%m%d')}-{uuid4().hex[:6].upper()}"
            dates = build_email_dates(
                start_date=today,
                days_between=days_between_emails,
                skip_weekends=skip_weekends,
            )
            payload = {
                "Lead ID": lead_id,
                "Name": row.get("Name", ""),
                "Email": row.get("Email", ""),
                "Phone": row.get("Phone", ""),
                "Created Time": created_time,
                "Triggered Time": datetime.now(UTC).isoformat(),
                "Source": row.get("Source", ""),
                "E1 Date": dates[0].isoformat(),
                "E1 Status": "Queued",
                "E1 Time": "",
                "E2 Date": dates[1].isoformat(),
                "E2 Status": "Queued",
                "E2 Time": "",
                "E3 Date": dates[2].isoformat(),
                "E3 Status": "Queued",
                "E3 Time": "",
                "E4 Date": dates[3].isoformat(),
                "E4 Status": "Queued",
                "E4 Time": "",
                "E5 Date": dates[4].isoformat(),
                "E5 Status": "Queued",
                "E5 Time": "",
                "E6 Date": dates[5].isoformat(),
                "E6 Status": "Queued",
                "E6 Time": "",
                "WA1 Status": "",
                "WA2 Status": "",
                "WA3 Status": "",
                "WA Link": "",
                "Score": "0",
                "Lead Priority": "Cold",
                "Archive Status": "Ready",
            }
            self.gateway.append_row("Campaign Engine", payload)
            self.gateway.update_rows(
                "Lead Intake",
                lambda intake_row, email=row.get("Email", ""): intake_row.get("Email", "") == email,
                {
                    "Lead Stage": "Triggered",
                    "Triggered Time": datetime.now(UTC).isoformat(),
                },
            )
            pushed += 1
        logger.info("Intake push completed: pushed=%s", pushed)
        return pushed

    def _load_system_control(self) -> dict[str, str]:
        table = self.gateway.read_table("System Control")
        controls: dict[str, str] = {}
        for row in table.rows:
            key = row.get("Config Key", "").strip()
            if not key:
                continue
            controls[key] = row.get("Value", "").strip()
        return controls

    def send_due_e1_emails(self) -> int:
        controls = self._load_system_control()
        daily_limit = int(controls.get("DailySendLimit", "20"))
        bounce_critical = float(controls.get("BounceRateCritical", "5.0"))
        today = date.today()

        campaign = self.gateway.read_table("Campaign Engine")
        due_rows = []
        for row in campaign.rows:
            status = row.get("E1 Status", "")
            raw_date = row.get("E1 Date", "")
            if status != "Queued" or not raw_date:
                continue
            try:
                due_date = date.fromisoformat(raw_date)
            except ValueError:
                continue
            if due_date <= today:
                due_rows.append(row)

        sent_count = 0
        for row in due_rows:
            if not can_send(
                daily_sent=sent_count,
                daily_limit=daily_limit,
                bounce_rate=0.0,
                bounce_critical=bounce_critical,
            ):
                break
            lead_id = row.get("Lead ID", "")
            to_email = row.get("Email", "")
            ok = self.email_sender(to_email, lead_id)
            new_status = "Sent" if ok else "Failed"
            self.gateway.update_rows(
                "Campaign Engine",
                lambda campaign_row, lid=lead_id: campaign_row.get("Lead ID", "") == lid,
                {
                    "E1 Status": new_status,
                    "E1 Time": datetime.now(UTC).isoformat(),
                },
            )
            if ok:
                sent_count += 1
        return sent_count

    def send_due_e2_emails(self) -> int:
        controls = self._load_system_control()
        daily_limit = int(controls.get("DailySendLimit", "20"))
        bounce_critical = float(controls.get("BounceRateCritical", "5.0"))
        today = date.today()

        campaign = self.gateway.read_table("Campaign Engine")
        due_rows = []
        for row in campaign.rows:
            if row.get("E1 Status", "") != "Sent":
                continue
            status = row.get("E2 Status", "")
            raw_date = row.get("E2 Date", "")
            if status != "Queued" or not raw_date:
                continue
            try:
                due_date = date.fromisoformat(raw_date)
            except ValueError:
                continue
            if due_date <= today:
                due_rows.append(row)

        sent_count = 0
        for row in due_rows:
            if not can_send(
                daily_sent=sent_count,
                daily_limit=daily_limit,
                bounce_rate=0.0,
                bounce_critical=bounce_critical,
            ):
                break
            lead_id = row.get("Lead ID", "")
            to_email = row.get("Email", "")
            ok = self.email_sender(to_email, lead_id)
            new_status = "Sent" if ok else "Failed"
            self.gateway.update_rows(
                "Campaign Engine",
                lambda campaign_row, lid=lead_id: campaign_row.get("Lead ID", "") == lid,
                {
                    "E2 Status": new_status,
                    "E2 Time": datetime.now(UTC).isoformat(),
                },
            )
            if ok:
                sent_count += 1
        return sent_count

    def send_due_e3_emails(self) -> int:
        controls = self._load_system_control()
        daily_limit = int(controls.get("DailySendLimit", "20"))
        bounce_critical = float(controls.get("BounceRateCritical", "5.0"))
        today = date.today()

        campaign = self.gateway.read_table("Campaign Engine")
        due_rows = []
        for row in campaign.rows:
            if row.get("E2 Status", "") != "Sent":
                continue
            status = row.get("E3 Status", "")
            raw_date = row.get("E3 Date", "")
            if status != "Queued" or not raw_date:
                continue
            try:
                due_date = date.fromisoformat(raw_date)
            except ValueError:
                continue
            if due_date <= today:
                due_rows.append(row)

        sent_count = 0
        for row in due_rows:
            if not can_send(
                daily_sent=sent_count,
                daily_limit=daily_limit,
                bounce_rate=0.0,
                bounce_critical=bounce_critical,
            ):
                break
            lead_id = row.get("Lead ID", "")
            to_email = row.get("Email", "")
            ok = self.email_sender(to_email, lead_id)
            new_status = "Sent" if ok else "Failed"
            self.gateway.update_rows(
                "Campaign Engine",
                lambda campaign_row, lid=lead_id: campaign_row.get("Lead ID", "") == lid,
                {
                    "E3 Status": new_status,
                    "E3 Time": datetime.now(UTC).isoformat(),
                },
            )
            if ok:
                sent_count += 1
        return sent_count

    def send_due_e4_emails(self) -> int:
        controls = self._load_system_control()
        daily_limit = int(controls.get("DailySendLimit", "20"))
        bounce_critical = float(controls.get("BounceRateCritical", "5.0"))
        today = date.today()

        campaign = self.gateway.read_table("Campaign Engine")
        due_rows = []
        for row in campaign.rows:
            if row.get("E3 Status", "") != "Sent":
                continue
            status = row.get("E4 Status", "")
            raw_date = row.get("E4 Date", "")
            if status != "Queued" or not raw_date:
                continue
            try:
                due_date = date.fromisoformat(raw_date)
            except ValueError:
                continue
            if due_date <= today:
                due_rows.append(row)

        sent_count = 0
        for row in due_rows:
            if not can_send(
                daily_sent=sent_count,
                daily_limit=daily_limit,
                bounce_rate=0.0,
                bounce_critical=bounce_critical,
            ):
                break
            lead_id = row.get("Lead ID", "")
            to_email = row.get("Email", "")
            ok = self.email_sender(to_email, lead_id)
            new_status = "Sent" if ok else "Failed"
            self.gateway.update_rows(
                "Campaign Engine",
                lambda campaign_row, lid=lead_id: campaign_row.get("Lead ID", "") == lid,
                {
                    "E4 Status": new_status,
                    "E4 Time": datetime.now(UTC).isoformat(),
                },
            )
            if ok:
                sent_count += 1
        return sent_count

