 # Enterprise LMS — FastAPI Modular Monolith Architecture

> **Stack:** FastAPI · PostgreSQL + pgvector · Redis · Qdrant · Celery · LangGraph · OpenTelemetry  
> **Pattern:** Modular Monolith → each module is a self-contained bounded context  
> **AI:** 6 LangGraph agents · RAG pipeline · Multi-provider LLM router · Eval framework

---

##  Key Principles

| Principle | Implementation |
|---|---|
| Domain isolation | Each module owns its models, repo, service, API, migrations |
| No cross-module imports | Modules communicate only via the internal **event bus** |
| Dependency injection | All I/O (DB, cache, LLM) injected via FastAPI `Depends()` |
| Async-first | All DB, HTTP, and LLM calls are `async/await` |
| Repository pattern | Services never touch SQLAlchemy directly |
| CQRS-lite | Separate read/write paths where read volume is high |
| Event-driven agents | AI agents triggered by domain events, not HTTP calls |
| Eval gates | CI blocks deploy if agent quality regresses |

---

##  Full Folder Structure

```
lms-platform/
│
├── pyproject.toml                  # Poetry/PDM — all deps pinned
├── alembic.ini                     # Points to per-module migration folders
├── Makefile                        # make dev / test / migrate / celery / evals
├── docker-compose.yml              # Postgres, Redis, Qdrant, MinIO, Mailhog, Flower
├── .env.example                    # All required env vars documented
├── .pre-commit-config.yaml         # ruff, mypy, bandit, detect-secrets
│
├── src/
│   ├── main.py                     # FastAPI app factory — registers routers, middleware, lifespan
│   ├── settings.py                 # Pydantic BaseSettings — typed config from .env
│   ├── dependencies.py             # Global Depends(): DB session, current_user, rate_limiter
│   │
│   ├── modules/                    # ── DOMAIN MODULES ──────────────────────────────────────
│   │   │
│   │   ├── auth/                   # 🔐 Authentication & Authorization
│   │   │   ├── api.py              # /login /refresh /logout /oauth/callback /mfa/verify
│   │   │   ├── schemas.py          # LoginRequest, TokenResponse, MFAVerify
│   │   │   ├── service.py          # Issue tokens, verify OTP, check permissions
│   │   │   ├── models.py           # User, Role, Permission, RefreshToken
│   │   │   ├── repository.py       # DB access — no raw SQL in services
│   │   │   ├── dependencies.py     # get_current_user, require_role() factories
│   │   │   ├── exceptions.py       # AuthError, ForbiddenError, TokenExpiredError
│   │   │   └── migrations/         # Alembic versions scoped to auth tables
│   │   │
│   │   ├── users/                  # 👤 User Profiles & Org Hierarchy
│   │   │   ├── api.py              # CRUD + bulk import + org tree management
│   │   │   ├── schemas.py          # UserProfile, LearnerPreferences, CohortSchema
│   │   │   ├── service.py          # Profile management, org logic, learner onboarding
│   │   │   ├── models.py           # User, LearnerProfile, Organization, Cohort, UserCohort
│   │   │   ├── repository.py       # Paginated queries, org-tree traversal
│   │   │   ├── events.py           # UserCreated, ProfileUpdated → published to event bus
│   │   │   └── migrations/
│   │   │
│   │   ├── catalog/                # 📚 Course & Content Catalog
│   │   │   ├── api.py              # CRUD + search + publish/draft lifecycle
│   │   │   ├── schemas.py          # CourseSchema, ModuleSchema, LessonSchema, SkillTag
│   │   │   ├── service.py          # Course lifecycle, versioning, prerequisite graph validation
│   │   │   ├── models.py           # Course, Module, Lesson, LessonContent, Skill, Prerequisite
│   │   │   ├── repository.py       # Full-text search bridge (OpenSearch)
│   │   │   ├── events.py           # CoursePublished, LessonUpdated
│   │   │   └── migrations/
│   │   │
│   │   ├── enrollment/             # 📋 Enrollment & Waitlists
│   │   │   ├── api.py              # enroll, unenroll, waitlist, bulk-enroll
│   │   │   ├── schemas.py          # EnrollmentSchema, WaitlistEntry
│   │   │   ├── service.py          # Seat checks, rule engine, auto-expiry logic
│   │   │   ├── models.py           # Enrollment, Waitlist, EnrollmentRule
│   │   │   ├── tasks.py            # Celery: process_waitlist, expire_enrollments
│   │   │   └── migrations/
│   │   │
│   │   ├── progress/               # 📈 Learner Progress & xAPI
│   │   │   ├── api.py              # xAPI endpoint, progress GET/POST, badge claims
│   │   │   ├── schemas.py          # xAPIStatement, ProgressRecord, BadgeAssertion
│   │   │   ├── service.py          # Completion % calc, streak engine, badge award logic
│   │   │   ├── models.py           # LessonProgress, CourseProgress, Badge, UserBadge, Streak
│   │   │   ├── repository.py       # Bulk upserts optimized for high-frequency writes
│   │   │   ├── events.py           # LessonCompleted, CourseCompleted, BadgeEarned
│   │   │   └── migrations/
│   │   │
│   │   ├── assessments/            # 📝 Quizzes, Assignments & Grading
│   │   │   ├── api.py              # submit, grade, results, rubric CRUD
│   │   │   ├── schemas.py          # QuizSchema, QuestionSchema, SubmissionSchema, GradeSchema
│   │   │   ├── service.py          # Auto-grading pipeline, retake policy, anti-cheat
│   │   │   ├── models.py           # Assessment, Question, Option, Submission, Grade, Rubric
│   │   │   ├── grader.py           # Rule-based grader + delegates to AI evaluator agent
│   │   │   ├── tasks.py            # Celery: async_grade_submission, notify_results
│   │   │   └── migrations/
│   │   │
│   │   ├── ai/                     # 🤖 AI Agents, RAG & LLM Orchestration
│   │   │   │
│   │   │   ├── agents/             # ── LangGraph Agents ─────────────────────────────────
│   │   │   │   ├── base.py         # BaseAgent: graph scaffold, state typing, retry, telemetry
│   │   │   │   │
│   │   │   │   ├── tutor/          # 🎓 Socratic Tutor Agent
│   │   │   │   │   ├── graph.py    # understand_question → retrieve_context → craft_hint → validate
│   │   │   │   │   ├── state.py    # TypedDict: conversation, retrieved_chunks, hints_given
│   │   │   │   │   ├── tools.py    # rag_search, get_lesson_context, check_learner_level
│   │   │   │   │   └── prompts.py  # Socratic chain-of-thought Jinja2 templates
│   │   │   │   │
│   │   │   │   ├── content_generator/  # ✍️ Lesson & Quiz Generator Agent
│   │   │   │   │   ├── graph.py    # outline → draft → critique → revise → approve
│   │   │   │   │   ├── nodes.py    # draft_lesson, generate_quiz_questions, summarize_module
│   │   │   │   │   ├── tools.py    # web_search, read_pdf, image_gen for enrichment
│   │   │   │   │   └── validators.py  # LLM-judge: quality, accuracy, reading level checks
│   │   │   │   │
│   │   │   │   ├── evaluator/      # 🧑‍⚖️ AI Grading Agent (essays, code, open-ended)
│   │   │   │   │   ├── graph.py    # parse_submission → rubric_align → score → explain
│   │   │   │   │   ├── rubric_engine.py  # Maps rubric criteria → LLM scoring prompts
│   │   │   │   │   ├── feedback_gen.py   # Generates personalized, actionable feedback
│   │   │   │   │   └── tools.py    # code_executor (sandboxed), plagiarism_check, similarity_score
│   │   │   │   │
│   │   │   │   ├── learning_path/  # 🗺️ Personalized Learning Path Agent
│   │   │   │   │   ├── graph.py    # profile_analysis → gap_detect → path_gen → validate
│   │   │   │   │   ├── recommender.py  # Hybrid CF + content-based + LLM reasoning
│   │   │   │   │   └── tools.py    # get_skill_gap, fetch_catalog, get_peer_paths
│   │   │   │   │
│   │   │   │   ├── coach/          # 💬 Proactive Learning Coach Agent
│   │   │   │   │   ├── graph.py    # detect_struggle → empathy_response → action_plan → nudge
│   │   │   │   │   ├── signals.py  # Dropout risk, inactivity, score trend analysis
│   │   │   │   │   └── nudge_engine.py  # Channel selection (push/email/in-app), tz-aware timing
│   │   │   │   │
│   │   │   │   └── analytics_agent/  # 📊 NL → SQL Analytics Agent
│   │   │   │       ├── graph.py    # parse_nl → generate_sql → execute → visualize → explain
│   │   │   │       └── sql_gen.py  # Schema-aware SQL gen with read-only safety guardrails
│   │   │   │
│   │   │   ├── rag/                # ── Retrieval-Augmented Generation Pipeline ──────────
│   │   │   │   ├── pipeline.py     # Main orchestrator: retrieve → rerank → inject → generate
│   │   │   │   ├── retriever.py    # Hybrid search: dense (Qdrant) + sparse (BM25) + RRF fusion
│   │   │   │   ├── reranker.py     # Cross-encoder reranking (Cohere/BGE) — filters top-k
│   │   │   │   ├── chunker.py      # Semantic chunking: sliding window, recursive, semantic
│   │   │   │   ├── embedder.py     # Embedding adapters: OpenAI, Cohere, sentence-transformers
│   │   │   │   ├── indexer.py      # Ingestion pipeline: parse → chunk → embed → upsert Qdrant
│   │   │   │   └── query_transformer.py  # HyDE, query expansion, multi-query generation
│   │   │   │
│   │   │   ├── llm/                # ── LLM Client Abstraction ───────────────────────────
│   │   │   │   ├── client.py       # Unified async LLM client — streaming + structured output
│   │   │   │   ├── router.py       # Cost / latency / capability-based provider routing
│   │   │   │   ├── cost_tracker.py # Per-user, per-agent token cost tracking + quota enforcement
│   │   │   │   ├── cache.py        # Semantic prompt caching via Redis — reduces repeat costs
│   │   │   │   └── providers/
│   │   │   │       ├── openai.py   # OpenAI async adapter — retries, token tracking, cost calc
│   │   │   │       ├── anthropic.py  # Anthropic Claude — extended thinking support
│   │   │   │       ├── azure.py    # Azure OpenAI endpoint adapter
│   │   │   │       └── ollama.py   # Local model fallback via Ollama REST
│   │   │   │
│   │   │   ├── evals/              # ── Agent Evaluation Framework ───────────────────────
│   │   │   │   ├── framework.py    # Runner: dataset → agent → judge → score → report
│   │   │   │   ├── metrics.py      # RAGAS, BLEU, ROUGE + custom LMS-specific metrics
│   │   │   │   ├── regression_runner.py  # CI suite — blocks deploy on quality degradation
│   │   │   │   ├── judges/         # LLM-as-judge: correctness, relevance, toxicity, coherence
│   │   │   │   └── datasets/       # Golden JSONL eval sets per agent
│   │   │   │
│   │   │   ├── api.py              # AI HTTP routes: /chat /generate /evaluate /recommend /ask
│   │   │   ├── schemas.py          # AI request/response schemas + SSE streaming support
│   │   │   ├── tasks.py            # Celery: run_content_generation, batch_eval, reindex_course
│   │   │   └── events.py           # ContentGenerated, EvalCompleted, PathRecommended
│   │   │
│   │   ├── notifications/          # 🔔 Multi-Channel Notification System
│   │   │   ├── api.py              # Preferences, history, mark-read
│   │   │   ├── dispatcher.py       # Routes to correct channel based on user prefs
│   │   │   ├── channels/
│   │   │   │   ├── email.py        # HTML/text via SendGrid or SES
│   │   │   │   ├── push.py         # Firebase FCM for mobile push
│   │   │   │   ├── inapp.py        # In-app store + SSE streaming to connected clients
│   │   │   │   └── sms.py          # Twilio SMS adapter
│   │   │   ├── templates/          # Jinja2 HTML email templates per notification type
│   │   │   └── tasks.py            # Celery: send_notification, bulk_send, retry_failed
│   │   │
│   │   ├── analytics/              # 📊 Learning Analytics & Reporting
│   │   │   ├── api.py              # Dashboard data, CSV/PDF export, real-time SSE stats
│   │   │   ├── aggregators/
│   │   │   │   ├── completion_rate.py  # Course/module completion rollups
│   │   │   │   ├── engagement.py   # Time-on-platform, video %, forum participation
│   │   │   │   └── skill_mastery.py   # Per-skill mastery across assessments
│   │   │   ├── reports/            # Parameterized report generators: instructor/admin/learner
│   │   │   └── tasks.py            # Celery Beat: scheduled aggregation, export generation
│   │   │
│   │   ├── content_management/     # 🎬 Rich Content: Video, SCORM, H5P, PDF
│   │   │   ├── api.py              # Upload, presigned URLs, SCORM package import
│   │   │   ├── storage.py          # S3/MinIO abstraction + CDN URL generation
│   │   │   ├── processors/
│   │   │   │   ├── video.py        # FFmpeg HLS transcoding via Celery (multi-quality)
│   │   │   │   ├── pdf.py          # Text extraction + thumbnail → fed to RAG indexer
│   │   │   │   ├── scorm.py        # SCORM 1.2/2004 validator and runtime bridge
│   │   │   │   └── transcription.py  # Whisper auto-transcription + caption generation
│   │   │   └── tasks.py            # Celery: process_upload, transcode_video, index_document
│   │   │
│   │   ├── billing/                # 💳 Subscriptions, Licenses & Invoicing
│   │   │   ├── api.py              # Stripe webhook handler, subscription mgmt, invoice download
│   │   │   ├── service.py          # Plan enforcement, seat limits, usage-based billing calc
│   │   │   ├── models.py           # Subscription, Plan, Invoice, UsageRecord, License
│   │   │   ├── stripe_client.py    # Stripe API: customers, subscriptions, payment intents
│   │   │   └── migrations/
│   │   │
│   │   └── gamification/           # 🏆 XP, Levels, Leaderboards & Achievements
│   │       ├── api.py              # Leaderboard, XP history, achievement details
│   │       ├── engine.py           # Event consumer: awards XP/badges on domain events
│   │       ├── models.py           # XPTransaction, Achievement, Leaderboard, Challenge
│   │       └── tasks.py            # Celery: refresh_leaderboard, expire_challenges
│   │
│   ├── shared/                     # ── CROSS-CUTTING CONCERNS ───────────────────────────
│   │   ├── base_model.py           # SQLAlchemy base: id, created_at, updated_at, soft-delete
│   │   ├── base_schema.py          # Pydantic base: timestamps, pagination, response envelopes
│   │   ├── base_repository.py      # Generic typed CRUD repository
│   │   ├── base_service.py         # Base service with logging + audit trail hooks
│   │   ├── pagination.py           # Cursor + offset pagination helpers
│   │   ├── exceptions.py           # AppException → NotFound, Validation, Forbidden, Conflict
│   │   ├── exception_handlers.py   # FastAPI handlers → JSON error responses
│   │   ├── enums.py                # Shared enums: Status, Role, ContentType, NotificationType
│   │   ├── events/
│   │   │   ├── bus.py              # EventBus: publish/subscribe — in-process dev, Redis Streams prod
│   │   │   ├── base_event.py       # BaseEvent: id, timestamp, version, aggregate_id
│   │   │   └── handlers.py         # Handler registry: event type → coroutine mapping
│   │   ├── middlewares/
│   │   │   ├── logging.py          # Structured JSON logging per request + trace_id injection
│   │   │   ├── tracing.py          # OpenTelemetry trace propagation
│   │   │   ├── rate_limit.py       # Redis sliding window rate limiter — per-user & per-IP
│   │   │   └── tenant.py           # Multi-tenant: extracts org_id from JWT → request state
│   │   ├── cache/
│   │   │   ├── redis_client.py     # Async Redis with connection pooling
│   │   │   └── decorators.py       # @cached, @cache_invalidate with TTL support
│   │   └── utils/                  # Pure utils: slugify, time, crypto, text, html_sanitize
│   │
│   ├── infra/                      # ── INFRASTRUCTURE ADAPTERS ──────────────────────────
│   │   ├── database/
│   │   │   ├── engine.py           # Async engine factory — pool tuning, retry logic
│   │   │   ├── session.py          # AsyncSession factory — read replica routing
│   │   │   └── mixins.py           # SoftDeleteMixin, TimestampMixin, TenantMixin
│   │   ├── vector_db/
│   │   │   └── qdrant_client.py    # Collection management, upsert, hybrid search, filter
│   │   ├── queue/
│   │   │   ├── celery_app.py       # Celery factory — task routing, priority queues
│   │   │   └── beat_schedule.py    # Celery Beat cron definitions
│   │   ├── search/
│   │   │   ├── client.py           # OpenSearch async client wrapper
│   │   │   └── indexers.py         # Course/content index mapping + bulk indexing
│   │   ├── email/                  # SES / SMTP sending infrastructure
│   │   ├── monitoring/
│   │   │   ├── metrics.py          # Custom Prometheus: agent_latency, rag_retrieval_ms, llm_cost
│   │   │   └── tracing.py          # OTLP exporter → Grafana Tempo / Jaeger
│   │   └── feature_flags/          # LaunchDarkly / Unleash client — per-org flag evaluation
│   │
│   └── workers/                    # ── CELERY WORKER ENTRYPOINTS ────────────────────────
│       ├── ai_worker.py            # AI queue: content_generation, eval, rag_indexing
│       ├── default_worker.py       # Default: notifications, enrollment, billing
│       └── media_worker.py         # Media: video transcoding, PDF processing, thumbnails
│
├── tests/
│   ├── conftest.py                 # Fixtures: test DB, auth tokens, mock LLM client
│   ├── factories/                  # factory_boy model factories for all entities
│   ├── unit/                       # Per-module unit tests — mock all I/O
│   ├── integration/                # Real DB via testcontainers — mock LLMs
│   ├── e2e/                        # Full API tests via httpx AsyncClient
│   └── ai/                         # Agent eval tests, RAG pipeline tests, LLM fixtures
│
├── scripts/
│   ├── seed_db.py                  # Dev seeder: demo courses, users, progress data
│   ├── reindex_rag.py              # Full Qdrant reindex from course content
│   ├── run_evals.py                # Execute full eval suite → writes report
│   └── migrate.py                  # Run all module migrations in dependency order
│
├── k8s/
│   ├── api-deployment.yaml         # FastAPI: HPA, resource limits, health probes
│   ├── worker-deployments.yaml     # Per-queue Celery workers (ai / default / media)
│   └── secrets.yaml                # ExternalSecrets → AWS Secrets Manager / Vault
│
├── .github/workflows/
│   ├── ci.yml                      # ruff → mypy → pytest → coverage gate → eval regression
│   └── deploy.yml                  # Docker build → ECR push → helm upgrade → smoke test
│
└── docs/
    ├── adr/                        # Architecture Decision Records
    └── agents/                     # Per-agent docs: purpose, graph diagrams, eval thresholds
```

