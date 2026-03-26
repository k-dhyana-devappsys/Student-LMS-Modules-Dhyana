import uuid
from typing import Any
 
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload
 
from src.shared.base_repository import BaseRepository
from src.shared.pagination import paginate_offset
from src.modules.content_management.models import (
    CareerPath,
    CareerStage,
    CareerCourse,
    CareerCourseTopic,
    UserCareerPath,
    CareerCourseProgress,
    CourseMapping,
)

class CareerPathRepository(BaseRepository[CareerPath]):
    def __init__(self, session: AsyncSession) -> None:
        super().__init__(session, CareerPath)
    
    async def create(self, data: dict[str, Any]) -> CareerPath:
        path = CareerPath(**data)
        self.session.add(path)
        await self.session.flush()
        await self.session.refresh(path)
        return path
    
    async def get_by_id(self, path_id: uuid.UUID) -> CareerPath | None:
        stmt = (
            select(CareerPath)
            .where(CareerPath.id == path_id, CareerPath.is_deleted.is_(False))
            .options(selectinload(CareerPath.stages))
        )
        result = await self.session.execute(stmt)
        return result.scalar_one_or_none()
    
    async def get_by_slug(self, slug: str) -> CareerPath | None:
        stmt = select(CareerPath).where(
            CareerPath.slug == slug,
            CareerPath.is_deleted.is_(False),
        )
        result = await self.session.execute(stmt)
        return result.scalar_one_or_none()
    
     
    async def list_all(self, *, page: int = 1, page_size: int = 20) -> dict:
        stmt = (
            select(CareerPath)
            .where(CareerPath.is_deleted.is_(False))
            .order_by(CareerPath.title)
        )
        return await paginate_offset(self.session, stmt, page=page, page_size=page_size)
    
    async def update(self, path_id: uuid.UUID, data: dict[str, Any]) -> CareerPath | None:
        path = await self.get_by_id(path_id)
        if not path:
            return None
        for field, value in data.items():
            if hasattr(path, field) and value is not None:
                setattr(path, field, value)
        await self.session.flush()
        await self.session.refresh(path)
        return path
    
    async def soft_delete(self, path_id: uuid.UUID) -> bool:
        path = await self.get_by_id(path_id)
        if not path:
            return False
        path.is_deleted = True
        await self.session.flush()
        return True


class CareerStageRepository(BaseRepository[CareerStage]):
 
    def __init__(self, session: AsyncSession) -> None:
        super().__init__(session, CareerStage)
 
    async def create(self, data: dict[str, Any]) -> CareerStage:
        stage = CareerStage(**data)
        self.session.add(stage)
        await self.session.flush()
        await self.session.refresh(stage)
        return stage
 
    async def get_by_id(self, stage_id: uuid.UUID) -> CareerStage | None:
        stmt = (
            select(CareerStage)
            .where(CareerStage.id == stage_id, CareerStage.is_deleted.is_(False))
            .options(selectinload(CareerStage.courses))
        )
        result = await self.session.execute(stmt)
        return result.scalar_one_or_none()
 
    async def list_by_path(self, career_path_id: uuid.UUID) -> list[CareerStage]:
        """All stages for a career path ordered by order_index."""
        
        stmt = (
            select(CareerStage)
            .where(
                CareerStage.career_path_id == career_path_id,
                CareerStage.is_deleted.is_(False),
            )
            .options(selectinload(CareerStage.courses))
            .order_by(CareerStage.order_index)
        )
        result = await self.session.execute(stmt)
        return list(result.scalars().all())
 
    async def update(self, stage_id: uuid.UUID, data: dict[str, Any]) -> CareerStage | None:
        stage = await self.get_by_id(stage_id)
        if not stage:
            return None
        for field, value in data.items():
            if hasattr(stage, field) and value is not None:
                setattr(stage, field, value)
        await self.session.flush()
        await self.session.refresh(stage)
        return stage
 
    async def soft_delete(self, stage_id: uuid.UUID) -> bool:
        stage = await self.get_by_id(stage_id)
        if not stage:
            return False
        stage.is_deleted = True
        await self.session.flush()
        return True
 

 
