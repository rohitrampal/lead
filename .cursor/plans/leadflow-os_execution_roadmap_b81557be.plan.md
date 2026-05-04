---
name: leadflow-os execution roadmap
overview: Implement LeadFlow OS as a per-client isolated Python backend with strict no-PII storage, sheet-first operations, and phased delivery across foundation, safety, intelligence, licensing, and hardening.
todos:
  - id: p0-scaffold
    content: Set up repository scaffolding, dependencies, env validation, constants, and logging baseline.
    status: completed
  - id: p1-sheet-contract
    content: Implement sheet_reader abstraction with dynamic col_map and Google+Microsoft adapter parity.
    status: completed
  - id: p1-structural-guard
    content: Implement structural_guard for sheet count, names, header validation, duplicate handling, and halt/alert logic.
    status: completed
  - id: p2-db-migrations
    content: Create Supabase/SQLite schemas and migration scripts with RLS and client isolation.
    status: completed
  - id: p2-no-pii-guards
    content: Implement data_layer with strict no-raw-PII write guards and hashing utilities.
    status: completed
  - id: p3-validation
    content: Build validation_engine email+phone+WHOIS workflow with notes composition and re-check handling.
    status: completed
  - id: p4-intake-push
    content: Implement intake-to-campaign push logic with prioritization, caps, ID/date generation, and atomic sheet updates.
    status: completed
  - id: p5-send-loop
    content: Implement sequence send loop with due-step resolution, retries, skipRemaining, and daily send cap enforcement.
    status: completed
  - id: p6-safety-unsub
    content: Build safety checks, Postmaster handling, reply detection, and unsubscribe endpoint flow end-to-end.
    status: completed
  - id: p7-scoring-priority
    content: Implement scoring events, explicit priority overrides, threshold fallbacks, and WA trigger hooks.
    status: completed
  - id: p8-wa-queue
    content: Implement WA queue generation and daily digest delivery with score-priority sorting.
    status: completed
  - id: p9-template-health
    content: Implement weekly template health scoring and spam-window correlation actions.
    status: completed
  - id: p10-archive-history
    content: Implement archive transition logic and on-demand history sheet generation from SQLite.
    status: completed
  - id: p11-license-lifecycle
    content: Implement license/trial/feature flag logic, sunset lifecycle actions, and Razorpay webhook updates.
    status: completed
  - id: p12-scheduler
    content: Orchestrate all timed jobs with timezone correctness, sequencing, and overlap protection.
    status: completed
  - id: p13-colour-protection
    content: Implement centralized colour engine and sheet protection policy enforcement.
    status: completed
  - id: p14-observability-security
    content: Add audit completeness, metrics, monitoring, and compliance verification scripts.
    status: completed
  - id: p15-test-rollout-handover
    content: Complete test suites, multi-instance performance validation, rollout runbooks, and final handover package.
    status: completed
isProject: false
---

# LeadFlow OS Execution Plan (Chunked)

## Planning Assumptions
- Build order follows your handoff phases, but broken into smaller implementation slices for low-debug risk.
- Primary target stack: Python 3.11+, FastAPI-compatible service boundaries, APScheduler jobs, Supabase + per-instance SQLite.
- Sheet-first architecture is non-negotiable: all platform I/O goes through [`leadflow/sheet_reader.py`](leadflow/sheet_reader.py).
- No raw PII persistence in Supabase or long-term logs.

## Architecture Baseline To Implement First
- **Runtime layout**
  - `instance_app` (per-client process/container): scheduler, sequence, validation, scoring, safety, WA queue, template health, structural guard.
  - `shared_services` (TwelfthKey-owned): tracking/unsub endpoints, Razorpay webhook receiver, optional monitoring hooks.
- **Data split**
  - Supabase: anonymized operational state (`clients`, `leads`, `events`, `templates`, `audit_log`).
  - SQLite per instance: readable activity stream for operator history sheet generation.
