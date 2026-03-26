# Week 1 — Foundation & Auth

> **Goal**: Running API server with complete auth, user management, org/cohort structure.
> **Demo**: Admin logs in → creates org → imports users → assigns roles → users can log in.

---

## Day 1-2: Infrastructure & Database

### T1.01 — Database setup and connection
- **Module**: `src/infra/database/`
- **Priority**: P0 (blocker)
- [ ] Configure async SQLAlchemy engine with connection pooling in `engine.py`
- [ ] Set up AsyncSession factory in `session.py`
- [ ] Add `get_db` dependency in `src/dependencies.py`
- [ ] Verify connection to Dockerized PostgreSQL
- [ ] Write health check endpoint `GET /api/v1/health` returning DB status
- **Test**: Integration test — connect to testcontainer Postgres, run a raw query

### T1.02 — Alembic migration infrastructure
- **Module**: `src/modules/auth/migrations/`, `src/modules/users/migrations/`
- **Priority**: P0
- [ ] Initialize Alembic with async driver config
- [ ] Configure multi-module migration setup (auth, users get their own `migrations/` folder)
- [ ] Write `scripts/migrate.py` wrapper for upgrade/downgrade
- [ ] Verify `make migrate` works end-to-end
- **Test**: Run migrate up + down + up — no errors

### T1.03 — Redis connection
- **Module**: `src/shared/cache/`
- **Priority**: P0
- [ ] Implement async Redis client with connection pooling in `redis_client.py`
- [ ] Add `get_redis` dependency
- [ ] Verify connection to Dockerized Redis
- [ ] Implement `@cached` and `@cache_invalidate` decorators
- **Test**: Unit test for cache decorator, integration test for Redis connection

### T1.04 — App factory and middleware stack
- **Module**: `src/main.py`, `src/shared/middlewares/`
- **Priority**: P0
- [ ] Implement `create_app()` factory with lifespan (startup/shutdown)
- [ ] Wire up CORS middleware from settings
- [ ] Implement `StructuredLoggingMiddleware` (trace_id per request, JSON output)
- [ ] Implement `TenantMiddleware` (extract org_id from JWT into request state)
- [ ] Register exception handlers (AppException → JSON responses)
- [ ] Verify `make dev` starts the server cleanly
- **Test**: e2e test — hit `/api/v1/health`, verify response + trace_id header

### T1.05 — Test infrastructure
- **Module**: `tests/`
- **Priority**: P0
- [ ] Set up `conftest.py` with async DB session fixtures (testcontainers)
- [ ] Set up httpx `AsyncClient` fixture for API testing
- [ ] Create auth token factory (`make_auth_token(user_id, role)`)
- [ ] Set up factory-boy base factory for SQLAlchemy models
- [ ] Verify `make test` runs and passes with at least the health check test
- [ ] Configure pytest markers: unit, integration, e2e, slow

---

## Day 2-3: Auth Module

### T1.06 — Auth models and migrations
- **Module**: `src/modules/auth/`
- **Priority**: P0
- [ ] Implement `User` model: id, email, hashed_password, first_name, last_name, role, org_id, is_active, mfa_secret, mfa_enabled
- [ ] Implement `Role` model: id, name, description, permissions (JSON)
- [ ] Implement `Permission` model: id, name, resource, action
- [ ] Implement `RefreshToken` model: id, user_id, token_hash, expires_at, is_revoked
- [ ] Generate Alembic migration, verify it applies cleanly
- **Test**: Integration — create user row, read it back

### T1.07 — Auth repository
- **Module**: `src/modules/auth/repository.py`
- **Priority**: P0
- [ ] `get_user_by_email(email)` — lookup for login
- [ ] `get_user_by_id(user_id)` — lookup for token validation
- [ ] `create_user(user_data)` — insert new user
- [ ] `store_refresh_token(user_id, token_hash, expires_at)`
- [ ] `revoke_refresh_token(token_hash)`
- [ ] `get_refresh_token(token_hash)` — validate refresh
- **Test**: Integration — each method with real DB