class CareerCourseRepository(BaseRepository[CareerCourse]):
 
    def __init__(self, session: AsyncSession) -> None:
        super().__init__(session, CareerCourse)
 
    async def create(self, data: dict[str, Any]) -> CareerCourse:
        course = CareerCourse(**data)
        self.session.add(course)
        await self.session.flush()
        await self.session.refresh(course)
        return course
 
    async def get_by_id(self, course_id: uuid.UUID) -> CareerCourse | None:
        stmt = (
            select(CareerCourse)
            .where(CareerCourse.id == course_id, CareerCourse.is_deleted.is_(False))
            .options(
                selectinload(CareerCourse.topics),
                selectinload(CareerCourse.course_mappings),
            )
        )
        result = await self.session.execute(stmt)
        return result.scalar_one_or_none()
 
    async def list_by_stage(self, career_stage_id: uuid.UUID) -> list[CareerCourse]:
        """All courses in a stage ordered by order_index."""

        stmt = (
            select(CareerCourse)
            .where(
                CareerCourse.career_stage_id == career_stage_id,
                CareerCourse.is_deleted.is_(False),
            )
            .options(selectinload(CareerCourse.topics))
            .order_by(CareerCourse.order_index)
        )
        result = await self.session.execute(stmt)
        return list(result.scalars().all())
 
    async def update(self, course_id: uuid.UUID, data: dict[str, Any]) -> CareerCourse | None:
        course = await self.get_by_id(course_id)
        if not course:
            return None
        for field, value in data.items():
            if hasattr(course, field) and value is not None:
                setattr(course, field, value)
        await self.session.flush()
        await self.session.refresh(course)
        return course
 
    async def soft_delete(self, course_id: uuid.UUID) -> bool:
        course = await self.get_by_id(course_id)
        if not course:
            return False
        course.is_deleted = True
        await self.session.flush()
        return True
 

 
class CareerCourseTopicRepository(BaseRepository[CareerCourseTopic]):
 
    def __init__(self, session: AsyncSession) -> None:
        super().__init__(session, CareerCourseTopic)
 
    async def create(self, data: dict[str, Any]) -> CareerCourseTopic:
        topic = CareerCourseTopic(**data)
        self.session.add(topic)
        await self.session.flush()
        await self.session.refresh(topic)
        return topic
 
    async def get_by_id(self, topic_id: uuid.UUID) -> CareerCourseTopic | None:
        stmt = select(CareerCourseTopic).where(
            CareerCourseTopic.id == topic_id,
            CareerCourseTopic.is_deleted.is_(False),
        )
        result = await self.session.execute(stmt)
        return result.scalar_one_or_none()
 
    async def list_by_course(self, career_course_id: uuid.UUID) -> list[CareerCourseTopic]:
        """All topics in a career course ordered by order_index."""

        stmt = (
            select(CareerCourseTopic)
            .where(
                CareerCourseTopic.career_course_id == career_course_id,
                CareerCourseTopic.is_deleted.is_(False),
            )
            .order_by(CareerCourseTopic.order_index)
        )
        result = await self.session.execute(stmt)
        return list(result.scalars().all())
 
    async def update(self, topic_id: uuid.UUID, data: dict[str, Any]) -> CareerCourseTopic | None:
        topic = await self.get_by_id(topic_id)
        if not topic:
            return None
        for field, value in data.items():
            if hasattr(topic, field) and value is not None:
                setattr(topic, field, value)
        await self.session.flush()
        await self.session.refresh(topic)
        return topic
 
    async def soft_delete(self, topic_id: uuid.UUID) -> bool:
        topic = await self.get_by_id(topic_id)
        if not topic:
            return False
        topic.is_deleted = True
        await self.session.flush()
        return True
 
 
class UserCareerPathRepository(BaseRepository[UserCareerPath]):
 
    def __init__(self, session: AsyncSession) -> None:
        super().__init__(session, UserCareerPath)
 
    async def create(self, data: dict[str, Any]) -> UserCareerPath:
        record = UserCareerPath(**data)
        self.session.add(record)
        await self.session.flush()
        await self.session.refresh(record)
        return record
 
    async def get_by_id(self, record_id: uuid.UUID) -> UserCareerPath | None:
        stmt = select(UserCareerPath).where(
            UserCareerPath.id == record_id,
            UserCareerPath.is_deleted.is_(False),
        )
        result = await self.session.execute(stmt)
        return result.scalar_one_or_none()
 
    async def get_by_user_and_path(self, user_id: uuid.UUID, career_path_id: uuid.UUID) -> UserCareerPath | None:
        """Check if student already enrolled in this career path."""

        stmt = select(UserCareerPath).where(
            UserCareerPath.user_id == user_id,
            UserCareerPath.career_path_id == career_path_id,
            UserCareerPath.is_deleted.is_(False),
        )
        result = await self.session.execute(stmt)
        return result.scalar_one_or_none()
 
    async def list_by_user(self, user_id: uuid.UUID) -> list[UserCareerPath]:
        """All career paths a student has enrolled in."""

        stmt = select(UserCareerPath).where(
            UserCareerPath.user_id == user_id,
            UserCareerPath.is_deleted.is_(False),
        )
        result = await self.session.execute(stmt)
        return list(result.scalars().all())
 
    async def update_status(self, record_id: uuid.UUID, status: str) -> UserCareerPath | None:
        record = await self.get_by_id(record_id)
        if not record:
            return None
        record.status = status
        await self.session.flush()
        return record
    
 
