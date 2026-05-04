# Credential Setup Steps (LeadFlow Sandbox/Production)

This guide explains how to collect and configure credentials required by `LeadFlow OS` in `.env`.

## 1) Environment File

1. Open `code/.env`.
2. Fill values for all keys.
3. Keep secrets private (never commit `.env`).

---

## 1.1) Client workbook template

Start from the canonical workbook template shipped in this repo:

- `templates/LeadFlow-OS-2.xlsx`

Do not hand-build the 7-sheet structure from scratch (high drift risk).

---

## 2) Core Runtime Values

- `TK_CLIENT_ID`: internal client identifier (for example `TK-CLIENT-001`)
- `TK_LICENSE_KEY_HASH`: license hash for client
- `TK_PLATFORM`: `google` or `microsoft`
- `TK_PLAN_STATE`: `trial`, `active`, or `suspended`
- `TK_TRIAL_END`: date in `YYYY-MM-DD`

---

## 3) Google Sheets Credentials (`TK_PLATFORM=google`)

### Step A: Create service account
1. Go to [Google Cloud Console](https://console.cloud.google.com/).
2. Create/select project.
3. Enable:
   - Google Sheets API
   - Google Drive API
4. Open IAM & Admin -> Service Accounts.
5. Create service account.
6. Create key -> JSON and download it.

### Step B: Share target sheet
1. Open target Google Sheet.
2. Click Share.
3. Add service account email (from JSON `client_email`).
4. Give Editor permission.

### Step C: Get Sheet ID
From URL:
`https://docs.google.com/spreadsheets/d/<SHEET_ID>/edit#gid=0`

Set:
- `TK_SHEET_ID=<SHEET_ID>`

### Step D: Set service account JSON
1. Open JSON key file.
2. Convert to one-line JSON (no line breaks).
3. Set:
- `TK_GOOGLE_SERVICE_ACCOUNT_JSON={...one-line-json...}`

---

## 4) Microsoft Graph Credentials (`TK_PLATFORM=microsoft`)

### Step A: App registration
1. Open [Azure Portal](https://portal.azure.com/).
2. Go to Microsoft Entra ID -> App registrations -> New registration.
3. Save:
   - Application (client) ID -> `TK_MS_CLIENT_ID`
   - Directory (tenant) ID -> `TK_MS_TENANT_ID`

### Step B: Client secret
1. Open Certificates & secrets.
2. Create New client secret.
3. Copy secret value -> `TK_MS_CLIENT_SECRET`.

### Step C: API permissions
1. Add Microsoft Graph permissions (application level as needed):
   - typically `Files.ReadWrite.All`
2. Grant admin consent.

### Step D: Workbook location IDs
Collect and set:
- `TK_EXCEL_FILE_ID` (workbook item id)
- `TK_MS_SITE_ID` (SharePoint site id)
- `TK_MS_DRIVE_ID` (drive id where workbook exists)

You can fetch IDs via Graph Explorer:
- `GET /sites?search=<site-name>`
- `GET /sites/{site-id}/drives`
- `GET /sites/{site-id}/drives/{drive-id}/root/children`

---

## 5) SMTP Credentials

- `TK_SMTP_USER`: sender mailbox
- `TK_SMTP_PASS`: SMTP/app password
- `TK_SPOC_EMAIL`: alert receiver mailbox

For Gmail:
1. Enable 2FA.
2. Generate app password.
3. Use app password in `TK_SMTP_PASS`.

---

## 6) Database, Keys, Tracking

### Local development (Docker Postgres)

1. From `code/` run:
   - `docker compose up -d`
2. Set:
   - `TK_DB_URL=postgresql://leadflow:leadflow@localhost:5432/leadflow`
3. `SUPABASE_KEY` is still required by config validation for now:
   - use a non-production placeholder value locally (for example `local-dev-placeholder`)

### Production (Supabase)

- `TK_DB_URL`: Supabase Postgres connection string
- `SUPABASE_KEY`: Supabase service role key

### All environments

- `ENCRYPTION_KEY`: Fernet key
- `TK_TRACKING_DOMAIN`: tracking base URL
- `TK_SQLITE_PATH`: local sqlite path (example `./activity_log.db`)

Generate Fernet key:

```bash
python -c "from cryptography.fernet import Fernet; print(Fernet.generate_key().decode())"
```

---

## 7) Final Validation Checklist

1. `python -m pytest`
2. `python -m ruff check .`
3. `python -m leadflow.app`

If app starts without config errors and structural guard passes, credentials are configured correctly.

---

## 8) Security Rules (Mandatory)

- Never commit `.env` or credential JSON files.
- Never share service keys in chat/email.
- Use separate sandbox vs production credentials.
- Rotate secrets immediately if exposed.
