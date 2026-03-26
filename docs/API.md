# LMS Platform — Complete API Documentation

> **Base URL**: `/api/v1`
> **Auth**: JWT Bearer token in `Authorization: Bearer <token>` header
> **Response Envelope**: `{ "success": bool, "data": T | null, "message": str }`
> **Pagination**: `?page=1&page_size=20&sort_by=created_at&sort_order=desc`
> **Multi-tenant**: All tenant-scoped endpoints filter by `org_id` extracted from JWT

---

## 1. Auth Module — `/api/v1/auth`

### 1.1 Login
```
POST /api/v1/auth/login
```
**Description**: Authenticate user with email/password. Returns access + refresh tokens.
**Auth**: None (public)

| Field | Type | Required | Description |
|---|---|---|---|
| email | string | yes | User email |
| password | string | yes | User password |

**Response** `200`:
```json
{
  "success": true,
  "data": {
    "access_token": "eyJhbG...",
    "refresh_token": "eyJhbG...",
    "token_type": "bearer",
    "expires_in": 1800,
    "user": {
      "id": "uuid",
      "email": "user@example.com",
      "role": "learner",
      "org_id": "uuid"
    }
  }
}
```

**Errors**: `401 Invalid credentials` | `403 Account disabled` | `422 MFA required`

---

### 1.2 Refresh Token
```
POST /api/v1/auth/refresh
```
**Description**: Exchange refresh token for new access + refresh token pair.
**Auth**: None (public — refresh token in body)

| Field | Type | Required | Description |
|---|---|---|---|
| refresh_token | string | yes | Current refresh token |

**Response** `200`: Same as login response with new tokens.

**Errors**: `401 Token expired or revoked`

---

### 1.3 Logout
```
POST /api/v1/auth/logout
```
**Description**: Revoke current refresh token. Access token remains valid until expiry.
**Auth**: Bearer token

**Response** `200`: `{ "success": true, "message": "Logged out successfully" }`

---

### 1.4 OAuth Callback
```
GET /api/v1/auth/oauth/callback?provider={provider}&code={code}&state={state}
```
**Description**: Handle OAuth2 callback from external providers (Google, Microsoft, SAML IDP).
**Auth**: None (public — redirected from OAuth provider)

| Param | Type | Required | Description |
|---|---|---|---|
| provider | string | yes | OAuth provider: `google`, `microsoft`, `saml` |
| code | string | yes | Authorization code from provider |
| state | string | yes | CSRF state token |

**Response** `200`: Same as login response. Creates user if first login.

---

### 1.5 MFA Verify
```
POST /api/v1/auth/mfa/verify
```
**Description**: Verify MFA OTP after initial login returns `422 MFA required`.
**Auth**: Temporary MFA token from login response

| Field | Type | Required | Description |
|---|---|---|---|
| mfa_token | string | yes | Temporary token from login |
| otp_code | string | yes | 6-digit TOTP code |

**Response** `200`: Full token response (same as login).

---

### 1.6 MFA Setup
```
POST /api/v1/auth/mfa/setup
```
**Description**: Generate MFA secret and QR code for user to scan.
**Auth**: Bearer token

**Response** `200`:
```json
{
  "success": true,
  "data": {
    "secret": "JBSWY3DPEHPK3PXP",
    "qr_code_uri": "otpauth://totp/LMS:user@example.com?secret=..."
  }
}
```

---

### 1.7 Change Password
```
POST /api/v1/auth/change-password
```
**Auth**: Bearer token

| Field | Type | Required | Description |
|---|---|---|---|
| current_password | string | yes | Current password |
| new_password | string | yes | New password (min 8 chars, complexity rules) |

**Response** `200`: `{ "success": true, "message": "Password changed" }`

---

### 1.8 Forgot Password
```
POST /api/v1/auth/forgot-password
```
**Auth**: None (public)

| Field | Type | Required | Description |
|---|---|---|---|
| email | string | yes | Registered email |

**Response** `200`: `{ "success": true, "message": "Reset link sent if account exists" }`

---

### 1.9 Reset Password
```
POST /api/v1/auth/reset-password
```
**Auth**: None (public — token from email)

| Field | Type | Required | Description |
|---|---|---|---|
| token | string | yes | Reset token from email link |
| new_password | string | yes | New password |

**Response** `200`: `{ "success": true, "message": "Password reset successful" }`

---

## 2. Users Module — `/api/v1/users`

### 2.1 List Users
```
GET /api/v1/users?page=1&page_size=20&role=learner&org_id=uuid&search=john
```
**Auth**: Bearer token (admin/instructor)
**Description**: Paginated user listing with filters.

| Param | Type | Required | Description |
|---|---|---|---|
| page | int | no | Page number (default 1) |
| page_size | int | no | Items per page (default 20, max 100) |
| role | string | no | Filter by role: `learner`, `instructor`, `org_admin`, `super_admin` |
| org_id | uuid | no | Filter by organization (super_admin only, others auto-scoped) |
| search | string | no | Search by name or email |
| cohort_id | uuid | no | Filter by cohort |
| is_active | bool | no | Filter active/inactive users |

**Response** `200`:
```json
{
  "success": true,
  "data": {
    "items": [
      {
        "id": "uuid",
        "email": "john@example.com",
        "first_name": "John",
        "last_name": "Doe",
        "role": "learner",
        "org_id": "uuid",
        "org_name": "Acme Corp",
        "is_active": true,
        "created_at": "2026-03-01T10:00:00Z"
      }
    ],
    "total": 150,
    "page": 1,
    "page_size": 20,
    "total_pages": 8
  }
}
```

---

### 2.2 Get User Profile
```
GET /api/v1/users/{user_id}
```
**Auth**: Bearer token (self, admin, or instructor)

