# Week 4 — Labs & Proctoring

> **Goal**: Sandboxed coding environments work. Proctored exams run with integrity monitoring.
> **Demo**: Learner launches Theia lab in Docker → writes Spring Boot code → takes proctored coding exam in kiosk mode.

---

## Day 1-3: Labs Module

### T4.01 — Lab models and migrations
- **Module**: `src/modules/labs/`
- **Priority**: P0
- [ ] Implement `LabTemplate` model: title, description, technology (java/dotnet/python/nodejs/kubernetes/docker/spring_boot/react), sandbox_mode (remote/local), docker_image, container_resources (JSON: {cpu_limit, memory_limit, disk_limit}), lifetime_seconds, starter_files (JSON array), validation_script, course_id, assessment_id, ports (JSON array), org_id, is_active
- [ ] Implement `LabEnvironment` model: template_id, technology, docker_image, environment_vars (JSON), setup_script, is_default
- [ ] Implement `LabSession` model: user_id, template_id, status (provisioning/running/stopping/stopped/expired/error), sandbox_mode, container_id, access_url, theia_url, deep_link_url, started_at, expires_at, stopped_at, time_spent_seconds, org_id
- [ ] Index on (user_id, status) for active session lookups
- [ ] Index on (expires_at, status) for cleanup queries
- [ ] Generate migration
- **Test**: Integration — create template → create session → verify fields

### T4.02 — Docker sandbox manager
- **Module**: `src/modules/labs/sandbox_manager.py`
- **Priority**: P0
- [ ] `SandboxManager.__init__(docker_host)` — connect to Docker daemon
- [ ] `provision_container(template, session_id)`:
  - Pull image if not cached
  - Create container with resource limits (CPU, memory, disk)
  - Mount starter files as volume
  - Expose Theia port (3000) + additional ports from template
  - Set environment variables (SESSION_ID, USER_ID, TIMEOUT)
  - Start container
  - Wait for Theia to be ready (health check on port 3000)
  - Return container_id + access_url
- [ ] `stop_container(container_id)`:
  - Save workspace state (optional: persist to MinIO)
  - Stop container gracefully (SIGTERM → wait 10s → SIGKILL)
  - Remove container
- [ ] `get_container_status(container_id)` → running/stopped/not_found
- [ ] `extend_container(container_id, extra_seconds)` → update timeout label
- [ ] `cleanup_expired()` — find containers past TTL and stop them
- [ ] `get_resource_usage(container_id)` → CPU %, memory, network
- **Test**: Integration — provision container → verify running → stop → verify removed (requires Docker)

### T4.03 — Lab service
- **Module**: `src/modules/labs/service.py`
- **Priority**: P0
- [ ] `start_lab(user_id, template_id)`:
  - Verify template exists and user has access (enrolled in course)
  - Check no active session for this user already (max 1 concurrent)
  - Create LabSession with status=provisioning
  - For remote mode: call sandbox_manager.provision_container()
  - For local mode: generate deep_link_url with session params
  - Update session with access_url, container_id
  - Emit LabStarted event
  - Return session details
- [ ] `stop_lab(session_id, user_id)`:
  - Verify ownership
  - Calculate time_spent
  - Stop container (if remote)
  - Update session status=stopped
  - Emit LabCompleted event
- [ ] `extend_lab(session_id, extra_seconds)`:
  - Verify session is running
  - Extend in sandbox_manager
  - Update expires_at
- [ ] `get_lab_status(session_id)` — session details + remaining time
- [ ] `get_my_sessions(user_id, filters)` — history
- [ ] `get_all_active_sessions(org_id)` — admin monitoring view
- **Test**: Unit — mock sandbox_manager, test access checks, concurrent session prevention

