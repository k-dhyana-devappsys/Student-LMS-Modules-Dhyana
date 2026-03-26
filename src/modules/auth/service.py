

import uuid
from datetime import datetime, timedelta, timezone
from typing import Any

from fastapi import HTTPException, status

# ✅ fix
from src.modules.users.models import User, RefreshToken, Role, Permission

from src.modules.auth.repository import AuthRepository
from src.modules.auth.models import User, RefreshToken, Role, Permission
from src.modules.auth.exceptions import (
    InvalidCredentialsError,
    AccountDisabledError,
    TokenExpiredError,
    InvalidTokenError,
)
from src.shared.base_service import BaseService
from src.shared.utils.security import (
    hash_password,
    verify_password,
    create_jwt_token,
    generate_opaque_token,
)
from src.settings import settings


class AuthService(BaseService):
    """Service layer for all authentication operations."""

    def __init__(self, repository: AuthRepository) -> None:
        super().__init__()
        self.repository = repository

    async def authenticate(self, email: str, password: str) -> dict[str, str]:
        """Validate credentials and return token pair."""
        user = await self.repository.get_user_by_email(email)
        if not user or not verify_password(password, user.hashed_password):
            self.logger.warning("auth_failed", email=email)
            raise InvalidCredentialsError()

        if not user.is_active:
            self.logger.warning("auth_failed_inactive", email=email)
            raise AccountDisabledError()

        return await self._generate_token_pair(user)

    async def create_access_token(self, user: User) -> str:
        """Generate a JWT access token for the user."""
        roles = await self.repository.get_user_roles(user.id)
        role_names = [role.name for role in roles]
        
        token_data = {
            "sub": str(user.id),
            "email": user.email,
            "roles": role_names,
            "org_id": str(user.org_id) if user.org_id else None,
        }
        return create_jwt_token(token_data)

    async def create_refresh_token(self, user: User) -> str:
        """Generate and store an opaque refresh token."""
        token_hash = generate_opaque_token()
        expires_at = datetime.now(timezone.utc) + timedelta(days=settings.REFRESH_TOKEN_EXPIRE_DAYS)
        await self.repository.store_refresh_token(user.id, token_hash, expires_at)
        return token_hash

    async def refresh_tokens(self, refresh_token: str) -> dict[str, str]:
        """Validate, rotate, and return a new token pair."""
        token_record = await self.repository.get_refresh_token(refresh_token)
        if not token_record:
            raise InvalidTokenError("Invalid or expired refresh token")

        # Rotate token: revoke old one
        await self.repository.revoke_refresh_token(refresh_token)

        user = await self.repository.get_user_by_id(token_record.user_id)
        if not user or not user.is_active:
             raise AccountDisabledError("User inactive or not found")

        return await self._generate_token_pair(user)

    async def revoke_token(self, refresh_token: str) -> None:
        """Revoke a refresh token (used for logout)."""
        await self.repository.revoke_refresh_token(refresh_token)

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
            # Don't reveal user existence for security
            self.logger.info("forgot_password_user_not_found", email=email)
            return

        # Generate a short-lived reset token (using JWT for simplicity here)
        reset_token = create_jwt_token(
            {"sub": str(user.id), "action": "reset_password"},
            expires_delta=timedelta(hours=1)
        )
        # TODO: Integrate with real email service
        self.logger.info("password_reset_initiated", user_id=user.id)
       

    async def reset_password(self, token: str, new_password: str) -> None:
        """Reset user password using a valid reset token."""
        from src.shared.utils.security import (
            decode_jwt_token,
            TokenExpiredError as JWTExpiredError,
            TokenInvalidError as JWTInvalidError,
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
