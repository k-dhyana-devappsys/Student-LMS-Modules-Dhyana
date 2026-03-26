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

class  ProgramRepository(BaseRepository[Program]):
    def __init__(self,session:AsyncSession)->None:
        super().__init__(session,Program)
    
    async def create(self, data: dict[str, Any]) -> Program:
        program = Program(**data)
        self.session.add(program)
        await self.session.flush()
        await self.session.refresh(program)
        return program
    
    async def get_by_id(self, program_id:uuid.UUID)->Program |None:
        stmt = (
            select(Program)
            .where(Program.id == program_id, Program.is_deleted.is_(False))
            .options(selectinload(Program.semesters))
        )
        result = await self.session.execute(stmt)
        return result.scalar_one_or_none()
    
    async def list_all(self, *, page: int = 1, page_size: int = 20,organization_id: uuid.UUID | None = None) -> dict:
        stmt = (
            select(Program)
            .where(Program.is_deleted.is_(False))
            .order_by(Program.created_at.desc())
        )
        if organization_id:
            stmt = stmt.where(Program.organization_id == organization_id)
        return await paginate_offset(self.session, stmt, page=page, page_size=page_size)
    
    async def update(self,program_id: uuid.UUID, data: dict[str, Any]) -> Program | None:
        program = await self.get_by_id(program_id)
        if not program:
            return None
        for field, value in data.items():
            if hasattr(program, field) and value is not None:
                setattr(program, field, value)
        await self.session.flush()
        await self.session.refresh(program)
        return program
    
    async def soft_delete(self, program_id: uuid.UUID) -> bool:
        program = await self.get_by_id(program_id)
        if not program:
            return False
        program.is_deleted = True
        await self.session.flush()
        return True
    

class UserProgramRepository(BaseRepository[UserProgram]):
 
    def __init__(self, session: AsyncSession) -> None:
        super().__init__(session, UserProgram)
 
    async def create(self, data: dict[str, Any]) -> UserProgram:
        record = UserProgram(**data)
        self.session.add(record)
        await self.session.flush()
        await self.session.refresh(record)
        return record
 
    async def get_by_id(self, record_id: uuid.UUID) -> UserProgram | None:
        stmt = select(UserProgram).where(
            UserProgram.id == record_id,
            UserProgram.is_deleted.is_(False),
        )
        result = await self.session.execute(stmt)
        return result.scalar_one_or_none()
 
    async def get_by_user_and_program(self, user_id: uuid.UUID, program_id: uuid.UUID) -> UserProgram | None:
        """Check if a student is already assigned to a program."""

        stmt = select(UserProgram).where(
            UserProgram.user_id == user_id,
            UserProgram.program_id == program_id,
            UserProgram.is_deleted.is_(False),
        )
        result = await self.session.execute(stmt)
        return result.scalar_one_or_none()
 
    async def list_by_program(self, program_id: uuid.UUID, *, page: int = 1, page_size: int = 20 ) -> dict:
        """All students enrolled in a program — for the manager's student view."""

        stmt = (
            select(UserProgram)
            .where(
                UserProgram.program_id == program_id,
                UserProgram.is_deleted.is_(False),
            )
            .order_by(UserProgram.assigned_at.desc())
        )
        return await paginate_offset(self.session, stmt, page=page, page_size=page_size)
 
    async def list_by_user(self, user_id: uuid.UUID) -> list[UserProgram]:
        """All programs a student belongs to."""

        stmt = select(UserProgram).where(
            UserProgram.user_id == user_id,
            UserProgram.is_deleted.is_(False),
        )
        result = await self.session.execute(stmt)
        return list(result.scalars().all())
 
    async def update_status(self, record_id: uuid.UUID, status: str) -> UserProgram | None:
        record = await self.get_by_id(record_id)
        if not record:
            return None
        record.status = status
        await self.session.flush()
        return record