- **Contract-first internal design**
  - `SheetGateway` interface in [`leadflow/sheet_reader.py`](leadflow/sheet_reader.py) for Google + Microsoft parity.
  - `DataRepository` interface in [`leadflow/data_layer.py`](leadflow/data_layer.py) for all DB writes/reads.
  - `ConfigProvider` in [`leadflow/config.py`](leadflow/config.py) to resolve sheet-config + env vars with strict validation.

## Delivery Roadmap (Micro-Chunks)

## Phase 0 — Project Scaffolding & Guardrails
- Create repository skeleton with exact module files from your module map.
- Add dependency management (`pyproject.toml`), virtual env bootstrap, lint/test tooling.
- Add `.env.example` and strict startup config validator (fail fast on missing keys).
- Add module-level README template for each core module.
- Define shared enums/constants for sheet names, statuses, priorities, event types.
- Add structured logging format (instance_id, client_id, module, action, outcome).

## Phase 1 — Sheet Abstraction + Structural Safety
- Implement dynamic header map loading (`col_map`) by sheet header names.
- Implement schema-reader logic from Schema sheet ranges.
- Build Google adapter inside `sheet_reader` (read rows, write cells, batch update, formatting primitives).
- Build Microsoft adapter parity in same abstraction.
- Implement `structural_guard` checks:
  - exact 7-sheet set
  - required headers present
  - duplicate sheet detection and cleanup hook
  - hard halt + alert path
- Add unit tests for column reordering, unknown extra columns, missing required headers.

## Phase 2 — Database Layer (No PII) + Migrations
- Create SQL migration files for all tables exactly as spec.
- Enable and test RLS policies and `client_id` isolation.
- Implement SHA-256 lead hashing + helper utilities.
- Build `data_layer` CRUD methods for leads/events/templates/clients/audit.
- Add data-write guards that reject raw email/name/phone payload fields.
- Add tests proving no-PII writes and duplicate suppression behavior.

## Phase 3 — Validation Engine
- Implement email validator pipeline: regex, @ checks, domain parsing, misspelling dictionary, WHOIS lookup with timeout handling.
- Implement phone validator pipeline with normalization and country-code handling.
- Implement validation notes composer and deterministic note ordering.
- Implement accepted/rejected updates to Lead Intake and last-checked timestamping.
- Add re-check loop for corrected rejected leads with high-intent prioritization.
- Emit `VALIDATION_*` and correction events to SQLite + Supabase.

## Phase 4 — Sequence Intake Push (Lead Intake → Campaign Engine)
- Implement accepted+new lead selector with intent-priority ordering.
- Enforce `MaxLeadsPerDay` cap.
- Generate Lead IDs and campaign row payload initializer.
- Compute E1–E6 dates with weekend skip logic and immutable scheduled dates.
- Initialize statuses, score, priority, archive status, WA blanks.
- Update Lead Intake stage/triggered timestamp atomically and log events.

## Phase 5 — Email Execution Engine (Core Send Loop)
- Implement per-lead next-step resolver (first queued step due today).
- Implement `skipRemaining()` rule (preserve already-finalized statuses).
- Integrate template fetch/active checks and per-position template selection.
- Integrate SMTP send path with TestMode rerouting behavior.
- Implement retry policy for failed/bounced sends.
- Enforce hard `DailySendLimit` with partial rollover behavior.
- Update sheet statuses, timestamps, and template usage counters.

## Phase 6 — Safety Layer + Reply + Unsubscribe
- Implement bounce/unsub/dedup policy checks before send.
- Implement Postmaster spam threshold logic (warning/critical with fallback to last-known value).
- Implement reply detection (SenderEmail + optional ReplyForwardEmail scanning).
- Build tracking server endpoints:
  - open pixel
  - click redirect
  - `/unsub/{lead_ref}` processing
- On unsubscribe: suppress remaining queued steps, write audit events, zero-retention request cleanup.
- Add re-entry suppression in validation via historical unsub state.

## Phase 7 — Scoring & Priority Engine
- Implement points engine for all events and score persistence.
- Implement explicit-priority override rules (BURNING/HOT/WARM/COLD).
- Implement fallback threshold priority rules.
- Trigger WA link generation when priority crosses HOT/BURNING.
- Emit `PRIORITY_CHANGED`, `SCORE_UPDATED`, `WA_LINK_GENERATED` events.

