<<<<<<< HEAD
from fastapi import APIRouter, Depends, status
from sqlalchemy.ext.asyncio import AsyncSession
from src.modules.users.models import User
from src.dependencies import get_db, get_current_user
from src.modules.auth.repository import AuthRepository
from src.modules.auth.service import AuthService
from src.modules.auth.schemas import (
    LoginRequest,
    TokenResponse,
    RefreshTokenRequest,
    ChangePasswordRequest,
    ForgotPasswordRequest,
    ResetPasswordRequest,
)

=======
"""Auth API endpoints — login, token refresh, logout, OAuth callbacks, and MFA verification.

Handles all authentication flows including credential-based login, OAuth2 social
login callbacks, JWT token lifecycle, and multi-factor authentication.
"""

from fastapi import APIRouter, Depends
>>>>>>> 3c40219 (chore: initial commit)

router = APIRouter(prefix="/auth", tags=["auth"])


<<<<<<< HEAD
def get_auth_service(db: AsyncSession = Depends(get_db)) -> AuthService:
    repository = AuthRepository(db)
    return AuthService(repository)


@router.post("/login", response_model=TokenResponse)
async def login(
    data: LoginRequest,
    auth_service: AuthService = Depends(get_auth_service)
):
    """Authenticate user with email/password and return JWT tokens.
    tokens = await auth_service.authenticate(data.email, data.password, "admin")
    return success_response(tokens, "Login successful")
    """
    return await auth_service.authenticate(data.email, data.password, "admin")


@router.post("/refresh", response_model=TokenResponse)
async def refresh_token(
    data: RefreshTokenRequest,
    auth_service: AuthService = Depends(get_auth_service)
):
    """Exchange a valid refresh token for new access + refresh token pair."""
    return await auth_service.refresh_tokens(data.refresh_token)


@router.post("/logout", status_code=status.HTTP_204_NO_CONTENT)
async def logout(
    data: RefreshTokenRequest,
    auth_service: AuthService = Depends(get_auth_service)
):
    """Invalidate the current session by revoking the refresh token."""
    await auth_service.revoke_token(data.refresh_token)


@router.post("/change-password", status_code=status.HTTP_204_NO_CONTENT)
async def change_password(
    data: ChangePasswordRequest,
    current_user: User = Depends(get_current_user),
    auth_service: AuthService = Depends(get_auth_service)
):
    """Change the current user's password."""
    await auth_service.change_password(
        current_user, data.current_password, data.new_password
    )


@router.post("/forgot-password", status_code=status.HTTP_202_ACCEPTED)
async def forgot_password(
    data: ForgotPasswordRequest,
    auth_service: AuthService = Depends(get_auth_service)
):
    """Initiate password reset flow."""
    await auth_service.forgot_password(data.email)
    return {"message": "If the email is registered, a reset link will be sent."}


@router.post("/reset-password", status_code=status.HTTP_204_NO_CONTENT)
async def reset_password(
    data: ResetPasswordRequest,
    auth_service: AuthService = Depends(get_auth_service)
):
    """Reset password using a token."""
    await auth_service.reset_password(data.token, data.new_password)
=======
@router.post("/login")
async def login():
    """Authenticate user with email/password and return JWT tokens.

    TODO: Validate credentials, check account status, issue access + refresh tokens.
    """
    # TODO: Implement login logic
    ...


@router.post("/refresh")
async def refresh_token():
    """Exchange a valid refresh token for new access + refresh token pair.

    TODO: Validate refresh token, rotate token, blacklist old refresh token.
    """
    # TODO: Implement token refresh
    ...


@router.post("/logout")
async def logout():
    """Invalidate the current session and blacklist the refresh token.

    TODO: Blacklist refresh token, clear server-side session if applicable.
    """
    # TODO: Implement logout
    ...


@router.get("/oauth/callback")
async def oauth_callback():
    """Handle OAuth2 provider callback after social login redirect.

    TODO: Exchange auth code for provider token, upsert user, issue JWT.
    """
    # TODO: Implement OAuth callback handling
    ...


@router.post("/mfa/verify")
async def mfa_verify():
    """Verify a TOTP or SMS code for multi-factor authentication.

    TODO: Validate MFA code against user secret, issue full-access token on success.
    """
    # TODO: Implement MFA verification
    ...
>>>>>>> 3c40219 (chore: initial commit)
