# Week 3 — Learning Experience

> **Goal**: Learners can consume content, track progress, take quizzes, and see scores. Notifications work.
> **Demo**: Learner completes lessons → takes quiz → gets score → earns badge → sees notification.

---

## Day 1-2: Progress Module

### T3.01 — Progress models and migrations
- **Module**: `src/modules/progress/`
- **Priority**: P0
- [ ] Implement `LessonProgress` model: user_id, lesson_id, course_id, status (started/in_progress/completed), time_spent_seconds, scroll_depth, video_position, completed_at, last_accessed_at
- [ ] Implement `CourseProgress` model: user_id, course_id, completion_percentage, total_time_spent_seconds, status, started_at, completed_at, last_accessed_at
- [ ] Implement `Badge` model: name, slug, description, icon_url, criteria_type, criteria_config (JSON), xp_reward
- [ ] Implement `UserBadge` model: user_id, badge_id, earned_at
- [ ] Implement `Streak` model: user_id, current_streak, longest_streak, last_activity_date
- [ ] Unique constraints on (user_id, lesson_id) and (user_id, course_id)
- [ ] Generate migration
- **Test**: Integration — create lesson progress → verify course progress auto-calculated

### T3.02 — Progress repository
- **Module**: `src/modules/progress/repository.py`
- **Priority**: P0
- [ ] `upsert_lesson_progress(user_id, lesson_id, data)` — create or update (high-frequency, needs to be efficient)
- [ ] `get_lesson_progress(user_id, lesson_id)` — single lesson
- [ ] `get_course_progress(user_id, course_id)` — with module and lesson breakdown
- [ ] `get_all_course_progress(user_id)` — all enrolled courses
- [ ] `bulk_upsert_progress(records)` — batch from xAPI
- [ ] `get_or_create_streak(user_id)`
- [ ] `update_streak(user_id, activity_date)`
- [ ] `get_user_badges(user_id)`, `award_badge(user_id, badge_id)`
- **Test**: Integration — bulk upsert, streak calculation

### T3.03 — Progress service
- **Module**: `src/modules/progress/service.py`
- **Priority**: P0
- [ ] `record_lesson_progress(user_id, lesson_id, data)`:
  - Upsert lesson progress
  - Recalculate course completion % (completed lessons / total lessons in course)
  - If lesson completed → emit LessonCompleted event
  - If all lessons completed → mark course completed, emit CourseCompleted event
  - Update streak (if new day)
- [ ] `get_course_progress(user_id, course_id)` — full breakdown with module-level completion
- [ ] `process_xapi_statement(statement)` — parse xAPI format, convert to lesson progress
- [ ] `check_and_award_badges(user_id, event)`:
  - First lesson completed → "First Step" badge
  - First course completed → "Graduate" badge
  - 7-day streak → "Consistent Learner" badge
  - Score > 90% → "High Achiever" badge
- [ ] `get_streak(user_id)` — current + longest + history
- **Test**: Unit — completion % calculation, streak logic, badge criteria

### T3.04 — Progress API endpoints
- **Module**: `src/modules/progress/api.py`
- **Priority**: P0
- [ ] `POST /api/v1/progress/lessons/{lesson_id}` — record lesson progress
- [ ] `GET /api/v1/progress/courses/{course_id}` — course progress with breakdown
- [ ] `GET /api/v1/progress/courses/{course_id}?user_id=uuid` — instructor view of learner
- [ ] `POST /api/v1/progress/xapi/statements` — xAPI ingestion
- [ ] `GET /api/v1/progress/badges` — all available badges
- [ ] `GET /api/v1/progress/badges/me` — earned badges
- [ ] `GET /api/v1/progress/streaks/me` — streak info
- [ ] `GET /api/v1/progress/leaderboard?scope=course&scope_id=uuid&period=weekly`
- [ ] Register router
- **Test**: e2e — complete 3 lessons → verify progress 60% → complete all → verify 100% + CourseCompleted event + badge