---

##  AI Module Deep-Dive

### Agent Overview

| Agent | Trigger | LangGraph Flow | Key Tools |
|---|---|---|---|
| **Tutor** | User question in chat | `understand → retrieve → hint → validate` | `rag_search`, `get_lesson_context` |
| **Content Generator** | Instructor creates outline | `outline → draft → critique → revise → approve` | `web_search`, `read_pdf`, `image_gen` |
| **Evaluator** | Assignment submitted | `parse → rubric_align → score → explain` | `code_executor`, `plagiarism_check` |
| **Learning Path** | Enrollment / profile update | `profile_analysis → gap_detect → path_gen` | `get_skill_gap`, `fetch_catalog` |
| **Coach** | Scheduled or event-triggered | `detect_struggle → empathy → action_plan → nudge` | `engagement_signals`, `nudge_engine` |
| **Analytics** | Instructor NL query | `parse_nl → gen_sql → execute → visualize` | `schema_lookup`, `safe_query_exec` |

### RAG Pipeline

```
User Query
    │
    ▼
Query Transformer ──► HyDE / Multi-query / Expansion
    │
    ▼
Hybrid Retriever
    ├── Dense search  (Qdrant, cosine similarity)
    └── Sparse search (BM25 via Elasticsearch)
         │
         ▼
     RRF Fusion (Reciprocal Rank Fusion)
         │
         ▼
Cross-Encoder Reranker (Cohere / BGE)
         │
         ▼
   Context Injected → LLM Generation
```