## Phase 8 — WhatsApp Queue + Digests
- Implement nightly eligibility selection and wa.me URL builder.
- Write WA links to Campaign Engine and apply priority cell colouring.
- Implement daily digest email sorted by score descending.
- Track operator WA status updates and related log events.

## Phase 9 — Template Health Intelligence
- Build weekly health computation for templates with `TimesUsed >= 50`.
- Update status/action-required fields and formatting.
- Implement 48–72h spam spike correlation logic using SQLite event windows.
- Alert SPOC when template enters Watch/Paused due to health/spike conditions.

## Phase 10 — Archive & History
- Implement archive eligibility check (all email terminal + WA statuses set).
- Move campaign row to Archive, update Lead Intake stage, status transitions.
- Implement on-demand history sheet generator from SQLite trail.
- Add overwrite-not-duplicate behavior for existing history sheets.
- Log history generated/deleted events to audit.

## Phase 11 — License, Trial, Lifecycle, Payments
- Implement trial start/end management and countdown alert milestones (Day 23, 27, 30).
- Implement read-only enforcement for expired/suspended/system-off conditions.
- Implement plan-based feature gates.
- Implement instance inactivity sunset logic (Day 45/60/90/120 actions).
- Implement webhook handler for Razorpay state transitions.
- Add idempotency and signature verification for webhook events.

## Phase 12 — Scheduler Orchestration
- Register all cron/time-based jobs with IST timezone correctness.
- Add startup ordering: structural guard -> license check -> safety checks -> operational jobs.
- Add per-job lock to prevent overlap/re-entrancy.
- Add retry/backoff strategy for transient external API failures.

## Phase 13 — Colour Engine & Protection Policies
- Centralize all colour/status mapping constants.
- Implement conditional formatting operations for each sheet rule set.
- Implement sheet protection application (schema lock, controlled editable ranges).
- Add verification routine to detect drift in protection settings.

## Phase 14 — Observability, Security & Compliance
- Implement audit-log writes for all DPDP actions.
- Add metrics counters (sends, failures, bounces, unsubs, queue depth, archive throughput).
- Add uptime health endpoints and monitoring probes.
- Add secrets handling checks and encrypted-at-rest sensitive config paths.
- Add security verification script proving no raw PII persisted.

## Phase 15 — Testing, Performance, Rollout, Handover
- Unit tests per module and contract tests between modules.
- Integration tests:
  - Google end-to-end
  - Microsoft end-to-end
  - unsubscribe flow
  - reply detection
- Load simulation for multi-instance isolation (initially 10, then 25, then 50 concurrent instances).
- Hardening bugfix sprint with regression suite freeze.
- Create deployment runbook (Railway/Render), env var matrix, operator SOP, incident SOP.
- Final handover checklist and acceptance traceability matrix against Section 16.

## Dependency & Execution Order (Why this order)
- Start with sheet abstraction + structural guard because every downstream module depends on reliable, schema-safe I/O.
- Build no-PII data layer before safety/intelligence to avoid rework and compliance risk.
- Implement validation + intake push before send loop so sequence logic runs on clean, prioritized data.
- Add safety/unsubscribe before scaling sends to reduce legal/reputation risk early.
- Add scoring/WA/template intelligence only after stable event pipeline exists.
- Add license/lifecycle after core engine is stable to prevent policy logic from obscuring baseline bugs.

## Review Cadence (How we discuss one-by-one)
- For each phase, we will review in this order:
  - Scope of the phase
  - module contracts
  - edge cases from Section 17 covered
  - test cases for phase exit
  - go/no-go to next phase
- We execute only 1–2 micro-chunks at a time to keep debugging isolated and fast.

## First Discussion Slice (Proposed)
- Slice A: `sheet_reader`, `structural_guard`, `config`, constants/enums.
- Output expected from Slice A:
  - stable cross-platform sheet read/write contract
  - schema/header protection functioning
  - deterministic startup halt on structural mismatch
  - test harness for sheet contract behavior
