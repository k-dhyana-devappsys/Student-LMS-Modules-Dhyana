# LMS Platform — 6-Week Implementation Plan

> Each week delivers a **working vertical slice** — something you can demo, test end-to-end, and build on.
> Tasks are in `docs/tasks/week-N-*.md` with checkboxes for tracking.

---

## Timeline Overview

| Week | Sprint Name | Deliverable | Demo |
|---|---|---|---|
| **1** | Foundation & Auth | Running API with auth, user management, org/cohort structure | Admin logs in, creates org, invites users, assigns roles |
| **2** | Content Platform | Course authoring + enrollment working end-to-end | Instructor creates course with lessons, learner enrolls |
| **3** | Learning Experience | Progress tracking + basic assessments + notifications | Learner completes lessons, takes quiz, sees score and progress |
| **4** | Labs & Proctoring | Sandbox coding environments + proctored exam flow | Learner launches Theia lab in Docker, takes proctored coding exam |
| **5** | AI & Intelligence | Tutor chat, AI grading, content generation, RAG pipeline | Learner asks AI tutor, instructor auto-generates quiz, code gets AI-graded |
| **6** | Production Readiness | Analytics, gamification, billing, monitoring, hardening | Admin sees dashboards, learner sees XP/leaderboard, Stripe billing works |

---

## Week 1 — Foundation & Auth

**Goal**: A running API server where admins can manage organizations, users, and roles. JWT auth works end-to-end.

**What gets delivered**:
- FastAPI server running with health check
- PostgreSQL connected with migrations working
- Redis connected for cache/sessions
- Complete auth flow: register, login, refresh, logout, password reset
- RBAC: super_admin, org_admin, instructor, learner
- User CRUD with profiles
- Organization and cohort management
- Bulk user import (CSV)
- Structured logging + request tracing
- Test infrastructure (conftest, factories, first tests)

**Demo scenario**: Admin logs in → creates organization → creates cohorts → bulk-imports 50 users from CSV → users can log in with their credentials.

**Task sheet**: [docs/tasks/week-1-foundation.md](tasks/week-1-foundation.md)

---

## Week 2 — Content Platform

**Goal**: Instructors can create full courses (modules, lessons, content). Learners can browse the catalog and enroll. Files upload to MinIO.

**What gets delivered**:
- Course CRUD with publish/draft lifecycle
- Module and lesson hierarchy with ordering
- Skill tags and prerequisite graph
- Full-text course search
- File upload to MinIO (video, PDF, documents)
- Presigned URLs for large file uploads
- SCORM package import (basic)
- Enrollment with seat limits and waitlists
- Bulk enrollment for admins
- Self-enrollment for learners

**Demo scenario**: Instructor creates "Spring Boot Microservices" course → adds 3 modules with 5 lessons each → uploads PDF and video content → publishes course → learner searches catalog → enrolls → sees course structure.

**Task sheet**: [docs/tasks/week-2-content.md](tasks/week-2-content.md)

---

## Week 3 — Learning Experience

**Goal**: Learners can consume content, track progress, take quizzes, see scores. Instructors can create assessments and view results. Basic in-app notifications.

**What gets delivered**:
- Lesson progress tracking (started, in-progress, completed)
- Time-spent tracking per lesson
- Course completion percentage calculation
- Learning streaks
- Quiz/assessment creation (MCQ, true/false, short answer, multi-select)
- Auto-grading for objective questions
- Submission flow with retake policy
- Score and feedback display
- Badge system (earn badges on milestones)
- In-app notification system (SSE real-time)
- Notification preferences

**Demo scenario**: Learner opens enrolled course → reads Lesson 1 (progress tracked) → completes 3 lessons (streak started) → takes Module 1 quiz → gets instant score 85% → earns "First Quiz" badge → instructor sees class results → learner gets "Well done!" notification.

**Task sheet**: [docs/tasks/week-3-learning.md](tasks/week-3-learning.md)

---

## Week 4 — Labs & Proctoring

**Goal**: Coding labs work — learners launch sandboxed Theia IDE environments. Proctored exams run in kiosk mode via Electron app integration.

**What gets delivered**:
- Lab template management (per technology)
- Docker container provisioning (Theia IDE)
- Remote sandbox: spin up, access, extend, stop
- Local sandbox: deep-link protocol for Electron
- Container lifecycle management (TTL, cleanup)
- Lab session tracking (time, status, resources)
- Proctoring configuration per assessment
- Proctoring session management
- Heartbeat monitoring
- Violation detection and recording
- Integrity score calculation
- Kiosk mode config (AI blocked, intellisense allowed)
- Coding assessment type with test case validation
- Assessment ↔ Lab ↔ Proctoring integration

**Demo scenario**: Instructor creates Spring Boot lab template → learner clicks "Start Lab" → Docker container with Theia + Java spins up in 30s → learner writes code in browser IDE → later: learner takes proctored coding exam → Electron app enters kiosk mode → heartbeats flow → learner submits → container auto-stops after 1 hour.

