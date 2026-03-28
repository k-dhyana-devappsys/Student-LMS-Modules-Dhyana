<<<<<<< HEAD
"""Users schemas — Pydantic models for user profiles, orgs, cohorts, and skill search.

Defines request/response shapes for all user-management endpoints.
=======
"""Users schemas — Pydantic models for user profiles, learner preferences, and cohorts.

Defines request/response shapes for user management endpoints.
>>>>>>> 3c40219 (chore: initial commit)
"""

import uuid
from datetime import datetime
<<<<<<< HEAD
from typing import Any, Literal

from pydantic import BaseModel, EmailStr, Field

from src.modules.users.models import UserRole


# ---------------------------------------------------------------------------
# User schemas
# ---------------------------------------------------------------------------
=======
from typing import Optional

from pydantic import BaseModel, EmailStr
>>>>>>> 3c40219 (chore: initial commit)


class UserProfile(BaseModel):
    """Schema for user profile data in API responses.

<<<<<<< HEAD
    Maps User ORM fields to the API surface.
    Note: org_id on the User model is exposed as organization_id here.
    """

    id: str | uuid.UUID
=======
    TODO: Add computed fields for full_name, avatar_url.
    """

    id: uuid.UUID
>>>>>>> 3c40219 (chore: initial commit)
    email: EmailStr
    first_name: str
    last_name: str
    is_active: bool = True
<<<<<<< HEAD
    organization_id: str | uuid.UUID | None = Field(None, alias="org_id")
    role: UserRole = UserRole.learner
    phone_number: str | None = None
    batch: str | None = None
    roll_number: str | None = None
    created_at: datetime | None = None

    model_config = {"populate_by_name": True, "from_attributes": True}

    @classmethod
    def from_user(cls, user) -> "UserProfile":
        """Construct UserProfile from a User ORM instance.

        Resolves role from the loaded roles relationship (first role name).
        Roles must be eagerly loaded before calling this.
        """
        role_name = user.roles[0].name if user.roles else None
        return cls(
            id=user.id,
            email=user.email,
            first_name=user.first_name,
            last_name=user.last_name,
            is_active=user.is_active,
            org_id=user.organization_id,
            role=role_name,
            phone_number=user.phone_number,
            batch=user.batch,
            roll_number=user.roll_number,
            created_at=user.created_at,
        )


class PaginatedUsersResponse(BaseModel):
    """Paginated wrapper for user listing responses."""

    items: list[UserProfile]
    total: int
    page: int
    page_size: int
    total_pages: int

=======
    organization_id: uuid.UUID | None = None
    role: str | None = None
    created_at: datetime | None = None

>>>>>>> 3c40219 (chore: initial commit)

class UserCreateRequest(BaseModel):
    """Schema for creating a new user.

<<<<<<< HEAD
    password is optional — a random password is generated when omitted and
    an invitation e-mail is sent to the new user.
=======
    TODO: Add password strength validation.
>>>>>>> 3c40219 (chore: initial commit)
    """

    email: EmailStr
    first_name: str
    last_name: str
<<<<<<< HEAD
    role: UserRole = UserRole.learner
    password: str | None = None          # generates random + sends email if omitted
    phone_number: str | None = Field(None, pattern="^[0-9]{10,15}$")
    batch: str | None = None
    roll_number: str | None = None
    org_id: str | uuid.UUID | None = None
    cohort_ids: list[uuid.UUID] = []


class UserUpdateRequest(BaseModel):
    """Schema for partially updating a user profile. All fields optional."""
=======
    password: str
    role: str = "learner"
    organization_id: uuid.UUID | None = None


class UserUpdateRequest(BaseModel):
    """Schema for updating an existing user profile.

    TODO: All fields optional for partial updates.
    """
>>>>>>> 3c40219 (chore: initial commit)

    first_name: str | None = None
    last_name: str | None = None
    is_active: bool | None = None
<<<<<<< HEAD
    profile: dict[str, Any] | None = None            # bio, avatar_url, timezone, language …
    learner_preferences: dict[str, Any] | None = None  # email_notifications, dark_mode …


# ---------------------------------------------------------------------------
# Learner preferences
# ---------------------------------------------------------------------------


class LearnerPreferences(BaseModel):
    """Schema for learner-specific preferences and settings."""
=======
    organization_id: uuid.UUID | None = None


class LearnerPreferences(BaseModel):
    """Schema for learner-specific preferences and settings.

    TODO: Add fields for language, timezone, notification preferences, learning pace.
    """
>>>>>>> 3c40219 (chore: initial commit)

    language: str = "en"
    timezone: str = "UTC"
    email_notifications: bool = True
    dark_mode: bool = False
    learning_pace: str = "standard"  # slow | standard | fast


<<<<<<< HEAD
# ---------------------------------------------------------------------------
# Bulk-import schemas
# ---------------------------------------------------------------------------


class BulkImportTask(BaseModel):
    """Async task reference returned immediately after a bulk-import upload (HTTP 202)."""

    task_id: uuid.UUID
    total_rows: int
    status: str = "processing"


class BulkImportErrorDetail(BaseModel):
    """Per-row error detail for bulk import status."""

    row: int
    email: str
    error: str


class BulkImportStatus(BaseModel):
    """Detailed status of an in-progress or completed bulk-import task."""

    task_id: uuid.UUID
    status: Literal["processing", "completed", "failed"] = "processing"
    total_rows: int = 0
    created: int = 0
    skipped: int = 0
    failed: int = 0
    errors: list[BulkImportErrorDetail] = []


