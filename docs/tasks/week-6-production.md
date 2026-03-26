# Week 6 — Production Readiness

> **Goal**: Full platform with analytics, gamification, billing, remaining AI agents, and production hardening.
> **Demo**: Admin dashboard with metrics → learner leaderboard → Stripe billing → monitoring → ready for deployment.

---

## Day 1-2: Analytics Module

### T6.01 — Analytics aggregators
- **Module**: `src/modules/analytics/aggregators/`
- **Priority**: P0
- [ ] `CompletionRateAggregator`:
  - Per-course completion rate (completed / enrolled)
  - Per-module drop-off rates (where do learners stop?)
  - Per-cohort completion comparison
  - Time-period trends (daily/weekly/monthly)
- [ ] `EngagementAggregator`:
  - Daily/weekly/monthly active learners
  - Average session duration
  - Time-on-platform per user
  - Content interaction rates (video watch %, PDF open rate)
- [ ] `SkillMasteryAggregator`:
  - Per-skill mastery distribution across org
  - Skill gap analysis per team/cohort
  - Org-wide skill heatmap data
- [ ] All aggregators: cache results in Redis with TTL, scheduled refresh via Celery
- **Test**: Unit — aggregation logic with sample data; Integration — verify queries

### T6.02 — Analytics API endpoints
- **Module**: `src/modules/analytics/api.py`
- **Priority**: P0
- [ ] `GET /api/v1/analytics/dashboard?period=30d` — admin overview:
  - Total/active learners, courses published, avg completion, avg score, total hours
  - Daily active learner trend
  - Top courses by enrollment
  - At-risk learner count
- [ ] `GET /api/v1/analytics/courses/{course_id}?period=30d` — course analytics:
  - Enrollment trend, completion rate, module drop-off, score distribution
  - Avg time per lesson, feedback scores
- [ ] `GET /api/v1/analytics/learners/{user_id}` — learner analytics:
  - Courses in progress, completion history, skill radar
  - Time trend, assessment scores, streaks
- [ ] `GET /api/v1/analytics/skills?org_id=` — skill analytics (corporate):
  - Org-wide skill distribution, gaps, mastery heatmap
- [ ] Register router
- **Test**: e2e — with seeded data, verify dashboard returns meaningful aggregations

### T6.03 — Report export
- **Module**: `src/modules/analytics/`
- **Priority**: P1
- [ ] `POST /api/v1/analytics/export` — request report (async):
  - Types: learner_progress, course_completion, assessment_results, skill_matrix, attendance
  - Formats: CSV, PDF (via reportlab or weasyprint)
  - Filters: date range, org, course, cohort
  - Returns task_id
- [ ] `GET /api/v1/analytics/export/{task_id}` — download when ready
- [ ] Celery task: generate report → store in MinIO → return presigned URL
- **Test**: e2e — request CSV export → poll → download → verify content

### T6.04 — Attendance tracking (academic use-case)
- **Module**: `src/modules/analytics/api.py`
- **Priority**: P1
- [ ] `GET /api/v1/analytics/attendance?course_id=&date=` — view attendance
- [ ] `POST /api/v1/analytics/attendance` — record attendance:
  - course_id, date, records: [{user_id, status: present/absent/late/excused}]
- [ ] Attendance summary per learner per course (present %, absent days)
- **Test**: e2e — record attendance for a class → query → verify percentages

### T6.05 — Analytics Celery tasks
- **Module**: `src/modules/analytics/tasks.py`
- **Priority**: P1
- [ ] `aggregate_completion_rates` — daily at 3 AM
- [ ] `aggregate_engagement` — daily at 3:30 AM
- [ ] `aggregate_skill_mastery` — daily at 4 AM
- [ ] `generate_periodic_report` — weekly summary for org admins
- [ ] Add all to Celery Beat schedule
- **Test**: Unit — verify tasks call aggregators

---

## Day 2-3: Gamification Module

