# LeadFlow OS

LeadFlow OS is a per-client outreach sequencing backend with strict no-PII persistence and sheet-driven operations.

## Quickstart

1. Create virtual environment with Python 3.11+
2. Install dependencies:
   - `pip install -e .[dev]`
3. Copy `.env.example` to `.env`
4. Run tests:
   - `pytest`
5. Review setup docs:
   - `setup.md`
   - `run.md`
   - `credentialsetupsetps.md`
6. Local database (optional):
   - `docker compose up -d` (see `docker-compose.yml`)
7. Client workbook template:
   - `templates/LeadFlow-OS-2.xlsx`