# Keep a minimal BulkImportResult alias for internal service use
class BulkImportResult(BaseModel):
    """Internal result of processing one bulk-import CSV (not the HTTP response)."""

    total_rows: int = 0
    created: int = 0
    skipped: int = 0
    errors: list[str] = []


# ---------------------------------------------------------------------------
# Organization schemas
# ---------------------------------------------------------------------------


class OrganizationSchema(BaseModel):
    """Response schema for an organization."""

    id: uuid.UUID
    name: str
    slug: str
    parent_id: uuid.UUID | None = None
    description: str | None = None
    is_active: bool = True
    created_at: datetime | None = None

    model_config = {"from_attributes": True}

    @classmethod
    def from_org(cls, org) -> "OrganizationSchema":
        return cls(
            id=org.id,
            name=org.name,
            slug=org.slug,
            parent_id=org.parent_id,
            description=org.description,
            is_active=org.is_active,
            created_at=org.created_at,
        )


class OrganizationCreateRequest(BaseModel):
    """Payload for creating an organization."""

    name: str
    slug: str
    parent_org_id: uuid.UUID | None = None
    description: str | None = None
    logo_url: str | None = None
    settings: dict[str, Any] | None = None


class OrganizationUpdateRequest(BaseModel):
    """Payload for partially updating an organization."""

    name: str | None = None
    slug: str | None = None
    parent_org_id: uuid.UUID | None = None
    description: str | None = None
    logo_url: str | None = None
    settings: dict[str, Any] | None = None
    is_active: bool | None = None


class PaginatedOrgsResponse(BaseModel):
    """Paginated wrapper for organization listing."""

    items: list[OrganizationSchema]
    total: int
    page: int
    page_size: int
    total_pages: int


# ---------------------------------------------------------------------------
# Cohort schemas
# ---------------------------------------------------------------------------


class CohortSchema(BaseModel):
    """Schema for a cohort."""
=======
class CohortSchema(BaseModel):
    """Schema for learner cohort data.

    TODO: Add enrollment window, capacity limits.
    """
>>>>>>> 3c40219 (chore: initial commit)

    id: uuid.UUID | None = None
    name: str
    description: str | None = None
    organization_id: uuid.UUID | None = None
    max_capacity: int | None = None
    start_date: datetime | None = None
    end_date: datetime | None = None
<<<<<<< HEAD
    is_active: bool = True
    member_count: int = 0

    model_config = {"from_attributes": True}

    @classmethod
    def from_cohort(cls, cohort, member_count: int = 0) -> "CohortSchema":
        return cls(
            id=cohort.id,
            name=cohort.name,
            description=cohort.description,
            organization_id=cohort.organization_id,
            max_capacity=cohort.max_capacity,
            start_date=cohort.start_date,
            end_date=cohort.end_date,
            is_active=cohort.is_active,
            member_count=member_count,
        )


class CohortCreateRequest(BaseModel):
    """Payload for creating a cohort."""

    name: str
    description: str | None = None
    organization_id: uuid.UUID | None = Field(None, alias="org_id")
    instructor_id: uuid.UUID | None = None
    max_capacity: int | None = None
    start_date: datetime | None = None
    end_date: datetime | None = None

    model_config = {"populate_by_name": True}


class CohortUpdateRequest(BaseModel):
    """Payload for partially updating a cohort."""

    organization_id: uuid.UUID | None = Field(None, alias="org_id")
    instructor_id: uuid.UUID | None = None
    max_capacity: int | None = None
    start_date: datetime | None = None
    end_date: datetime | None = None
    is_active: bool | None = None

    model_config = {"populate_by_name": True}


class CohortMemberRequest(BaseModel):
    """Payload for adding members to a cohort."""

    user_ids: list[uuid.UUID]
    role: str = "member"


class UserCohortsResponse(BaseModel):
    """Response wrapper for a user's cohort list."""

    user_id: uuid.UUID
    cohorts: list[CohortSchema]


class PaginatedCohortsResponse(BaseModel):
    """Paginated wrapper for cohort listing."""

    items: list[CohortSchema]
    total: int
    page: int
    page_size: int
    total_pages: int


# ---------------------------------------------------------------------------
# Organization tree schemas
# ---------------------------------------------------------------------------


class OrgTreeNode(BaseModel):
    """Recursive node in the organization hierarchy tree."""

    id: uuid.UUID
    name: str
    slug: str
    parent_id: uuid.UUID | None = None
    description: str | None = None
    is_active: bool = True
    depth: int = 0
    children: list["OrgTreeNode"] = []


OrgTreeNode.model_rebuild()  # required for self-referential model


class OrgTreeResponse(BaseModel):
    """Response wrapper for the organization tree endpoint."""

    roots: list[OrgTreeNode]


# ---------------------------------------------------------------------------
# Skill search schemas
# ---------------------------------------------------------------------------


class UserSkillMatch(BaseModel):
    """A single user result from the skill-search endpoint."""

    user_id: uuid.UUID
    email: str
    first_name: str
    last_name: str
    organization_id: uuid.UUID | None = None
    matched_skills: list[dict[str, Any]] = []   # [{skill, mastery}]


class SkillSearchResponse(BaseModel):
    """Response for GET /search-by-skills."""

    total: int
    users: list[UserSkillMatch]
=======


class BulkImportResult(BaseModel):
    """Schema for bulk import operation results.

    TODO: Include per-row error details.
    """

    total_rows: int = 0
    created: int = 0
    skipped: int = 0
    errors: list[str] = []
>>>>>>> 3c40219 (chore: initial commit)
