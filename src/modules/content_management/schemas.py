import uuid
from datetime import datetime
from typing import Any,Dict
 
from pydantic import BaseModel


class _Base(BaseModel):
    model_config = {"from_attributes": True}

class StoreJsonCreate(_Base):
    """Admin uploads JSON data from frontend."""
    
    json_file: Dict[str,Any]


class StoreJsonResponse(_Base):
    id : uuid.UUID
    json_file : Dict[str, Any]
    created_at : datetime | None = None
    updated_at : datetime | None = None


class ProgramCreate(_Base):
    """Admin sends this to create a new program (e.g. B.E. AIML)."""
    organization_id: uuid.UUID | None=None
    name: str
    description: str | None = None
 
 
class ProgramResponse(_Base):
    id: uuid.UUID
    organization_id: uuid.UUID
    name: str
    description: str | None = None
    created_at: datetime | None = None
    updated_at : datetime |None=None


class UserProgramCreate(_Base):
    """Admin sends this to assign a student to a program."""
    user_id: uuid.UUID
    program_id: uuid.UUID
    batch_year: int
    status: str 
 
 
class UserProgramResponse(_Base):
    id: uuid.UUID
    user_id: uuid.UUID
    program_id: uuid.UUID
    batch_year: int
    status: str
    assigned_at: datetime | None = None


class SemesterCreate(_Base):
    """Admin creates a semester under a program for a specific batch."""
    program_id: uuid.UUID
    semester_number: int
    title: str
    batch_year: int
    end_batch: int
 
 
class SemesterResponse(_Base):
    id: uuid.UUID
    program_id: uuid.UUID
    semester_number: int
    title: str
    batch_year: int
    end_batch: int

class SyllabusCourseCreate(_Base):
    """Admin adds a subject to a semester."""
    semester_id: uuid.UUID
    title: str
    code: str
    credits: int
    theory_hours_per_week: int 
    practical_hours_per_week: int 
    see_marks: int 
    cie_marks: int 
    category: str     
 
 
class SyllabusCourseResponse(_Base):
    id: uuid.UUID
    semester_id: uuid.UUID
    title: str
    code: str
    credits: int
    theory_hours_per_week: int
    practical_hours_per_week: int
    see_marks: int
    cie_marks: int
    category: str
 
 
class SyllabusUnitCreate(_Base):
    """Admin adds a unit/topic block to a syllabus course."""
    syllabus_course_id: uuid.UUID
    unit_number: int
    title: str
    hours: int
    description: str | None = None
 
 
class SyllabusUnitResponse(_Base):
    id: uuid.UUID
    syllabus_course_id: uuid.UUID
    unit_number: int
    title: str
    hours: int
    description: str | None = None
 
 
class SyllabusCompletionCreate(_Base):
    """Faculty/admin marks a syllabus course as completed for a student."""
    user_id: uuid.UUID
    syllabus_course_id: uuid.UUID
    status: str = "completed"
    grade: int | None = None
 
 
class SyllabusCompletionResponse(_Base):
    id: uuid.UUID
    user_id: uuid.UUID
    syllabus_course_id: uuid.UUID
    status: str
    grade: int | None = None
    completed_at: datetime | None = None
 
 
class CareerPathCreate(_Base):
    """Admin creates a career path (e.g. Full Stack, AI/ML, DevOps)."""
    title: str
    slug: str
    description: str | None = None
 
 
class CareerPathResponse(_Base):
    id: uuid.UUID
    title: str
    slug: str
    description: str | None = None
    created_at: datetime | None = None
 
 
 
class UserCareerPathCreate(_Base):
    """Student sends this when they choose a career path."""
    user_id: uuid.UUID
    career_path_id: uuid.UUID
 
 
class UserCareerPathResponse(_Base):
    id: uuid.UUID
    user_id: uuid.UUID
    career_path_id: uuid.UUID
    status: str
    chosen_at: datetime | None = None
 
 
class CareerStageCreate(_Base):
    career_path_id: uuid.UUID
    title: str
    order_index: int
 
 
class CareerStageResponse(_Base):
    id: uuid.UUID
    career_path_id: uuid.UUID
    title: str
    order_index: int
 

 
class CareerCourseCreate(_Base):
    career_stage_id: uuid.UUID
    title: str
    description: str | None = None
    order_index: int
    estimated_hours: int 
 
 
class CareerCourseResponse(_Base):
    id: uuid.UUID
    career_stage_id: uuid.UUID
    title: str
    description: str | None = None
    order_index: int
    estimated_hours: int
 
 
 
class CareerCourseTopicCreate(_Base):
    career_course_id: uuid.UUID
    title: str
    description: str | None = None
    order_index: int
 
 
class CareerCourseTopicResponse(_Base):
    id: uuid.UUID
    career_course_id: uuid.UUID
    title: str
    description: str | None = None
    order_index: int
 
 
 
class CareerCourseProgressUpdate(_Base):
    """Student or system sends this to update progress on a career course."""
    status: str                     # not_started | in_progress | completed
 
 
class CareerCourseProgressResponse(_Base):
    id: uuid.UUID
    user_career_path_id: uuid.UUID
    career_course_id: uuid.UUID
    status: str
    updated_at: datetime | None = None
 
 
 
class CourseMappingCreate(_Base):
    """Admin links a career course to a syllabus prerequisite."""
    career_course_id: uuid.UUID
    syllabus_course_id: uuid.UUID
    relationship_type: str          # covers | foundation | partial
 
 
class CourseMappingResponse(_Base):
    id: uuid.UUID
    career_course_id: uuid.UUID
    syllabus_course_id: uuid.UUID
    relationship_type: str


