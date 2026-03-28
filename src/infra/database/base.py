from src.shared.base_model import Base

# Import all models here to register them with Base.metadata
from src.modules.auth.models import RefreshToken
from src.modules.users.models import User, Role, Permission, Organization, Cohort, LearnerProfile, BulkImportTask
from src.modules.enrollment.models import Enrollment, Waitlist, EnrollmentRule
from src.modules.assessments.models import Assessment, Question, Option, Submission, Grade, Rubric
from src.modules.catalog.models import Skill, Course, Module, Lesson, LessonContent, Prerequisite
from src.modules.content_management.models import (
    StoreJson, Program, UserProgram, Semester, SyllabusCourse, SyllabusUnit, 
    SyllabusCompletion, CareerPath, UserCareerPath, CareerStage, CareerCourse, 
    CareerCourseTopic, CareerCourseProgress, CourseMapping
)