### T4.04 — Lab API endpoints
- **Module**: `src/modules/labs/api.py`
- **Priority**: P0
- [ ] `POST /api/v1/labs/sessions/start` — start lab (learner)
- [ ] `GET /api/v1/labs/sessions/{session_id}` — status + access URL
- [ ] `POST /api/v1/labs/sessions/{session_id}/extend` — extend time
- [ ] `POST /api/v1/labs/sessions/{session_id}/stop` — stop lab
- [ ] `GET /api/v1/labs/sessions/me?status=&technology=` — my sessions
- [ ] `GET /api/v1/labs/sessions?status=running&org_id=` — admin view
- [ ] `GET /api/v1/labs/sessions/{session_id}/events` — SSE for real-time status
- [ ] Lab template CRUD (instructor/admin):
  - `GET /api/v1/labs/templates`
  - `POST /api/v1/labs/templates`
  - `GET /api/v1/labs/templates/{template_id}`
  - `PATCH /api/v1/labs/templates/{template_id}`
  - `DELETE /api/v1/labs/templates/{template_id}`
- [ ] Register router
- **Test**: e2e — create template → start lab → verify provisioning → get status → extend → stop

### T4.05 — Lab lifecycle Celery tasks
- **Module**: `src/modules/labs/tasks.py`
- **Priority**: P0
- [ ] `cleanup_expired_containers` — runs every 10 min via Celery Beat:
  - Query sessions where expires_at < now() AND status = running
  - Stop each container
  - Update session status = expired
  - Emit LabExpired event
- [ ] `monitor_container_health` — runs every 5 min:
  - For each running session, check container is alive
  - If container is dead, mark session as error
- **Test**: Unit — mock sandbox_manager, verify cleanup logic

### T4.06 — Lab template seed data
- **Module**: `scripts/seed_db.py`
- **Priority**: P1
- [ ] Create lab templates:
  - "Spring Boot Lab" — Java + Spring Boot + Maven + Theia (remote)
  - "Python Data Science" — Python + Jupyter + Theia (remote)
  - ".NET Console App" — .NET SDK + Theia (local mode)
  - "Kubernetes Basics" — minikube + kubectl + Theia (remote)
- [ ] Include starter files for each template
- **Test**: Seed runs, templates visible in API

---

## Day 3-5: Proctoring Module

### T4.07 — Proctoring models and migrations
- **Module**: `src/modules/proctoring/`
- **Priority**: P0
- [ ] Implement `ProctoringConfig` model: assessment_id, mode (none/basic/kiosk/full), kiosk_mode (bool), ai_agent_blocked (bool), full_intellisense (bool), clipboard_blocked (bool), screen_capture_blocked (bool), browser_lockdown (bool), max_violations_before_terminate (int), allowed_urls (JSON array), heartbeat_interval_seconds (int), max_missed_heartbeats (int)
- [ ] Implement `ProctoringSession` model: assessment_id, user_id, submission_id, status (active/completed/terminated/expired), client_info (JSON: {os, app_version, screen_resolution, kiosk_mode}), started_at, ended_at, duration_seconds, integrity_score (float 0-1), violation_count, verdict (clean/suspicious/flagged/terminated)
- [ ] Implement `Violation` model: session_id, type (tab_switch/window_blur/copy_paste/external_app/screen_share/ai_tool_detected/multiple_monitors/missed_heartbeat), severity (warning/critical/auto_terminate), details, evidence (JSON), detected_at
- [ ] Generate migration
- **Test**: Integration — create config → create session → add violations → verify

### T4.08 — Proctoring service
- **Module**: `src/modules/proctoring/service.py`
- **Priority**: P0
- [ ] `start_session(user_id, assessment_id, client_info)`:
  - Load proctoring config for assessment
  - Validate config exists and mode != none
  - Create session with status=active
  - Emit ProctoringStarted event
  - Return session + config
- [ ] `record_heartbeat(session_id, payload)`:
  - Verify session is active
  - Update last_heartbeat timestamp
  - Check for violations in heartbeat data (unfocused window, suspicious processes)
  - Auto-create violations if detected
  - Return next heartbeat interval