### T3.05 — Progress events
- **Module**: `src/modules/progress/events.py`
- **Priority**: P0
- [ ] `LessonCompleted(user_id, lesson_id, course_id, time_spent)`
- [ ] `CourseCompleted(user_id, course_id, completion_date)`
- [ ] `BadgeEarned(user_id, badge_id, badge_name)`
- [ ] Wire into event bus — publish from progress service
- **Test**: Unit — verify events emitted on completion

---

## Day 2-4: Assessments Module

### T3.06 — Assessment models and migrations
- **Module**: `src/modules/assessments/`
- **Priority**: P0
- [ ] Implement `Assessment` model: title, type (quiz/coding/essay/assignment/lab), course_id, module_id, description, time_limit_minutes, max_attempts, passing_score, shuffle_questions, show_results, available_from, available_until, proctoring_mode, rubric_id, org_id
- [ ] Implement `Question` model: assessment_id, question_text, type (mcq/multi_select/true_false/short_answer/essay/code/fill_blank), points, order, difficulty, explanation, code_template, code_language, skill_tags (JSON)
- [ ] Implement `Option` model: question_id, text, is_correct, order
- [ ] Implement `Submission` model: assessment_id, user_id, status (in_progress/submitted/grading/graded), score, max_score, time_taken_seconds, attempt_number, submitted_at, graded_at, grading_method, proctoring_session_id
- [ ] Implement `Grade` model: submission_id, question_id, answer_text, selected_option_ids (JSON), code_submission, points_earned, max_points, is_correct, feedback
- [ ] Implement `Rubric` model: title, description, criteria (JSON array: [{name, description, levels: [{score, description}]}])
- [ ] Generate migration
- **Test**: Integration — create assessment → add questions with options → verify

### T3.07 — Assessment service — creation
- **Module**: `src/modules/assessments/service.py`
- **Priority**: P0
- [ ] `create_assessment(data)` — validate course exists, set defaults
- [ ] `update_assessment(id, data)` — no updates after submissions exist (or force flag)
- [ ] `add_question(assessment_id, data)` — validate type-specific fields
- [ ] `update_question(question_id, data)`, `delete_question(question_id)`
- [ ] `create_rubric(data)`, `get_rubric(id)`
- [ ] `get_assessment(id)` — full assessment with questions (ordered)
- [ ] `list_assessments(course_id, type)` — filtered list
- **Test**: Unit — validation logic, ordering

### T3.08 — Assessment service — submission and grading
- **Module**: `src/modules/assessments/service.py`, `grader.py`
- **Priority**: P0
- [ ] `start_attempt(user_id, assessment_id)`:
  - Check max_attempts not exceeded
  - Check availability window
  - Create submission with status=in_progress
  - Return assessment with questions (shuffled if configured)
- [ ] `submit_assessment(submission_id, answers)`:
  - Validate all required questions answered
  - Store answers in Grade records
  - Auto-grade objective questions immediately (MCQ, true/false, short answer, fill-blank)
  - For code/essay: queue async grading task, set status=grading
  - Calculate total score from graded questions
  - Check if passed
  - Mark as graded (or partially_graded if async items pending)
- [ ] `AutoGrader.grade_question(question, answer)`:
  - MCQ/multi-select: compare selected options vs correct
  - True/false: direct comparison
  - Short answer: exact match or fuzzy match (configurable)
  - Fill-blank: exact match
  - Code: run test cases (delegate to evaluator later in Week 5)
  - Essay: queue for AI grading (Week 5)
- **Test**: Unit — grading logic for each question type, scoring calculation, retake enforcement

### T3.09 — Assessment API endpoints
- **Module**: `src/modules/assessments/api.py`
- **Priority**: P0
- [ ] `GET /api/v1/assessments?course_id=&type=` — list
- [ ] `GET /api/v1/assessments/{id}` — details (no answers for learners)
- [ ] `POST /api/v1/assessments` — create (instructor)
- [ ] `PATCH /api/v1/assessments/{id}` — update (instructor)
- [ ] `DELETE /api/v1/assessments/{id}` — delete (instructor)
- [ ] `POST /api/v1/assessments/{id}/questions` — add question
- [ ] `PATCH /api/v1/assessments/questions/{question_id}` — update question
- [ ] `DELETE /api/v1/assessments/questions/{question_id}` — delete question
- [ ] `POST /api/v1/assessments/{id}/submit` — submit answers
- [ ] `GET /api/v1/assessments/submissions/{submission_id}` — results with feedback
- [ ] `GET /api/v1/assessments/{id}/submissions` — all submissions (instructor)
- [ ] `GET /api/v1/assessments/{id}/submissions/me` — my submissions
- [ ] `GET /api/v1/assessments/{id}/analytics` — score distribution (instructor)
- [ ] Rubric CRUD endpoints
- [ ] Register router
- **Test**: e2e — create quiz with 5 MCQ questions → learner submits → auto-graded → verify score

