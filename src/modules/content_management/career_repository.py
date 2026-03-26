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
    
    async def get_by_id(self, path_id: uuid.UUID) -> CareerPath | None:
        """Fetch career path with stages pre-loaded."""
        return await super().get_by_id(path_id, options=[selectinload(CareerPath.stages)])
    
    async def get_by_slug(self, slug: str) -> CareerPath | None:
        """Fetch by URL slug."""
        stmt = select(CareerPath).where(
            CareerPath.slug == slug,
            CareerPath.is_deleted.is_(False),
        )
        result = await self.session.execute(stmt)
        return result.scalar_one_or_none()
    
    async def list_paths(self, *, page: int = 1, page_size: int = 20) -> dict:
        """Paginated career paths."""
        return await self.list_all_paginated(page=page, page_size=page_size)


class CareerStageRepository(BaseRepository[CareerStage]):
    def __init__(self, session: AsyncSession) -> None:
        super().__init__(session, CareerStage)
 
    async def get_by_id(self, stage_id: uuid.UUID) -> CareerStage | None:
        """Fetch stage with courses pre-loaded."""
        return await super().get_by_id(stage_id, options=[selectinload(CareerStage.courses)])
 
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


class CareerCourseRepository(BaseRepository[CareerCourse]):
    def __init__(self, session: AsyncSession) -> None:
        super().__init__(session, CareerCourse)
 
    async def get_by_id(self, course_id: uuid.UUID) -> CareerCourse | None:
        """Fetch course with topics and mappings pre-loaded."""
        return await super().get_by_id(
            course_id, 
            options=[
                selectinload(CareerCourse.topics),
                selectinload(CareerCourse.course_mappings),
            ]
        )
 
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


class CareerCourseTopicRepository(BaseRepository[CareerCourseTopic]):
    def __init__(self, session: AsyncSession) -> None:
        super().__init__(session, CareerCourseTopic)
 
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


class UserCareerPathRepository(BaseRepository[UserCareerPath]):
    def __init__(self, session: AsyncSession) -> None:
        super().__init__(session, UserCareerPath)
 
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


class CareerCourseProgressRepository(BaseRepository[CareerCourseProgress]):
    def __init__(self, session: AsyncSession) -> None:
        super().__init__(session, CareerCourseProgress)
 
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
 
    async def upsert(self, user_career_path_id: uuid.UUID, career_course_id: uuid.UUID, status: str) -> CareerCourseProgress:
        """Update if exists, create if not."""
        existing = await self.get_by_enrollment_and_course(user_career_path_id, career_course_id)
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
 
    async def get_prerequisites(self, career_course_id: uuid.UUID) -> list[CourseMapping]:
        """All syllabus prerequisites for a career course."""
        stmt = select(CourseMapping).where(
            CourseMapping.career_course_id == career_course_id,
            CourseMapping.is_deleted.is_(False),
        )
        result = await self.session.execute(stmt)
        return list(result.scalars().all())
 
    async def get_prerequisites_with_completion(self, career_course_id: uuid.UUID, completed_ids: list[uuid.UUID]) -> list[dict]:
        """Return prerequisites split into completed vs pending for a student."""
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
 