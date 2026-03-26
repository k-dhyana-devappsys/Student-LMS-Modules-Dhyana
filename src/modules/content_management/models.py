import uuid

from datetime import datetime

from sqlalchemy import DateTime, ForeignKey, Integer, String, Text, func
from sqlalchemy.dialects.postgresql import UUID, JSONB
from sqlalchemy.orm import Mapped, mapped_column, relationship
 
from src.shared.base_model import BaseModel

#store the json
class StoreJson(BaseModel):
    """Generic JSON blob uploaded by admin from the frontend."""
    __tablename__ = "store_json"
    json_file:Mapped[dict] = mapped_column(JSONB,nullable=False)


class Program(BaseModel):
    """Top-level academic program e.g. B.E. AIML, BCA ,MCA, MBBS."""
    __tablename__ = "programs"

    # program unique ID
    organization_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("organizations.id",ondelete="SET NULL"),
        nullable=True,
        index=True
    )

    # name of the program 
    name:Mapped[str] = mapped_column(
        String(200),
        nullable=False
    )

    # description of the program
    description : Mapped[str |  None] = mapped_column(
        Text,
        nullable=True
    )

    #semesters
    semesters : Mapped[list["Semester"]] = relationship(
        "Semester",
        back_populates="program", # bidirectional relationship between two models
        lazy = "select" #Related objects are loaded only when accessed.
    )

    #user programs 
    user_programs : Mapped[list["UserProgram"]] = relationship(
        "UserProgram",
        back_populates="program",
        lazy="select" 
    )


class UserProgram(BaseModel):
    """Admin assigns a student to a program with a batch year."""
    __tablename__ =  "user_programs"

    #user id
    user_id:Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("users.id",ondelete="CASCADE"),
        nullable=False,
        index=True
    )

    #program id
    program_id:Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("programs.id",ondelete="CASCADE"),
        nullable=False,
        index=True
    )

    #batch year 
    batch_year : Mapped[int] = mapped_column(
        Integer,
        nullable=False
    )

    #status
    status:Mapped[str] = mapped_column(
        String(50),
        default="active",
        nullable=False
    )

    #time stamp
    assigned_at : Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False
    )

    #program
    program : Mapped["Program"] = relationship(
        "Program",
        back_populates="user_programs",
        lazy="select"
    )


class Semester(BaseModel):
    """Semester under a program, scoped to a batch year."""
    __tablename__ = "semesters"

    #program id uni
    program_id : Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("programs.id",ondelete="CASCADE"),
        nullable=False,
        index=True
    )

    #semester number (1-6)
    semester_number:Mapped[int] = mapped_column(
        Integer,
        nullable=False
    )

    #title of the 
    title:Mapped[str] = mapped_column(
        String(200),
        nullable=False
    )

    #batch year
    batch_year:Mapped[int] = mapped_column(
        Integer,
        nullable=False
    )

    #end of batch
    end_batch :Mapped[int] = mapped_column(
        Integer,
        nullable=False
    )

    #mapping to other table 
    program:Mapped["Program"] = relationship(
        "Program",
        back_populates="semesters",
        lazy="select"
    )

    #mapping to another table
    syllabus_courses :Mapped[list["SyllabusCourse"]] = relationship(
        "SyllabusCourse",
        back_populates="semester",
        lazy="select"
    )


