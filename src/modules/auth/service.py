<<<<<<< HEAD
from datetime import datetime, timedelta, timezone

from fastapi import HTTPException, status

from src.modules.auth.exceptions import (
    AccountDisabledError,
    InvalidCredentialsError,
    InvalidTokenError,
    MFARequiredError,
    TokenExpiredError,
)
from src.modules.auth.repository import AuthRepository
from src.modules.users.models import User
from src.settings import settings
from src.shared.base_service import BaseService
from src.shared.utils.security import (
    create_jwt_token,
    generate_opaque_token,
    hash_password,
    hash_token,
    verify_password,
)


class AuthService(BaseService):
    """Service layer for all authentication operations."""

    def __init__(self, repository: AuthRepository) -> None:
        super().__init__()
        self.repository = repository

    async def authenticate(self, email: str, password: str, context: str) -> dict[str, str]:
        """Validate credentials and return token pair."""
        user = await self.repository.get_user_by_email(email)
        if not user or not verify_password(password, user.hashed_password):
            self.logger.warning("auth_failed_invalid_credentials", email=email)
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid email or password",
                headers={"WWW-Authenticate": "Bearer"},
            )

        if not user.is_active:
            self.logger.warning("auth_failed_inactive_user", email=email)
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="User account is deactivated. Please contact support.",
            )

        if user.mfa_enabled:
            mfa_token = create_jwt_token(
                {"sub": str(user.id), "action": "mfa_verify"},
                expires_delta=timedelta(minutes=5),
            )
            raise MFARequiredError(mfa_token=mfa_token)

        effective_roles = self._get_effective_role_names(user)
        is_student_portal_user = effective_roles == {"learner"}

        if is_student_portal_user and context != "student":
            self.logger.warning("auth_failed_ui_restriction", email=email, role=getattr(user, "role", None), context=context)
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Students can only login from student portal",
            )

        if not is_student_portal_user and context == "student":
            self.logger.warning("auth_failed_ui_restriction", email=email, role=getattr(user, "role", None), context=context)
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Admins cannot login from student portal",
            )

        return await self._generate_token_pair(user)

    async def create_access_token(self, user: User) -> str:
        """Generate a JWT access token for the user."""
        roles = await self.repository.get_user_roles(user.id)
        role_names = [role.name for role in roles]

        token_data = {
            "sub": str(user.id),
            "email": user.email,
            "role": role_names[0] if role_names else None,
            "organization_id": str(user.organization_id) if user.organization_id else None,
        }
        return create_jwt_token(token_data)

    async def create_refresh_token(self, user: User) -> str:
        """Generate and store an opaque refresh token (hashed in DB)."""
        raw_token = generate_opaque_token()
        token_hash = hash_token(raw_token)
        expires_at = datetime.now(timezone.utc) + timedelta(days=settings.REFRESH_TOKEN_EXPIRE_DAYS)
        await self.repository.store_refresh_token(user.id, token_hash, expires_at)
        return raw_token

    async def refresh_tokens(self, refresh_token: str) -> dict[str, str]:
        """Validate, rotate, and return a new token pair."""
        token_hash = hash_token(refresh_token)
        token_record = await self.repository.get_refresh_token(token_hash)
        if not token_record:
            raise InvalidTokenError("Invalid or expired refresh token")

        await self.repository.revoke_refresh_token(token_hash)

        user = await self.repository.get_user_by_id(token_record.user_id)
        if not user or not user.is_active:
            raise AccountDisabledError("User inactive or not found")

        return await self._generate_token_pair(user)

    async def revoke_token(self, refresh_token: str) -> None:
        """Revoke a refresh token (used for logout)."""
        token_hash = hash_token(refresh_token)
        await self.repository.revoke_refresh_token(token_hash)

    async def change_password(self, user: User, current_password: str, new_password: str) -> None:
        """Change user password after verifying the current one."""
        if not verify_password(current_password, user.hashed_password):
            raise InvalidCredentialsError("Incorrect current password")

        user.hashed_password = hash_password(new_password)
        await self.repository.session.flush()

    async def forgot_password(self, email: str) -> None:
        """Initiate password reset flow by sending a reset email (stubbed)."""
        user = await self.repository.get_user_by_email(email)
        if not user:
            self.logger.info("forgot_password_user_not_found", email=email)
            return

        reset_token = create_jwt_token(
            {"sub": str(user.id), "action": "reset_password"},
            expires_delta=timedelta(hours=1),
        )
        self.logger.info("password_reset_initiated", user_id=user.id, reset_token_issued=bool(reset_token))

    async def reset_password(self, token: str, new_password: str) -> None:
        """Reset user password using a valid reset token."""
        from src.shared.utils.security import (
            TokenExpiredError as JWTExpiredError,
            TokenInvalidError as JWTInvalidError,
            decode_jwt_token,
        )

        try:
            payload = decode_jwt_token(token)
        except JWTExpiredError:
            raise TokenExpiredError("Reset token has expired")
        except JWTInvalidError:
            raise InvalidTokenError("Invalid or expired reset token")

        if payload.get("action") != "reset_password":
            raise InvalidTokenError("Invalid or expired reset token")

        user_id = payload.get("sub")
        user = await self.repository.get_user_by_id(user_id)
        if not user:
            raise InvalidCredentialsError("User not found")

        user.hashed_password = hash_password(new_password)
        await self.repository.session.flush()

    async def _generate_token_pair(self, user: User) -> dict[str, str]:
        """Helper to create both access and refresh tokens."""
        access_token = await self.create_access_token(user)
        refresh_token = await self.create_refresh_token(user)
        return {
            "access_token": access_token,
            "refresh_token": refresh_token,
            "token_type": "bearer",
        }

    def _get_effective_role_names(self, user: User) -> set[str]:
        """Resolve portal access from RBAC roles with a fallback to the legacy enum field."""
        role_names = {role.name for role in getattr(user, "roles", []) if getattr(role, "name", None)}
        legacy_role = getattr(user, "role", None)
        if legacy_role is not None:
            role_names.add(legacy_role.value if hasattr(legacy_role, "value") else str(legacy_role))
        return role_names
