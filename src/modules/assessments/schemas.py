"""Assessments schemas — Pydantic models for quizzes, questions, submissions, and grades.

Defines the data shapes for assessment management and grading workflows.
"""

import uuid
from datetime import datetime

from pydantic import BaseModel


class OptionSchema(BaseModel):
    """Schema for a single answer option in a question.

    TODO: Add media attachment support.
    """

    id: uuid.UUID | None = None
    text: str
    is_correct: bool = False
    position: int = 0


class QuestionSchema(BaseModel):
    """Schema for an assessment question.

    TODO: Support multiple question types (MCQ, true/false, short answer, essay, code).
    """

    id: uuid.UUID | None = None
    text: str
    question_type: str = "multiple_choice"  # multiple_choice | true_false | short_answer | essay | code
    points: float = 1.0
    position: int = 0
    options: list[OptionSchema] = []
    explanation: str | None = None


class QuizSchema(BaseModel):
    """Schema for a quiz/assessment definition.

    TODO: Add time limit, attempt limit, randomization settings.
    """

    id: uuid.UUID | None = None
    title: str
    description: str | None = None
    lesson_id: uuid.UUID | None = None
    time_limit_minutes: int | None = None
    max_attempts: int = 1
    passing_score: float = 70.0
    randomize_questions: bool = False
    questions: list[QuestionSchema] = []


class SubmissionSchema(BaseModel):
    """Schema for a learner's assessment submission.

    TODO: Add timestamp validation, prevent submission after deadline.
    """

    id: uuid.UUID | None = None
    assessment_id: uuid.UUID
    user_id: uuid.UUID
    answers: list[dict] = []  # [{question_id, selected_option_ids or text_answer}]
    submitted_at: datetime | None = None
    attempt_number: int = 1


class GradeSchema(BaseModel):
    """Schema for grading results.

    TODO: Add per-question feedback, rubric-level breakdown.
    """

    id: uuid.UUID | None = None
    submission_id: uuid.UUID
    score: float = 0.0
    max_score: float = 100.0
    percentage: float = 0.0
    passed: bool = False
    feedback: str | None = None
    graded_by: str = "auto"  # auto | instructor_id
    graded_at: datetime | None = None


class RubricSchema(BaseModel):
    """Schema for a grading rubric.

    TODO: Add criteria levels with descriptions and point ranges.
    """

    id: uuid.UUID | None = None
    name: str
    description: str | None = None
    criteria: list[dict] = []  # [{name, description, max_points, levels: [...]}]
