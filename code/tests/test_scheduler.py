from datetime import date

from leadflow.scheduler import build_scheduler, register_jobs


class DummyOrchestrator:
    def run_structural_guard(self) -> None:
        return

    def run_daily_cycle(self, license_status: str, system_active: str, trial_end: date) -> None:
        _ = (license_status, system_active, trial_end)
        return

    def run_wa_digest_cycle(self) -> None:
        return

    def run_template_health_cycle(self) -> None:
        return


def test_register_jobs_adds_expected_ids() -> None:
    scheduler = build_scheduler()
    register_jobs(
        scheduler=scheduler,
        orchestrator=DummyOrchestrator(),
        license_status="trial",
        system_active="YES",
        trial_end=date(2026, 5, 30),
    )
    job_ids = {job.id for job in scheduler.get_jobs()}
    assert job_ids == {
        "structural_guard",
        "daily_cycle",
        "wa_digest_cycle",
        "template_health_cycle",
    }

