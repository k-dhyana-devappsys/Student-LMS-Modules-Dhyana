"""Assessments domain models — SQLAlchemy models for assessments, questions, submissions, and grades.

Defines the persistence layer for the assessment engine including quiz definitions,
question banks, learner submissions, grading records, and rubrics.
"""

import uuid
from datetime import datetime

from sqlalchemy import Boolean, DateTime, Float, ForeignKey, Integer, String, Text, func
from sqlalchemy.dialects.postgresql import UUID, JSONB
from sqlalchemy.orm import Mapped, mapped_column

from src.shared.base_model import BaseModel


class Assessment(BaseModel):
    """Assessment definition — a quiz, exam, or assignment attached to a lesson.

    TODO: Add relationships to questions, submissions.
    """

    __tablename__ = "assessments"

    title: Mapped[str] = mapped_column(String(300), nullable=False)
    description: Mapped[str | None] = mapped_column(Text, nullable=True)
    lesson_id: Mapped[uuid.UUID | None] = mapped_column(
        UUID(as_uuid=True), ForeignKey("lessons.id"), nullable=True
    )
    assessment_type: Mapped[str] = mapped_column(String(30), default="quiz", nullable=False)
    time_limit_minutes: Mapped[int | None] = mapped_column(Integer, nullable=True)
    max_attempts: Mapped[int] = mapped_column(Integer, default=1, nullable=False)
    passing_score: Mapped[float] = mapped_column(Float, default=70.0, nullable=False)
    randomize_questions: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    total_points: Mapped[float] = mapped_column(Float, default=0.0, nullable=False)

    # TODO: Add relationships
    # questions = relationship("Question", back_populates="assessment")


class Question(BaseModel):
    """A single question within an assessment.

    TODO: Add support for question pools and randomization.
    """

    __tablename__ = "questions"

    assessment_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("assessments.id"), nullable=False
    )
    text: Mapped[str] = mapped_column(Text, nullable=False)
    question_type: Mapped[str] = mapped_column(String(30), default="multiple_choice", nullable=False)
    points: Mapped[float] = mapped_column(Float, default=1.0, nullable=False)
    position: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    explanation: Mapped[str | None] = mapped_column(Text, nullable=True)
    extended_metadata: Mapped[dict | None] = mapped_column(JSONB, nullable=True)


    # TODO: Add relationships
    # options = relationship("Option", back_populates="question")


class Option(BaseModel):
    """An answer option for a question (for MCQ and similar types).

    TODO: Add media attachment support.
    """

    __tablename__ = "options"

    question_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("questions.id"), nullable=False
    )
    text: Mapped[str] = mapped_column(Text, nullable=False)
    is_correct: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    position: Mapped[int] = mapped_column(Integer, default=0, nullable=False)


class Submission(BaseModel):
    """A learner's submitted answers for an assessment.

    TODO: Add IP address tracking for proctoring integration.
    """

    __tablename__ = "submissions"

    assessment_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("assessments.id"), nullable=False
    )
    user_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("users.id"), nullable=False
    )
    answers: Mapped[dict | None] = mapped_column(JSONB, nullable=True)
    attempt_number: Mapped[int] = mapped_column(Integer, default=1, nullable=False)
    submitted_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), nullable=False
    )
    status: Mapped[str] = mapped_column(String(20), default="submitted", nullable=False)


class Grade(BaseModel):
    """Grading record for a submission.

    TODO: Add per-question grade breakdown.
    """

    __tablename__ = "grades"

    submission_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("submissions.id"), unique=True, nullable=False
    )
    score: Mapped[float] = mapped_column(Float, default=0.0, nullable=False)
    max_score: Mapped[float] = mapped_column(Float, default=100.0, nullable=False)
    percentage: Mapped[float] = mapped_column(Float, default=0.0, nullable=False)
    passed: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    feedback: Mapped[str | None] = mapped_column(Text, nullable=True)
    graded_by: Mapped[str] = mapped_column(String(50), default="auto", nullable=False)
    graded_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), nullable=False
    )


class Rubric(BaseModel):
    """Grading rubric definition for manual assessment.

    TODO: Add rubric criteria as a separate model for normalization.
    """

    __tablename__ = "rubrics"

    name: Mapped[str] = mapped_column(String(200), nullable=False)
    description: Mapped[str | None] = mapped_column(Text, nullable=True)
    criteria: Mapped[dict | None] = mapped_column(JSONB, nullable=True)
    assessment_id: Mapped[uuid.UUID | None] = mapped_column(
        UUID(as_uuid=True), ForeignKey("assessments.id"), nullable=True
    )
