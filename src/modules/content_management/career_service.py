
import uuid

from fastapi import HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from src.modules.content_management.career_repository import (
    CareerPathRepository,
    CareerStageRepository,
    CareerCourseRepository,
    CareerCourseTopicRepository,
    UserCareerPathRepository,
    CareerCourseProgressRepository,
)
from src.modules.content_management.schemas import (
    CareerPathCreate,
    CareerPathResponse,
    CareerStageCreate,
    CareerStageResponse,
    CareerCourseCreate,
    CareerCourseResponse,
    CareerCourseTopicCreate,
    CareerCourseTopicResponse,
    UserCareerPathCreate,
    UserCareerPathResponse,
    CareerCourseProgressUpdate,
    CareerCourseProgressResponse,
)
from src.modules.content_management.exceptions import (
    CareerPathNotFoundError,
    CareerStageNotFoundError,
    CareerCourseNotFoundError,
    CareerTopicNotFoundError,
)

class CareerPathService:
    def __init__(self, db: AsyncSession) -> None:
        self._repo = CareerPathRepository(db)

    async def create(self, payload: CareerPathCreate) -> CareerPathResponse:
        # Duplicate slug — silently return existing
        existing = await self._repo.get_by_slug(payload.slug)
        if existing:
            return CareerPathResponse.model_validate(existing)

        path = await self._repo.create(payload.model_dump())
        return CareerPathResponse.model_validate(path)

    async def get(self, path_id: uuid.UUID) -> CareerPathResponse:
        path = await self._repo.get_by_id(path_id)
        if not path:
            raise CareerPathNotFoundError(str(path_id))
        return CareerPathResponse.model_validate(path)

    async def get_by_slug(self, slug: str) -> CareerPathResponse:
        path = await self._repo.get_by_slug(slug)
        if not path:
            raise CareerPathNotFoundError(slug)
        return CareerPathResponse.model_validate(path)

    async def list_all(self, page: int = 1, page_size: int = 20) -> dict:
        return await self._repo.list_paths(page=page, page_size=page_size)

    async def update(self, path_id: uuid.UUID, payload: CareerPathCreate) -> CareerPathResponse:
        data = payload.model_dump(exclude_unset=True)
        path = await self._repo.update(path_id, data)
        if not path:
            raise CareerPathNotFoundError(str(path_id))
        return CareerPathResponse.model_validate(path)

    async def delete(self, path_id: uuid.UUID) -> None:
        deleted = await self._repo.soft_delete(path_id)
        if not deleted:
            raise CareerPathNotFoundError(str(path_id))


class CareerStageService:
    def __init__(self, db: AsyncSession) -> None:
        self._repo = CareerStageRepository(db)
        self._path_repo = CareerPathRepository(db)

    async def create(self, payload: CareerStageCreate) -> CareerStageResponse:
        # Guard: parent path must exist
        path = await self._path_repo.get_by_id(payload.career_path_id)
        if not path:
            raise CareerPathNotFoundError(str(payload.career_path_id))
        stage = await self._repo.create(payload.model_dump())
        return CareerStageResponse.model_validate(stage)

    async def get(self, stage_id: uuid.UUID) -> CareerStageResponse:
        stage = await self._repo.get_by_id(stage_id)
        if not stage:
            raise CareerStageNotFoundError(str(stage_id))
        return CareerStageResponse.model_validate(stage)

    async def list_by_path(self, career_path_id: uuid.UUID) -> list[CareerStageResponse]:
        stages = await self._repo.list_by_path(career_path_id)
        return [CareerStageResponse.model_validate(s) for s in stages]

    async def update(self, stage_id: uuid.UUID, payload: CareerStageCreate) -> CareerStageResponse:
        data = payload.model_dump(exclude_unset=True)
        stage = await self._repo.update(stage_id, data)
        if not stage:
            raise CareerStageNotFoundError(str(stage_id))
        return CareerStageResponse.model_validate(stage)

    async def delete(self, stage_id: uuid.UUID) -> None:
        deleted = await self._repo.soft_delete(stage_id)
        if not deleted:
            raise CareerStageNotFoundError(str(stage_id))


class CareerCourseService:
    def __init__(self, db: AsyncSession) -> None:
        self._repo = CareerCourseRepository(db)
        self._stage_repo = CareerStageRepository(db)

    async def create(self, payload: CareerCourseCreate) -> CareerCourseResponse:
        # Guard: parent stage must exist
        stage = await self._stage_repo.get_by_id(payload.career_stage_id)
        if not stage:
            raise CareerStageNotFoundError(str(payload.career_stage_id))
        course = await self._repo.create(payload.model_dump())
        return CareerCourseResponse.model_validate(course)

    async def get(self, course_id: uuid.UUID) -> CareerCourseResponse:
        course = await self._repo.get_by_id(course_id)
        if not course:
            raise CareerCourseNotFoundError(str(course_id))
        return CareerCourseResponse.model_validate(course)

    async def list_by_stage(self, career_stage_id: uuid.UUID) -> list[CareerCourseResponse]:
        courses = await self._repo.list_by_stage(career_stage_id)
        return [CareerCourseResponse.model_validate(c) for c in courses]

    async def update(self, course_id: uuid.UUID, payload: CareerCourseCreate) -> CareerCourseResponse:
        data = payload.model_dump(exclude_unset=True)
        course = await self._repo.update(course_id, data)
        if not course:
            raise CareerCourseNotFoundError(str(course_id))
        return CareerCourseResponse.model_validate(course)

    async def delete(self, course_id: uuid.UUID) -> None:
        deleted = await self._repo.soft_delete(course_id)
        if not deleted:
            raise CareerCourseNotFoundError(str(course_id))


