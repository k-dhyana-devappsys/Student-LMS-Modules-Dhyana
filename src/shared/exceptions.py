<<<<<<< HEAD


=======
>>>>>>> 3c40219 (chore: initial commit)
"""Application-level exceptions — mapped to HTTP responses by exception handlers."""


class AppException(Exception):
    """Base exception for all application errors."""

    def __init__(self, message: str = "An error occurred", status_code: int = 500) -> None:
        self.message = message
        self.status_code = status_code
        super().__init__(message)


class NotFoundError(AppException):
    def __init__(self, resource: str = "Resource", identifier: str = "") -> None:
        detail = f"{resource} not found" if not identifier else f"{resource} '{identifier}' not found"
        super().__init__(message=detail, status_code=404)


class ValidationError(AppException):
    def __init__(self, message: str = "Validation error") -> None:
        super().__init__(message=message, status_code=422)


class ForbiddenError(AppException):
    def __init__(self, message: str = "Forbidden") -> None:
        super().__init__(message=message, status_code=403)


class ConflictError(AppException):
    def __init__(self, message: str = "Resource already exists") -> None:
        super().__init__(message=message, status_code=409)


class UnauthorizedError(AppException):
    def __init__(self, message: str = "Unauthorized") -> None:
        super().__init__(message=message, status_code=401)