### LLM Router Logic

```
Request
  │
  ├── capability check  →  does task need vision / code exec / long context?
  ├── cost threshold    →  cheap model if confidence is high
  ├── latency SLA       →  streaming routes to fastest available
  └── fallback chain    →  OpenAI → Anthropic → Azure → Ollama (local)
```

---

## Event Flow Example

```
LessonCompleted event (progress module)
    │
    ├──► Gamification engine     → award XP, check badge conditions
    ├──► Coach agent             → check dropout risk signals
    ├──► Learning Path agent     → re-evaluate next recommended content
    ├──► Analytics aggregator    → update completion rate counters
    └──► Notification dispatcher → send "keep it up!" nudge if streak
```

---

##  Eval Gate in CI

```yaml
# .github/workflows/ci.yml (excerpt)
- name: Run AI Eval Regression
  run: python scripts/run_evals.py --threshold 0.85
  # Fails the pipeline if any agent scores below threshold
  # Compares against baseline stored in evals/datasets/baselines/
```

---

##  Local Dev Quick Start

```bash
# 1. Start all infra services
docker-compose up -d

# 2. Install deps
poetry install

# 3. Run all migrations
make migrate

# 4. Seed dev data
make seed

# 5. Start API
make dev

# 6. Start workers (separate terminals)
make celery-default
make celery-ai
make celery-media

# 7. Run eval suite
make evals
```

---

##  Module Dependency Rules

```
modules/*  →  can import from  →  shared/*, infra/*
modules/*  →  CANNOT import from  →  other modules/*   (use events instead)
shared/*   →  can import from  →  infra/*
infra/*    →  no imports from src/  (pure adapters)
```

> This boundary is enforced by `import-linter` in CI. Any cross-module import fails the build.

---

##  Database Strategy

| Concern | Solution |
|---|---|
| Primary DB | PostgreSQL (async via SQLAlchemy 2.x) |
| Vector embeddings | pgvector extension on same Postgres instance |
| Dedicated vector search | Qdrant (for RAG at scale) |
| Full-text search | OpenSearch (course catalog) |
| Cache / broker | Redis (sessions, rate limits, Celery, event bus) |
| File storage | S3 / MinIO (videos, PDFs, SCORM packages) |
| Per-module migrations | Alembic — each module has its own `migrations/` folder |
| Multi-tenancy | `org_id` column on all tenant-scoped tables + row-level security |

---
