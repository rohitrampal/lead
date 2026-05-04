# Deployment Runbook

## Railway/Render Per-Client Instance

1. Provision new service/container for each `TK_CLIENT_ID`.
2. Set all required env vars from `.env.example`.
3. Mount persistent volume for `TK_SQLITE_PATH`.
4. Run migrations in Supabase from `migrations/*.sql`.
5. Start process: `python -m leadflow.app`.
6. Verify health: tracking server routes and scheduler startup logs.

## Rollback

1. Pause scheduler.
2. Revert image to previous stable release.
3. Re-run smoke tests against client sheet.
