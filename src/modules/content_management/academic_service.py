import uuid
 
from fastapi import HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
 
from src.modules.content_management.academic_repository import (
    ProgramRepository,
    UserProgramRepository,
    SemesterRepository,
    SyllabusCourseRepository,
    SyllabusUnitRepository,
    SyllabusCompletionRepository,
)
from src.modules.content_management.schemas import(
    ProgramCreate,
    ProgramResponse,
    UserProgramCreate,
    UserProgramResponse,
    SemesterCreate,
    SemesterResponse,
    SyllabusCourseCreate,
    SyllabusCourseResponse,
    SyllabusUnitCreate,
    SyllabusUnitResponse,
    SyllabusCompletionCreate,
    SyllabusCompletionResponse,
)
from src.modules.content_management.exceptions import (
    ProgramNotFoundError,
    SemesterNotFoundError,
    CourseNotFoundError,
)

class ProgramService:
    def __init__(self, db: AsyncSession) -> None:
        self._repo = ProgramRepository(db)
    
    async def create(self, payload: ProgramCreate, org_id: uuid.UUID) -> ProgramResponse:
        """Create a new academic program scoped to the caller's organisation."""
        data = payload.model_dump()
        data["organization_id"] = org_id
        program = await self._repo.create(data)
        return ProgramResponse.model_validate(program)
    
    async def get(self, program_id: uuid.UUID) -> ProgramResponse:
        program = await self._repo.get_by_id(program_id)
        if not program:
            raise ProgramNotFoundError(str(program_id))
        return ProgramResponse.model_validate(program)
    
    async def list_all(self, org_id: uuid.UUID | None, page: int = 1, page_size: int = 20) -> dict:
        return await self._repo.list_programs(page=page, page_size=page_size, organization_id=org_id)
    
    async def update(self, program_id: uuid.UUID, payload: ProgramCreate) -> ProgramResponse:
        data = payload.model_dump(exclude_unset=True)
        program = await self._repo.update(program_id, data)
        if not program:
            raise ProgramNotFoundError(str(program_id))
        return ProgramResponse.model_validate(program)
    
    async def delete(self, program_id: uuid.UUID) -> None:
        deleted = await self._repo.soft_delete(program_id)
        if not deleted:
            raise ProgramNotFoundError(str(program_id))


class UserProgramService:
    def __init__(self, db: AsyncSession) -> None:
        self._repo = UserProgramRepository(db)
    
    async def assign(self, payload: UserProgramCreate) -> UserProgramResponse:
        # Guard: program must exist
        existing = await self._repo.get_by_user_and_program(payload.user_id, payload.program_id)
        if existing:
            return UserProgramResponse.model_validate(existing)
        record = await self._repo.create(payload.model_dump())
        return UserProgramResponse.model_validate(record)
    
    async def get(self, record_id: uuid.UUID) -> UserProgramResponse:
        record = await self._repo.get_by_id(record_id)
        if not record:
            from src.shared.exceptions import NotFoundError
            raise NotFoundError(resource="UserProgram", identifier=str(record_id))
        return UserProgramResponse.model_validate(record)
    
    async def list_by_program(self, program_id: uuid.UUID, page: int = 1, page_size: int = 20) -> dict:
        return await self._repo.list_by_program(program_id, page=page, page_size=page_size)
    
    async def list_by_user(self, user_id: uuid.UUID) -> list[UserProgramResponse]:
        records = await self._repo.list_by_user(user_id)
        return [UserProgramResponse.model_validate(record) for record in records]
    
    async def update_status(self, record_id: uuid.UUID, new_status: str) -> UserProgramResponse:
        record = await self._repo.update(record_id, {"status": new_status})
        if not record:
            from src.shared.exceptions import NotFoundError
            raise NotFoundError(resource="UserProgram", identifier=str(record_id))
        return UserProgramResponse.model_validate(record)


class SemesterService:
    def __init__(self, db: AsyncSession) -> None:
        self._repo = SemesterRepository(db)
        self._program_repo = ProgramRepository(db)
    
    async def create(self, payload: SemesterCreate) -> SemesterResponse:
        # Guard: program must exist
        program = await self._program_repo.get_by_id(payload.program_id)
        if not program:
            raise ProgramNotFoundError(str(payload.program_id))
        semester = await self._repo.create(payload.model_dump())
        return SemesterResponse.model_validate(semester)
    
    async def get(self, semester_id: uuid.UUID) -> SemesterResponse:
        semester = await self._repo.get_by_id(semester_id)
        if not semester:
            raise SemesterNotFoundError(str(semester_id))
        return SemesterResponse.model_validate(semester)
    
    async def list_by_program(self, program_id: uuid.UUID) -> list[SemesterResponse]:
        semesters = await self._repo.list_by_program(program_id)
        return [SemesterResponse.model_validate(s) for s in semesters]
    
    async def list_by_batch(self, program_id: uuid.UUID, batch_year: int) -> list[SemesterResponse]:
        semesters = await self._repo.get_by_batch(program_id, batch_year)
        return [SemesterResponse.model_validate(s) for s in semesters]
    
    async def update(self, semester_id: uuid.UUID, payload: SemesterCreate) -> SemesterResponse:
        data = payload.model_dump(exclude_unset=True)
        semester = await self._repo.update(semester_id, data)
        if not semester:
            raise SemesterNotFoundError(str(semester_id))
        return SemesterResponse.model_validate(semester)
    
    async def delete(self, semester_id: uuid.UUID) -> None:
        success = await self._repo.soft_delete(semester_id)
        if not success:
            raise SemesterNotFoundError(str(semester_id))


