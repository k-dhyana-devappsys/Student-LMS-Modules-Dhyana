# LMS Platform — Claude Code Guidelines

## Project Overview
Enterprise Learning Management System built as a **FastAPI modular monolith**.
Three core pillars: **Content** (static learning), **Labs** (sandboxed coding environments), **Evaluation** (proctored assessments).

## Tech Stack
- **Runtime**: Python 3.12+ / FastAPI / Uvicorn
- **Build**: uv (package manager, venv, lockfile)
- **Database**: PostgreSQL 16 + pgvector (async via SQLAlchemy 2.x + asyncpg)
- **Cache/Broker**: Redis (sessions, rate limits, Celery, event bus)
- **Vector DB**: Qdrant (RAG pipeline)
- **Task Queue**: Celery (3 queues: default, ai, media)
- **AI**: LangGraph agents, multi-provider LLM router (OpenAI/Anthropic/Azure/Ollama)
- **Storage**: S3/MinIO
- **Observability**: OpenTelemetry + Prometheus + structlog

## Commands
```bash
uv sync                    # Install all dependencies
uv sync --all-groups       # Install with dev dependencies
make dev                   # Run FastAPI dev server (port 8000)
make test                  # Run all tests
make test-unit             # Run unit tests only
make test-cov              # Run tests with coverage
make lint                  # Ruff linter
make format                # Ruff format + fix
make typecheck             # mypy strict mode
make ci                    # Full CI: lint → typecheck → test → import-check
make migrate               # Run all Alembic migrations
make seed                  # Seed dev data
make docker-up             # Start Postgres, Redis, Qdrant, MinIO, Mailhog
make docker-down           # Stop all containers
make celery-default        # Start default queue worker
make celery-ai             # Start AI queue worker
make celery-media          # Start media queue worker
make evals                 # Run AI agent eval suite
```

## Architecture Rules

### Modular Monolith Boundaries
- Each module in `src/modules/` is a **self-contained bounded context**
- Modules own their: models, repository, service, API, schemas, events, migrations
- **NEVER import across modules** — use the event bus (`src/shared/events/bus.py`) instead
- Modules CAN import from `src/shared/` and `src/infra/`
- `src/infra/` must NOT import from `src/modules/` or `src/shared/` (pure adapters)
- Enforced by `import-linter` in CI — cross-module imports fail the build

### Module Structure (every module follows this)
```
src/modules/<name>/
├── api.py           # FastAPI APIRouter — HTTP endpoints only
├── schemas.py       # Pydantic request/response models
├── service.py       # Business logic — inherits BaseService
├── models.py        # SQLAlchemy models — inherits BaseModel
├── repository.py    # DB access — inherits BaseRepository
├── events.py        # Domain events — inherits BaseEvent
├── tasks.py         # Celery async tasks (if needed)
├── exceptions.py    # Module-specific exceptions (if needed)
└── migrations/      # Alembic versions scoped to this module
```

### Code Patterns
- **Async-first**: All DB, HTTP, and LLM calls use `async/await`
- **Repository pattern**: Services NEVER touch SQLAlchemy directly
- **Dependency injection**: All I/O injected via FastAPI `Depends()`
- **CQRS-lite**: Separate read/write paths where read volume is high
- **Event-driven**: AI agents triggered by domain events, not HTTP calls
- **Multi-tenant**: `org_id` on all tenant-scoped tables + row-level security

### Naming Conventions
- Files: `snake_case.py`
- Classes: `PascalCase`
- Functions/methods: `snake_case`
- Constants: `UPPER_SNAKE_CASE`
- API routes: `kebab-case` (e.g., `/api/v1/start-lab`)
- Database tables: `snake_case` plural (e.g., `lab_sessions`)
- Events: `PascalCase` past tense (e.g., `LessonCompleted`, `LabStarted`)

### API Conventions
- All routes under `/api/v1/` prefix
- Response envelope: `{"success": bool, "data": T, "message": str}`
- Pagination: cursor-based for feeds, offset-based for admin tables
- Auth: JWT Bearer token in Authorization header
- Errors: `AppException` hierarchy → JSON error responses

### Database
- Use `BaseModel` from `src/shared/base_model.py` (provides id, timestamps, soft-delete)
- Use `TenantMixin` from `src/infra/database/mixins.py` for multi-tenant tables
- Per-module Alembic migrations
- All queries go through Repository classes

### Testing
- `tests/unit/` — Mock all I/O, test business logic
- `tests/integration/` — Real DB via testcontainers, mocked LLMs
- `tests/e2e/` — Full API via httpx AsyncClient
- `tests/ai/` — Agent eval tests, RAG pipeline tests
- Markers: `@pytest.mark.unit`, `@pytest.mark.integration`, `@pytest.mark.e2e`, `@pytest.mark.ai`

### AI Module
- 6 LangGraph agents in `src/modules/ai/agents/`
- RAG pipeline in `src/modules/ai/rag/`
- Multi-provider LLM router in `src/modules/ai/llm/`
- Eval framework in `src/modules/ai/evals/` — CI blocks deploy if quality regresses

## Key Modules
| Module | Purpose |
|---|---|
| `auth` | JWT auth, OAuth, MFA, RBAC |
| `users` | Profiles, org hierarchy, cohorts |
| `catalog` | Courses, modules, lessons, skills, prerequisites |
| `enrollment` | Enroll/waitlist/bulk, seat management |
| `progress` | xAPI, completion tracking, badges, streaks |
| `assessments` | Quizzes, assignments, auto/AI grading |
| `labs` | Remote Docker sandbox (Theia IDE) + local execution |
| `proctoring` | Kiosk mode, violation detection, exam integrity |
| `ai` | LangGraph agents, RAG, LLM router, evals |
| `notifications` | Email, push, in-app, SMS multi-channel |
| `analytics` | Dashboards, aggregations, reports, export |
| `content_management` | Video/PDF/SCORM upload, transcoding, transcription |
| `billing` | Stripe subscriptions, licenses, usage tracking |
| `gamification` | XP, achievements, leaderboards, challenges |

## Two End-User Contexts
1. **Academic**: Fixed subjects, admin manages assignments/attendance, student performance tracking
2. **Corporate**: Self-paced upskilling, certification, skill-based developer search/assignment