### T1.08 — Auth service — token management
- **Module**: `src/modules/auth/service.py`
- **Priority**: P0
- [ ] `authenticate(email, password)` → verify password hash, return tokens
- [ ] `create_access_token(user)` → JWT with user_id, role, org_id, exp
- [ ] `create_refresh_token(user)` → opaque token stored in DB
- [ ] `refresh_tokens(refresh_token)` → validate, rotate, return new pair
- [ ] `revoke_token(refresh_token)` → mark as revoked
- [ ] Password hashing with passlib bcrypt
- **Test**: Unit — mock repository, test token creation/validation/rotation logic

### T1.09 — Auth dependencies
- **Module**: `src/modules/auth/dependencies.py`
- **Priority**: P0
- [ ] `get_current_user(token)` → decode JWT, fetch user, return
- [ ] `require_role(*roles)` → factory that returns dependency checking role
- [ ] Handle expired token, invalid token, disabled user
- **Test**: Unit — mock JWT decode, test role checking

### T1.10 — Auth API endpoints
- **Module**: `src/modules/auth/api.py`
- **Priority**: P0
- [ ] `POST /api/v1/auth/login` — email + password → tokens
- [ ] `POST /api/v1/auth/refresh` — refresh token → new tokens
- [ ] `POST /api/v1/auth/logout` — revoke refresh token
- [ ] `POST /api/v1/auth/change-password` — current + new password
- [ ] `POST /api/v1/auth/forgot-password` — send reset email (stub email sender)
- [ ] `POST /api/v1/auth/reset-password` — token + new password
- [ ] Register router in `src/main.py`
- **Test**: e2e — full login → refresh → logout flow; invalid credentials; expired token

### T1.11 — Auth exceptions
- **Module**: `src/modules/auth/exceptions.py`
- **Priority**: P1
- [ ] `AuthError` — base auth exception
- [ ] `InvalidCredentialsError` → 401
- [ ] `TokenExpiredError` → 401
- [ ] `InvalidTokenError` → 401
- [ ] `AccountDisabledError` → 403
- [ ] `MFARequiredError` → 422 (with temporary MFA token)
- [ ] Wire into exception handlers

---

## Day 3-4: Users Module

### T1.12 — Users models and migrations
- **Module**: `src/modules/users/`
- **Priority**: P0
- [ ] Implement `LearnerProfile` model: user_id, bio, avatar_url, timezone, preferred_language, notification_prefs (JSON), learner_prefs (JSON)
- [ ] Implement `Organization` model: id, name, slug, parent_org_id (self-referencing), settings (JSON), logo_url
- [ ] Implement `Cohort` model: id, name, description, org_id, instructor_id, start_date, end_date
- [ ] Implement `UserCohort` model: user_id, cohort_id, joined_at
- [ ] Generate migration, verify
- **Test**: Integration — create org → create cohort → add user to cohort

### T1.13 — Users repository
- **Module**: `src/modules/users/repository.py`
- **Priority**: P0
- [ ] `list_users(filters, pagination)` — paginated with search, role, org, cohort filters
- [ ] `get_user_profile(user_id)` — user + learner profile joined
- [ ] `create_user_with_profile(user_data, profile_data)`
- [ ] `update_user(user_id, updates)` — partial update
- [ ] `get_org_tree(org_id)` — recursive CTE for org hierarchy
- [ ] `list_cohorts(org_id)`, `get_cohort_members(cohort_id)`
- [ ] `add_to_cohort(user_id, cohort_id)`, `remove_from_cohort(...)`
- **Test**: Integration — each query with real DB

### T1.14 — Users service
- **Module**: `src/modules/users/service.py`
- **Priority**: P0
- [ ] `list_users(filters)` — delegates to repo, applies tenant scoping
- [ ] `get_profile(user_id)` — returns enriched profile
- [ ] `create_user(data)` — creates auth user + learner profile, publishes UserCreated event
- [ ] `update_user(user_id, data)` — partial update, publishes ProfileUpdated event
- [ ] `deactivate_user(user_id)` — soft delete
- [ ] `bulk_import_users(csv_file, org_id)` — parse CSV, create users, return results
- **Test**: Unit — mock repo, test business logic (duplicate email check, role validation)

