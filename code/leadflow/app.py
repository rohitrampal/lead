from __future__ import annotations

from datetime import date

from leadflow.config import load_settings
from leadflow.config import google_service_account_info
from leadflow.logging_utils import configure_logging
from leadflow.orchestrator import LeadflowOrchestrator
from leadflow.scheduler import build_scheduler, register_jobs
from leadflow.sheet_reader import GoogleSheetGateway, MicrosoftSheetGateway


def bootstrap() -> None:
    settings = load_settings()
    configure_logging()
    if settings.platform == "google":
        gateway = GoogleSheetGateway(
            service_account_info=google_service_account_info(settings),
            sheet_id=settings.sheet_id,
        )
    else:
        gateway = MicrosoftSheetGateway(
            tenant_id=settings.ms_tenant_id,
            client_id=settings.ms_client_id,
            client_secret=settings.ms_client_secret,
            site_id=settings.ms_site_id,
            drive_id=settings.ms_drive_id,
            item_id=settings.excel_file_id,
        )
    orchestrator = LeadflowOrchestrator(gateway)
    orchestrator.run_structural_guard()
    scheduler = build_scheduler()
    register_jobs(
        scheduler=scheduler,
        orchestrator=orchestrator,
        license_status=settings.plan_state,
        system_active="YES",
        trial_end=date.fromisoformat(settings.trial_end),
    )
    scheduler.start()
    print(f"LeadFlow bootstrap prepared for client={settings.client_id} platform={settings.platform}")


if __name__ == "__main__":
    bootstrap()