class SemesterRepository(BaseRepository[Semester]):
 
    def __init__(self, session: AsyncSession) -> None:
        super().__init__(session, Semester)
 
    async def create(self, data: dict[str, Any]) -> Semester:
        semester = Semester(**data)
        self.session.add(semester)
        await self.session.flush()
        await self.session.refresh(semester)
        return semester
 
    async def get_by_id(self, semester_id: uuid.UUID) -> Semester | None:
        stmt = (
            select(Semester)
            .where(Semester.id == semester_id, Semester.is_deleted.is_(False))
            .options(selectinload(Semester.syllabus_courses))
        )
        result = await self.session.execute(stmt)
        return result.scalar_one_or_none()
 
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
        """Fetch all semesters for a specific batch year — used to resolve
        which syllabus applies to a student enrolled in that batch."""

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
 
    async def update(self, semester_id: uuid.UUID, data: dict[str, Any]) -> Semester | None:
        semester = await self.get_by_id(semester_id)
        if not semester:
            return None
        for field, value in data.items():
            if hasattr(semester, field) and value is not None:
                setattr(semester, field, value)
        await self.session.flush()
        await self.session.refresh(semester)
        return semester


class SyllabusCourseRepository(BaseRepository[SyllabusCourse]):
 
    def __init__(self, session: AsyncSession) -> None:
        super().__init__(session, SyllabusCourse)
 
    async def create(self, data: dict[str, Any]) -> SyllabusCourse:
        course = SyllabusCourse(**data)
        self.session.add(course)
        await self.session.flush()
        await self.session.refresh(course)
        return course
 
    async def get_by_id(self, course_id: uuid.UUID) -> SyllabusCourse | None:
        stmt = (
            select(SyllabusCourse)
            .where(SyllabusCourse.id == course_id, SyllabusCourse.is_deleted.is_(False))
            .options(selectinload(SyllabusCourse.units))
        )
        result = await self.session.execute(stmt)
        return result.scalar_one_or_none()
 
    async def get_by_code(self, code: str) -> SyllabusCourse | None:
        """Fetch by subject code e.g. BAI031 etc etc."""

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
        """All subjects in a semester, optionally filtered by category (core / language / activity / project)."""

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
 
    async def update(self, course_id: uuid.UUID, data: dict[str, Any]) -> SyllabusCourse | None:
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

class SyllabusUnitRepository(BaseRepository[SyllabusUnit]):
 
    def __init__(self, session: AsyncSession) -> None:
        super().__init__(session, SyllabusUnit)
 
    async def create(self, data: dict[str, Any]) -> SyllabusUnit:
        unit = SyllabusUnit(**data)
        self.session.add(unit)
        await self.session.flush()
        await self.session.refresh(unit)
        return unit
 
    async def get_by_id(self, unit_id: uuid.UUID) -> SyllabusUnit | None:
        stmt = select(SyllabusUnit).where(
            SyllabusUnit.id == unit_id,
            SyllabusUnit.is_deleted.is_(False),
        )
        result = await self.session.execute(stmt)
        return result.scalar_one_or_none()
 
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
 
    async def update(self, unit_id: uuid.UUID, data: dict[str, Any]) -> SyllabusUnit | None:
        unit = await self.get_by_id(unit_id)
        if not unit:
            return None
        for field, value in data.items():
            if hasattr(unit, field) and value is not None:
                setattr(unit, field, value)
        await self.session.flush()
        await self.session.refresh(unit)
        return unit
 
    async def soft_delete(self, unit_id: uuid.UUID) -> bool:
        unit = await self.get_by_id(unit_id)
        if not unit:
            return False
        unit.is_deleted = True
        await self.session.flush()
        return True


class SyllabusCompletionRepository(BaseRepository[SyllabusCompletion]):
 
    def __init__(self, session: AsyncSession) -> None:
        super().__init__(session, SyllabusCompletion)
 
    async def create(self, data: dict[str, Any]) -> SyllabusCompletion:
        record = SyllabusCompletion(**data)
        self.session.add(record)
        await self.session.flush()
        await self.session.refresh(record)
        return record
 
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
        """Return just the syllabus_course_id values a student has completed.
        Used by the course_mapping query to compute completed vs pending prerequisites."""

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
 
 