### T1.15 — Users API endpoints
- **Module**: `src/modules/users/api.py`
- **Priority**: P0
- [ ] `GET /api/v1/users` — list with filters + pagination (admin/instructor)
- [ ] `GET /api/v1/users/{user_id}` — get profile (self, admin, instructor)
- [ ] `POST /api/v1/users` — create user (admin)
- [ ] `PATCH /api/v1/users/{user_id}` — update (self or admin)
- [ ] `DELETE /api/v1/users/{user_id}` — soft delete (admin)
- [ ] `POST /api/v1/users/bulk-import` — CSV upload (admin)
- [ ] `GET /api/v1/users/bulk-import/{task_id}` — import status
- [ ] Register router in `src/main.py`
- **Test**: e2e — create user → get → update → list with filters → delete

### T1.16 — Organization endpoints
- **Module**: `src/modules/users/api.py`
- **Priority**: P1
- [ ] `GET /api/v1/users/organizations` — list orgs (super_admin)
- [ ] `POST /api/v1/users/organizations` — create org
- [ ] `GET /api/v1/users/organizations/{org_id}` — details
- [ ] `PATCH /api/v1/users/organizations/{org_id}` — update
- [ ] `GET /api/v1/users/organizations/{org_id}/tree` — hierarchy
- **Test**: e2e — create parent org → create child org → verify tree

### T1.17 — Cohort endpoints
- **Module**: `src/modules/users/api.py`
- **Priority**: P1
- [ ] `GET /api/v1/users/cohorts` — list cohorts
- [ ] `POST /api/v1/users/cohorts` — create cohort
- [ ] `GET /api/v1/users/cohorts/{cohort_id}` — details with member count
- [ ] `POST /api/v1/users/cohorts/{cohort_id}/members` — add members
- [ ] `DELETE /api/v1/users/cohorts/{cohort_id}/members/{user_id}` — remove member
- **Test**: e2e — create cohort → add 3 members → remove 1 → verify count

---

## Day 4-5: Events, Shared Enums, Seed Data

### T1.18 — Event bus implementation
- **Module**: `src/shared/events/`
- **Priority**: P1
- [ ] Implement in-process EventBus (pub/sub via asyncio)
- [ ] Register event handlers in `handlers.py` (initially empty, wired in lifespan)
- [ ] Implement `UserCreated` and `ProfileUpdated` events in users module
- [ ] Verify events fire when users are created/updated
- **Test**: Unit — publish event, verify handler called

### T1.19 — Seed script
- **Module**: `scripts/seed_db.py`
- **Priority**: P1
- [ ] Create default roles: super_admin, org_admin, instructor, learner
- [ ] Create demo organization "Acme Corp"
- [ ] Create admin user (admin@lms.local / admin123)
- [ ] Create 5 instructors, 50 learners across 3 cohorts
- [ ] Verify `make seed` runs idempotently (skip if data exists)
- **Test**: Run seed twice — no duplicates, no errors

### T1.20 — CI pipeline
- **Module**: `.github/workflows/ci.yml`
- **Priority**: P1
- [ ] Ruff lint check
- [ ] mypy type check
- [ ] pytest (unit + integration with testcontainers)
- [ ] Coverage gate (minimum 60% for Week 1)
- [ ] import-linter boundary check
- **Test**: Push to branch, verify CI passes green

---

## Week 1 Definition of Done

- [ ] `make docker-up && make migrate && make seed && make dev` works from clean clone
- [ ] Admin can log in with seeded credentials
- [ ] Full auth flow works: login → refresh → change password → logout
- [ ] Admin can CRUD users, create orgs, manage cohorts
- [ ] Bulk CSV import creates users and returns results
- [ ] All endpoints have at least 1 e2e test
- [ ] All services have unit tests
- [ ] CI pipeline passes: lint + typecheck + tests + import boundaries
- [ ] No cross-module imports detected
- [ ] API docs updated for auth + users endpoints