### T6.06 — Gamification models and migrations
- **Module**: `src/modules/gamification/`
- **Priority**: P0
- [ ] Implement `XPTransaction` model: user_id, amount, source_type (lesson_complete/quiz_pass/streak_bonus/badge_earned/challenge), source_id, description, created_at
- [ ] Implement `Achievement` model: name, slug, description, icon_url, xp_reward, criteria_type, criteria_config (JSON), is_active
- [ ] Implement `UserAchievement` model: user_id, achievement_id, earned_at, progress (JSON: {current, target})
- [ ] Implement `Leaderboard` model (materialized/cached): user_id, org_id, scope (org/course/cohort), scope_id, period (weekly/monthly/all_time), xp_total, rank, updated_at
- [ ] Implement `Challenge` model: title, description, criteria (JSON), xp_reward, start_date, end_date, org_id, is_active
- [ ] Generate migration
- **Test**: Integration — create XP transaction → verify leaderboard entry

### T6.07 — Gamification engine
- **Module**: `src/modules/gamification/engine.py`
- **Priority**: P0
- [ ] `GamificationEngine` — event consumer:
  - LessonCompleted → +10 XP
  - CourseCompleted → +100 XP
  - Quiz passed (>= passing_score) → +25 XP
  - Quiz score > 90% → +50 bonus XP
  - Daily streak maintained → +5 XP per day
  - Badge earned → XP from badge.xp_reward
- [ ] `check_achievements(user_id)`:
  - Evaluate all unearned achievements against user state
  - Award matched achievements
  - Create XP transactions for achievement rewards
- [ ] `update_leaderboard(user_id)`:
  - Recalculate user's total XP for each scope
  - Update rank
- [ ] Register event handlers in event bus
- **Test**: Unit — XP calculation per event type; verify achievement criteria matching

### T6.08 — Gamification API endpoints
- **Module**: `src/modules/gamification/api.py`
- **Priority**: P0
- [ ] `GET /api/v1/gamification/leaderboard?scope=org&period=weekly&limit=50`
- [ ] `GET /api/v1/gamification/xp/me?period=30d` — XP history with daily breakdown
- [ ] `GET /api/v1/gamification/xp/balance` — current XP + level
- [ ] `GET /api/v1/gamification/achievements` — all achievements with progress
- [ ] `GET /api/v1/gamification/achievements/me` — earned achievements
- [ ] `GET /api/v1/gamification/challenges` — active challenges
- [ ] `GET /api/v1/gamification/challenges/{id}` — challenge details + my progress
- [ ] Register router
- **Test**: e2e — complete lesson → verify XP awarded → check leaderboard position

### T6.09 — Gamification Celery tasks
- **Module**: `src/modules/gamification/tasks.py`
- **Priority**: P1
- [ ] `refresh_leaderboard` — hourly rebuild of all leaderboard rankings
- [ ] `expire_challenges` — daily, deactivate ended challenges
- [ ] `process_achievement_batch` — batch check unearned achievements for active users
- **Test**: Unit — verify task logic

### T6.10 — Achievement and challenge seed data
- **Module**: `scripts/seed_db.py`
- **Priority**: P1
- [ ] Seed achievements:
  - First Step (complete 1 lesson), Quick Learner (complete 5 lessons in a day)
  - Quiz Master (pass 10 quizzes), Perfect Score (100% on any quiz)
  - Consistent (7-day streak), Dedicated (30-day streak)
  - Course Graduate (complete 1 course), Scholar (complete 5 courses)
  - Lab Rat (complete 5 labs), Code Warrior (pass 10 coding assessments)
- [ ] Seed one active challenge: "Complete 3 lessons this week"
- [ ] Seed sample XP transactions for existing learners

---

## Day 3-4: Billing + Remaining AI Agents

### T6.11 — Billing module implementation
- **Module**: `src/modules/billing/`
- **Priority**: P1
- [ ] Implement Stripe client wrapper (`stripe_client.py`):
  - `create_customer(org_id, email)`
  - `create_subscription(customer_id, plan_id)`
  - `cancel_subscription(subscription_id)`
  - `construct_webhook_event(payload, signature)` — verify Stripe webhook
  - `list_invoices(customer_id)`
