# APGI API

REST API for Allostatic Precision-Gated Ignition (APGI) consciousness modeling and the APGI research pilot: participant consent, behavioral battery ingestion, scoring, norms and psychometrics.

[![License: MIT](https://img.shields.io/badge/code-MIT-2a5db0)](LICENSE)
[![Python](https://img.shields.io/badge/Python-3.12%2B-5b6b7f)](pyproject.toml)
[![SSOT v1.2](https://img.shields.io/badge/SSOT-v1.2-5b6b7f)](#apgi-ssot-v12)
[![OSF](https://img.shields.io/badge/OSF-t5hcq-1284c5.svg)](https://osf.io/t5hcq)
[![DOI](https://img.shields.io/badge/Zenodo-10.5281%2Fzenodo.25024109-2a5db0)](https://doi.org/10.5281/zenodo.25024109)

[Quickstart](#quickstart) · [API endpoints](#api-endpoints) · [Documentation](#documentation) · [Citation](#citation) · [Archive](https://doi.org/10.5281/zenodo.25024109)

## How this repo relates to the other APGI repositories

- **[apgi-framework](https://github.com/apgiframework/apgi-framework):** the companion code for the four APGI papers, including their figure and simulation scripts.
- **[apgi-implementation](https://github.com/apgiframework/apgi-implementation):** the reference implementation of the APGI v1.2 core, with the computation engine and the identifiability and recovery gates.
- **[apgi-lean](https://github.com/apgiframework/apgi-lean):** the registry, the Lean proofs and the verification routines.
- **[apgi-validation](https://github.com/apgiframework/apgi-validation):** the application layer: the registered protocol bundle, the validation and falsification protocols and the K-gate pipeline.
- **[apgi-system](https://github.com/apgiframework/apgi-system):** the testing, simulation and analysis platform, with a desktop GUI, a REST API server and a Python API.
- **[apgi-research](https://github.com/apgiframework/apgi-research):** the desktop platform for paradigm simulations and human-supervised parameter tuning.
- **[apgi-hardware](https://github.com/apgiframework/apgi-hardware):** the v1.2 core on an Arduino UNO Q, with hardware-in-the-loop apps and a verification bench.
- **[APGI-Appendix](https://github.com/apgiframework/APGI-Appendix):** an iOS and macOS reference and learning app with a glossary, a bibliography and an illustrative simulator.
- **[APGI-Explorer](https://github.com/apgiframework/APGI-Explorer):** an iOS and macOS self-report questionnaire app.
- **apgi-api (this repository):** the hosted REST API at `api.apgiframework.com` for the research pilot: consent, battery ingestion, scoring and norms.

![APGI API service architecture and research data flow: a FastAPI REST v1 service with public metadata, a simulation path through the canonical APGI core and an exposure gate to allow-listed outputs, and a research path through consent, trial ingestion, scoring and screening to restricted reports, backed by PostgreSQL, Redis and Celery workers](docs/images/apgi-api-architecture.png)

*Service architecture and research data flow. This is an architecture schematic only. It makes no claim of empirical validation or live deployment status.*

## What this repository does

This repository is the service layer of the APGI research pilot. It does three things:

- **Research pilot.** It records participants and their versioned consents, ingests behavioral trial events, and scores them against norms and psychometrics.
- **Simulation.** It runs APGI simulation sessions on the canonical v1.2 core. The latent trajectory is withheld by the identifiability gate, so a client can run a simulation but cannot yet read it.
- **Public metadata.** It serves version, citation and licensing records generated from `identifiers.yaml`.

## Status and scope

- **Release state:** pre-registered. Enrollment of participants has not been approved, and no confirmatory data have been collected.
- **Version:** 1.2.0, for APGI framework v1.2. The software has no Zenodo deposit of its own; cite the corpus (see [Citation](#citation)).
- **Reference dataset:** restricted.
- **In scope:** consent, trial ingestion, scoring, norms, psychometrics, the simulation session API and public metadata.
- **Out of scope:** empirical evidence for APGI. A simulation output is a model prediction under chosen parameters. It is not data about any person. This README makes no claim about live deployment status.

## Architecture

- **Stack:** FastAPI, PostgreSQL, Redis and Celery workers, with JWT authentication and role-based access control. Endpoints are versioned under `/v1`.
- **Application factory:** `app/main.py` builds the app and wires the middleware and routers. Routers that need Redis or a session manager are initialized at startup, not at import time.
- **Middleware (outermost first):** CORS, security headers, security validation, authentication, rate limiting, CSRF, response-schema validation, API versioning, request logging, optional profiling, Prometheus metrics, gzip and a request-size limit.
- **Data:** PostgreSQL through SQLAlchemy, with Alembic migrations. Redis database 0 holds caches and sessions, database 1 is the Celery broker and database 2 the Celery results.
- **Workers:** Celery tasks run experimental tasks, scoring and the cascading deletion for right to erasure.
- **Configuration:** `app/config.py` reads environment variables. In production it refuses to start if `JWT_SECRET_KEY`, `CURSOR_SIGNING_KEY`, `DATABASE_URL` or `REDIS_URL` is missing or insecure.
- **Infrastructure as code:** `deployment/terraform/gcp/` (Cloud Run, Cloud SQL, Memorystore, Secret Manager and IAM).

## API endpoints

All endpoints except `/health`, `/docs` and `/openapi.json` need an `Authorization: Bearer <token>` header. The full reference is [`docs/REST-API.md`](docs/REST-API.md).

| Group | Main endpoints |
| :--- | :--- |
| Authentication | `POST /v1/auth/login`, `/v1/auth/refresh`, `/v1/auth/logout`; API keys under `/v1/api-keys` |
| Simulation sessions | `/v1/sessions` (create, start, pause, stop, reset, delete), `POST /v1/sessions/{id}/step`, `/v1/sessions/{id}/state` and `/metrics`, `/v1/templates` |
| Async tasks and export | `/v1/tasks`; `/v1/sessions/{id}/export/{json,csv,summary,timeseries,events}`; `/v1/webhooks/deliveries` |
| Research pilot | `/v1/participants` (including consents and right to erasure), `/v1/studies`, `/v1/batteries`, `/v1/participant-sessions` (trial ingestion and completion) |
| Scoring and psychometrics | `GET /v1/norms`, `GET /v1/instrument/psychometrics`, `GET /v1/longitudinal/metrics`, `/v1/n-of-1/experiments` |
| Metadata | `GET /v1/meta`, `GET /v1/dataset-card`, `GET /version` |
| Health and monitoring | `/health`, `/health/ready`, `/health/live`, `/metrics` (Prometheus) |

## Quickstart

### Local development

You need Python 3.12 or later, PostgreSQL 14 or later, Redis 7 or later and, for the easy route, Docker with Docker Compose.

With Docker (PostgreSQL, Redis, the API and a Celery worker):

```bash
./scripts/start.sh
```

Without Docker:

```bash
pip install -r requirements-dev.txt
alembic upgrade head
uvicorn app.main:app --reload --host 127.0.0.1 --port 8000
celery -A app.celery_app worker --loglevel=info --concurrency=2
```

Set these environment variables first. Generate each key with `python -c "import secrets; print(secrets.token_urlsafe(32))"`; the keys must be at least 32 characters long.

```bash
ENVIRONMENT=development
DATABASE_URL=postgresql://apgi_dev:dev_password@localhost:5432/apgi_api_dev
REDIS_URL=redis://localhost:6379/0
JWT_SECRET_KEY=<random string>
CURSOR_SIGNING_KEY=<random string>
```

The research pilot also needs `PII_ENCRYPTION_KEY` (a Fernet key: `python -c "from cryptography.fernet import Fernet; print(Fernet.generate_key().decode())"`) and `AUDIT_SIGNING_KEY` (a random string of at least 32 characters). See [`docs/CONFIGURATION.md`](docs/CONFIGURATION.md) for the full list.

### Verify the service

```bash
curl http://localhost:8000/health
curl http://localhost:8000/version
```

Interactive API docs are at `http://localhost:8000/docs`. `pytest tests/unit/` runs the fast unit tests.

## Data governance and scientific safeguards

- **Consent.** Participation needs two versioned consents, `research_participation` and `data_sharing`. A consent can be revoked, and the effective status of both is queryable.
- **Right to erasure.** `DELETE /v1/participants/{id}` tombstones the participant and enqueues a cascading deletion.
- **Personal data.** Participant PII is stored in encrypted columns (Fernet). Audit records are signed.
- **Access control.** Creating studies and batteries is staff-only. Change reports for a participant need an active subscription or staff access.
- **Exposure gate.** The identifiability (K7) gate withholds the simulation's latent state, thresholds and precisions. A client receives only allow-listed outputs.
- **Reporting.** Norms carry bootstrap confidence intervals, and change classification is gated by the minimal detectable change.
- **No evidential claims.** A passing test, a simulation output or a score is a statement about the software, never evidence that APGI describes the brain.
- **Compliance posture:** [`docs/COMPLIANCE.md`](docs/COMPLIANCE.md).

## Testing and reproducibility

```bash
pytest                       # all tests
pytest tests/unit/           # unit tests (SQLite in memory)
pytest tests/integration/    # integration tests
pytest tests/property/       # property-based tests (Hypothesis)
pytest --hypothesis-profile=ci   # 100 examples per property
black app/ tests/ && isort app/ tests/
flake8 app/ tests/ && mypy app/
```

- **Hypothesis profiles:** `dev` (20 examples, the local default), `ci` (100) and `thorough` (1000).
- **Pinned core:** the simulation engine runs the reference implementation from [apgi-implementation](https://github.com/apgiframework/apgi-implementation) (`apgi` 1.2.0), pinned by commit. This repository tests that its adapter reproduces the reference pipeline exactly.
- **Identifiers:** `identifiers.yaml` is the single source of truth for citation, DOI and license metadata. `python scripts/generate_identifiers.py` regenerates the identifiers block below, `CITATION.cff` and `.zenodo.json`, and CI fails if they drift.

## Documentation

- [`docs/DEPLOYMENT.md`](docs/DEPLOYMENT.md): deployment guide
- [`docs/REST-API.md`](docs/REST-API.md): REST API reference
- [`docs/CONFIGURATION.md`](docs/CONFIGURATION.md): configuration reference
- [`docs/COMPLIANCE.md`](docs/COMPLIANCE.md): security and compliance posture
- [`docs/THEORY.md`](docs/THEORY.md): the APGI model this service is versioned against

## APGI SSOT v1.2

This service is versioned against APGI framework v1.2 and the APGI Single Source of Truth (SSOT, 9 December 2026). [`docs/THEORY.md`](docs/THEORY.md) is a summary, not an authority. Where it disagrees with the SSOT, the registry or the [OSF registration](https://osf.io/yk29g), they govern.

- **Core.** `/v1/sessions` runs the canonical core through apgi-implementation at the declared operating point OP-V12 (SSOT §9.3). Conformance of the core itself is tested in apgi-implementation and apgi-lean, not here.
- **Adapter.** This repository tests that its adapter reproduces the reference pipeline exactly.
- **Parameters.** `custom_config` overrides core parameters only. Extensions are not available. Other keys are listed under `ignored_config_keys` and have no effect.
- **Outputs.** S, θ and the precisions are withheld by the identifiability (K7) gate.
- **Not checked here.** Experimental background tasks can call a separate `apgi_system` package if one is installed. Its conformance has not been checked in this repository.
- **Limits.** No confirmatory data have been collected. A proof, a passing test or a coverage figure is not empirical evidence for APGI.

## License

Code: MIT, see [LICENSE](LICENSE). Documentation: CC BY 4.0.

## Citation

Cite the APGI corpus through the concept DOI listed below. This software has no DOI of its own. Machine-readable metadata is in [`CITATION.cff`](CITATION.cff).

<!-- IDENTIFIERS:START — generated by scripts/generate_identifiers.py, do not hand-edit -->
### Identifiers

- **Researcher (ORCID):** [Dimitry Pesochin](https://orcid.org/0009-0005-0328-2896) `0009-0005-0328-2896`
- **OSF preregistration:** [t5hcq](https://osf.io/t5hcq) &middot; instrument: [yk29g](https://osf.io/yk29g)
- **OSF registration DOI:** [10.17605/OSF.IO/YK29G](https://doi.org/10.17605/OSF.IO/YK29G)
- **APGI framework version:** `1.2`
- **Zenodo concept DOI:** [10.5281/zenodo.21632263](https://doi.org/10.5281/zenodo.21632263)
- **Version DOI:** _none — this software is not archived on Zenodo_
- **Web:** [https://apgiframework.com](https://apgiframework.com) &middot; API: [https://api.apgiframework.com](https://api.apgiframework.com) (v1)
- **Licences:** code `MIT` &middot; docs `CC-BY-4.0` &middot; reference dataset `restricted`
- **Release state:** `pre-registered`

| Repository | Role | Zenodo |
|---|---|---|
| [`apgi-api`](https://github.com/apgiframework/apgi-api) | apgi-core service | citable |
| [`apgi-battery`](https://github.com/apgiframework/apgi-battery) | jsPsych behavioural tasks | citable |
| [`apgi-analysis`](https://github.com/apgiframework/apgi-analysis) | PyMC pipeline; K7a structural, K7c recovery | citable |

<!-- IDENTIFIERS:END -->
