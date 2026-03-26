# LMS Platform — Enterprise Learning Management System

A production-grade **Learning Management System** backend built with **FastAPI** using a **Modular Monolith** architecture. Designed for both **academic institutions** (managed classrooms, attendance, admin-driven enrollment) and **corporate organizations** (self-paced upskilling, certification, skill-based developer search).

## Three Pillars

| Pillar | What It Does | Frontend |
|---|---|---|
| **Content** | Static learning material — topics, subjects, progress tracking, time spent analytics | React Web App |
| **Labs** | Sandboxed coding environments — remote Docker containers (Theia IDE) or local execution for pre-installed toolchains | Electron Desktop App (deep-linked from React) |
| **Evaluation** | Proctored assessments with kiosk mode, full intellisense, AI agents blocked, integrity scoring | Electron Desktop App (kiosk mode) |

## Tech Stack

| Layer | Technology |
|---|---|
| Framework | FastAPI (async) + Uvicorn |
| Language | Python 3.12+ |
| Package Manager | [uv](https://docs.astral.sh/uv/) (by Astral) |
| Database | PostgreSQL 16 + pgvector |
| ORM | SQLAlchemy 2.x (async) + Alembic migrations |
| Cache / Broker | Redis 7 |
| Vector DB | Qdrant (RAG pipeline) |
| Task Queue | Celery (3 queues: default, ai, media) |
| AI Agents | LangGraph + multi-provider LLM router |
| Object Storage | S3 / MinIO |
| Observability | OpenTelemetry + Prometheus + structlog |
| Code Quality | Ruff (lint + format) + mypy (strict) + import-linter |
| Testing | pytest (async) + factory-boy + testcontainers |

---

## Prerequisites

- **Python 3.12+** (3.14 recommended)
- **uv** — `curl -LsSf https://astral.sh/uv/install.sh | sh`
- **Docker & Docker Compose** — for Postgres, Redis, Qdrant, MinIO
- **Make** — for development commands

---

## Quick Start

### 1. Clone and enter the project

```bash
git clone <repo-url>
cd lms-platform
```

### 2. Copy environment config

```bash
cp .env.example .env
# Edit .env with your LLM API keys and any overrides
```

### 3. Start infrastructure services

```bash
make docker-up
```

This starts:
- **PostgreSQL 16** (pgvector) on port `5432`
- **Redis 7** on port `6379`
- **Qdrant** on port `6333`
- **MinIO** (S3-compatible storage) on port `9000` (console: `9001`)
- **Mailhog** (email testing) on port `8025`

### 4. Install dependencies

```bash
make install-dev    # Installs all deps including dev tools
```

### 5. Run database migrations

```bash
make migrate
```

### 6. Seed development data

```bash
make seed
```

### 7. Start the API server

```bash
make dev
```

API is now live at `http://localhost:8000`. OpenAPI docs at `http://localhost:8000/docs`.

### 8. Start background workers (separate terminals)

```bash
make celery-default    # Notifications, enrollment, analytics, gamification
make celery-ai         # RAG indexing, content generation, AI grading
make celery-media      # Video transcoding, PDF processing, SCORM import
```

---

## All Available Commands

```bash
# Development
make dev                  # Run FastAPI dev server with hot reload
make docker-up            # Start all infrastructure containers
make docker-down          # Stop all containers
make docker-logs          # Tail container logs

# Database
make migrate              # Run all Alembic migrations (upgrade)
make migrate-down         # Rollback last migration
make migrate-new          # Create new migration (prompts for message)
make seed                 # Seed database with dev data

# Workers
make celery-default       # Start default queue worker
make celery-ai            # Start AI queue worker
make celery-media         # Start media queue worker
make celery-beat          # Start scheduled task runner
make flower               # Start Celery monitoring UI (port 5555)

# Testing
make test                 # Run all tests
make test-unit            # Run unit tests only
make test-integration     # Run integration tests (needs Docker)
make test-e2e             # Run end-to-end API tests
make test-ai              # Run AI agent evaluation tests
make test-cov             # Run tests with coverage report

# Code Quality
make lint                 # Run Ruff linter
make format               # Auto-format with Ruff
make typecheck            # Run mypy strict type checking
make import-check         # Verify no cross-module imports
make ci                   # Full CI pipeline: lint + typecheck + test + import-check

# AI
make evals                # Run AI agent evaluation suite
make reindex              # Rebuild RAG vector index
```

---

## Project Structure

```
lms-platform/
│
├── pyproject.toml                    # uv/PEP 621 project config, all deps, tool settings
├── Makefile                          # Developer commands (make dev, test, migrate, etc.)
├── docker-compose.yml                # Postgres, Redis, Qdrant, MinIO, Mailhog
├── alembic.ini                       # Database migration config
├── .env.example                      # All environment variables documented
├── .pre-commit-config.yaml           # Git hooks: ruff, mypy, bandit, detect-secrets
├── .python-version                   # Python version pin for uv
├── CLAUDE.md                         # AI assistant conventions for this project
├── Plan.md                           # Architecture design document
│
├── src/                              # ══════ APPLICATION SOURCE CODE ══════
│   ├── main.py                       # FastAPI app factory — assembles routers, middleware, lifespan
│   ├── settings.py                   # Pydantic BaseSettings — typed config loaded from .env
│   ├── dependencies.py               # Global Depends(): DB session, current_user, rate_limiter
│   │
│   ├── modules/                      # ── DOMAIN MODULES (bounded contexts) ──────────────────
│   │   │
│   │   ├── auth/                     # Authentication & Authorization
│   │   │   ├── api.py               #   Routes: /login /refresh /logout /oauth /mfa
│   │   │   ├── schemas.py           #   LoginRequest, TokenResponse, MFAVerify
│   │   │   ├── service.py           #   Token issuance, OTP verification, permission checks
│   │   │   ├── models.py            #   User, Role, Permission, RefreshToken tables
│   │   │   ├── repository.py        #   DB queries — email lookup, role checks
│   │   │   ├── dependencies.py      #   get_current_user, require_role() factories
│   │   │   ├── exceptions.py        #   AuthError, TokenExpiredError, ForbiddenError
│   │   │   └── migrations/          #   Alembic versions scoped to auth tables
│   │   │
│   │   ├── users/                    # User Profiles & Organization Hierarchy
│   │   │   ├── api.py               #   CRUD, bulk import, org tree, cohort management
│   │   │   ├── schemas.py           #   UserProfile, LearnerPreferences, CohortSchema
│   │   │   ├── service.py           #   Profile management, org logic, skill search
│   │   │   ├── models.py            #   LearnerProfile, Organization, Cohort, UserCohort
│   │   │   ├── repository.py        #   Paginated queries, org-tree traversal
│   │   │   └── events.py            #   UserCreated, ProfileUpdated → event bus
│   │   │
│   │   ├── catalog/                  # Course & Content Catalog
│   │   │   ├── api.py               #   Course CRUD, search, publish/draft lifecycle
│   │   │   ├── schemas.py           #   CourseSchema, ModuleSchema, LessonSchema, SkillTag
│   │   │   ├── service.py           #   Versioning, prerequisite graph, ordering
│   │   │   ├── models.py            #   Course, Module, Lesson, LessonContent, Skill, Prerequisite
│   │   │   ├── repository.py        #   Full-text search, eager loading
│   │   │   └── events.py            #   CoursePublished, LessonUpdated
│   │   │
│   │   ├── enrollment/               # Enrollment & Waitlists
│   │   │   ├── api.py               #   Enroll, unenroll, waitlist, bulk-enroll
│   │   │   ├── schemas.py           #   EnrollmentSchema, WaitlistEntry
│   │   │   ├── service.py           #   Seat checks, rule engine, auto-expiry
│   │   │   ├── models.py            #   Enrollment, Waitlist, EnrollmentRule
│   │   │   └── tasks.py             #   Celery: process_waitlist, expire_enrollments
│   │   │
│   │   ├── progress/                 # Learner Progress & xAPI
│   │   │   ├── api.py               #   xAPI ingestion, progress tracking, badges, streaks
│   │   │   ├── schemas.py           #   xAPIStatement, ProgressRecord, BadgeAssertion
│   │   │   ├── service.py           #   Completion calc, streak engine, badge awards
│   │   │   ├── models.py            #   LessonProgress, CourseProgress, Badge, Streak
│   │   │   ├── repository.py        #   Bulk upserts for high-frequency writes
│   │   │   └── events.py            #   LessonCompleted, CourseCompleted, BadgeEarned
│   │   │
│   │   ├── assessments/              # Quizzes, Assignments & Grading
│   │   │   ├── api.py               #   Submit, grade, results, rubric CRUD
│   │   │   ├── schemas.py           #   QuizSchema, QuestionSchema, SubmissionSchema
│   │   │   ├── service.py           #   Auto-grading pipeline, retake policy, anti-cheat
│   │   │   ├── models.py            #   Assessment, Question, Option, Submission, Grade, Rubric
│   │   │   ├── grader.py            #   Rule-based grader + delegates to AI evaluator
│   │   │   └── tasks.py             #   Celery: async_grade_submission, notify_results
│   │   │
│   │   ├── labs/                     # Sandboxed Coding Environments
│   │   │   ├── api.py               #   /start-lab /stop-lab /lab-status /extend-lab
│   │   │   ├── schemas.py           #   LabSessionSchema, LabConfigSchema, SandboxStatus
│   │   │   ├── service.py           #   Orchestrates remote vs local sandbox provisioning
│   │   │   ├── models.py            #   LabTemplate, LabEnvironment, LabSession
│   │   │   ├── repository.py        #   Active/expired session queries
│   │   │   ├── sandbox_manager.py   #   Docker container lifecycle for Theia IDE
│   │   │   ├── events.py            #   LabStarted, LabCompleted, LabExpired
│   │   │   └── tasks.py             #   Celery: cleanup containers, health monitoring
│   │   │
│   │   ├── proctoring/               # Exam Proctoring & Kiosk Mode
│   │   │   ├── api.py               #   /start-session /heartbeat /report-violation
│   │   │   ├── schemas.py           #   ProctoringSession, Violation, HeartbeatPayload
│   │   │   ├── service.py           #   Session management, violation detection, scoring
│   │   │   ├── models.py            #   ProctoringConfig, ProctoringSession, Violation
│   │   │   ├── repository.py        #   Violation queries, config lookup
│   │   │   └── events.py            #   ProctoringStarted, ViolationDetected
│   │   │
│   │   ├── ai/                       # AI Agents, RAG & LLM Orchestration
│   │   │   ├── api.py               #   /chat /generate /evaluate /recommend /ask
│   │   │   ├── schemas.py           #   AI request/response + SSE streaming
│   │   │   ├── tasks.py             #   Celery: generation, batch eval, reindex
│   │   │   ├── events.py            #   ContentGenerated, EvalCompleted
│   │   │   │
│   │   │   ├── agents/              #   ── LangGraph Agent Definitions ──
│   │   │   │   ├── tutor/           #     Socratic tutor — hints, not answers
│   │   │   │   ├── content_generator/#    Lesson & quiz auto-generation
│   │   │   │   ├── evaluator/       #     AI grading (essays, code, open-ended)
│   │   │   │   ├── learning_path/   #     Personalized course recommendations
│   │   │   │   ├── coach/           #     Proactive dropout/struggle detection
│   │   │   │   └── analytics_agent/ #     Natural language → SQL queries
│   │   │   │
│   │   │   ├── rag/                 #   ── RAG Pipeline ──
│   │   │   │                        #     retriever, reranker, chunker, embedder,
│   │   │   │                        #     indexer, query_transformer
│   │   │   │
│   │   │   ├── llm/                 #   ── LLM Client Abstraction ──
│   │   │   │   ├── providers/       #     OpenAI, Anthropic, Azure, Ollama adapters
│   │   │   │   └── (router, cache, cost_tracker)
│   │   │   │
│   │   │   └── evals/               #   ── Agent Evaluation Framework ──
│   │   │       ├── judges/          #     LLM-as-judge scorers
│   │   │       └── datasets/        #     Golden eval datasets (JSONL)
│   │   │
│   │   ├── notifications/            # Multi-Channel Notifications
│   │   │   ├── api.py               #   Preferences, history, mark-read, SSE stream
│   │   │   ├── dispatcher.py        #   Routes to correct channel by user prefs
│   │   │   ├── channels/            #   email.py, push.py, inapp.py, sms.py
│   │   │   ├── templates/           #   Jinja2 email templates
│   │   │   └── tasks.py             #   Celery: send_notification, bulk_send
│   │   │
│   │   ├── analytics/                # Learning Analytics & Reporting
│   │   │   ├── api.py               #   Dashboard data, export, attendance
│   │   │   ├── aggregators/         #   completion_rate, engagement, skill_mastery
│   │   │   ├── reports/             #   Parameterized report generators
│   │   │   └── tasks.py             #   Celery Beat: scheduled aggregation
│   │   │
│   │   ├── content_management/       # Rich Content: Video, SCORM, PDF
│   │   │   ├── api.py               #   Upload, presigned URLs, SCORM import
│   │   │   ├── storage.py           #   S3/MinIO abstraction + CDN URLs
│   │   │   ├── processors/          #   video, pdf, scorm, transcription
│   │   │   └── tasks.py             #   Celery: transcode, extract, index
│   │   │
│   │   ├── billing/                  # Subscriptions, Licenses & Invoicing
│   │   │   ├── api.py               #   Stripe webhook, subscription management
│   │   │   ├── service.py           #   Plan enforcement, seat limits, usage billing
│   │   │   ├── models.py            #   Subscription, Plan, Invoice, License
│   │   │   └── stripe_client.py     #   Stripe API wrapper
│   │   │
│   │   └── gamification/             # XP, Levels, Leaderboards & Achievements
│   │       ├── api.py               #   Leaderboard, XP history, achievements
│   │       ├── engine.py            #   Event consumer — awards XP on domain events
│   │       ├── models.py            #   XPTransaction, Achievement, Leaderboard
│   │       └── tasks.py             #   Celery: refresh leaderboard, expire challenges
│   │
│   ├── shared/                       # ── CROSS-CUTTING CONCERNS ─────────────────────────────
│   │   ├── base_model.py            #   SQLAlchemy base: id (UUID), created_at, updated_at, soft-delete
│   │   ├── base_schema.py           #   Pydantic base: timestamps, pagination, response envelope
│   │   ├── base_repository.py       #   Generic typed CRUD repository (get, list, create, update, delete)
│   │   ├── base_service.py          #   Base service with structured logging
│   │   ├── pagination.py            #   Cursor + offset pagination helpers
│   │   ├── exceptions.py            #   AppException → NotFound, Validation, Forbidden, Conflict
│   │   ├── exception_handlers.py    #   FastAPI handlers → JSON error responses
│   │   ├── enums.py                 #   UserRole, ContentType, AssessmentType, LabTechnology, etc.
│   │   ├── events/                  #   Event bus (in-process dev, Redis Streams prod)
│   │   │   ├── base_event.py        #     BaseEvent: id, timestamp, version, aggregate_id
│   │   │   ├── bus.py               #     EventBus: publish/subscribe singleton
│   │   │   └── handlers.py          #     Handler registry: event type → handler mapping
│   │   ├── middlewares/
│   │   │   ├── logging.py           #     Structured JSON logging + trace_id per request
│   │   │   └── tenant.py            #     Multi-tenant: extracts org_id from JWT
│   │   ├── cache/
│   │   │   ├── redis_client.py      #     Async Redis with connection pooling
│   │   │   └── decorators.py        #     @cached, @cache_invalidate with TTL
│   │   └── utils/                   #     Pure utilities: slugify, crypto, sanitize, etc.
│   │
│   ├── infra/                        # ── INFRASTRUCTURE ADAPTERS (no domain logic) ──────────
│   │   ├── database/
│   │   │   ├── engine.py            #     Async SQLAlchemy engine with pool tuning
│   │   │   ├── session.py           #     AsyncSession factory
│   │   │   └── mixins.py            #     TenantMixin (org_id), SlugMixin
│   │   ├── vector_db/               #     Qdrant client: collections, search, upsert
│   │   ├── queue/
│   │   │   ├── celery_app.py        #     Celery factory with task routing to 3 queues
│   │   │   └── beat_schedule.py     #     Periodic task cron schedule
│   │   ├── search/                  #     OpenSearch client + index mappings
│   │   ├── email/                   #     SES / SMTP sending infrastructure
│   │   ├── monitoring/              #     Prometheus metrics + OTLP tracing exporter
│   │   └── feature_flags/           #     LaunchDarkly / Unleash client
│   │
│   └── workers/                      # ── CELERY WORKER ENTRYPOINTS ──────────────────────────
│       ├── default_worker.py        #     Queue: notifications, enrollment, analytics, gamification
│       ├── ai_worker.py             #     Queue: RAG indexing, content gen, AI grading, evals
│       └── media_worker.py          #     Queue: video transcoding, PDF, SCORM, transcription
│
├── tests/                            # ══════ TEST SUITE ══════
│   ├── conftest.py                  # Shared fixtures: test DB, auth tokens, mock LLM
│   ├── factories/                   # factory-boy model factories
│   ├── unit/                        # Pure logic tests — all I/O mocked
│   ├── integration/                 # Real DB via testcontainers — LLMs mocked
│   ├── e2e/                         # Full API tests via httpx AsyncClient
│   └── ai/                          # Agent eval tests, RAG pipeline tests
│
├── scripts/                          # ══════ UTILITY SCRIPTS ══════
│   ├── seed_db.py                   # Seed demo data: users, courses, progress
│   ├── reindex_rag.py               # Full Qdrant reindex from course content
│   ├── run_evals.py                 # Execute AI eval suite → quality report
│   └── migrate.py                   # Run all module migrations in order
│
├── k8s/                              # ══════ KUBERNETES MANIFESTS ══════
│   ├── api-deployment.yaml          # FastAPI: HPA, resource limits, health probes
│   ├── worker-deployments.yaml      # Per-queue Celery workers
│   └── secrets.yaml                 # ExternalSecrets → AWS Secrets Manager / Vault
│
├── .github/workflows/                # ══════ CI/CD ══════
│   ├── ci.yml                       # ruff → mypy → pytest → coverage → eval regression
│   └── deploy.yml                   # Docker build → ECR → helm upgrade → smoke test
│
└── docs/                             # ══════ DOCUMENTATION ══════
    ├── API.md                       # Complete API documentation (all 14 modules)
    ├── adr/                         # Architecture Decision Records
    └── agents/                      # Per-agent docs: purpose, graphs, eval thresholds
```

---

## Architecture Overview

### Modular Monolith Pattern

Each module in `src/modules/` is a **self-contained bounded context** that owns its:
- **API** — HTTP endpoints (FastAPI router)
- **Schemas** — Request/response validation (Pydantic)
- **Service** — Business logic
- **Models** — Database tables (SQLAlchemy)
- **Repository** — Data access layer
- **Events** — Domain events for inter-module communication
- **Migrations** — Alembic versions scoped to this module's tables

### Module Communication

Modules **never import from each other** directly. This rule is enforced by `import-linter` in CI — any cross-module import fails the build.

Instead, modules communicate through the **event bus**:

```
LessonCompleted event (progress module)
    │
    ├──► gamification engine     → award XP, check badge conditions
    ├──► coach agent             → check dropout risk signals
    ├──► learning path agent     → re-evaluate recommendations
    ├──► analytics aggregator    → update completion rate counters
    └──► notification dispatcher → send "keep it up!" nudge
```

### Dependency Rules

```
src/modules/*  →  CAN import from   →  src/shared/*, src/infra/*
src/modules/*  →  CANNOT import     →  other src/modules/*
src/shared/*   →  CAN import from   →  src/infra/*
src/infra/*    →  NO imports from   →  src/ (pure adapters)
```

### Labs Architecture

The labs module supports two sandbox modes:

**Remote (Docker)** — For cloud-hosted environments:
- Spins up a Docker container with Theia IDE + technology toolchain
- Supported stacks: Java/Spring Boot, .NET, Python, Node.js, Kubernetes (minikube), Docker, React
- Each container has a configurable lifetime (default: 1 hour)
- Auto-cleanup via Celery beat task every 10 minutes
- Accessible via browser URL

**Local** — For pre-provisioned laptops:
- When the organization provides laptops with toolchains pre-installed (e.g., .NET SDK)
- Theia IDE runs locally against the local toolchain
- Launched via deep-link from the React content site
- Backend tracks session, time, and progress identically

### Proctoring Architecture

The proctoring module works with the **Electron desktop app**:

- **Kiosk mode** — Locks the exam to a full-screen window
- **Full intellisense** — Code editor autocomplete remains available
- **AI agents blocked** — No Copilot, ChatGPT, or AI assistants
- **Heartbeat monitoring** — Electron app sends periodic heartbeats
- **Violation detection** — Tab switches, window blur, external apps, screen capture
- **Integrity scoring** — Calculated from violations and session data
- **Cross-platform** — Works on Windows, macOS, and Linux

---

## Environment Variables

All configuration is managed through environment variables. See [.env.example](.env.example) for the complete list.

Key variables:

| Variable | Purpose | Default |
|---|---|---|
| `DATABASE_URL` | PostgreSQL connection string | `postgresql+asyncpg://lms:lms@localhost:5432/lms` |
| `REDIS_URL` | Redis connection | `redis://localhost:6379/0` |
| `SECRET_KEY` | JWT signing key | (must change in production) |
| `OPENAI_API_KEY` | OpenAI API key for AI agents | — |
| `ANTHROPIC_API_KEY` | Anthropic API key | — |
| `LABS_SANDBOX_MODE` | Lab default mode: `remote` or `local` | `remote` |
| `LABS_CONTAINER_LIFETIME_SECONDS` | Docker container TTL | `3600` |
| `S3_ENDPOINT_URL` | MinIO/S3 endpoint | `http://localhost:9000` |
| `QDRANT_HOST` | Vector DB host | `localhost` |

---

## Testing

```bash
# Run all tests
make test

# Run by category
make test-unit          # Fast — no I/O, all mocked
make test-integration   # Needs Docker — real DB, mocked LLMs
make test-e2e           # Full API flow via httpx
make test-ai            # AI agent quality evaluation

# With coverage
make test-cov           # Generates HTML report in htmlcov/
```

Test markers:
- `@pytest.mark.unit` — Pure logic tests
- `@pytest.mark.integration` — Real database via testcontainers
- `@pytest.mark.e2e` — Full HTTP API tests
- `@pytest.mark.ai` — Agent evaluation tests
- `@pytest.mark.slow` — Tests exceeding 10 seconds

---

## Code Quality

```bash
make lint         # Ruff linter (errors, security, async, imports)
make format       # Ruff auto-formatter
make typecheck    # mypy strict mode
make import-check # Verify module boundary integrity
make ci           # All of the above + tests
```

Pre-commit hooks run automatically on `git commit`:
- **Ruff** — lint + format
- **mypy** — type checking
- **Bandit** — security scanning
- **detect-secrets** — prevent secret leaks

---

## Database Migrations

Each module maintains its own Alembic migration history:

```bash
make migrate        # Apply all pending migrations
make migrate-down   # Rollback last migration
make migrate-new    # Generate new migration from model changes
```

---

## Docker Services

| Service | Port | Purpose |
|---|---|---|
| PostgreSQL | 5432 | Primary database (pgvector enabled) |
| Redis | 6379 | Cache, sessions, Celery broker, event bus |
| Qdrant | 6333 | Vector database for RAG pipeline |
| MinIO | 9000 / 9001 | S3-compatible object storage (console on 9001) |
| Mailhog | 1025 / 8025 | Email testing (SMTP on 1025, UI on 8025) |

---

## API Documentation

- **Interactive** — `http://localhost:8000/docs` (Swagger UI, dev mode only)
- **Written** — [docs/API.md](docs/API.md) — Complete documentation for all 14 modules (~100+ endpoints)

---

## Two End-User Contexts

### Academic Mode
- Admin creates and manages course structure, subjects, schedules
- Admin assigns subjects to students via cohorts
- Attendance tracking (mark present/absent/late per session)
- Performance dashboards for instructors and parents
- Mandatory assessments with proctoring

### Corporate Mode
- Employees browse catalog and self-enroll for upskilling
- Complete courses and earn certifications
- Skill mastery tracked per employee
- Managers search for developers by skill set (e.g., "find developers with Spring Boot + SAML + IDP experience")
- Project-based learning assignments (assign specific topics to new team members)
- Organization-wide skill gap analytics

---

## License

Proprietary — All rights reserved.