### T3.10 — Assessment Celery tasks
- **Module**: `src/modules/assessments/tasks.py`
- **Priority**: P1
- [ ] `async_grade_submission(submission_id)` — for code/essay (delegates to AI in Week 5)
- [ ] `notify_results(submission_id)` — send notification to learner when grading complete
- **Test**: Unit — verify tasks dispatch correctly

---

## Day 4-5: Notifications + Badges + Integration

### T3.11 — In-app notification system
- **Module**: `src/modules/notifications/`
- **Priority**: P1
- [ ] Implement notification model (or use Redis sorted sets for fast reads)
- [ ] `NotificationDispatcher.send(user_id, type, title, body, action_url)` — in-app only for now
- [ ] `GET /api/v1/notifications?unread_only=true` — list notifications
- [ ] `POST /api/v1/notifications/mark-read` — mark as read
- [ ] `GET /api/v1/notifications/unread-count` — badge count
- [ ] `GET /api/v1/notifications/stream` — SSE for real-time push
- [ ] Wire notification sends into events:
  - CourseCompleted → "Congratulations on completing {course}!"
  - BadgeEarned → "You earned the {badge} badge!"
  - Assessment graded → "Your {assessment} has been graded. Score: {score}%"
- **Test**: e2e — trigger event → verify notification appears in list

### T3.12 — Notification preferences
- **Module**: `src/modules/notifications/api.py`
- **Priority**: P2
- [ ] `GET /api/v1/notifications/preferences` — current settings
- [ ] `PUT /api/v1/notifications/preferences` — update settings
- [ ] Schema: enable/disable per channel (email, push, in_app, sms) per category
- [ ] Quiet hours support (start, end, timezone)
- **Test**: e2e — set preferences → trigger notification → verify filtering

### T3.13 — Badge seed data and event wiring
- **Module**: `scripts/seed_db.py`, `src/shared/events/handlers.py`
- **Priority**: P1
- [ ] Seed 8 default badges: First Step, Quiz Master, Consistent Learner (7-day streak), Speed Demon (complete lesson in <5 min), High Achiever (>90%), Course Graduate, Bookworm (10 lessons), Social Learner (placeholder)
- [ ] Register badge-check handler on LessonCompleted, CourseCompleted events
- [ ] Register notification handler on BadgeEarned events
- **Test**: Complete a lesson → verify badge awarded + notification sent

### T3.14 — Update seed script with assessments
- **Module**: `scripts/seed_db.py`
- **Priority**: P1
- [ ] Add 1 quiz per course (5 MCQ questions each)
- [ ] Add sample submissions with scores for 10 learners
- [ ] Add sample progress data (some learners partially complete, some 100%)
- **Test**: Seed runs, progress and assessment data visible via API

---

## Week 3 Definition of Done

- [ ] Learner can mark lessons as started/in-progress/completed
- [ ] Time spent is tracked per lesson and aggregated per course
- [ ] Course completion % calculates correctly from lesson progress
- [ ] Streaks track correctly (new day = +1, missed day = reset)
- [ ] Instructor can create quizzes with MCQ, true/false, short answer, multi-select questions
- [ ] Learner can submit quiz and get instant score for objective questions
- [ ] Retake policy enforced (max attempts)
- [ ] Score and per-question feedback visible after submission
- [ ] Badges award automatically on milestones
- [ ] In-app notifications work (list, mark-read, unread count)
- [ ] SSE real-time notification stream works
- [ ] Event bus is actively used (LessonCompleted → badges, notifications)
- [ ] All endpoints tested
- [ ] CI green