class CareerCourseProgressRepository(BaseRepository[CareerCourseProgress]):
 
    def __init__(self, session: AsyncSession) -> None:
        super().__init__(session, CareerCourseProgress)
 
    async def create(self, data: dict[str, Any]) -> CareerCourseProgress:
        record = CareerCourseProgress(**data)
        self.session.add(record)
        await self.session.flush()
        await self.session.refresh(record)
        return record
 
    async def get_by_enrollment_and_course(self, user_career_path_id: uuid.UUID, career_course_id: uuid.UUID) -> CareerCourseProgress | None:
        stmt = select(CareerCourseProgress).where(
            CareerCourseProgress.user_career_path_id == user_career_path_id,
            CareerCourseProgress.career_course_id == career_course_id,
            CareerCourseProgress.is_deleted.is_(False),
        )
        result = await self.session.execute(stmt)
        return result.scalar_one_or_none()
 
    async def list_by_enrollment(self, user_career_path_id: uuid.UUID) -> list[CareerCourseProgress]:
        """All progress records for a student's career path enrollment."""

        stmt = select(CareerCourseProgress).where(
            CareerCourseProgress.user_career_path_id == user_career_path_id,
            CareerCourseProgress.is_deleted.is_(False),
        )
        result = await self.session.execute(stmt)
        return list(result.scalars().all())
 
    async def upsert(self,user_career_path_id: uuid.UUID,career_course_id: uuid.UUID,status: str,) -> CareerCourseProgress:
        """Update if exists, create if not — avoids duplicate progress rows."""

        existing = await self.get_by_enrollment_and_course(
            user_career_path_id, career_course_id
        )
        if existing:
            existing.status = status
            await self.session.flush()
            return existing
        return await self.create({
            "user_career_path_id": user_career_path_id,
            "career_course_id": career_course_id,
            "status": status,
        })
    
 
class CourseMappingRepository(BaseRepository[CourseMapping]):
 
    def __init__(self, session: AsyncSession) -> None:
        super().__init__(session, CourseMapping)
 
    async def create(self, data: dict[str, Any]) -> CourseMapping:
        mapping = CourseMapping(**data)
        self.session.add(mapping)
        await self.session.flush()
        await self.session.refresh(mapping)
        return mapping
 
    async def get_by_id(self, mapping_id: uuid.UUID) -> CourseMapping | None:
        stmt = select(CourseMapping).where(
            CourseMapping.id == mapping_id,
            CourseMapping.is_deleted.is_(False),
        )
        result = await self.session.execute(stmt)
        return result.scalar_one_or_none()
 
    async def get_prerequisites(self, career_course_id: uuid.UUID) -> list[CourseMapping]:
        """All syllabus prerequisites for a career course."""

        stmt = select(CourseMapping).where(
            CourseMapping.career_course_id == career_course_id,
            CourseMapping.is_deleted.is_(False),
        )
        result = await self.session.execute(stmt)
        return list(result.scalars().all())
 
    async def get_prerequisites_with_completion(self, career_course_id: uuid.UUID, completed_ids: list[uuid.UUID]) -> list[dict]:
        """Return prerequisites split into completed vs pending for a student.
 
        This powers the 'you already know this from college' view.
        completed_ids comes from SyllabusCompletionRepository.list_completed_course_ids().
        """

        mappings = await self.get_prerequisites(career_course_id)
        result = []
        for m in mappings:
            result.append({
                "syllabus_course_id": m.syllabus_course_id,
                "relationship_type": m.relationship_type,
                "status": "completed" if m.syllabus_course_id in completed_ids else "pending",
            })
        return result
 
    async def delete_mapping(self, career_course_id: uuid.UUID, syllabus_course_id: uuid.UUID) -> bool:
        """Remove a specific prerequisite link."""

        stmt = select(CourseMapping).where(
            CourseMapping.career_course_id == career_course_id,
            CourseMapping.syllabus_course_id == syllabus_course_id,
            CourseMapping.is_deleted.is_(False),
        )
        result = await self.session.execute(stmt)
        mapping = result.scalar_one_or_none()
        if not mapping:
            return False
        mapping.is_deleted = True
        await self.session.flush()
        return True
 