"""Content management specific exceptions."""

from src.shared.exceptions import AppException, NotFoundError


class ContentManagementError(AppException):
    """Base exception for content management module."""
    pass


class ProgramNotFoundError(NotFoundError):
    def __init__(self, identifier: str = "") -> None:
        super().__init__(resource="Program", identifier=identifier)


class SemesterNotFoundError(NotFoundError):
    def __init__(self, identifier: str = "") -> None:
        super().__init__(resource="Semester", identifier=identifier)


class CourseNotFoundError(NotFoundError):
    def __init__(self, identifier: str = "") -> None:
        super().__init__(resource="Course", identifier=identifier)


class CareerPathNotFoundError(NotFoundError):
    def __init__(self, identifier: str = "") -> None:
        super().__init__(resource="CareerPath", identifier=identifier)


class CareerStageNotFoundError(NotFoundError):
    def __init__(self, identifier: str = "") -> None:
        super().__init__(resource="CareerStage", identifier=identifier)


class CareerCourseNotFoundError(NotFoundError):
    def __init__(self, identifier: str = "") -> None:
        super().__init__(resource="CareerCourse", identifier=identifier)


class CareerTopicNotFoundError(NotFoundError):
    def __init__(self, identifier: str = "") -> None:
        super().__init__(resource="CareerCourseTopic", identifier=identifier)


class SyllabusCourseNotFoundError(NotFoundError):
    def __init__(self, identifier: str = "") -> None:
        super().__init__(resource="SyllabusCourse", identifier=identifier)


class CourseMappingNotFoundError(NotFoundError):
    def __init__(self, identifier: str = "") -> None:
        super().__init__(resource="CourseMapping", identifier=identifier)


class StoreJsonNotFoundError(NotFoundError):
    def __init__(self, identifier: str = "") -> None:
        super().__init__(resource="StoreJson", identifier=identifier)
