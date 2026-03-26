

"""Auth exceptions — domain-specific errors for authentication and authorization.

These exceptions are caught by the global exception handler and translated
into appropriate HTTP responses.
"""

from src.shared.exceptions import AppException


class AuthError(AppException):
    """Base exception for authentication failures."""

    def __init__(self, message: str = "Authentication failed", status_code: int = 401) -> None:
        super().__init__(message=message, status_code=status_code)


class InvalidCredentialsError(AuthError):
    """Raised when email or password is incorrect."""

    def __init__(self, message: str = "Invalid email or password") -> None:
        super().__init__(message=message, status_code=401)


class TokenExpiredError(AuthError):
    """Raised when an access or refresh token has expired."""

    def __init__(self, message: str = "Token has expired") -> None:
        super().__init__(message=message, status_code=401)


class InvalidTokenError(AuthError):
    """Raised when a token is malformed or has an invalid signature."""

    def __init__(self, message: str = "Invalid token") -> None:
        super().__init__(message=message, status_code=401)


class AccountDisabledError(AuthError):
    """Raised when a user attempts to log in to a disabled account."""

    def __init__(self, message: str = "Account is disabled") -> None:
        super().__init__(message=message, status_code=403)


class MFARequiredError(AuthError):
    """Raised when MFA is enabled but not yet verified for the session."""

    def __init__(
        self, 
        message: str = "MFA verification required", 
        mfa_token: str | None = None
    ) -> None:
        self.mfa_token = mfa_token
        super().__init__(message=message, status_code=422)


class ForbiddenError(AppException):
    """Raised when an authenticated user lacks the required role or permission."""

    def __init__(self, message: str = "Insufficient permissions") -> None:
        super().__init__(message=message, status_code=403)