**Response** `200`:
```json
{
  "success": true,
  "data": {
    "id": "uuid",
    "email": "john@example.com",
    "first_name": "John",
    "last_name": "Doe",
    "role": "learner",
    "org_id": "uuid",
    "profile": {
      "bio": "Software developer",
      "avatar_url": "https://...",
      "timezone": "Asia/Kolkata",
      "preferred_language": "en",
      "notification_preferences": {
        "email": true,
        "push": true,
        "in_app": true,
        "sms": false
      }
    },
    "learner_preferences": {
      "learning_style": "visual",
      "daily_goal_minutes": 30,
      "interests": ["python", "kubernetes", "spring-boot"]
    },
    "skills": [
      { "skill_id": "uuid", "name": "Python", "mastery_level": 0.85 },
      { "skill_id": "uuid", "name": "Docker", "mastery_level": 0.60 }
    ],
    "cohorts": ["Backend Batch 2026", "Spring Boot Advanced"],
    "created_at": "2026-01-15T10:00:00Z"
  }
}
```

---

### 2.3 Create User
```
POST /api/v1/users
```
**Auth**: Bearer token (admin)

| Field | Type | Required | Description |
|---|---|---|---|
| email | string | yes | User email (unique) |
| first_name | string | yes | First name |
| last_name | string | yes | Last name |
| role | string | yes | `learner`, `instructor`, `org_admin` |
| password | string | no | Temp password (generates random if omitted, sends email) |
| org_id | uuid | no | Organization (defaults to admin's org) |
| cohort_ids | uuid[] | no | Assign to cohorts |

**Response** `201`: Full user object.

---

### 2.4 Update User
```
PATCH /api/v1/users/{user_id}
```
**Auth**: Bearer token (self or admin)

Accepts partial updates for: `first_name`, `last_name`, `profile`, `learner_preferences`, `is_active`.

**Response** `200`: Updated user object.

---

### 2.5 Bulk Import Users
```
POST /api/v1/users/bulk-import
```
**Auth**: Bearer token (admin)
**Content-Type**: `multipart/form-data`

| Field | Type | Required | Description |
|---|---|---|---|
| file | file | yes | CSV with columns: email, first_name, last_name, role, cohort |
| send_invites | bool | no | Send invitation emails (default true) |

**Response** `202`:
```json
{
  "success": true,
  "data": {
    "task_id": "uuid",
    "total_rows": 150,
    "status": "processing"
  }
}
```

---

### 2.6 Bulk Import Status
```
GET /api/v1/users/bulk-import/{task_id}
```
**Response** `200`:
```json
{
  "success": true,
  "data": {
    "task_id": "uuid",
    "status": "completed",
    "total_rows": 150,
    "created": 145,
    "skipped": 3,
    "failed": 2,
    "errors": [
      { "row": 42, "email": "bad@email", "error": "Duplicate email" }
    ]
  }
}
```

---

### 2.7 Organizations

```
GET    /api/v1/users/organizations                          # List orgs (super_admin)
POST   /api/v1/users/organizations                          # Create org
GET    /api/v1/users/organizations/{org_id}                  # Get org details
PATCH  /api/v1/users/organizations/{org_id}                  # Update org
GET    /api/v1/users/organizations/{org_id}/tree             # Org hierarchy tree
```

**Org Create/Update fields**: `name`, `slug`, `parent_org_id`, `settings`, `logo_url`

---

### 2.8 Cohorts

```
GET    /api/v1/users/cohorts                                 # List cohorts
POST   /api/v1/users/cohorts                                 # Create cohort
GET    /api/v1/users/cohorts/{cohort_id}                     # Get cohort
PATCH  /api/v1/users/cohorts/{cohort_id}                     # Update cohort
POST   /api/v1/users/cohorts/{cohort_id}/members             # Add members
DELETE /api/v1/users/cohorts/{cohort_id}/members/{user_id}   # Remove member
```

**Cohort fields**: `name`, `description`, `org_id`, `instructor_id`, `start_date`, `end_date`

---

### 2.9 Skill Search (Corporate use-case)
```
GET /api/v1/users/search-by-skills?skills=spring-boot,saml,idp&min_mastery=0.7
```
**Auth**: Bearer token (admin/manager)
**Description**: Find developers with specific skill sets — for project staffing.

| Param | Type | Required | Description |
|---|---|---|---|
| skills | string | yes | Comma-separated skill slugs |
| min_mastery | float | no | Minimum mastery level 0.0-1.0 (default 0.5) |
| org_id | uuid | no | Scope to organization |
| available | bool | no | Filter by availability flag |

**Response** `200`: List of users with matching skills and mastery levels.

---

## 3. Catalog Module — `/api/v1/catalog`

### 3.1 Courses

```
GET    /api/v1/catalog/courses                               # List/search courses
POST   /api/v1/catalog/courses                               # Create course (instructor/admin)
GET    /api/v1/catalog/courses/{course_id}                    # Get course with modules/lessons
PATCH  /api/v1/catalog/courses/{course_id}                    # Update course
DELETE /api/v1/catalog/courses/{course_id}                    # Soft-delete course
POST   /api/v1/catalog/courses/{course_id}/publish            # Publish draft → live
POST   /api/v1/catalog/courses/{course_id}/unpublish          # Unpublish → draft
POST   /api/v1/catalog/courses/{course_id}/clone              # Clone entire course
```

**Course Create fields**:
| Field | Type | Required | Description |
|---|---|---|---|
| title | string | yes | Course title |
| slug | string | no | URL slug (auto-generated from title if omitted) |
| description | string | yes | Rich text description |
| thumbnail_url | string | no | Course thumbnail |
| category | string | yes | Category slug |
| difficulty | string | yes | `beginner`, `intermediate`, `advanced`, `expert` |
| estimated_hours | float | no | Estimated completion time |
| skills | string[] | no | Skill tags for the course |
| prerequisites | uuid[] | no | Required course IDs |
| is_mandatory | bool | no | Mandatory for all learners in org |
| max_seats | int | no | Enrollment cap (null = unlimited) |

**Course Response**:
```json
{
  "id": "uuid",
  "title": "Spring Boot Microservices",
  "slug": "spring-boot-microservices",
  "description": "...",
  "status": "published",
  "difficulty": "advanced",
  "estimated_hours": 40,
  "instructor": { "id": "uuid", "name": "Jane Smith" },
  "skills": ["spring-boot", "microservices", "java"],
  "prerequisites": [{ "id": "uuid", "title": "Java Fundamentals" }],
  "modules": [
    {
      "id": "uuid",
      "title": "Introduction to Microservices",
      "order": 1,
      "lesson_count": 5
    }
  ],
  "stats": {
    "enrolled_count": 85,
    "completion_rate": 0.72,
    "avg_rating": 4.6
  },
  "created_at": "2026-01-01T00:00:00Z",
  "updated_at": "2026-02-15T00:00:00Z"
}
```

---

### 3.2 Search Courses
```
GET /api/v1/catalog/courses?search=kubernetes&category=devops&difficulty=advanced&skills=docker,k8s
```

| Param | Type | Required | Description |
|---|---|---|---|
| search | string | no | Full-text search on title + description |
| category | string | no | Filter by category |
| difficulty | string | no | Filter by difficulty level |
| skills | string | no | Comma-separated skill tags |
| status | string | no | `draft`, `published`, `archived` |
| instructor_id | uuid | no | Filter by instructor |
| is_mandatory | bool | no | Only mandatory courses |

---

### 3.3 Modules (within a course)

```
GET    /api/v1/catalog/courses/{course_id}/modules                    # List modules
POST   /api/v1/catalog/courses/{course_id}/modules                    # Create module
PATCH  /api/v1/catalog/courses/{course_id}/modules/{module_id}        # Update module
DELETE /api/v1/catalog/courses/{course_id}/modules/{module_id}        # Delete module
POST   /api/v1/catalog/courses/{course_id}/modules/reorder            # Reorder modules
```

**Module fields**: `title`, `description`, `order`, `is_optional`

---

### 3.4 Lessons (within a module)

```
GET    /api/v1/catalog/modules/{module_id}/lessons                    # List lessons
POST   /api/v1/catalog/modules/{module_id}/lessons                    # Create lesson
GET    /api/v1/catalog/lessons/{lesson_id}                            # Get lesson with content
PATCH  /api/v1/catalog/lessons/{lesson_id}                            # Update lesson
DELETE /api/v1/catalog/lessons/{lesson_id}                            # Delete lesson
POST   /api/v1/catalog/modules/{module_id}/lessons/reorder            # Reorder lessons
```

**Lesson fields**:
| Field | Type | Required | Description |
|---|---|---|---|
| title | string | yes | Lesson title |
| content_type | string | yes | `video`, `pdf`, `text`, `code`, `scorm`, `h5p`, `interactive` |
| content_body | string | no | Rich text / markdown content |
| content_url | string | no | URL to media (video, PDF, SCORM package) |
| estimated_minutes | int | no | Estimated time to complete |
| is_graded | bool | no | Lesson contributes to grade |
| order | int | yes | Position within module |

---

### 3.5 Skills

```
GET    /api/v1/catalog/skills                                         # List all skills
POST   /api/v1/catalog/skills                                         # Create skill tag
GET    /api/v1/catalog/skills/{skill_id}                              # Get skill details
PATCH  /api/v1/catalog/skills/{skill_id}                              # Update skill
GET    /api/v1/catalog/skills/{skill_id}/courses                      # Courses teaching this skill
```

**Skill fields**: `name`, `slug`, `category`, `description`

---

## 4. Enrollment Module — `/api/v1/enrollments`

### 4.1 Enroll
```
POST /api/v1/enrollments
```
**Auth**: Bearer token (self-enroll or admin bulk)

| Field | Type | Required | Description |
|---|---|---|---|
| user_id | uuid | yes | Learner to enroll (admin can enroll others) |
| course_id | uuid | yes | Target course |

**Response** `201`:
```json
{
  "success": true,
  "data": {
    "id": "uuid",
    "user_id": "uuid",
    "course_id": "uuid",
    "status": "active",
    "enrolled_at": "2026-03-03T10:00:00Z",
    "expires_at": "2026-09-03T10:00:00Z"
  }
}
```

**Errors**: `409 Already enrolled` | `422 Prerequisites not met` | `422 Course full (waitlisted)`

---

### 4.2 Unenroll
```
DELETE /api/v1/enrollments/{enrollment_id}
```

---

### 4.3 List Enrollments
```
GET /api/v1/enrollments?user_id=uuid&course_id=uuid&status=active
```

---

### 4.4 Bulk Enroll
```
POST /api/v1/enrollments/bulk
```
**Auth**: Bearer token (admin)

| Field | Type | Required | Description |
|---|---|---|---|
| user_ids | uuid[] | yes | List of user IDs |
| course_id | uuid | yes | Course to enroll in |

**Response** `202`: `{ "task_id": "uuid", "status": "processing", "count": 50 }`

---

### 4.5 Waitlist
```
GET  /api/v1/enrollments/waitlist?course_id=uuid                   # View waitlist
POST /api/v1/enrollments/waitlist                                   # Join waitlist
DELETE /api/v1/enrollments/waitlist/{waitlist_id}                    # Leave waitlist
```

---

### 4.6 My Enrollments (Learner)
```
GET /api/v1/enrollments/me?status=active&sort_by=enrolled_at
```
Returns enriched list with course info, progress %, next lesson.

---

## 5. Progress Module — `/api/v1/progress`

### 5.1 Record Lesson Progress
```
POST /api/v1/progress/lessons/{lesson_id}
```
**Auth**: Bearer token (learner)

| Field | Type | Required | Description |
|---|---|---|---|
| status | string | yes | `started`, `in_progress`, `completed` |
| time_spent_seconds | int | yes | Time spent on this session |
| scroll_depth | float | no | 0.0 - 1.0 for text content |
| video_position | int | no | Video position in seconds |

**Response** `200`:
```json
{
  "success": true,
  "data": {
    "lesson_id": "uuid",
    "status": "completed",
    "total_time_spent_seconds": 1200,
    "completion_percentage": 100,
    "completed_at": "2026-03-03T10:30:00Z"
  }
}
```

---

### 5.2 Get Course Progress
```
GET /api/v1/progress/courses/{course_id}
```
**Auth**: Bearer token (learner — own progress; instructor — any learner)

| Param | Type | Required | Description |
|---|---|---|---|
| user_id | uuid | no | Specific user (instructor/admin only) |

**Response** `200`:
```json
{
  "success": true,
  "data": {
    "course_id": "uuid",
    "user_id": "uuid",
    "completion_percentage": 65.5,
    "status": "in_progress",
    "modules": [
      {
        "module_id": "uuid",
        "title": "Module 1",
        "completion_percentage": 100,
        "lessons": [
          {
            "lesson_id": "uuid",
            "title": "Lesson 1",
            "status": "completed",
            "time_spent_seconds": 900,
            "completed_at": "2026-03-01T10:00:00Z"
          }
        ]
      }
    ],
    "total_time_spent_seconds": 14400,
    "last_accessed_at": "2026-03-03T09:00:00Z",
    "estimated_completion_date": "2026-03-20T00:00:00Z"
  }
}
```

---

### 5.3 xAPI Statement Ingestion
```
POST /api/v1/progress/xapi/statements
```
**Description**: Ingest xAPI (Experience API) statements from external content (SCORM, H5P).
**Auth**: Bearer token or xAPI basic auth

**Body**: Standard xAPI statement format.

---

### 5.4 Badges
```
GET  /api/v1/progress/badges                                        # List all badges
GET  /api/v1/progress/badges/me                                     # My earned badges
POST /api/v1/progress/badges/{badge_id}/claim                       # Claim available badge
```

---

### 5.5 Streaks
```
GET /api/v1/progress/streaks/me
```
**Response** `200`:
```json
{
  "success": true,
  "data": {
    "current_streak": 12,
    "longest_streak": 30,
    "last_activity_date": "2026-03-03",
    "streak_history": [
      { "date": "2026-03-03", "minutes": 45 },
      { "date": "2026-03-02", "minutes": 30 }
    ]
  }
}
```

---

### 5.6 Leaderboard (by course or org)
```
GET /api/v1/progress/leaderboard?scope=course&scope_id=uuid&period=weekly&limit=50
```

---

## 6. Assessments Module — `/api/v1/assessments`

### 6.1 Create Assessment
```
POST /api/v1/assessments
```
**Auth**: Bearer token (instructor/admin)

| Field | Type | Required | Description |
|---|---|---|---|
| title | string | yes | Assessment title |
| type | string | yes | `quiz`, `coding`, `essay`, `assignment`, `lab` |
| course_id | uuid | yes | Associated course |
| module_id | uuid | no | Associated module |
| description | string | no | Instructions |
| time_limit_minutes | int | no | Time limit (null = no limit) |
| max_attempts | int | no | Max retake attempts (default 1) |
| passing_score | float | yes | 0.0 - 100.0 |
| shuffle_questions | bool | no | Randomize question order |
| show_results | string | no | `immediately`, `after_deadline`, `manual` |
| available_from | datetime | no | Start availability |
| available_until | datetime | no | End availability |
| proctoring_mode | string | no | `none`, `basic`, `kiosk`, `full` |
| rubric_id | uuid | no | Grading rubric |

---

### 6.2 Add Questions to Assessment
```
POST /api/v1/assessments/{assessment_id}/questions
```

| Field | Type | Required | Description |
|---|---|---|---|
| question_text | string | yes | Question content (supports markdown) |
| type | string | yes | `mcq`, `multi_select`, `true_false`, `short_answer`, `essay`, `code`, `fill_blank` |
| points | float | yes | Points for this question |
| options | object[] | no | For MCQ/multi-select: `{ text, is_correct }` |
| correct_answer | string | no | For short answer/fill-blank |
| code_template | string | no | Starter code for coding questions |
| code_language | string | no | Programming language for coding questions |
| test_cases | object[] | no | For coding: `{ input, expected_output, is_hidden, points }` |
| explanation | string | no | Explanation shown after grading |
| difficulty | string | no | `easy`, `medium`, `hard` |
| skill_tags | string[] | no | Skills this question tests |

---

### 6.3 Submit Assessment
```
POST /api/v1/assessments/{assessment_id}/submit
```
**Auth**: Bearer token (learner)

| Field | Type | Required | Description |
|---|---|---|---|
| answers | object[] | yes | `{ question_id, answer_text?, selected_option_ids?, code_submission? }` |
| time_taken_seconds | int | yes | Total time taken |
| proctoring_session_id | uuid | no | If proctored exam |

**Response** `202`: `{ "submission_id": "uuid", "status": "grading" }` (async grading for code/essay)

---

### 6.4 Get Submission Results
```
GET /api/v1/assessments/submissions/{submission_id}
```
**Response** `200`:
```json
{
  "success": true,
  "data": {
    "id": "uuid",
    "assessment_id": "uuid",
    "user_id": "uuid",
    "status": "graded",
    "score": 85.0,
    "max_score": 100.0,
    "passing_score": 70.0,
    "passed": true,
    "time_taken_seconds": 2400,
    "submitted_at": "2026-03-03T11:00:00Z",
    "graded_at": "2026-03-03T11:01:00Z",
    "grading_method": "auto+ai",
    "answers": [
      {
        "question_id": "uuid",
        "question_text": "...",
        "answer": "...",
        "is_correct": true,
        "points_earned": 10.0,
        "max_points": 10.0,
        "feedback": "Well explained. Consider also mentioning..."
      }
    ],
    "ai_feedback": "Overall strong understanding of microservice patterns..."
  }
}
```

---

### 6.5 Other Assessment Endpoints
```
GET    /api/v1/assessments?course_id=uuid&type=quiz                  # List assessments
GET    /api/v1/assessments/{assessment_id}                            # Get assessment details
PATCH  /api/v1/assessments/{assessment_id}                            # Update assessment
DELETE /api/v1/assessments/{assessment_id}                            # Delete assessment

GET    /api/v1/assessments/{assessment_id}/submissions                # All submissions (instructor)
GET    /api/v1/assessments/{assessment_id}/submissions/me             # My submissions
GET    /api/v1/assessments/{assessment_id}/analytics                  # Score distribution, avg, pass rate

POST   /api/v1/assessments/rubrics                                    # Create rubric
GET    /api/v1/assessments/rubrics                                    # List rubrics
GET    /api/v1/assessments/rubrics/{rubric_id}                        # Get rubric
PATCH  /api/v1/assessments/rubrics/{rubric_id}                        # Update rubric
```

---

## 7. Labs Module — `/api/v1/labs`

### 7.1 Lab Templates (Admin/Instructor)
```
GET    /api/v1/labs/templates                                         # List templates
POST   /api/v1/labs/templates                                         # Create template
GET    /api/v1/labs/templates/{template_id}                           # Get template
PATCH  /api/v1/labs/templates/{template_id}                           # Update template
DELETE /api/v1/labs/templates/{template_id}                           # Delete template
```

**Lab Template fields**:
| Field | Type | Required | Description |
|---|---|---|---|
| title | string | yes | Lab name |
| description | string | yes | Instructions (markdown) |
| technology | string | yes | `java`, `dotnet`, `python`, `nodejs`, `kubernetes`, `docker`, `spring_boot`, `react` |
| sandbox_mode | string | yes | `remote` (Docker sandbox) or `local` (local Theia) |
| docker_image | string | cond | Required for remote mode — base Docker image with Theia + toolchain |
| container_resources | object | no | `{ cpu_limit: "2", memory_limit: "4Gi", disk_limit: "10Gi" }` |
| lifetime_seconds | int | no | Container TTL (default 3600 = 1 hour) |
| starter_files | object[] | no | `{ path: "src/Main.java", content: "..." }` — pre-loaded files |
| validation_script | string | no | Script to auto-validate lab completion |
| course_id | uuid | no | Associated course |
| assessment_id | uuid | no | Linked assessment for graded labs |
| ports | int[] | no | Additional ports to expose (e.g., [8080, 3000]) |

---

### 7.2 Start Lab Session
```
POST /api/v1/labs/sessions/start
```
**Auth**: Bearer token (learner)
**Description**: Provisions a sandbox environment (remote Docker or local Theia).

| Field | Type | Required | Description |
|---|---|---|---|
| template_id | uuid | yes | Lab template to launch |

**Response** `201`:
```json
{
  "success": true,
  "data": {
    "session_id": "uuid",
    "status": "provisioning",
    "sandbox_mode": "remote",
    "technology": "spring_boot",
    "access_url": null,
    "estimated_ready_seconds": 30
  }
}
```

After provisioning completes (poll or SSE):
```json
{
  "session_id": "uuid",
  "status": "running",
  "sandbox_mode": "remote",
  "access_url": "https://lab-abc123.lms.example.com",
  "theia_url": "https://lab-abc123.lms.example.com/theia",
  "container_id": "docker-container-id",
  "expires_at": "2026-03-03T12:00:00Z",
  "remaining_seconds": 3540
}
```

For **local** mode:
```json
{
  "session_id": "uuid",
  "status": "ready",
  "sandbox_mode": "local",
  "deep_link_url": "lms-lab://open?template_id=uuid&session_id=uuid",
  "technology": "dotnet",
  "starter_files_url": "https://api.lms.example.com/api/v1/labs/sessions/{id}/files"
}
```

---

### 7.3 Lab Session Status
```
GET /api/v1/labs/sessions/{session_id}
```

---

### 7.4 Extend Lab Session
```
POST /api/v1/labs/sessions/{session_id}/extend
```
| Field | Type | Required | Description |
|---|---|---|---|
| extend_seconds | int | no | Additional time (default: 1800 = 30 min) |

---

### 7.5 Stop Lab Session
```
POST /api/v1/labs/sessions/{session_id}/stop
```
Saves work, stops container, records time spent.

---

### 7.6 Lab Session Events (SSE)
```
GET /api/v1/labs/sessions/{session_id}/events
```
**Description**: Server-Sent Events stream for real-time lab status updates.

Events: `provisioning`, `ready`, `heartbeat`, `warning_expiring`, `expired`, `error`

---

### 7.7 My Lab Sessions
```
GET /api/v1/labs/sessions/me?status=running&technology=spring_boot
```

---

### 7.8 Admin: All Active Sessions
```
GET /api/v1/labs/sessions?status=running&org_id=uuid
```
**Auth**: Admin only — monitor resource usage.

---

## 8. Proctoring Module — `/api/v1/proctoring`

### 8.1 Start Proctoring Session
```
POST /api/v1/proctoring/sessions/start
```
**Auth**: Bearer token (learner — initiated from Electron app)

| Field | Type | Required | Description |
|---|---|---|---|
| assessment_id | uuid | yes | Assessment being proctored |
| client_info | object | yes | `{ os, app_version, screen_resolution, kiosk_mode }` |

**Response** `201`:
```json
{
  "success": true,
  "data": {
    "session_id": "uuid",
    "status": "active",
    "config": {
      "kiosk_mode": true,
      "ai_agent_blocked": true,
      "full_intellisense": true,
      "clipboard_blocked": true,
      "screen_capture_blocked": true,
      "allowed_urls": [],
      "heartbeat_interval_seconds": 30,
      "max_missed_heartbeats": 3
    },
    "started_at": "2026-03-03T10:00:00Z"
  }
}
```

---

### 8.2 Heartbeat
```
POST /api/v1/proctoring/sessions/{session_id}/heartbeat
```
**Description**: Electron app sends periodic heartbeats to prove it's still running in kiosk mode.

| Field | Type | Required | Description |
|---|---|---|---|
| timestamp | datetime | yes | Client timestamp |
| window_focused | bool | yes | Is the exam window focused |
| processes_running | string[] | no | List of foreground processes (for violation detection) |
| screen_hash | string | no | Hash of screen capture for integrity |

**Response** `200`: `{ "success": true, "data": { "status": "ok", "next_heartbeat_in": 30 } }`

---

### 8.3 Report Violation
```
POST /api/v1/proctoring/sessions/{session_id}/violations
```
**Description**: Client or server-detected violation.

| Field | Type | Required | Description |
|---|---|---|---|
| type | string | yes | `tab_switch`, `window_blur`, `copy_paste`, `external_app`, `screen_share`, `ai_tool_detected`, `multiple_monitors`, `missed_heartbeat` |
| severity | string | yes | `warning`, `critical`, `auto_terminate` |
| details | string | no | Additional context |
| evidence | object | no | Screenshot hash, process list, etc. |

---

### 8.4 End Proctoring Session
```
POST /api/v1/proctoring/sessions/{session_id}/end
```

**Response** `200`:
```json
{
  "success": true,
  "data": {
    "session_id": "uuid",
    "status": "completed",
    "duration_seconds": 3600,
    "integrity_score": 0.95,
    "violations": [
      { "type": "window_blur", "severity": "warning", "timestamp": "...", "count": 2 }
    ],
    "verdict": "clean"
  }
}
```

---

### 8.5 Proctoring Config (per assessment)
```
GET  /api/v1/proctoring/config/{assessment_id}                       # Get config
POST /api/v1/proctoring/config/{assessment_id}                       # Set/update config
```

**Config fields**:
| Field | Type | Default | Description |
|---|---|---|---|
| mode | string | none | `none`, `basic`, `kiosk`, `full` |
| kiosk_mode | bool | false | Lock to full-screen exam window |
| ai_agent_blocked | bool | true | Block AI assistants/copilot |
| full_intellisense | bool | true | Allow editor intellisense |
| clipboard_blocked | bool | true | Block copy/paste from external |
| screen_capture_blocked | bool | true | Block screenshots |
| browser_lockdown | bool | false | Prevent URL navigation |
| max_violations_before_terminate | int | 5 | Auto-terminate threshold |
| allowed_urls | string[] | [] | Whitelisted URLs (e.g., docs) |

---

### 8.6 Admin: View Proctoring Reports
```
GET /api/v1/proctoring/sessions?assessment_id=uuid&status=completed
GET /api/v1/proctoring/sessions/{session_id}/report
```

---

## 9. AI Module — `/api/v1/ai`

### 9.1 Tutor Chat
```
POST /api/v1/ai/chat
```
**Auth**: Bearer token (learner)
**Description**: Socratic tutor — answers questions with hints, uses RAG from course content.

| Field | Type | Required | Description |
|---|---|---|---|
| message | string | yes | Learner's question |
| lesson_id | uuid | no | Current lesson context |
| course_id | uuid | no | Current course context |
| conversation_id | uuid | no | Continue existing conversation |

**Response** `200` (streaming SSE):
```
event: chunk
data: {"content": "That's a great question! Let me guide you..."}

event: chunk
data: {"content": " Consider what happens when..."}

event: sources
data: {"sources": [{"lesson_id": "uuid", "title": "Lesson 3", "chunk": "..."}]}

event: done
data: {"conversation_id": "uuid", "tokens_used": 450}
```

---

### 9.2 Content Generation
```
POST /api/v1/ai/generate/lesson
```
**Auth**: Bearer token (instructor)

| Field | Type | Required | Description |
|---|---|---|---|
| topic | string | yes | Topic to generate content for |
| course_id | uuid | no | Course context |
| content_type | string | yes | `text`, `quiz`, `summary`, `flashcards` |
| difficulty | string | no | Target difficulty level |
| word_count | int | no | Approximate word count |
| style | string | no | `technical`, `conversational`, `academic` |

**Response** `202`:
```json
{
  "success": true,
  "data": {
    "task_id": "uuid",
    "status": "generating"
  }
}
```

Poll for result:
```
GET /api/v1/ai/generate/{task_id}
```

---

### 9.3 Generate Quiz Questions
```
POST /api/v1/ai/generate/questions
```
**Auth**: Bearer token (instructor)

| Field | Type | Required | Description |
|---|---|---|---|
| lesson_id | uuid | yes | Generate questions from this lesson |
| count | int | yes | Number of questions (1-20) |
| types | string[] | no | `mcq`, `true_false`, `short_answer`, `code` |
| difficulty | string | no | `easy`, `medium`, `hard`, `mixed` |

**Response** `200`: Array of generated questions with options and correct answers.

---

### 9.4 AI Evaluate Submission
```
POST /api/v1/ai/evaluate
```
**Auth**: Internal (called by assessment grader, not directly by users)

| Field | Type | Required | Description |
|---|---|---|---|
| submission_id | uuid | yes | Submission to evaluate |
| rubric_id | uuid | no | Rubric to grade against |
| submission_type | string | yes | `code`, `essay`, `open_ended` |

**Response** `200`:
```json
{
  "success": true,
  "data": {
    "score": 82.0,
    "max_score": 100.0,
    "rubric_scores": [
      { "criterion": "Correctness", "score": 9, "max": 10, "feedback": "..." },
      { "criterion": "Code Quality", "score": 7, "max": 10, "feedback": "..." }
    ],
    "overall_feedback": "Strong implementation with room for improvement in...",
    "code_analysis": {
      "compilation": "success",
      "test_results": { "passed": 8, "failed": 2, "total": 10 },
      "complexity_score": "moderate",
      "suggestions": ["Consider extracting method...", "Add error handling for..."]
    }
  }
}
```

---

### 9.5 Learning Path Recommendation
```
GET /api/v1/ai/recommend/path?user_id=uuid
POST /api/v1/ai/recommend/path
```
**Auth**: Bearer token (learner for self, admin for others)

**POST body**:
| Field | Type | Required | Description |
|---|---|---|---|
| user_id | uuid | no | Default to self |
| target_skills | string[] | no | Skills user wants to learn |
| time_budget_hours | float | no | Available learning hours per week |

**Response** `200`:
```json
{
  "success": true,
  "data": {
    "path": [
      {
        "order": 1,
        "course_id": "uuid",
        "title": "Java Fundamentals",
        "reason": "Foundation for Spring Boot",
        "estimated_hours": 20,
        "current_mastery": 0.3
      },
      {
        "order": 2,
        "course_id": "uuid",
        "title": "Spring Boot Core",
        "reason": "Core framework skills",
        "estimated_hours": 30,
        "current_mastery": 0.0
      }
    ],
    "skill_gaps": [
      { "skill": "Spring Boot", "current": 0.0, "target": 0.8 },
      { "skill": "SAML/IDP", "current": 0.0, "target": 0.7 }
    ],
    "estimated_total_hours": 80,
    "estimated_completion_date": "2026-06-01"
  }
}
```

---

### 9.6 NL Analytics Query
```
POST /api/v1/ai/analytics/query
```
**Auth**: Bearer token (instructor/admin)

| Field | Type | Required | Description |
|---|---|---|---|
| question | string | yes | Natural language question (e.g., "What's the average score for Module 3?") |

**Response** `200`:
```json
{
  "success": true,
  "data": {
    "answer": "The average score for Module 3 is 78.5% across 120 students.",
    "sql_query": "SELECT AVG(score) FROM submissions WHERE module_id = ...",
    "chart": {
      "type": "bar",
      "data": { ... }
    }
  }
}
```

---

### 9.7 Conversation History
```
GET    /api/v1/ai/conversations                                      # List conversations
GET    /api/v1/ai/conversations/{conversation_id}                    # Get conversation
DELETE /api/v1/ai/conversations/{conversation_id}                    # Delete conversation
```

---

## 10. Notifications Module — `/api/v1/notifications`

### 10.1 My Notifications
```
GET /api/v1/notifications?unread_only=true&type=in_app&page=1&page_size=20
```

**Response** `200`:
```json
{
  "success": true,
  "data": {
    "items": [
      {
        "id": "uuid",
        "type": "in_app",
        "category": "course_update",
        "title": "New lesson available",
        "body": "Module 3, Lesson 5 has been published",
        "action_url": "/courses/uuid/lessons/uuid",
        "is_read": false,
        "created_at": "2026-03-03T10:00:00Z"
      }
    ],
    "unread_count": 5,
    "total": 42
  }
}
```

---

### 10.2 Mark Read
```
POST /api/v1/notifications/mark-read
```
| Field | Type | Required | Description |
|---|---|---|---|
| notification_ids | uuid[] | yes | IDs to mark as read (`["all"]` for all) |

---

### 10.3 Notification Preferences
```
GET  /api/v1/notifications/preferences
PUT  /api/v1/notifications/preferences
```

**Preferences schema**:
```json
{
  "email": { "enabled": true, "categories": ["course_update", "grade_posted", "deadline_reminder"] },
  "push": { "enabled": true, "categories": ["deadline_reminder", "badge_earned"] },
  "in_app": { "enabled": true, "categories": ["all"] },
  "sms": { "enabled": false, "categories": [] },
  "quiet_hours": { "start": "22:00", "end": "08:00", "timezone": "Asia/Kolkata" }
}
```

---

### 10.4 Unread Count
```
GET /api/v1/notifications/unread-count
```
**Response** `200`: `{ "success": true, "data": { "count": 5 } }`

---

### 10.5 SSE Real-time Notifications
```
GET /api/v1/notifications/stream
```
**Description**: Server-Sent Events for real-time in-app notifications.

---

## 11. Analytics Module — `/api/v1/analytics`

### 11.1 Dashboard (Admin/Instructor)
```
GET /api/v1/analytics/dashboard?period=30d&org_id=uuid
```

**Response** `200`:
```json
{
  "success": true,
  "data": {
    "overview": {
      "total_learners": 2500,
      "active_learners_30d": 1800,
      "courses_published": 45,
      "avg_completion_rate": 0.72,
      "avg_assessment_score": 78.5,
      "total_learning_hours": 15000
    },
    "trends": {
      "daily_active_learners": [{ "date": "2026-03-01", "count": 450 }],
      "completion_trend": [{ "date": "2026-03-01", "rate": 0.71 }]
    },
    "top_courses": [
      { "course_id": "uuid", "title": "...", "enrolled": 200, "completion_rate": 0.85 }
    ],
    "at_risk_learners": 45
  }
}
```

---

### 11.2 Course Analytics
```
GET /api/v1/analytics/courses/{course_id}?period=30d
```
Returns: enrollment trend, completion rate, module-wise drop-off, score distribution, avg time per lesson, feedback scores.

---

### 11.3 Learner Analytics
```
GET /api/v1/analytics/learners/{user_id}
```
Returns: courses in progress, completion history, skill radar, time trend, assessment scores, streaks.

---

### 11.4 Skill Analytics (Corporate use-case)
```
GET /api/v1/analytics/skills?org_id=uuid
```
Returns: org-wide skill distribution, skill gaps, mastery heatmap by team/cohort.

---

### 11.5 Export Report
```
POST /api/v1/analytics/export
```
| Field | Type | Required | Description |
|---|---|---|---|
| report_type | string | yes | `learner_progress`, `course_completion`, `assessment_results`, `skill_matrix`, `attendance` |
| format | string | yes | `csv`, `pdf`, `xlsx` |
| filters | object | no | Date range, org_id, course_id, cohort_id |

**Response** `202`: `{ "task_id": "uuid", "status": "generating" }`

```
GET /api/v1/analytics/export/{task_id}
```
Returns download URL when ready.

---

### 11.6 Attendance (Academic use-case)
```
GET  /api/v1/analytics/attendance?course_id=uuid&date=2026-03-03
POST /api/v1/analytics/attendance
```
| Field | Type | Required | Description |
|---|---|---|---|
| course_id | uuid | yes | Course |
| date | date | yes | Attendance date |
| records | object[] | yes | `[{ user_id, status: "present"|"absent"|"late"|"excused" }]` |

---

## 12. Content Management Module — `/api/v1/content`

### 12.1 Upload Content
```
POST /api/v1/content/upload
```
**Auth**: Bearer token (instructor/admin)
**Content-Type**: `multipart/form-data`

| Field | Type | Required | Description |
|---|---|---|---|
| file | file | yes | Video, PDF, SCORM zip, H5P |
| content_type | string | yes | `video`, `pdf`, `scorm`, `h5p`, `image`, `document` |
| title | string | no | Display title |
| course_id | uuid | no | Associate with course |

**Response** `202`:
```json
{
  "success": true,
  "data": {
    "content_id": "uuid",
    "upload_status": "processing",
    "task_id": "uuid",
    "presigned_url": "https://..."
  }
}
```

---

### 12.2 Get Presigned Upload URL (large files)
```
POST /api/v1/content/presigned-url
```
| Field | Type | Required | Description |
|---|---|---|---|
| filename | string | yes | Original filename |
| content_type | string | yes | MIME type |
| size_bytes | int | yes | File size |

**Response** `200`:
```json
{
  "success": true,
  "data": {
    "upload_url": "https://minio...",
    "content_id": "uuid",
    "expires_in": 3600
  }
}
```

---

### 12.3 Content Processing Status
```
GET /api/v1/content/{content_id}/status
```
Returns processing stage: `uploaded`, `processing`, `transcoding`, `indexing`, `ready`, `failed`.

---

### 12.4 SCORM Package Import
```
POST /api/v1/content/scorm/import
```
Uploads SCORM 1.2/2004 package, validates manifest, extracts content, creates lesson entries.

---

### 12.5 Other Content Endpoints
```
GET    /api/v1/content?type=video&course_id=uuid                     # List content
GET    /api/v1/content/{content_id}                                   # Get content metadata
DELETE /api/v1/content/{content_id}                                   # Delete content
GET    /api/v1/content/{content_id}/download                          # Get presigned download URL
GET    /api/v1/content/{content_id}/stream                            # Video streaming (HLS)
GET    /api/v1/content/{content_id}/transcript                        # Auto-generated transcript
```

---

## 13. Billing Module — `/api/v1/billing`

### 13.1 Plans
```
GET /api/v1/billing/plans                                             # List available plans
GET /api/v1/billing/plans/{plan_id}                                   # Plan details
```

**Plan response**:
```json
{
  "id": "uuid",
  "name": "Enterprise",
  "billing_period": "annual",
  "price_cents": 9900,
  "currency": "USD",
  "features": {
    "max_learners": 500,
    "max_courses": 100,
    "ai_features": true,
    "labs_enabled": true,
    "proctoring_enabled": true,
    "custom_branding": true,
    "sso_enabled": true,
    "api_access": true
  }
}
```

---

### 13.2 Subscriptions
```
GET  /api/v1/billing/subscriptions/current                           # Current org subscription
POST /api/v1/billing/subscriptions                                    # Create/change subscription
POST /api/v1/billing/subscriptions/cancel                             # Cancel subscription
```

---

### 13.3 Stripe Webhook
```
POST /api/v1/billing/webhooks/stripe
```
**Auth**: Stripe webhook signature verification (not JWT)
Handles: `invoice.paid`, `invoice.payment_failed`, `customer.subscription.updated`, `customer.subscription.deleted`

---

### 13.4 Invoices
```
GET /api/v1/billing/invoices                                          # List invoices
GET /api/v1/billing/invoices/{invoice_id}/download                    # Download PDF
```

---

### 13.5 Usage
```
GET /api/v1/billing/usage?period=current                              # Current period usage
```
Returns: learner count, storage used, AI tokens consumed, lab hours used.

---

### 13.6 Licenses (seat management)
```
GET  /api/v1/billing/licenses                                         # List license allocations
POST /api/v1/billing/licenses/assign                                  # Assign license to user
POST /api/v1/billing/licenses/revoke                                  # Revoke license
```

---

## 14. Gamification Module — `/api/v1/gamification`

### 14.1 Leaderboard
```
GET /api/v1/gamification/leaderboard?scope=org&period=weekly&limit=50
```

| Param | Type | Required | Description |
|---|---|---|---|
| scope | string | no | `org`, `course`, `cohort` (default: org) |
| scope_id | uuid | no | Course/cohort ID if scope != org |
| period | string | no | `weekly`, `monthly`, `all_time` (default: weekly) |
| limit | int | no | Results count (default 50) |

**Response** `200`:
```json
{
  "success": true,
  "data": {
    "entries": [
      {
        "rank": 1,
        "user_id": "uuid",
        "name": "Alice Smith",
        "avatar_url": "...",
        "xp": 4500,
        "level": 12,
        "streak_days": 15,
        "badges_count": 8
      }
    ],
    "my_rank": 23,
    "my_xp": 2100,
    "period": "weekly"
  }
}
```

---

### 14.2 XP History
```
GET /api/v1/gamification/xp/me?period=30d
```
Returns daily XP breakdown with sources (lesson, assessment, streak bonus, etc.).

---

### 14.3 Achievements
```
GET /api/v1/gamification/achievements                                 # All available achievements
GET /api/v1/gamification/achievements/me                              # My achievements
```

**Achievement response**:
```json
{
  "id": "uuid",
  "name": "First Blood",
  "description": "Complete your first lesson",
  "icon_url": "...",
  "xp_reward": 50,
  "is_earned": true,
  "earned_at": "2026-02-01T10:00:00Z",
  "progress": { "current": 1, "target": 1 }
}
```

---

### 14.4 Challenges
```
GET /api/v1/gamification/challenges                                   # Active challenges
GET /api/v1/gamification/challenges/{challenge_id}                    # Challenge details + progress
```

**Challenge**: Time-limited group challenges (e.g., "Complete 5 lessons this week").

---

## Common Error Responses

All errors follow this format:
```json
{
  "success": false,
  "data": null,
  "message": "Human-readable error description"
}
```

| Status | Meaning |
|---|---|
| 400 | Bad request — invalid input |
| 401 | Unauthorized — missing or invalid token |
| 403 | Forbidden — insufficient permissions |
| 404 | Not found — resource doesn't exist |
| 409 | Conflict — duplicate resource |
| 422 | Validation error — invalid field values |
| 429 | Rate limited — too many requests |
| 500 | Internal server error |

---

## Authentication Roles & Permissions

| Role | Capabilities |
|---|---|
| `super_admin` | Everything + cross-org management |
| `org_admin` | Manage own org: users, courses, billing, analytics |
| `instructor` | Create/manage courses, grade, view enrolled learner analytics |
| `learner` | Enroll, learn, take assessments, view own progress |

---

## Rate Limits

| Endpoint Pattern | Limit |
|---|---|
| `/api/v1/auth/login` | 5 req/min per IP |
| `/api/v1/ai/*` | 30 req/min per user |
| `/api/v1/labs/sessions/start` | 5 req/hour per user |
| General API | 100 req/min per user |
| Webhooks | 1000 req/min per IP |

---

## Webhook Events (Outbound)

For integrations, the platform can send outbound webhooks:
```
POST /api/v1/webhooks/configure
```

Available events:
- `user.created`, `user.updated`
- `enrollment.created`, `enrollment.completed`
- `assessment.submitted`, `assessment.graded`
- `course.published`, `course.completed`
- `lab.started`, `lab.completed`
- `certificate.issued`
