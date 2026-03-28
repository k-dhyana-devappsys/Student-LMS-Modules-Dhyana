<<<<<<< HEAD
"""Global FastAPI dependencies — injected via Depends().

This is the single source of truth for all shared dependencies.
No module-specific logic lives here — only infrastructure plumbing
and cross-cutting auth dependencies that every module may need.

Rule: modules import FROM here. This file never imports from any module.
"""

import uuid
from collections.abc import AsyncIterator

from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from sqlalchemy.ext.asyncio import AsyncSession

from src.infra.database.session import async_session_factory
from src.modules.users.models import User


# ---------------------------------------------------------------------------
# Database
# ---------------------------------------------------------------------------

async def get_db() -> AsyncIterator[AsyncSession]:
    """Yield a scoped async DB session per request."""
    async with async_session_factory() as session:
=======
"""Global FastAPI dependencies — injected via Depends()."""

from collections.abc import AsyncGenerator

from sqlalchemy.ext.asyncio import AsyncSession
from src.infra.database.session import get_session_factory


async def get_db() -> AsyncGenerator[AsyncSession, None]:
    """Provide a transactional scope per request."""
    session_factory = get_session_factory()

    async with session_factory() as session:
>>>>>>> 3c40219 (chore: initial commit)
        try:
            yield session
            await session.commit()
        except Exception:
            await session.rollback()
            raise

<<<<<<< HEAD

# ---------------------------------------------------------------------------
# Authentication
# ---------------------------------------------------------------------------

_bearer = HTTPBearer()


async def get_current_user(
    credentials: HTTPAuthorizationCredentials = Depends(_bearer),
    db: AsyncSession = Depends(get_db),
) -> User:
    """Extract and validate the current user from the Authorization header.

    Decodes the JWT, resolves the user row, and enforces is_active.
    Raises HTTP 401 on any token or account problem.

    Imported from auth.dependencies originally — moved here so every module
    can depend on it without creating a cross-module import cycle.
    """
    # Late import: auth is allowed to be imported by src/dependencies.py
    # because dependencies.py sits above all modules in the layer hierarchy.
    from src.modules.auth.repository import AuthRepository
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


# ---------------------------------------------------------------------------
# Authorization helpers
# ---------------------------------------------------------------------------

def require_role(*roles: str):
    """Return a dependency that enforces the user holds at least one of *roles*."""

    async def role_checker(current_user: User = Depends(get_current_user)) -> User:
        user_role_names = [role.name for role in current_user.roles]
        if not any(r in roles for r in user_role_names):
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail=f"User lacks one of the required roles: {', '.join(roles)}",
            )
        return current_user

    return role_checker


def require_permission(permission_name: str):
    """Return a dependency that enforces the user holds *permission_name*."""

    async def permission_checker(
        current_user: User = Depends(get_current_user),
        db: AsyncSession = Depends(get_db),
    ) -> User:
        from src.modules.auth.repository import AuthRepository

        repository = AuthRepository(db)
        permissions = await repository.get_user_permissions(current_user.id)
        if permission_name not in {p.name for p in permissions}:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail=f"User lacks required permission: {permission_name}",
            )
        return current_user

    return permission_checker
=======
# TODO: Add get_current_user, get_redis, rate_limiter dependencies
>>>>>>> 3c40219 (chore: initial commit)