=======
"""Auth service — business logic for authentication, token management, and MFA.

Orchestrates credential validation, JWT issuance/rotation, OAuth provider
integration, and multi-factor authentication flows.
"""

from src.shared.base_service import BaseService


class AuthService(BaseService):
    """Service layer for all authentication operations.

    TODO: Inject AuthRepository, token manager, and OAuth provider clients.
    """

    def __init__(self) -> None:
        super().__init__()
        # TODO: Accept repository and config dependencies

    async def authenticate(self, email: str, password: str):
        """Validate credentials and return token pair.

        TODO: Hash-check password, verify account active, generate tokens.
        """
        # TODO: Implement authentication
        ...

    async def refresh_tokens(self, refresh_token: str):
        """Rotate refresh token and issue new access token.

        TODO: Validate refresh token, check blacklist, issue new pair.
        """
        # TODO: Implement token refresh
        ...

    async def logout(self, refresh_token: str) -> None:
        """Blacklist refresh token to invalidate session.

        TODO: Add token to blacklist store (Redis/DB).
        """
        # TODO: Implement logout
        ...

    async def handle_oauth_callback(self, provider: str, code: str):
        """Exchange OAuth code for user info and issue tokens.

        TODO: Call provider token endpoint, upsert user, return tokens.
        """
        # TODO: Implement OAuth callback
        ...

    async def verify_mfa(self, user_id: str, code: str, method: str):
        """Verify MFA code and upgrade token to full-access.

        TODO: Validate TOTP/SMS code, return upgraded token.
        """
        # TODO: Implement MFA verification
        ...
>>>>>>> 3c40219 (chore: initial commit)