class SyllabusCourse(BaseModel):
    """Academic subject inside a semester e.g. BCAIAI104 — Python."""
    __tablename__ = "syllabus_courses"

    semester_id:Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("semesters.id",ondelete="CASCADE"),
        nullable=False,
        index=True
    )

    title:Mapped[str] = mapped_column(
        String(200),
        nullable=False
    )

    code : Mapped[str] = mapped_column(
        String(50),
        nullable=False,
        index=True
    )

    credits:Mapped[int] = mapped_column(
        Integer,
        nullable=False,
    )

    theory_hours_per_week:Mapped[int] = mapped_column(
        Integer,
        default=0,
        nullable=False
    )

    practical_hours_per_week:Mapped[int] = mapped_column(
        Integer,
        default=0,
        nullable=False
    )

    see_marks:Mapped[int] = mapped_column(
        Integer,
        default=50,
        nullable=False
    )

    cie_marks:Mapped[int] = mapped_column(
        Integer,
        default=50,
        nullable=False
    )

    category:Mapped[str] = mapped_column(
        String(50),
        default="core",
        nullable=False
    )

    semester:Mapped["Semester"] = relationship(
        "Semester",
        back_populates="syllabus_courses",
        lazy="select"
    )

    units:Mapped[list["SyllabusUnit"]] = relationship(
        "SyllabusUnit",
        back_populates="syllabus_course",
        lazy="select"
    )

    completions:Mapped[list["SyllabusCompletion"]] = relationship(
        "SyllabusCompletion",
        back_populates="syllabus_course",
        lazy="select"
    )

    course_mappings:Mapped[list["CourseMapping"]] = relationship(
        "CourseMapping",
        back_populates="syllabus_course",
        lazy="select"
    )
    

class SyllabusUnit(BaseModel):
    """Unit/topic block inside a syllabus course e.g. Unit-I: Intro to Python."""
    __tablename__ = "syllabus_units"

    syllabus_course_id:Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("syllabus_courses.id",ondelete="CASCADE"),
        nullable=False,
        index=True
    )

    unit_number:Mapped[int] = mapped_column(
        Integer,
        nullable=False
    )

    title:Mapped[str] = mapped_column(
        String(200),
        nullable=False
    )

    hours:Mapped[int] = mapped_column(
        Integer,
        nullable=False
    )

    description:Mapped[str | None] = mapped_column(
        Text,
        nullable=True
    )

    syllabus_course:Mapped["SyllabusCourse"] = relationship(
        "SyllabusCourse",
        back_populates="units",
        lazy="select"
    )


class SyllabusCompletion(BaseModel):
    """Records that a student completed a syllabus course with a grade."""
    __tablename__ = "syllabus_completions"

    user_id:Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("users.id",ondelete="CASCADE"),
        nullable=False,
        index=True
    )

    syllabus_course_id:Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("syllabus_courses.id",ondelete="CASCADE"),
        nullable=False,
        index=True
    )

    status:Mapped[str] = mapped_column(
        String(50),
        default="completed",
        nullable=False
    )

    grade:Mapped[int |None] = mapped_column(
        Integer,
        nullable=True
    )

    completed_at:Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False
    )

    syllabus_course:Mapped["SyllabusCourse"] = relationship(
        "SyllabusCourse",
        back_populates="completions",
        lazy="select"
    )


class CareerPath(BaseModel):
    """Career track e.g. Full Stack, AI/ML, DevOps, Data Science, Cloud etc tec......"""
    __tablename__ = "career_paths"

    title:Mapped[str] = mapped_column(
        String(200),
        nullable=False
    )

    slug:Mapped[str] = mapped_column(
        String(200),
        nullable=False,
        index=True
    )

    description:Mapped[str | None] = mapped_column(
        Text,
        nullable=True
    )

    stages:Mapped[list["CareerStage"]] = relationship(
        "CareerStage",
        back_populates="career_path",
        lazy="select",
        cascade="all, delete-orphan"
    )

    user_career_paths:Mapped[list["UserCareerPath"]] = relationship(
        "UserCareerPath",
        back_populates="career_path",
        lazy="select"
    )


class UserCareerPath(BaseModel):
    """Student chooses a career path — one row per choice."""
    __tablename__ = "user_career_paths"

    user_id:Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("users.id",ondelete="CASCADE"),
        nullable=False,
        index=True
    )

    career_path_id:Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("career_paths.id", ondelete="CASCADE"),
        nullable=False,
        index=True
    )

    status:Mapped[str] = mapped_column(
        String(50),
        default="active",
        nullable=False
    )

    chosen_at:Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False
    )

    career_path:Mapped["CareerPath"] = relationship(
        "CareerPath",
        back_populates="user_career_paths",
        lazy="select"
    )

    progress:Mapped[list["CareerCourseProgress"]] = relationship(
        "CareerCourseProgress",
        back_populates="user_career_path",
        lazy="select"
    )