class SyllabusCourseService:
    def __init__(self, db: AsyncSession) -> None:
        self._repo = SyllabusCourseRepository(db)
        self._semester_repo = SemesterRepository(db)
    
    async def create(self, payload: SyllabusCourseCreate) -> SyllabusCourseResponse:
        semester = await self._semester_repo.get_by_id(payload.semester_id)
        if not semester:
            raise SemesterNotFoundError(str(payload.semester_id))
        existing = await self._repo.get_by_code(payload.code)
        if existing:
            return SyllabusCourseResponse.model_validate(existing)
        course = await self._repo.create(payload.model_dump())
        return SyllabusCourseResponse.model_validate(course)
    
    async def get_by_code(self, code: str) -> SyllabusCourseResponse:
        course = await self._repo.get_by_code(code)
        if not course:
            raise CourseNotFoundError(code)
        return SyllabusCourseResponse.model_validate(course)
 
    async def list_by_semester(self, semester_id: uuid.UUID, category: str | None = None) -> list[SyllabusCourseResponse]:
        courses = await self._repo.list_by_semester(semester_id, category=category)
        return [SyllabusCourseResponse.model_validate(c) for c in courses]
 
    async def update(self, course_id: uuid.UUID, payload: SyllabusCourseCreate) -> SyllabusCourseResponse:
        data = payload.model_dump(exclude_unset=True)
        course = await self._repo.update(course_id, data)
        if not course:
            raise CourseNotFoundError(str(course_id))
        return SyllabusCourseResponse.model_validate(course)
 
    async def delete(self, course_id: uuid.UUID) -> None:
        deleted = await self._repo.soft_delete(course_id)
        if not deleted:
            raise CourseNotFoundError(str(course_id))
 
 
class SyllabusUnitService:
    def __init__(self, db: AsyncSession) -> None:
        self._repo = SyllabusUnitRepository(db)
        self._course_repo = SyllabusCourseRepository(db)
 
    async def create(self, payload: SyllabusUnitCreate) -> SyllabusUnitResponse:
        # Guard: parent course must exist
        course = await self._course_repo.get_by_id(payload.syllabus_course_id)
        if not course:
            raise CourseNotFoundError(str(payload.syllabus_course_id))
        unit = await self._repo.create(payload.model_dump())
        return SyllabusUnitResponse.model_validate(unit)
 
    async def get(self, unit_id: uuid.UUID) -> SyllabusUnitResponse:
        unit = await self._repo.get_by_id(unit_id)
        if not unit:
            from src.modules.content_management.exceptions import CareerTopicNotFoundError
            raise CareerTopicNotFoundError(str(unit_id))
        return SyllabusUnitResponse.model_validate(unit)
 
    async def list_by_course(self, syllabus_course_id: uuid.UUID) -> list[SyllabusUnitResponse]:
        units = await self._repo.list_by_course(syllabus_course_id)
        return [SyllabusUnitResponse.model_validate(u) for u in units]
 
    async def update(self, unit_id: uuid.UUID, payload: SyllabusUnitCreate) -> SyllabusUnitResponse:
        data = payload.model_dump(exclude_unset=True)
        unit = await self._repo.update(unit_id, data)
        if not unit:
            from src.modules.content_management.exceptions import CareerTopicNotFoundError
            raise CareerTopicNotFoundError(str(unit_id))
        return SyllabusUnitResponse.model_validate(unit)
 
    async def delete(self, unit_id: uuid.UUID) -> None:
        deleted = await self._repo.soft_delete(unit_id)
        if not deleted:
            from src.modules.content_management.exceptions import CareerTopicNotFoundError
            raise CareerTopicNotFoundError(str(unit_id))
 
 
class SyllabusCompletionService:
    def __init__(self, db: AsyncSession) -> None:
        self._repo = SyllabusCompletionRepository(db)
        self._course_repo = SyllabusCourseRepository(db)
 
    async def mark_complete(self, payload: SyllabusCompletionCreate) -> SyllabusCompletionResponse:
        """Mark a syllabus course as completed for a student."""
        existing = await self._repo.get_by_user_and_course(
            payload.user_id, payload.syllabus_course_id
        )
        if existing:
            return SyllabusCompletionResponse.model_validate(existing)
 
        # Guard: course must exist
        course = await self._course_repo.get_by_id(payload.syllabus_course_id)
        if not course:
            raise CourseNotFoundError(str(payload.syllabus_course_id))
 
        record = await self._repo.create(payload.model_dump())
        return SyllabusCompletionResponse.model_validate(record)
 
    async def update_grade(self, user_id: uuid.UUID, syllabus_course_id: uuid.UUID, grade: int, new_status: str) -> SyllabusCompletionResponse:
        record = await self._repo.update_grade(
            user_id, syllabus_course_id, grade, new_status
        )
        if not record:
            from src.shared.exceptions import NotFoundError
            raise NotFoundError(resource="SyllabusCompletion", identifier=f"{user_id}/{syllabus_course_id}")
        return SyllabusCompletionResponse.model_validate(record)
 
    async def list_by_user(self, user_id: uuid.UUID) -> list[SyllabusCompletionResponse]:
        records = await self._repo.list_by_user(user_id)
        return [SyllabusCompletionResponse.model_validate(r) for r in records]
 
    async def list_completed_ids(self, user_id: uuid.UUID) -> list[uuid.UUID]:
        """Raw list of completed syllabus_course_ids."""
        return await self._repo.list_completed_course_ids(user_id)
 
    



          
 