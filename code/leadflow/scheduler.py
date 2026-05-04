from __future__ import annotations

from datetime import date

from apscheduler.schedulers.background import BackgroundScheduler

from leadflow.orchestrator import LeadflowOrchestrator


def build_scheduler(timezone: str = "Asia/Kolkata") -> BackgroundScheduler:
    scheduler = BackgroundScheduler(timezone=timezone)
    return scheduler


def register_jobs(
    scheduler: BackgroundScheduler,
    orchestrator: LeadflowOrchestrator,
    license_status: str,
    system_active: str,
    trial_end: date,
) -> None:
    scheduler.add_job(
        orchestrator.run_structural_guard,
        trigger="cron",
        hour=8,
        minute=55,
        id="structural_guard",
        replace_existing=True,
        max_instances=1,
    )
    scheduler.add_job(
        orchestrator.run_daily_cycle,
        trigger="cron",
        hour=9,
        minute=0,
        kwargs={
            "license_status": license_status,
            "system_active": system_active,
            "trial_end": trial_end,
        },
        id="daily_cycle",
        replace_existing=True,
        max_instances=1,
    )
    scheduler.add_job(
        orchestrator.run_wa_digest_cycle,
        trigger="cron",
        hour=20,
        minute=30,
        id="wa_digest_cycle",
        replace_existing=True,
        max_instances=1,
    )
    scheduler.add_job(
        orchestrator.run_template_health_cycle,
        trigger="cron",
        day_of_week="mon",
        hour=7,
        minute=0,
        id="template_health_cycle",
        replace_existing=True,
        max_instances=1,
    )

