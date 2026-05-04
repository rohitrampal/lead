# LeadFlow OS Setup Guide (Production-Oriented)

This document explains how a developer should prepare a production-grade LeadFlow OS instance.

For credential collection details, read `credentialsetupsetps.md`.

## 1) Prerequisites

- Python `3.11+`
- `pip` latest stable
- Docker Desktop (or Docker Engine + Compose) for local Postgres
- Access to TwelfthKey-owned repo and deployment platform (Railway/Render)
- Supabase project with service role key (production) or local Postgres (development)
- Google Cloud service account (for Google Sheets) or Azure AD app (for Microsoft Graph)
- SMTP credentials for sender mailbox

## 2) Local Postgres (Docker)

From `code/`:

1. Start Postgres:
   - `docker compose up -d`
2. Set `TK_DB_URL` in `.env` to:
   - `postgresql://leadflow:leadflow@localhost:5432/leadflow`
3. Apply SQL migrations (from `migrations/`) using your preferred SQL client or `psql`.

Stop Postgres:

- `docker compose down`

## 3) Clone and Environment

1. Clone into your working machine.
2. Create and activate virtual env.
3. Install dependencies:
   - `python -m pip install -e .[dev]`
4. Copy `.env.example` to `.env`.

## 4) Required Environment Variables

Core:
- `TK_CLIENT_ID`
- `TK_LICENSE_KEY_HASH`
- `TK_PLATFORM` (`google` or `microsoft`)
- `TK_PLAN_STATE`
- `TK_TRIAL_END`
- `TK_DB_URL`
- `SUPABASE_KEY`
- `ENCRYPTION_KEY`

Email/alerts:
- `TK_SMTP_USER`
- `TK_SMTP_PASS`
- `TK_SPOC_EMAIL`

Sheets/Workbook:
- `TK_SHEET_ID` (Google)
- `TK_EXCEL_FILE_ID` (Microsoft)

Tracking/logging:
- `TK_TRACKING_DOMAIN`
- `TK_SQLITE_PATH`

Google adapter:
- `TK_GOOGLE_SERVICE_ACCOUNT_JSON` (escaped one-line JSON)

Microsoft adapter:
- `TK_MS_TENANT_ID`
- `TK_MS_CLIENT_ID`
- `TK_MS_CLIENT_SECRET`
- `TK_MS_SITE_ID`
- `TK_MS_DRIVE_ID`

## 5) External Integrations Setup

### Client workbook template (recommended)

LeadFlow requires a fixed 7-sheet workbook contract. The fastest and safest client onboarding is:

1. Start from the canonical template file in this repo:
   - `templates/LeadFlow-OS-2.xlsx`
2. Give the client a copy (do not hand-build tabs/column headers manually).
3. Import/upload to Google Drive / OneDrive as needed, preserving **exact sheet names**.

Optional: regenerate the template locally after dependency install:

```bash
python scripts/generate_leadflow_os_2_workbook.py
```

### Google Sheets

1. Create service account in TwelfthKey GCP project.
2. Enable Google Sheets API + Drive API.
3. Share client sheet with service account email.
4. Store credentials JSON in `TK_GOOGLE_SERVICE_ACCOUNT_JSON`.

### Microsoft Graph (Excel Web)

1. Register app in TwelfthKey Azure tenant.
2. Grant Files.ReadWrite.All (application permissions as required).
3. Grant admin consent.
4. Save app values into `TK_MS_*` env vars.
5. Verify workbook location by `site_id`, `drive_id`, `item_id`.

### Supabase (production)

1. Apply SQL migrations in `migrations/`.
2. Ensure RLS is enabled.
3. Inject `TK_DB_URL` and `SUPABASE_KEY`.

### Local Postgres (development)

Use Docker Compose service in `docker-compose.yml` and point `TK_DB_URL` at `localhost:5432`.

## 6) Workbook Requirements

LeadFlow workbook must include exactly:
- `Schema`
- `Lead Intake`
- `Campaign Engine`
- `Templates`
- `System Control`
- `Archive`
- `Dashboard`

Automation accesses columns by header name, not index. Unknown extra columns are ignored, missing required columns halt execution.

## 7) Deployment Topology

- One isolated instance per client.
- Shared services allowed only for:
  - tracking/unsubscribe server
  - webhook endpoint
  - monitoring

Do not share scheduler state or SQLite files across clients.

## 8) Security and Compliance Notes

- Never persist raw email, name, phone in Supabase.
- Store only hashed lead reference (`SHA-256`) and operational metadata.
- Use HTTPS-only external endpoints.
- Keep license and payment updates in TwelfthKey-owned infra only.

## 9) Smoke Checklist Before First Production Run

- Config loads successfully via `leadflow.config.load_settings()`.
- Structural guard passes workbook shape and required headers.
- TestMode works and reroutes to sender address.
- Scheduler starts and registers all expected jobs.
- Tracking server routes respond (`/pixel`, `/click`, `/unsub`).