class CareerStage(BaseModel):
    """Milestone inside a career path e.g. Foundation, Core ML, Capstone."""
    __tablename__ = "career_stages"

    career_path_id:Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("career_paths.id", ondelete="CASCADE"),
        nullable=False,
        index=True
    )

    title:Mapped[str] = mapped_column(
        String(200),
        nullable=False
    )

    order_index:Mapped[int] = mapped_column(
        Integer,
        nullable=False
    )

    career_path:Mapped["CareerPath"] = relationship(
        "CareerPath",
        back_populates="stages",
        lazy="select"
    )

    courses:Mapped[list["CareerCourse"]] = relationship(
        "CareerCourse",
        back_populates="stage",
        lazy="select",
        cascade="all, delete-orphan"
    )


class CareerCourse(BaseModel):
    """Skill unit inside a career stage e.g. ML with Python."""
    __tablename__ = "career_courses"

    career_stage_id:Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("career_stages.id", ondelete="CASCADE"),
        nullable=False,
        index=True
    )

    title:Mapped[str] = mapped_column(
        String(200),
        nullable=False
    )

    description:Mapped[str | None] = mapped_column(
        Text,
        nullable=True
    )

    order_index:Mapped[int] = mapped_column(
        Integer,
        nullable=False
    )
    
    estimated_hours:Mapped[int] = mapped_column(
        Integer,
        default=0,
        nullable=False
    )

    stage:Mapped["CareerStage"] = relationship(
        "CareerStage", 
        back_populates="courses", 
        lazy="select"
    )

    topics: Mapped[list["CareerCourseTopic"]] = relationship(
        "CareerCourseTopic", 
        back_populates="career_course",
        lazy="select", 
        cascade="all, delete-orphan"
    )

    progress_records: Mapped[list["CareerCourseProgress"]] = relationship(
        "CareerCourseProgress", 
        back_populates="career_course", 
        lazy="select"
    )

    course_mappings: Mapped[list["CourseMapping"]] = relationship(
        "CourseMapping", 
        back_populates="career_course", 
        lazy="select"
    )


class CareerCourseTopic(BaseModel):
    """Granular topic inside a career course."""
    __tablename__ = "career_course_topics"

    career_course_id:Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("career_courses.id", ondelete="CASCADE"),
        nullable=False,
        index=True
    )

    title:Mapped[str] = mapped_column(
        String(200),
        nullable=False
    )

    description:Mapped[str] = mapped_column(
        Text,
        nullable=True
    )

    order_index: Mapped[int] = mapped_column(
        Integer,
        nullable=False
    )

    career_course: Mapped["CareerCourse"] = relationship(
        "CareerCourse", 
        back_populates="topics", 
        lazy="select"
    )


class CareerCourseProgress(BaseModel):
    """Tracks a student's progress on a career course within their chosen path."""
    __tablename__ =  "career_course_progress"

    user_career_path_id:Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("user_career_paths.id", ondelete="CASCADE"),
        nullable=False,
        index=True
    )

    career_course_id:Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("career_courses.id", ondelete="CASCADE"),
        nullable=False,
        index=True
    )

    status:Mapped[str] = mapped_column(
        String(50),
        default="not_started",
        nullable=False
    )

    updated_at:Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        onupdate=func.now(),
        nullable=False,
    )

    user_career_path:Mapped["UserCareerPath"] = relationship(
        "UserCareerPath", 
        back_populates="progress", 
        lazy="select"
    )

    career_course: Mapped["CareerCourse"] = relationship(
        "CareerCourse", 
        back_populates="progress_records", 
        lazy="select"
    )


class CourseMapping(BaseModel):
    """Links a career course to a syllabus course as a soft prerequisite."""
    __tablename__ = "course_mapping"

     
    career_course_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("career_courses.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )

    syllabus_course_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("syllabus_courses.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )

    relationship_type: Mapped[str] = mapped_column(
        String(50), 
        nullable=False
    )  
 
    career_course: Mapped["CareerCourse"] = relationship(
        "CareerCourse", 
        back_populates="course_mappings", 
        lazy="select"
    )

    syllabus_course: Mapped["SyllabusCourse"] = relationship(
        "SyllabusCourse", 
        back_populates="course_mappings", 
        lazy="select"
    )
    