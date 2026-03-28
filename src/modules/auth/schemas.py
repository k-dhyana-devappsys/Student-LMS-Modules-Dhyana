<<<<<<< HEAD


=======
>>>>>>> 3c40219 (chore: initial commit)
"""Auth request/response schemas — Pydantic models for authentication payloads.

Defines the data shapes for login requests, token responses, and MFA verification
used across auth API endpoints.
"""

<<<<<<< HEAD
from pydantic import BaseModel, ConfigDict, EmailStr
=======
from pydantic import BaseModel, EmailStr
>>>>>>> 3c40219 (chore: initial commit)


class LoginRequest(BaseModel):
    """Schema for email/password login requests.

    TODO: Add field validators for password complexity.
    """

<<<<<<< HEAD
    model_config = ConfigDict(
        json_schema_extra={
            "examples": [
                {
                    "email": "admin@lms.com",
                    "password": "admin123",
                }
            ]
        }
    )

=======
>>>>>>> 3c40219 (chore: initial commit)
    email: EmailStr
    password: str


class TokenResponse(BaseModel):
    """Schema for JWT token pair returned after successful authentication.

    TODO: Add token_type field, consider adding expires_in.
    """

    access_token: str
    refresh_token: str
    token_type: str = "bearer"
    expires_in: int = 3600


class RefreshTokenRequest(BaseModel):
    """Schema for token refresh requests.

    TODO: Validate refresh token format.
    """

    refresh_token: str


class MFAVerifyRequest(BaseModel):
    """Schema for multi-factor authentication code verification.

    TODO: Support multiple MFA methods (TOTP, SMS, email).
    """

    code: str
    method: str = "totp"  # totp | sms | email


class OAuthCallbackParams(BaseModel):
    """Schema for OAuth2 callback query parameters.

    TODO: Add state validation for CSRF protection.
    """

    code: str
    state: str
    provider: str = "google"
<<<<<<< HEAD


class ChangePasswordRequest(BaseModel):
    """Schema for password change requests."""

    current_password: str
    new_password: str


class ForgotPasswordRequest(BaseModel):
    """Schema for forgot password requests."""

    email: EmailStr


class ResetPasswordRequest(BaseModel):
    """Schema for password reset requests using a token."""

    token: str
    new_password: str
=======
>>>>>>> 3c40219 (chore: initial commit)
