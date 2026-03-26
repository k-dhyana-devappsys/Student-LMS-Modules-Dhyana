# Week 2 — Content Platform

> **Goal**: Instructors can create full courses with content. Learners can browse the catalog and enroll.
> **Demo**: Instructor creates course with modules/lessons → uploads PDF/video → publishes → learner enrolls.

---

## Day 1-2: Catalog Module

### T2.01 — Catalog models and migrations
- **Module**: `src/modules/catalog/`
- **Priority**: P0
- [ ] Implement `Course` model: title, slug, description, thumbnail_url, category, difficulty, estimated_hours, status (draft/published/archived), instructor_id, org_id, max_seats, is_mandatory, version
- [ ] Implement `Module` model: course_id, title, description, order, is_optional
- [ ] Implement `Lesson` model: module_id, title, content_type, content_body, content_url, estimated_minutes, is_graded, order
- [ ] Implement `LessonContent` model: lesson_id, content_format, body, media_url (supports multiple content blocks per lesson)
- [ ] Implement `Skill` model: name, slug, category, description
- [ ] Implement `CourseSkill` model: course_id, skill_id (many-to-many)
- [ ] Implement `Prerequisite` model: course_id, required_course_id
- [ ] Generate migration, verify
- **Test**: Integration — create course → add module → add lesson → verify relationships

### T2.02 — Catalog repository
- **Module**: `src/modules/catalog/repository.py`
- **Priority**: P0
- [ ] `list_courses(filters, pagination)` — with search, category, difficulty, skill, status, instructor filters
- [ ] `get_course_with_modules(course_id)` — eager load modules + lesson summaries
- [ ] `get_lesson_with_content(lesson_id)` — full content
- [ ] `create_course(data)`, `update_course(course_id, data)`
- [ ] `reorder_modules(course_id, module_order_list)`
- [ ] `reorder_lessons(module_id, lesson_order_list)`
- [ ] `get_prerequisites(course_id)`, `check_prerequisites_met(user_id, course_id)`
- [ ] `search_courses(query, filters)` — PostgreSQL full-text search (ts_vector)
- **Test**: Integration — CRUD + search + reorder

### T2.03 — Catalog service
- **Module**: `src/modules/catalog/service.py`
- **Priority**: P0
- [ ] `create_course(data)` — validate instructor, auto-generate slug, set draft status
- [ ] `update_course(course_id, data)` — partial update, slug regeneration if title changes
- [ ] `publish_course(course_id)` — validate: has at least 1 module with 1 lesson, mark published, emit CoursePublished event
- [ ] `unpublish_course(course_id)` — revert to draft
- [ ] `clone_course(course_id)` — deep copy course + modules + lessons (new IDs)
- [ ] `add_module(course_id, data)`, `update_module(...)`, `delete_module(...)`
- [ ] `add_lesson(module_id, data)`, `update_lesson(...)`, `delete_lesson(...)`
- [ ] `reorder_modules(course_id, order)`, `reorder_lessons(module_id, order)`
- [ ] Prerequisite graph validation (no circular dependencies)
- **Test**: Unit — publish validation, circular prerequisite detection, slug generation

### T2.04 — Catalog API endpoints
- **Module**: `src/modules/catalog/api.py`
- **Priority**: P0
- [ ] `GET /api/v1/catalog/courses` — list/search with filters
- [ ] `POST /api/v1/catalog/courses` — create (instructor/admin)
- [ ] `GET /api/v1/catalog/courses/{course_id}` — full course with modules
- [ ] `PATCH /api/v1/catalog/courses/{course_id}` — update
- [ ] `DELETE /api/v1/catalog/courses/{course_id}` — soft delete
- [ ] `POST /api/v1/catalog/courses/{course_id}/publish`
- [ ] `POST /api/v1/catalog/courses/{course_id}/unpublish`
- [ ] `POST /api/v1/catalog/courses/{course_id}/clone`
- [ ] Module CRUD + reorder endpoints (nested under course)
- [ ] Lesson CRUD + reorder endpoints (nested under module)
- [ ] Register router in `src/main.py`
- **Test**: e2e — create course → add modules → add lessons → reorder → publish → search

### T2.05 — Skills endpoints
- **Module**: `src/modules/catalog/api.py`
- **Priority**: P1
- [ ] `GET /api/v1/catalog/skills` — list all skills
- [ ] `POST /api/v1/catalog/skills` — create skill tag (admin)
- [ ] `GET /api/v1/catalog/skills/{skill_id}` — details
- [ ] `GET /api/v1/catalog/skills/{skill_id}/courses` — courses teaching this skill
- [ ] Assign skills to courses during course creation/update
- **Test**: e2e — create skills → assign to course → query courses by skill

---

## Day 2-3: Content Management Module

### T2.06 — MinIO storage service
- **Module**: `src/modules/content_management/storage.py`
- **Priority**: P0
- [ ] Implement S3/MinIO client using boto3 (async wrapper)
- [ ] `upload_file(file, path)` → store and return key
- [ ] `generate_presigned_upload_url(key, content_type, expires)` → for large files
- [ ] `generate_presigned_download_url(key, expires)` → for content access
- [ ] `delete_file(key)`
- [ ] `file_exists(key)` → check without downloading
- [ ] Auto-create bucket on startup if missing
- **Test**: Integration — upload to MinIO, download, verify content matches

