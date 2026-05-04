# LeadFlow OS Run Guide

This document covers local run, test, and production process flow.

## 1) Local Boot

From `D:\aditya\leadflow\code`:

0. Start local Postgres (Docker):
   - `docker compose up -d`
1. Create env and install:
   - `python -m pip install -e .[dev]`
2. Prepare env:
   - `copy .env.example .env`
   - fill all real values
3. Run tests:
   - `python -m pytest`
4. Run lint:
   - `python -m ruff check .`

## 1.1) Read-only sheet sandbox check (recommended)

This validates credentials + workbook shape **without writing** to the sheet:

- `python scripts/sandbox_sheet_smoke.py`

Dry-run daily eligibility counters (reads Campaign Engine dates/statuses, **no writes**):

- `python scripts/sandbox_daily_cycle_dryrun.py`

## 2) Start Main Instance Service

- `python -m leadflow.app`

What it does:
- loads settings
- configures logging
- builds sheet gateway (Google/Microsoft)
- runs structural guard
- wires scheduler jobs
- starts scheduler loop

## 3) Start Tracking Server

- `python -m uvicorn leadflow.tracking_server:app --host 0.0.0.0 --port 8000`

Health checks:
- `GET /pixel/{lead_ref}`
- `GET /click?url=https://example.com`
- `GET /unsub/{lead_ref}`

## 4) Typical Daily Operations Flow

1. Structural guard check
2. License and system mode gate
3. Safety pre-check (spam/bounce thresholds)
4. Validation/re-validation
5. Intake push into campaign engine
6. Sequence send cycle
7. WA queue generation + digest
8. Archive pass
9. End-of-day run state update

## 5) Recommended Production Command Pattern

Instance worker:
- `python -m leadflow.app`

Tracking API:
- `python -m uvicorn leadflow.tracking_server:app --host 0.0.0.0 --port 8000`

Optional one-off migration apply:
- Execute SQL in `migrations/001_core.sql`
- Initialize SQLite with `migrations/002_sqlite_activity.sql`

## 6) Debugging Commands

- Print installed package:
  - `python -m pip show leadflow-os`
- Run only one test file:
  - `python -m pytest tests/test_structural_guard.py -q`
- Run with verbose logs:
  - `python -m leadflow.app`