- [ ] Billing service:
  - `create_subscription(org_id, plan_id)` — create Stripe customer + sub
  - `handle_webhook(event_type, data)` — process invoice.paid, payment_failed, sub updated/deleted
  - `check_license(org_id)` — verify active subscription + seat count
  - `get_usage(org_id)` — learner count, storage, AI tokens, lab hours
- [ ] API endpoints:
  - `GET /api/v1/billing/plans` — list plans
  - `GET /api/v1/billing/subscriptions/current` — current org subscription
  - `POST /api/v1/billing/subscriptions` — create/update
  - `POST /api/v1/billing/subscriptions/cancel`
  - `POST /api/v1/billing/webhooks/stripe` — Stripe webhook
  - `GET /api/v1/billing/invoices`
  - `GET /api/v1/billing/usage?period=current`
- **Test**: Unit — mock Stripe client, test webhook handling logic

### T6.12 — Coach agent (proactive learning coach)
- **Module**: `src/modules/ai/agents/coach/`
- **Priority**: P2
- [ ] Signal detection:
  - Dropout risk: no activity for 3+ days when enrolled
  - Score decline: last 3 assessments trending down
  - Stuck: same lesson accessed 5+ times without completion
- [ ] LangGraph flow:
  - `detect_struggle` → analyze signals
  - `empathy_response` → generate empathetic message
  - `action_plan` → suggest specific next steps
  - `nudge` → send via notification (in-app + email)
- [ ] Celery Beat: run coach check daily for all active learners
- **Test**: Unit — signal detection logic with mock data

### T6.13 — Analytics agent (NL → SQL)
- **Module**: `src/modules/ai/agents/analytics_agent/`
- **Priority**: P2
- [ ] LangGraph flow:
  - `parse_nl_question` → understand intent
  - `generate_sql` → schema-aware SQL generation (READ-ONLY queries)
  - `execute_sql` → run against read replica with timeout + row limit
  - `format_response` → human-readable answer
- [ ] SQL safety: whitelist SELECT only, timeout 10s, max 1000 rows
- [ ] `POST /api/v1/ai/analytics/query` — NL question → answer
- **Test**: Unit — mock DB, verify SQL generation; verify safety guards block DELETE/UPDATE

---

## Day 4-5: Notifications (Full), Monitoring, Hardening

### T6.14 — Email notifications
- **Module**: `src/modules/notifications/channels/email.py`
- **Priority**: P1
- [ ] SendGrid or SES adapter
- [ ] Jinja2 HTML email templates:
  - Welcome/invitation email
  - Password reset
  - Course enrollment confirmation
  - Assessment graded notification
  - Weekly progress digest
- [ ] Celery task: `send_email_notification`
- **Test**: Integration — send email via Mailhog, verify received

### T6.15 — Push notifications
- **Module**: `src/modules/notifications/channels/push.py`
- **Priority**: P2
- [ ] Firebase FCM adapter
- [ ] Device token registration endpoint: `POST /api/v1/notifications/devices`
- [ ] Celery task: `send_push_notification`
- **Test**: Unit — mock FCM, verify payload format

### T6.16 — Rate limiting middleware
- **Module**: `src/shared/middlewares/rate_limit.py`
- **Priority**: P1
- [ ] Redis sliding window rate limiter
- [ ] Per-user rate limits (from JWT user_id)
- [ ] Per-IP rate limits (for unauthenticated endpoints)
- [ ] Configurable limits per route pattern:
  - `/auth/login` → 5/min per IP
  - `/ai/*` → 30/min per user
  - `/labs/sessions/start` → 5/hour per user
  - General → 100/min per user
- [ ] Return `429 Too Many Requests` with Retry-After header
- **Test**: Integration — exceed limit → verify 429