### T2.07 — Content upload API
- **Module**: `src/modules/content_management/api.py`
- **Priority**: P0
- [ ] `POST /api/v1/content/upload` — multipart file upload (video, PDF, image, document)
- [ ] `POST /api/v1/content/presigned-url` — get presigned upload URL for large files
- [ ] `GET /api/v1/content/{content_id}` — get content metadata
- [ ] `GET /api/v1/content/{content_id}/download` — get presigned download URL
- [ ] `DELETE /api/v1/content/{content_id}` — delete from storage + DB
- [ ] `GET /api/v1/content?type=video&course_id=uuid` — list content
- [ ] File type validation (whitelist: mp4, pdf, png, jpg, zip)
- [ ] Max file size enforcement (configurable, default 500MB)
- **Test**: e2e — upload PDF → get metadata → download URL → verify accessible

### T2.08 — PDF processor (basic)
- **Module**: `src/modules/content_management/processors/pdf.py`
- **Priority**: P1
- [ ] Extract text from PDF (for future RAG indexing)
- [ ] Extract page count and metadata
- [ ] Celery task: `process_pdf_upload`
- **Test**: Unit — process a sample PDF, verify text extraction

### T2.09 — SCORM import (basic)
- **Module**: `src/modules/content_management/processors/scorm.py`
- **Priority**: P2
- [ ] Validate SCORM 1.2 manifest (imsmanifest.xml)
- [ ] Extract content files from ZIP
- [ ] Store extracted content in MinIO
- [ ] Create lesson entries from SCORM items
- [ ] `POST /api/v1/content/scorm/import` endpoint
- **Test**: Integration — import sample SCORM package, verify lessons created

---

## Day 3-4: Enrollment Module

### T2.10 — Enrollment models and migrations
- **Module**: `src/modules/enrollment/`
- **Priority**: P0
- [ ] Implement `Enrollment` model: user_id, course_id, status (active/completed/dropped/waitlisted/expired), enrolled_at, completed_at, expires_at, org_id
- [ ] Implement `Waitlist` model: user_id, course_id, position, created_at
- [ ] Implement `EnrollmentRule` model: course_id, rule_type, rule_config (JSON) — for seat limits, prerequisites, date restrictions
- [ ] Unique constraint on (user_id, course_id) for active enrollments
- [ ] Generate migration
- **Test**: Integration — create enrollment, verify uniqueness constraint

### T2.11 — Enrollment service
- **Module**: `src/modules/enrollment/service.py`
- **Priority**: P0
- [ ] `enroll(user_id, course_id)`:
  - Check course exists and is published
  - Check not already enrolled
  - Check prerequisites met (via catalog repo — through event/query interface)
  - Check seat availability (max_seats - current_enrolled)
  - If full → add to waitlist, return waitlisted status
  - If ok → create enrollment, return active status
- [ ] `unenroll(enrollment_id)` — mark dropped, process waitlist
- [ ] `bulk_enroll(user_ids, course_id)` — batch enrollment for admin
- [ ] `process_waitlist(course_id)` — promote next in line when seat opens
- [ ] `get_my_enrollments(user_id)` — enriched with course info + progress %
- **Test**: Unit — seat limit logic, prerequisite check, waitlist promotion

### T2.12 — Enrollment API endpoints
- **Module**: `src/modules/enrollment/api.py`
- **Priority**: P0
- [ ] `POST /api/v1/enrollments` — enroll (self or admin)
- [ ] `DELETE /api/v1/enrollments/{enrollment_id}` — unenroll
- [ ] `GET /api/v1/enrollments?user_id=&course_id=&status=` — list
- [ ] `POST /api/v1/enrollments/bulk` — bulk enroll (admin)
- [ ] `GET /api/v1/enrollments/me` — my enrollments with progress
- [ ] `GET /api/v1/enrollments/waitlist?course_id=` — view waitlist
- [ ] `POST /api/v1/enrollments/waitlist` — join waitlist
- [ ] `DELETE /api/v1/enrollments/waitlist/{id}` — leave waitlist
- [ ] Register router
- **Test**: e2e — enroll → verify → unenroll → waitlist flow (set max_seats=1)

### T2.13 — Enrollment Celery tasks
- **Module**: `src/modules/enrollment/tasks.py`
- **Priority**: P1
- [ ] `process_waitlist` — triggered when enrollment is dropped
- [ ] `expire_enrollments` — daily task, expire past-due enrollments
- [ ] `send_enrollment_reminder` — reminder for upcoming expiry
- **Test**: Unit — mock service, verify task calls correct methods

---

## Day 5: Seed Data + Integration

### T2.14 — Extended seed script
- **Module**: `scripts/seed_db.py`
- **Priority**: P1
- [ ] Create 5 skills: Python, Java, Spring Boot, Docker, Kubernetes
- [ ] Create 3 courses with modules and lessons (2-3 modules each, 3-5 lessons each)
- [ ] Upload sample PDF to MinIO for one lesson
- [ ] Publish all courses
- [ ] Enroll 20 learners across courses
- **Test**: Seed runs cleanly; courses visible in catalog search

### T2.15 — Catalog events
- **Module**: `src/modules/catalog/events.py`
- **Priority**: P1
- [ ] Implement `CoursePublished` event (course_id, title, instructor_id)
- [ ] Implement `LessonUpdated` event (lesson_id, course_id, change_type)
- [ ] Fire events from catalog service on publish/update
- **Test**: Unit — verify events emitted

---

## Week 2 Definition of Done

- [ ] Instructor can create a course with modules, lessons, and skill tags
- [ ] Instructor can upload PDF/video content and attach to lessons
- [ ] Instructor can reorder modules and lessons via drag-and-drop API
- [ ] Instructor can publish/unpublish courses
- [ ] Learner can search the catalog by keyword, category, skill, difficulty
- [ ] Learner can self-enroll (respects prerequisites and seat limits)
- [ ] Waitlist works when course is full
- [ ] Admin can bulk-enroll users
- [ ] Presigned URLs work for both upload and download
- [ ] Seed script creates demo courses with real content structure
- [ ] All endpoints tested (e2e)
- [ ] CI passes green
