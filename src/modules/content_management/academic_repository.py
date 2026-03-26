import uuid
from typing import Any

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload
 
from src.shared.base_repository import BaseRepository
from src.shared.pagination import paginate_offset
from src.modules.content_management.models import (
    Program,
    UserProgram,
    Semester,
    SyllabusCourse,
    SyllabusUnit,
    SyllabusCompletion,
)


class ProgramRepository(BaseRepository[Program]):
    def __init__(self, session: AsyncSession) -> None:
        super().__init__(session, Program)
    
    async def get_by_id(self, program_id: uuid.UUID) -> Program | None:
        """Fetch program with semesters pre-loaded."""
        return await super().get_by_id(program_id, options=[selectinload(Program.semesters)])
    
    async def list_programs(self, *, page: int = 1, page_size: int = 20, organization_id: uuid.UUID | None = None) -> dict:
        """Paginated programs, optionally filtered by org."""
        return await self.list_all_paginated(page=page, page_size=page_size, organization_id=organization_id)


class UserProgramRepository(BaseRepository[UserProgram]):
    def __init__(self, session: AsyncSession) -> None:
        super().__init__(session, UserProgram)
 
    async def get_by_user_and_program(self, user_id: uuid.UUID, program_id: uuid.UUID) -> UserProgram | None:
        """Check if a student is already assigned to a program."""
        stmt = select(UserProgram).where(
            UserProgram.user_id == user_id,
            UserProgram.program_id == program_id,
            UserProgram.is_deleted.is_(False),
        )
        result = await self.session.execute(stmt)
        return result.scalar_one_or_none()
 
    async def list_by_program(self, program_id: uuid.UUID, *, page: int = 1, page_size: int = 20) -> dict:
        """All students enrolled in a program — for the manager's student view."""
        return await self.list_all_paginated(page=page, page_size=page_size, program_id=program_id)
 
    async def list_by_user(self, user_id: uuid.UUID) -> list[UserProgram]:
        """All programs a student belongs to."""
        stmt = select(UserProgram).where(
            UserProgram.user_id == user_id,
            UserProgram.is_deleted.is_(False),
        )
        result = await self.session.execute(stmt)
        return list(result.scalars().all())


class SemesterRepository(BaseRepository[Semester]):
    def __init__(self, session: AsyncSession) -> None:
        super().__init__(session, Semester)
 
    async def get_by_id(self, semester_id: uuid.UUID) -> Semester | None:
        """Fetch semester with courses pre-loaded."""
        return await super().get_by_id(semester_id, options=[selectinload(Semester.syllabus_courses)])
 
    async def list_by_program(self, program_id: uuid.UUID) -> list[Semester]:
        """All semesters for a program ordered by semester number."""
        stmt = (
            select(Semester)
            .where(
                Semester.program_id == program_id,
                Semester.is_deleted.is_(False),
            )
            .options(selectinload(Semester.syllabus_courses))
            .order_by(Semester.semester_number)
        )
        result = await self.session.execute(stmt)
        return list(result.scalars().all())
 
    async def get_by_batch(self, program_id: uuid.UUID, batch_year: int) -> list[Semester]:
        """Fetch all semesters for a specific batch year."""
        stmt = (
            select(Semester)
            .where(
                Semester.program_id == program_id,
                Semester.batch_year == batch_year,
                Semester.is_deleted.is_(False),
            )
            .options(selectinload(Semester.syllabus_courses))
            .order_by(Semester.semester_number)
        )
        result = await self.session.execute(stmt)
        return list(result.scalars().all())


class SyllabusCourseRepository(BaseRepository[SyllabusCourse]):
    def __init__(self, session: AsyncSession) -> None:
        super().__init__(session, SyllabusCourse)
 
    async def get_by_id(self, course_id: uuid.UUID) -> SyllabusCourse | None:
        """Fetch course with units pre-loaded."""
        return await super().get_by_id(course_id, options=[selectinload(SyllabusCourse.units)])
 
    async def get_by_code(self, code: str) -> SyllabusCourse | None:
        """Fetch by subject code."""
        stmt = (
            select(SyllabusCourse)
            .where(
                SyllabusCourse.code == code,
                SyllabusCourse.is_deleted.is_(False),
            )
            .options(selectinload(SyllabusCourse.units))
        )
        result = await self.session.execute(stmt)
        return result.scalar_one_or_none()
 
    async def list_by_semester(self, semester_id: uuid.UUID, category: str | None = None) -> list[SyllabusCourse]:
        """All subjects in a semester, optionally filtered by category."""
        stmt = (
            select(SyllabusCourse)
            .where(
                SyllabusCourse.semester_id == semester_id,
                SyllabusCourse.is_deleted.is_(False),
            )
            .options(selectinload(SyllabusCourse.units))
            .order_by(SyllabusCourse.code)
        )
        if category:
            stmt = stmt.where(SyllabusCourse.category == category)
        result = await self.session.execute(stmt)
        return list(result.scalars().all())


class SyllabusUnitRepository(BaseRepository[SyllabusUnit]):
    def __init__(self, session: AsyncSession) -> None:
        super().__init__(session, SyllabusUnit)
 
    async def list_by_course(self, syllabus_course_id: uuid.UUID) -> list[SyllabusUnit]:
        """All units for a syllabus course ordered by unit number."""
        stmt = (
            select(SyllabusUnit)
            .where(
                SyllabusUnit.syllabus_course_id == syllabus_course_id,
                SyllabusUnit.is_deleted.is_(False),
            )
            .order_by(SyllabusUnit.unit_number)
        )
        result = await self.session.execute(stmt)
        return list(result.scalars().all())


class SyllabusCompletionRepository(BaseRepository[SyllabusCompletion]):
    def __init__(self, session: AsyncSession) -> None:
        super().__init__(session, SyllabusCompletion)
 
    async def get_by_user_and_course(self, user_id: uuid.UUID, syllabus_course_id: uuid.UUID) -> SyllabusCompletion | None:
        """Check if a student already has a completion record for a subject."""
        stmt = select(SyllabusCompletion).where(
            SyllabusCompletion.user_id == user_id,
            SyllabusCompletion.syllabus_course_id == syllabus_course_id,
            SyllabusCompletion.is_deleted.is_(False),
        )
        result = await self.session.execute(stmt)
        return result.scalar_one_or_none()
 
    async def list_by_user(self, user_id: uuid.UUID) -> list[SyllabusCompletion]:
        """All syllabus subjects a student has completed."""
        stmt = select(SyllabusCompletion).where(
            SyllabusCompletion.user_id == user_id,
            SyllabusCompletion.is_deleted.is_(False),
        )
        result = await self.session.execute(stmt)
        return list(result.scalars().all())
 
    async def list_completed_course_ids(self, user_id: uuid.UUID) -> list[uuid.UUID]:
        """Return just the syllabus_course_id values a student has completed."""
        stmt = select(SyllabusCompletion.syllabus_course_id).where(
            SyllabusCompletion.user_id == user_id,
            SyllabusCompletion.status == "completed",
            SyllabusCompletion.is_deleted.is_(False),
        )
        result = await self.session.execute(stmt)
        return list(result.scalars().all())
 
    async def update_grade(self, user_id: uuid.UUID, syllabus_course_id: uuid.UUID, grade: int, status: str) -> SyllabusCompletion | None:
        record = await self.get_by_user_and_course(user_id, syllabus_course_id)
        if not record:
            return None
        record.grade = grade
        record.status = status
        await self.session.flush()
        return record
 
 
