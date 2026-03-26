# LMS Platform — Task Tracker

> Quick reference for all tasks across 6 weeks. Check off as completed.
> Detailed breakdowns in each weekly file.

---

## Week 1 — Foundation & Auth (20 tasks)

| ID | Task | Module | Priority | Status |
|---|---|---|---|---|
| T1.01 | Database setup and connection | infra/database | P0 | [ ] |
| T1.02 | Alembic migration infrastructure | auth, users | P0 | [ ] |
| T1.03 | Redis connection + cache decorators | shared/cache | P0 | [ ] |
| T1.04 | App factory + middleware stack | main.py, middlewares | P0 | [ ] |
| T1.05 | Test infrastructure (conftest, factories, markers) | tests | P0 | [ ] |
| T1.06 | Auth models (User, Role, Permission, RefreshToken) | auth | P0 | [ ] |
| T1.07 | Auth repository | auth | P0 | [ ] |
| T1.08 | Auth service — token management | auth | P0 | [ ] |
| T1.09 | Auth dependencies (get_current_user, require_role) | auth | P0 | [ ] |
| T1.10 | Auth API endpoints (login, refresh, logout, password) | auth | P0 | [ ] |
| T1.11 | Auth exceptions | auth | P1 | [ ] |
| T1.12 | Users models (LearnerProfile, Org, Cohort) | users | P0 | [ ] |
| T1.13 | Users repository | users | P0 | [ ] |
| T1.14 | Users service (CRUD, bulk import, events) | users | P0 | [ ] |
| T1.15 | Users API endpoints | users | P0 | [ ] |
| T1.16 | Organization endpoints | users | P1 | [ ] |
| T1.17 | Cohort endpoints | users | P1 | [ ] |
| T1.18 | Event bus implementation + user events | shared/events | P1 | [ ] |
| T1.19 | Seed script (roles, org, admin, users) | scripts | P1 | [ ] |
| T1.20 | CI pipeline (ruff, mypy, pytest, import-linter) | .github | P1 | [ ] |

---

## Week 2 — Content Platform (15 tasks)

| ID | Task | Module | Priority | Status |
|---|---|---|---|---|
| T2.01 | Catalog models (Course, Module, Lesson, Skill) | catalog | P0 | [ ] |
| T2.02 | Catalog repository (CRUD, search, reorder) | catalog | P0 | [ ] |
| T2.03 | Catalog service (lifecycle, publish, clone, prereqs) | catalog | P0 | [ ] |
| T2.04 | Catalog API endpoints | catalog | P0 | [ ] |
| T2.05 | Skills endpoints | catalog | P1 | [ ] |
| T2.06 | MinIO storage service (upload, presigned, delete) | content_management | P0 | [ ] |
| T2.07 | Content upload API | content_management | P0 | [ ] |
| T2.08 | PDF processor (text extraction) | content_management | P1 | [ ] |
| T2.09 | SCORM import (basic SCORM 1.2) | content_management | P2 | [ ] |
| T2.10 | Enrollment models (Enrollment, Waitlist, Rule) | enrollment | P0 | [ ] |
| T2.11 | Enrollment service (enroll, waitlist, bulk, prereqs) | enrollment | P0 | [ ] |
| T2.12 | Enrollment API endpoints | enrollment | P0 | [ ] |
| T2.13 | Enrollment Celery tasks (waitlist, expiry) | enrollment | P1 | [ ] |
| T2.14 | Extended seed script (courses, skills, enrollments) | scripts | P1 | [ ] |
| T2.15 | Catalog events (CoursePublished, LessonUpdated) | catalog | P1 | [ ] |

---

## Week 3 — Learning Experience (14 tasks)

| ID | Task | Module | Priority | Status |
|---|---|---|---|---|
| T3.01 | Progress models (LessonProgress, Badge, Streak) | progress | P0 | [ ] |
| T3.02 | Progress repository (upsert, bulk, streaks) | progress | P0 | [ ] |
| T3.03 | Progress service (tracking, completion %, badges) | progress | P0 | [ ] |
| T3.04 | Progress API endpoints | progress | P0 | [ ] |
| T3.05 | Progress events (LessonCompleted, CourseCompleted) | progress | P0 | [ ] |
| T3.06 | Assessment models (Assessment, Question, Submission) | assessments | P0 | [ ] |
| T3.07 | Assessment service — creation (CRUD, questions) | assessments | P0 | [ ] |
| T3.08 | Assessment service — submission + auto-grading | assessments | P0 | [ ] |
| T3.09 | Assessment API endpoints | assessments | P0 | [ ] |
| T3.10 | Assessment Celery tasks | assessments | P1 | [ ] |
| T3.11 | In-app notification system + SSE | notifications | P1 | [ ] |
| T3.12 | Notification preferences | notifications | P2 | [ ] |
| T3.13 | Badge seed data + event wiring | scripts, events | P1 | [ ] |
| T3.14 | Seed script with assessments + progress data | scripts | P1 | [ ] |

---

## Week 4 — Labs & Proctoring (11 tasks)