**Task sheet**: [docs/tasks/week-4-labs.md](tasks/week-4-labs.md)

---

## Week 5 — AI & Intelligence

**Goal**: AI agents are functional — tutor answers questions using RAG, content gets auto-generated, code/essays get AI-graded, personalized learning paths recommended.

**What gets delivered**:
- LLM client abstraction (multi-provider: OpenAI, Anthropic, Azure, Ollama)
- LLM router (cost/latency/capability-based routing)
- Token cost tracking per user and per agent
- RAG pipeline: chunker → embedder → Qdrant indexer
- RAG retriever: hybrid search (dense + sparse) + reranker
- Tutor agent: Socratic question-answering with course context
- Content generator agent: lesson and quiz auto-generation
- Evaluator agent: AI grading for essays and code submissions
- Learning path agent: personalized recommendations based on skill gaps
- Prompt caching (Redis) to reduce LLM costs
- Streaming responses (SSE) for chat
- Integration: AI grading plugged into assessment submission pipeline

**Demo scenario**: Course content gets indexed into Qdrant → learner asks tutor "How do microservices communicate?" → tutor gives hint using RAG from course content → instructor clicks "Generate quiz" for Module 2 → 10 questions auto-generated with answers → learner submits essay → AI evaluator grades it with rubric feedback → learner gets personalized path recommendation.

**Task sheet**: [docs/tasks/week-5-ai.md](tasks/week-5-ai.md)

---

## Week 6 — Production Readiness

**Goal**: Full platform with analytics dashboards, gamification, billing, remaining AI agents, observability, and production hardening.

**What gets delivered**:
- Analytics dashboards (admin, instructor, learner)
- Report generation and export (CSV, PDF)
- Skill analytics for corporate use-case
- Attendance tracking for academic use-case
- Gamification engine (XP awards on events)
- Leaderboards (org, course, cohort — weekly/monthly/all-time)
- Achievements and challenges
- Billing: Stripe subscription management
- License/seat management
- Coach agent: dropout detection + nudges
- Analytics agent: natural language → SQL
- Email notifications (SendGrid/SES)
- Push notifications (FCM)
- Rate limiting middleware
- OpenTelemetry tracing + Prometheus metrics
- Feature flags
- AI eval framework + CI regression gate
- API documentation finalized
- Load testing baseline

**Demo scenario**: Admin opens dashboard → sees 2500 learners, 72% completion rate, at-risk learners flagged → downloads skill matrix PDF → learner sees XP: 4500, rank #3 on leaderboard → manager searches "spring-boot + SAML experts" → finds 5 developers → billing admin sees current plan usage → Stripe subscription active.

**Task sheet**: [docs/tasks/week-6-production.md](tasks/week-6-production.md)

---

## Cross-Week Ongoing

These run throughout all 6 weeks, not assigned to a specific sprint:

| Activity | Frequency |
|---|---|
| Write unit tests for every service method | Every task |
| Write integration tests for every API endpoint | Every task |
| Update API documentation as endpoints are built | Every task |
| Code review (all PRs reviewed before merge) | Every PR |
| Migration scripts for every model change | Every model change |
| Ruff lint + mypy passes before merge | Every commit (pre-commit hooks) |
| Module boundary check (import-linter) | Every CI run |

---

## Team Allocation Suggestion

| Role | Week 1 | Week 2 | Week 3 | Week 4 | Week 5 | Week 6 |
|---|---|---|---|---|---|---|
| **Dev 1** (Backend Lead) | Auth + DB setup | Catalog service | Assessment engine | Proctoring module | LLM router + RAG | Analytics + monitoring |
| **Dev 2** (Backend) | Users + Orgs | Enrollment + search | Progress tracking | Labs + Docker sandbox | AI agents (tutor, evaluator) | Gamification + billing |
| **Dev 3** (Backend) | Middleware + tests | Content upload + S3 | Notifications | Lab cleanup + lifecycle | Content generator agent | Coach + analytics agent |
| **Dev 4** (Full-stack) | Test infra + CI | Seed scripts + e2e | Badge system + e2e | Electron integration | Streaming SSE + e2e | Eval framework + load test |

---

## Risk Mitigation

| Risk | Mitigation |
|---|---|
| Docker sandbox provisioning is slow | Pre-warm container pools; cache base images locally |
| LLM costs spiral during development | Use Ollama local models for dev; cost tracking from day 1 |
| AI agent quality is unpredictable | Eval framework in Week 5; golden datasets; CI regression gate |
| SCORM compatibility issues | Start with SCORM 1.2 only; 2004 as stretch goal |
| Module boundaries violated under deadline pressure | import-linter blocks merge; no exceptions |
| Proctoring Electron integration complexity | Define deep-link protocol in Week 1; stub Electron responses in Week 4 |
