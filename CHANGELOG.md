# Changelog

All notable changes to the APGI System API are recorded here. Versions follow
the apgiframework/apgi-framework release they ship alongside.

## [Unreleased]

### Fixed

- Migrations after `add_nof1_experiment_engine` run on a database where application
  startup had already created some of their tables.
- The audit-chain migration no longer fails on a database that holds audit records.
- Migrations accept a database URL whose password is percent-encoded.

## [1.2.0] — 2026-12-24

Versioned against APGI framework v1.2 (Single Source of Truth, 2026-12-09). The service
runs the v1.2 core for simulation sessions only; see `docs/THEORY.md`.

Known limitations:

- The server does not score accuracy: no answer keys are shipped.
- Ethics approval and privacy review are pending. Do not enroll participants.
- Latent simulation values (S, θ, precisions) are withheld by the identifiability gate.
- The framework release DOI 10.5281/zenodo.25024109 is not yet public.
- The software has no DOI of its own.

- Identifiers: concept DOI corrected to 10.5281/zenodo.21632263 (SSOT Table 1); OSF
  registration DOI, framework version and framework-release DOI added.
- `docs/THEORY.md` rewritten to match the SSOT scope, core equations and non-claims.
- Web pages: removed unsupported usage, uptime and SLA claims and examples for SDKs that
  are not in this repository; wording now refers to access consciousness.
- CI: fixed the flake8 and `mypy --strict` failures and brought integration tests up to
  date with study-scoped access, server-side grading and the completion rules.
- Simulation sessions now run the APGI v1.2 canonical core (`apgi` 1.2.0 from
  `apgi-implementation`, pinned by commit) in place of a placeholder that returned fixed
  values. Step inputs and core parameters are validated; invalid ones are rejected.
- Licence: software is now MIT (was Apache-2.0), matching APGI SSOT v1.2 Table 1.
- Deployment: the production image now includes the operator console and metrics
  dashboard files, which `/console` and the dashboard route need.
- Web: corrected the landing page's authentication and rate-limit answers and removed
  answers about retention and custom architectures that the code does not support.
- Checkout: the page takes the Stripe publishable key from `/v1/payments/create-intent`
  instead of a hard-coded test key.
- Security: aiohttp 3.14.4, PyJWT 2.15.0, OpenTelemetry 1.45.2 / 0.66b2 (`pip-audit` clean).
- Deployment: the production image now installs the pinned `requirements-prod.txt`, which
  includes the Google Cloud clients that `requirements.txt` lacked.

- Operations console at `/console` with a read-only `/v1/ops/*` API (home panels, catalog,
  failures with retry, per-source freshness). Unmeasurable values are `null`/unknown. See `docs/CONSOLE.md`.
- `participant_sessions.data_origin` / `correlation_id` (migration `add_session_data_origin`),
  `POST /v1/ops/sessions/{id}:classify`, and `X-APGI-Correlation-Id` middleware.
- Durable `ops_jobs` records for upload verification and scoring with a lease watchdog
  (`ops.sweep_jobs`); Celery now registers the scoring and erasure tasks.
- Operational alerts (`ops_alerts`): stale sources, dead/lost jobs, quarantine and task-failure rates,
  with dedup, acknowledgment, reminders and recovery notices; Alerts screen in the console.
- Platform-health panel: Cloud Monitoring request metrics, Cloud SQL backup status and local probes
  (`GET /v1/ops/platform`), plus 5xx-ratio and stale-backup alert rules.
- Data-quality screen and `GET /v1/ops/data-quality`: the fourteen scientific indicators with explicit
  measured / partial / unmeasured status and study, protocol and origin filters.
- Session metadata (administration mode, app version, browser family) and set-once enrollment partitions
  (migration `add_session_metadata`); data-quality indicators 6 and 11 now report.
- Console governance: separate `ops:read|write|quality` scopes (admin only), purpose-bound audited session reads
  that fail closed, withdrawal-aware research views, and an access-denial test matrix.
- Server-side effort/fraud/validity screening (`app/services/screening.py`):
  fast responses, invariant responding, straight-lining/zig-zagging, failed
  attention checks, form-layer bot signals, and duplicate device-fingerprint /
  email-hash flags (flag, never block). Outcomes are stored on the session
  (`screening`, `norm_eligible`); `POST /v1/participant-sessions/{id}/quality`
  submits telemetry; sessions completed without it are kept out of norms.
- Versioned `tier_config` device tiers (A/B/C) stored per session together with
  `tier_config_version` and the per-session timing-error distribution.
- Norms count only norm-eligible sessions: one per participant per battery
  version, no tier C, no bot or failed-attention sessions.
- `GET /v1/studies/{id}/exclusion-report` for the dataset card.
- Parallel-form order is counterbalanced (Williams square) and persisted at
  enrolment (`study_enrollments.form_order`); sessions report
  `expected_form_label`. Migration `add_session_screening_and_form_order`.
- `faker` added to `requirements-dev.txt` (unit tests import it).
- Audit log is hash-chained and append-only: `audit_logs` gains `chain_seq`,
  `prev_record_sha256` and `signing_key_version` (`AUDIT_SIGNING_KEY_VERSION`);
  signatures bind the predecessor hash; `verify_chain()` detects tampering and
  deletion; a Postgres trigger rejects UPDATE/DELETE (migration `add_audit_hash_chain`).
- Exposure gate (`app/modules/scoring/exposure.py`, `gate_table.yaml`): the allow-list
  is loaded at start-up (the service refuses to start without it); `ExposureGate`
  raises `GateViolation` on any non-allow-listed outbound field. The five latent
  routes (`/state-vector`, `/interoception`, `/prediction-errors`,
  `/somatic-markers`, `/ignition-history`) now return gate state only, never values.
- `/v1/users/create-default` and `/v1/profiling/*` are no longer mounted in production.
- Canonical API host `https://api.apgiframework.com`: client docs default to it, and
  `web/register.html` / `web/checkout.html` no longer hard-code `127.0.0.1:8000`.

## [1.1.0] — 2026-10-17

Aligned with apgi-framework 1.1.0 (protocol specification v1.1.0).

- Release version bumped to 1.1.0 in `app.__version__` and `pyproject.toml`.
- `app.__version__` is now the single in-code source: the FastAPI app, `GET /`,
  `GET /v1/version`, `Settings.api_version` and tracing `service.version`
  default to it instead of carrying their own `1.0.0` literals. The
  `API_VERSION` environment variable still overrides it where it did before.
- `identifiers.yaml` gains `code.version`; `CITATION.cff` now reports the
  software version (previously `0.0.0`, taken from the unset
  `release_state.model_version`) and `.zenodo.json` carries a `version` field.
- Deployment docs and `docker-compose.prod.yml` reference the 1.1.0 image tag.
- Dependencies: `sqlalchemy` capped below 2.1 (2.1 makes `postgresql://` use
  psycopg 3, but the service ships psycopg2); unused `python-jose` removed
  (JWTs are handled by PyJWT), which also drops the transitive `ecdsa`.
- Type-check fixes for mypy 2.x and current OpenTelemetry stubs.

## [1.0.0]

Initial release.