| ID | Task | Module | Priority | Status |
|---|---|---|---|---|
| T4.01 | Lab models (LabTemplate, LabSession, LabEnvironment) | labs | P0 | [ ] |
| T4.02 | Docker sandbox manager (provision, stop, extend, cleanup) | labs | P0 | [ ] |
| T4.03 | Lab service (start, stop, extend, monitoring) | labs | P0 | [ ] |
| T4.04 | Lab API endpoints + SSE events | labs | P0 | [ ] |
| T4.05 | Lab lifecycle Celery tasks (cleanup, health) | labs | P0 | [ ] |
| T4.06 | Lab template seed data | scripts | P1 | [ ] |
| T4.07 | Proctoring models (Config, Session, Violation) | proctoring | P0 | [ ] |
| T4.08 | Proctoring service (sessions, heartbeat, violations, score) | proctoring | P0 | [ ] |
| T4.09 | Proctoring API endpoints | proctoring | P0 | [ ] |
| T4.10 | Assessment ↔ Lab ↔ Proctoring integration | cross-module | P0 | [ ] |
| T4.11 | Proctoring Celery tasks (heartbeat check) | proctoring | P1 | [ ] |

---

## Week 5 — AI & Intelligence (17 tasks)

| ID | Task | Module | Priority | Status |
|---|---|---|---|---|
| T5.01 | LLM client abstraction (multi-provider) | ai/llm | P0 | [ ] |
| T5.02 | LLM router (cost/latency/capability routing) | ai/llm | P0 | [ ] |
| T5.03 | Cost tracking (per user, per agent, quotas) | ai/llm | P1 | [ ] |
| T5.04 | Prompt caching (Redis) | ai/llm | P2 | [ ] |
| T5.05 | Document chunker (semantic, recursive) | ai/rag | P0 | [ ] |
| T5.06 | Embedding service (OpenAI, local fallback) | ai/rag | P0 | [ ] |
| T5.07 | Qdrant indexer (course indexing pipeline) | ai/rag | P0 | [ ] |
| T5.08 | Hybrid retriever (dense search + filtering) | ai/rag | P0 | [ ] |
| T5.09 | Query transformer (HyDE, multi-query) | ai/rag | P2 | [ ] |
| T5.10 | RAG pipeline orchestrator | ai/rag | P0 | [ ] |
| T5.11 | Tutor agent (Socratic LangGraph flow) | ai/agents/tutor | P0 | [ ] |
| T5.12 | Tutor chat API (SSE streaming) | ai | P0 | [ ] |
| T5.13 | Content generator agent (lesson + quiz) | ai/agents/content_generator | P0 | [ ] |
| T5.14 | Evaluator agent (code + essay AI grading) | ai/agents/evaluator | P0 | [ ] |
| T5.15 | Learning path recommendation agent | ai/agents/learning_path | P1 | [ ] |
| T5.16 | RAG auto-indexing on CoursePublished event | ai/tasks, events | P1 | [ ] |
| T5.17 | AI integration testing + seed data | tests/ai, scripts | P1 | [ ] |

---

## Week 6 — Production Readiness (21 tasks)

| ID | Task | Module | Priority | Status |
|---|---|---|---|---|
| T6.01 | Analytics aggregators (completion, engagement, skill) | analytics | P0 | [ ] |
| T6.02 | Analytics API (dashboard, course, learner, skills) | analytics | P0 | [ ] |
| T6.03 | Report export (CSV, PDF) | analytics | P1 | [ ] |
| T6.04 | Attendance tracking (academic) | analytics | P1 | [ ] |
| T6.05 | Analytics Celery tasks (daily aggregation) | analytics | P1 | [ ] |
| T6.06 | Gamification models (XP, Achievement, Leaderboard) | gamification | P0 | [ ] |
| T6.07 | Gamification engine (event consumer, XP awards) | gamification | P0 | [ ] |
| T6.08 | Gamification API (leaderboard, XP, achievements) | gamification | P0 | [ ] |
| T6.09 | Gamification Celery tasks | gamification | P1 | [ ] |
| T6.10 | Achievement + challenge seed data | scripts | P1 | [ ] |
| T6.11 | Billing module (Stripe integration) | billing | P1 | [ ] |
| T6.12 | Coach agent (dropout detection + nudges) | ai/agents/coach | P2 | [ ] |
| T6.13 | Analytics agent (NL → SQL) | ai/agents/analytics_agent | P2 | [ ] |
| T6.14 | Email notifications (SendGrid/SES + templates) | notifications | P1 | [ ] |
| T6.15 | Push notifications (FCM) | notifications | P2 | [ ] |
| T6.16 | Rate limiting middleware | shared/middlewares | P1 | [ ] |
| T6.17 | OpenTelemetry tracing | infra/monitoring | P1 | [ ] |
| T6.18 | Prometheus metrics | infra/monitoring | P1 | [ ] |
| T6.19 | AI evaluation framework + CI gate | ai/evals | P1 | [ ] |
| T6.20 | Skill search endpoint (corporate) | users | P1 | [ ] |
| T6.21 | Final seed script polish | scripts | P1 | [ ] |

---

## Summary

| Week | Total Tasks | P0 | P1 | P2 |
|---|---|---|---|---|
| Week 1 | 20 | 14 | 6 | 0 |
| Week 2 | 15 | 9 | 5 | 1 |
| Week 3 | 14 | 9 | 4 | 1 |
| Week 4 | 11 | 8 | 3 | 0 |
| Week 5 | 17 | 10 | 4 | 3 |
| Week 6 | 21 | 6 | 11 | 4 |
| **Total** | **98** | **56** | **33** | **9** |

---

## Priority Legend

- **P0** — Must complete this week. Blocks demo deliverable.
- **P1** — Should complete this week. Important but demo can work without it.
- **P2** — Nice to have. Can slip to next week if needed.
