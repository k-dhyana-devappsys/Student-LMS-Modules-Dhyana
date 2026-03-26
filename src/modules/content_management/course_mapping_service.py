
import uuid

from fastapi import HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from src.modules.content_management.career_repository import (
    CareerCourseRepository,
    CourseMappingRepository,
)
from src.modules.content_management.academic_repository import (
    SyllabusCourseRepository,
    SyllabusCompletionRepository,
)
from src.modules.content_management.schemas import (
    CourseMappingCreate,
    CourseMappingResponse,
)
from src.modules.content_management.exceptions import (
    CareerCourseNotFoundError,
    SyllabusCourseNotFoundError,
    CourseMappingNotFoundError,
)
from src.shared.exceptions import AppException

_VALID_RELATIONSHIP_TYPES = {"covers", "foundation", "partial"}


class CourseMappingService:
    def __init__(self, db: AsyncSession) -> None:
        self._repo = CourseMappingRepository(db)
        self._career_course_repo = CareerCourseRepository(db)
        self._syllabus_course_repo = SyllabusCourseRepository(db)
        self._completion_repo = SyllabusCompletionRepository(db)

    async def create(self, payload: CourseMappingCreate) -> CourseMappingResponse:
        """Link a career course to a syllabus prerequisite."""
        if payload.relationship_type not in _VALID_RELATIONSHIP_TYPES:
            raise AppException(
                message=f"Invalid relationship_type '{payload.relationship_type}'. Must be one of {_VALID_RELATIONSHIP_TYPES}.",
                error_code="INVALID_RELATIONSHIP",
                status_code=422
            )

        # Guard: career course must exist
        career_course = await self._career_course_repo.get_by_id(payload.career_course_id)
        if not career_course:
            raise CareerCourseNotFoundError(str(payload.career_course_id))

        # Guard: syllabus course must exist
        syllabus_course = await self._syllabus_course_repo.get_by_id(payload.syllabus_course_id)
        if not syllabus_course:
            raise SyllabusCourseNotFoundError(str(payload.syllabus_course_id))

        # Duplicate check — silently return existing
        existing_mappings = await self._repo.get_prerequisites(payload.career_course_id)
        for m in existing_mappings:
            if m.syllabus_course_id == payload.syllabus_course_id:
                return CourseMappingResponse.model_validate(m)

        mapping = await self._repo.create(payload.model_dump())
        return CourseMappingResponse.model_validate(mapping)

    async def get(self, mapping_id: uuid.UUID) -> CourseMappingResponse:
        mapping = await self._repo.get_by_id(mapping_id)
        if not mapping:
            raise CourseMappingNotFoundError(str(mapping_id))
        return CourseMappingResponse.model_validate(mapping)

    async def list_prerequisites(self, career_course_id: uuid.UUID) -> list[CourseMappingResponse]:
        """All syllabus prerequisites mapped to a career course."""
        mappings = await self._repo.get_prerequisites(career_course_id)
        return [CourseMappingResponse.model_validate(m) for m in mappings]

    async def list_prerequisites_with_completion(self, career_course_id: uuid.UUID, user_id: uuid.UUID) -> list[dict]:
        """Return prerequisites split into completed vs pending for a student."""
        # Guard: career course must exist
        course = await self._career_course_repo.get_by_id(career_course_id)
        if not course:
            raise CareerCourseNotFoundError(str(career_course_id))

        completed_ids = await self._completion_repo.list_completed_course_ids(user_id)
        return await self._repo.get_prerequisites_with_completion(career_course_id, completed_ids)

    async def delete(self, career_course_id: uuid.UUID, syllabus_course_id: uuid.UUID) -> None:
        """Remove a specific prerequisite link between a career and syllabus course."""
        deleted = await self._repo.delete_mapping(career_course_id, syllabus_course_id)
        if not deleted:
            raise CourseMappingNotFoundError(f"{career_course_id}/{syllabus_course_id}")