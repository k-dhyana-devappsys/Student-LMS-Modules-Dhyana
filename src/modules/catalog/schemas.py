"""Catalog schemas — Pydantic models for courses, modules, lessons, and skill tags.

Defines the data shapes for catalog CRUD and search operations.
"""

import uuid
from datetime import datetime

from pydantic import BaseModel


class SkillTag(BaseModel):
    """Schema for skill/competency tags attached to courses and lessons.

    TODO: Add taxonomy level (e.g., Bloom's taxonomy).
    """

    id: uuid.UUID | None = None
    name: str
    category: str | None = None


class LessonSchema(BaseModel):
    """Schema for individual lesson data.

    TODO: Add content_type enum (video, text, quiz, lab, scorm).
    """

    id: uuid.UUID | None = None
    title: str
    description: str | None = None
    content_type: str = "text"  # text | video | quiz | lab | scorm
    position: int = 0
    duration_minutes: int | None = None
    is_mandatory: bool = True


class ModuleSchema(BaseModel):
    """Schema for course module (section/chapter) data.

    TODO: Add unlock rules (sequential, date-based).
    """

    id: uuid.UUID | None = None
    title: str
    description: str | None = None
    position: int = 0
    lessons: list[LessonSchema] = []


class CourseSchema(BaseModel):
    """Schema for course data in API responses.

    TODO: Add cover_image_url, estimated_duration, difficulty_level.
    """

    id: uuid.UUID | None = None
    title: str
    description: str | None = None
    status: str = "draft"  # draft | published | archived
    category: str | None = None
    difficulty_level: str = "beginner"  # beginner | intermediate | advanced
    estimated_hours: float | None = None
    skills: list[SkillTag] = []
    modules: list[ModuleSchema] = []
    created_at: datetime | None = None
    updated_at: datetime | None = None


class CourseCreateRequest(BaseModel):
    """Schema for creating a new course.

    TODO: Validate title length, category enum.
    """

    title: str
    description: str | None = None
    category: str | None = None
    difficulty_level: str = "beginner"
    skill_ids: list[uuid.UUID] = []
