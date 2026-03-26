

"""Auth dependencies — FastAPI dependency injection for authentication and authorization.

Provides reusable dependencies for extracting the current user from JWT tokens
and enforcing role-based access on protected endpoints.
"""

import uuid

from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from sqlalchemy.ext.asyncio import AsyncSession

from src.dependencies import (
    get_db,
    get_current_user,
    require_role,
    require_permission,
)
from src.modules.auth.repository import AuthRepository
from src.modules.users.models import User
from src.modules.auth.exceptions import (
    TokenExpiredError,
    InvalidTokenError,
    AccountDisabledError,
)
from src.shared.utils.security import (
    decode_jwt_token,
    TokenExpiredError as JWTExpiredError,
    TokenInvalidError as JWTInvalidError,
)

security = HTTPBearer()


async def get_current_user(
    credentials: HTTPAuthorizationCredentials = Depends(security),
    db: AsyncSession = Depends(get_db),
) -> User:
    """Extract and validate the current user from the Authorization header."""
    token = credentials.credentials
    try:
        payload = decode_jwt_token(token)
    except JWTExpiredError:
        raise TokenExpiredError("Access token has expired")
    except JWTInvalidError:
        raise InvalidTokenError("Could not validate credentials")

    user_id_str = payload.get("sub")
    if not user_id_str:
        raise InvalidTokenError("Token missing subject")

    try:
        user_id = uuid.UUID(user_id_str)
    except (ValueError, AttributeError):
        raise InvalidTokenError("Token subject is not a valid UUID")

    repository = AuthRepository(db)
    user = await repository.get_user_by_id(user_id)

    if not user:
        raise InvalidTokenError("User not found")

    if not user.is_active:
        raise AccountDisabledError()

    return user


def require_role(*roles: str):
    """Factory that returns a dependency requiring the user to have one of the given roles."""

    async def role_checker(current_user: User = Depends(get_current_user)):
        user_roles = [role.name for role in current_user.roles]
        if not any(role in roles for role in user_roles):
             raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail=f"User lacks one of the required roles: {', '.join(roles)}",
            )
        return current_user

    return role_checker


def require_permission(permission_name: str):
    """Factory that returns a dependency requiring a specific permission."""

    async def permission_checker(
        current_user: User = Depends(get_current_user),
        db: AsyncSession = Depends(get_db)
    ):
        repository = AuthRepository(db)
        permissions = await repository.get_user_permissions(current_user.id)
        permission_names = [p.name for p in permissions]
        
        if permission_name not in permission_names:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail=f"User lacks required permission: {permission_name}",
            )
        return current_user

    return permission_checker