class CareerCourseTopicService:
    def __init__(self, db: AsyncSession) -> None:
        self._repo = CareerCourseTopicRepository(db)
        self._course_repo = CareerCourseRepository(db)

    async def create(self, payload: CareerCourseTopicCreate) -> CareerCourseTopicResponse:
        # Guard: parent course must exist
        course = await self._course_repo.get_by_id(payload.career_course_id)
        if not course:
            raise CareerCourseNotFoundError(str(payload.career_course_id))
        topic = await self._repo.create(payload.model_dump())
        return CareerCourseTopicResponse.model_validate(topic)

    async def get(self, topic_id: uuid.UUID) -> CareerCourseTopicResponse:
        topic = await self._repo.get_by_id(topic_id)
        if not topic:
            raise CareerTopicNotFoundError(str(topic_id))
        return CareerCourseTopicResponse.model_validate(topic)

    async def list_by_course(self, career_course_id: uuid.UUID) -> list[CareerCourseTopicResponse]:
        topics = await self._repo.list_by_course(career_course_id)
        return [CareerCourseTopicResponse.model_validate(t) for t in topics]

    async def update(self, topic_id: uuid.UUID, payload: CareerCourseTopicCreate) -> CareerCourseTopicResponse:
        data = payload.model_dump(exclude_unset=True)
        topic = await self._repo.update(topic_id, data)
        if not topic:
            raise CareerTopicNotFoundError(str(topic_id))
        return CareerCourseTopicResponse.model_validate(topic)

    async def delete(self, topic_id: uuid.UUID) -> None:
        deleted = await self._repo.soft_delete(topic_id)
        if not deleted:
            raise CareerTopicNotFoundError(str(topic_id))


class UserCareerPathService:
    def __init__(self, db: AsyncSession) -> None:
        self._repo = UserCareerPathRepository(db)
        self._path_repo = CareerPathRepository(db)

    async def enroll(self, payload: UserCareerPathCreate) -> UserCareerPathResponse:
        """Enroll a student in a career path."""
        existing = await self._repo.get_by_user_and_path(
            payload.user_id, payload.career_path_id
        )
        if existing:
            return UserCareerPathResponse.model_validate(existing)

        # Guard: career path must exist
        path = await self._path_repo.get_by_id(payload.career_path_id)
        if not path:
            raise CareerPathNotFoundError(str(payload.career_path_id))

        record = await self._repo.create(payload.model_dump())
        return UserCareerPathResponse.model_validate(record)

    async def get(self, record_id: uuid.UUID) -> UserCareerPathResponse:
        record = await self._repo.get_by_id(record_id)
        if not record:
            from src.shared.exceptions import NotFoundError
            raise NotFoundError(resource="UserCareerPath", identifier=str(record_id))
        return UserCareerPathResponse.model_validate(record)

    async def list_by_user(self, user_id: uuid.UUID) -> list[UserCareerPathResponse]:
        records = await self._repo.list_by_user(user_id)
        return [UserCareerPathResponse.model_validate(r) for r in records]

    async def update_status(self, record_id: uuid.UUID, new_status: str) -> UserCareerPathResponse:
        record = await self._repo.update(record_id, {"status": new_status})
        if not record:
            from src.shared.exceptions import NotFoundError
            raise NotFoundError(resource="UserCareerPath", identifier=str(record_id))
        return UserCareerPathResponse.model_validate(record)


class CareerCourseProgressService:
    def __init__(self, db: AsyncSession) -> None:
        self._repo = CareerCourseProgressRepository(db)
        self._enrollment_repo = UserCareerPathRepository(db)
        self._course_repo = CareerCourseRepository(db)

    async def update_progress(self, user_career_path_id: uuid.UUID, career_course_id: uuid.UUID, payload: CareerCourseProgressUpdate) -> CareerCourseProgressResponse:
        """Upsert progress for a student on a career course."""
        _VALID_STATUSES = {"not_started", "in_progress", "completed"}
        if payload.status not in _VALID_STATUSES:
            from src.shared.exceptions import AppException
            raise AppException(
                message=f"Invalid status '{payload.status}'. Must be one of {_VALID_STATUSES}.",
                error_code="INVALID_STATUS",
                status_code=422
            )

        # Guard: enrollment must exist
        enrollment = await self._enrollment_repo.get_by_id(user_career_path_id)
        if not enrollment:
            from src.shared.exceptions import NotFoundError
            raise NotFoundError(resource="UserCareerPath", identifier=str(user_career_path_id))

        # Guard: course must exist
        course = await self._course_repo.get_by_id(career_course_id)
        if not course:
            raise CareerCourseNotFoundError(str(career_course_id))

        record = await self._repo.upsert(
            user_career_path_id, career_course_id, payload.status
        )
        return CareerCourseProgressResponse.model_validate(record)

    async def list_by_enrollment(self, user_career_path_id: uuid.UUID) -> list[CareerCourseProgressResponse]:
        records = await self._repo.list_by_enrollment(user_career_path_id)
        return [CareerCourseProgressResponse.model_validate(r) for r in records]

    async def get_progress(self, user_career_path_id: uuid.UUID, career_course_id: uuid.UUID) -> CareerCourseProgressResponse:
        record = await self._repo.get_by_enrollment_and_course(
            user_career_path_id, career_course_id
        )
        if not record:
            from src.shared.exceptions import NotFoundError
            raise NotFoundError(resource="CareerCourseProgress", identifier=f"{user_career_path_id}/{career_course_id}")
        return CareerCourseProgressResponse.model_validate(record)
d)