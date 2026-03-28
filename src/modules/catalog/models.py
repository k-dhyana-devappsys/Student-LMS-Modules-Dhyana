"""Catalog domain models — SQLAlchemy models for courses, modules, lessons, and skills.

Defines the persistence layer for the course catalog, including hierarchical
content structure and skill tagging.
"""

import uuid

from sqlalchemy import Boolean, Float, ForeignKey, Integer, String, Text
from sqlalchemy.dialects.postgresql import UUID, JSONB
from sqlalchemy.orm import Mapped, mapped_column, relationship

from src.shared.base_model import BaseModel


class Skill(BaseModel):
    """Skill/competency tag that can be attached to courses and lessons.

    TODO: Add taxonomy categorization, proficiency levels.
    """

    __tablename__ = "skills"

    name: Mapped[str] = mapped_column(String(100), unique=True, nullable=False)
    category: Mapped[str | None] = mapped_column(String(100), nullable=True)
    description: Mapped[str | None] = mapped_column(Text, nullable=True)


class Course(BaseModel):
    """Top-level course entity — the primary unit of the catalog.

    TODO: Add relationships to modules, enrollments, skills.
    """

    __tablename__ = "courses"

    title: Mapped[str] = mapped_column(String(300), nullable=False)
    description: Mapped[str | None] = mapped_column(Text, nullable=True)
    status: Mapped[str] = mapped_column(String(20), default="draft", nullable=False)
    category: Mapped[str | None] = mapped_column(String(100), nullable=True)
    difficulty_level: Mapped[str] = mapped_column(String(20), default="beginner", nullable=False)
    estimated_hours: Mapped[float | None] = mapped_column(Float, nullable=True)
    cover_image_url: Mapped[str | None] = mapped_column(String(500), nullable=True)
    creator_id: Mapped[uuid.UUID | None] = mapped_column(
        UUID(as_uuid=True), ForeignKey("users.id"), nullable=True
    )

    # TODO: Add relationships
    # modules = relationship("Module", back_populates="course", order_by="Module.position")
    # skills = relationship("Skill", secondary="course_skills")


class Module(BaseModel):
    """Course module (section/chapter) — groups lessons in a specific order.

    TODO: Add unlock rules, completion percentage tracking.
    """

    __tablename__ = "modules"

    course_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("courses.id"), nullable=False
    )
    title: Mapped[str] = mapped_column(String(300), nullable=False)
    description: Mapped[str | None] = mapped_column(Text, nullable=True)
    position: Mapped[int] = mapped_column(Integer, default=0, nullable=False)

    # TODO: Add relationships
    # course = relationship("Course", back_populates="modules")
    # lessons = relationship("Lesson", back_populates="module", order_by="Lesson.position")


class Lesson(BaseModel):
    """Individual lesson within a module — the atomic learning unit.

    TODO: Add content type polymorphism, duration tracking.
    """

    __tablename__ = "lessons"

    module_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("modules.id"), nullable=False
    )
    title: Mapped[str] = mapped_column(String(300), nullable=False)
    description: Mapped[str | None] = mapped_column(Text, nullable=True)
    content_type: Mapped[str] = mapped_column(String(30), default="text", nullable=False)
    position: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    duration_minutes: Mapped[int | None] = mapped_column(Integer, nullable=True)
    is_mandatory: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)

    # TODO: Add relationships
    # module = relationship("Module", back_populates="lessons")
    # content = relationship("LessonContent", back_populates="lesson", uselist=False)


class LessonContent(BaseModel):
    """Content payload for a lesson — stores the actual learning material.

    TODO: Add versioning, content rendering format.
    """

    __tablename__ = "lesson_contents"

    lesson_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("lessons.id"), unique=True, nullable=False
    )
    body: Mapped[str | None] = mapped_column(Text, nullable=True)
    media_url: Mapped[str | None] = mapped_column(String(500), nullable=True)
    extended_metadata: Mapped[dict | None] = mapped_column(JSONB, nullable=True)


    # TODO: Add relationship
    # lesson = relationship("Lesson", back_populates="content")


class Prerequisite(BaseModel):
    """Course prerequisite — defines required completion before enrollment.

    TODO: Add prerequisite type (course, skill, assessment).
    """

    __tablename__ = "prerequisites"

    course_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("courses.id"), nullable=False
    )
    required_course_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("courses.id"), nullable=False
    )
    is_strict: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