### T6.17 — OpenTelemetry tracing
- **Module**: `src/infra/monitoring/`
- **Priority**: P1
- [ ] OTLP exporter setup (Jaeger / Tempo)
- [ ] Auto-instrument FastAPI, SQLAlchemy, httpx, Celery
- [ ] Custom spans for: LLM calls (provider, model, tokens), RAG retrieval, Docker operations
- [ ] Trace propagation through event bus and Celery tasks
- **Test**: Start server with tracing → make request → verify spans in Jaeger

### T6.18 — Prometheus metrics
- **Module**: `src/infra/monitoring/metrics.py`
- **Priority**: P1
- [ ] Custom counters/histograms:
  - `lms_http_requests_total` (method, path, status)
  - `lms_llm_request_duration_seconds` (provider, model)
  - `lms_llm_token_cost_total` (provider, agent)
  - `lms_rag_retrieval_duration_seconds`
  - `lms_lab_container_count` (status)
  - `lms_active_proctoring_sessions`
- [ ] `GET /metrics` endpoint for Prometheus scraping
- **Test**: Make requests → verify metrics values increment

### T6.19 — AI evaluation framework
- **Module**: `src/modules/ai/evals/`
- **Priority**: P1
- [ ] Eval runner (`framework.py`):
  - Load golden dataset (JSONL) per agent
  - Run agent on each test case
  - Score with LLM-as-judge
  - Calculate aggregate metrics
  - Output report (pass/fail per agent)
- [ ] Metrics (`metrics.py`):
  - Groundedness: is answer supported by retrieved context?
  - Relevance: does answer address the question?
  - Correctness: is the factual content accurate?
  - Helpfulness: would a learner find this useful?
- [ ] Golden datasets for tutor, evaluator, content generator (10 test cases each)
- [ ] `scripts/run_evals.py` — run full suite with threshold (default 0.85)
- [ ] CI integration: eval regression blocks deploy
- **Test**: Run eval suite on seeded data → verify report generated

### T6.20 — Skill search endpoint (corporate use-case)
- **Module**: `src/modules/users/api.py`
- **Priority**: P1
- [ ] `GET /api/v1/users/search-by-skills?skills=spring-boot,saml&min_mastery=0.7`
- [ ] Query: join users → skill mastery → filter by skill + min level
- [ ] Return users ranked by combined mastery score
- **Test**: e2e — seed users with skills → search → verify ranked results

### T6.21 — Final seed script polish
- **Module**: `scripts/seed_db.py`
- **Priority**: P1
- [ ] Full realistic seed data for demo:
  - 3 organizations
  - 5 instructors, 100 learners across cohorts
  - 10 courses with full content hierarchy
  - Enrollment, progress, and assessment data
  - XP transactions and leaderboard data
  - Lab templates and sample sessions
  - Billing plans
  - Achievements and badges
- **Test**: Full seed → hit every dashboard endpoint → verify non-empty responses

---

## Week 6 Definition of Done

- [ ] Admin dashboard returns real metrics (learners, completion rates, at-risk count)
- [ ] Course analytics show enrollment trends, drop-off, score distributions
- [ ] Skill analytics show org-wide mastery heatmap
- [ ] Report export works (CSV at minimum)
- [ ] Attendance tracking works for academic use-case
- [ ] XP awards automatically on lesson/course/quiz completion events
- [ ] Leaderboard shows rankings by org/course, weekly/monthly/all-time
- [ ] Achievements earned automatically based on criteria
- [ ] Stripe billing: create subscription, handle webhook, check license
- [ ] Email notifications sent (verifiable via Mailhog)
- [ ] Rate limiting active on auth and AI endpoints
- [ ] OpenTelemetry traces visible in Jaeger
- [ ] Prometheus metrics exposed
- [ ] AI eval suite runs and reports agent quality scores
- [ ] Skill search returns matching developers ranked by mastery
- [ ] Full seed script creates demo-ready data
- [ ] All 14 module routers registered and functional
- [ ] CI pipeline: lint + typecheck + unit + integration + e2e + eval regression
- [ ] Module boundaries enforced (import-linter passes)
- [ ] API documentation complete and accurate
- [ ] README setup instructions verified on clean clone
