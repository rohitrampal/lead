# Environment Reference

| Variable | Purpose |
|---|---|
| `TK_CLIENT_ID` | Per-client instance identifier |
| `TK_LICENSE_KEY_HASH` | License hash bound to client |
| `TK_PLATFORM` | `google` or `microsoft` |
| `TK_PLAN_STATE` | trial/active/suspended |
| `TK_TRIAL_END` | Trial cutoff date |
| `TK_SPOC_EMAIL` | Alert recipient |
| `TK_SMTP_USER` | Sender account |
| `TK_SMTP_PASS` | Sender app password |
| `TK_SHEET_ID` | Google Sheet id |
| `TK_EXCEL_FILE_ID` | Microsoft workbook id |
| `TK_DB_URL` | Postgres DSN (local Docker: `postgresql://leadflow:leadflow@localhost:5432/leadflow`) |
| `TK_TRACKING_DOMAIN` | Tracking host URL |
| `TK_SQLITE_PATH` | Local activity sqlite path |
| `SUPABASE_KEY` | Supabase service role key (local dev may use a placeholder until wired) |
| `ENCRYPTION_KEY` | Fernet key |