- [ ] `report_violation(session_id, violation_data)`:
  - Create violation record
  - Increment session violation_count
  - If count >= max_violations_before_terminate → auto-terminate session
  - Emit ViolationDetected event
- [ ] `end_session(session_id)`:
  - Calculate duration
  - Calculate integrity_score:
    - Start at 1.0
    - -0.05 per warning violation
    - -0.15 per critical violation
    - 0.0 if terminated
  - Determine verdict based on score (>0.9 clean, >0.7 suspicious, else flagged)
  - Emit ProctoringEnded event
  - Return session report
- [ ] `check_missed_heartbeats()`:
  - Find active sessions where last_heartbeat > heartbeat_interval * max_missed
  - Create missed_heartbeat violation for each
- **Test**: Unit — integrity score calculation, violation threshold logic, heartbeat timeout

### T4.09 — Proctoring API endpoints
- **Module**: `src/modules/proctoring/api.py`
- **Priority**: P0
- [ ] `POST /api/v1/proctoring/sessions/start` — start proctoring (learner/Electron app)
- [ ] `POST /api/v1/proctoring/sessions/{session_id}/heartbeat` — periodic heartbeat
- [ ] `POST /api/v1/proctoring/sessions/{session_id}/violations` — report violation
- [ ] `POST /api/v1/proctoring/sessions/{session_id}/end` — end session + get report
- [ ] `GET /api/v1/proctoring/config/{assessment_id}` — get config
- [ ] `POST /api/v1/proctoring/config/{assessment_id}` — set/update config (instructor)
- [ ] `GET /api/v1/proctoring/sessions?assessment_id=&status=` — admin view
- [ ] `GET /api/v1/proctoring/sessions/{session_id}/report` — full violation report
- [ ] Register router
- **Test**: e2e — set config → start session → send 5 heartbeats → report 2 violations → end → verify integrity score

### T4.10 — Assessment ↔ Lab ↔ Proctoring integration
- **Module**: Cross-concern wiring
- **Priority**: P0
- [ ] When assessment.type == "coding" and has lab_template:
  - Starting assessment also starts a lab session
  - Lab session_id linked to submission
  - Stopping lab auto-submits code for grading
- [ ] When assessment.proctoring_mode != "none":
  - Submission requires active proctoring session
  - Proctoring session_id stored on submission
  - Assessment results include proctoring report
- [ ] Proctoring config returned alongside assessment details
- **Test**: e2e — create coding assessment with lab + proctoring → start exam → start lab → write code → submit → verify all linked

### T4.11 — Proctoring Celery tasks
- **Module**: `src/modules/proctoring/tasks.py` (new file if needed)
- **Priority**: P1
- [ ] `check_missed_heartbeats` — runs every minute via Celery Beat:
  - Find sessions exceeding heartbeat timeout
  - Record violations
  - Auto-terminate if threshold exceeded
- **Test**: Unit — mock service, verify detection logic

---

## Week 4 Definition of Done

- [ ] Instructor can create lab templates for different technologies
- [ ] Learner can start a lab → Docker container provisions with Theia IDE
- [ ] Learner can access Theia in browser (remote mode) or via deep-link (local mode)
- [ ] Lab session tracks time and expires after TTL
- [ ] Expired containers auto-cleaned by Celery beat
- [ ] Admin can see all active lab sessions and resource usage
- [ ] Instructor can set proctoring config per assessment (kiosk, AI blocked, etc.)
- [ ] Proctoring session starts from Electron app with client info
- [ ] Heartbeats flow and missed heartbeats trigger violations
- [ ] Violations recorded with severity and evidence
- [ ] Integrity score calculated on session end
- [ ] Auto-terminate works when violation threshold exceeded
- [ ] Coding assessments integrate with labs and proctoring
- [ ] All endpoints tested
- [ ] CI green
