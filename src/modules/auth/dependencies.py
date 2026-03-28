<<<<<<< HEAD


=======
>>>>>>> 3c40219 (chore: initial commit)
"""Auth dependencies — FastAPI dependency injection for authentication and authorization.

Provides reusable dependencies for extracting the current user from JWT tokens
and enforcing role-based access on protected endpoints.
"""

<<<<<<< HEAD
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
=======
from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
>>>>>>> 3c40219 (chore: initial commit)

security = HTTPBearer()


async def get_current_user(
    credentials: HTTPAuthorizationCredentials = Depends(security),
<<<<<<< HEAD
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
=======
):
    """Extract and validate the current user from the Authorization header.

    TODO: Decode JWT, verify signature and expiry, load user from DB or cache.

    Raises:
        HTTPException: 401 if token is missing, invalid, or expired.
    """
    # TODO: Implement JWT decoding and user retrieval
    ...


def require_role(*roles: str):
    """Factory that returns a dependency requiring the user to have one of the given roles.

    Usage:
        @router.get("/admin", dependencies=[Depends(require_role("admin", "org_admin"))])

    TODO: Implement role check against current user's roles.
    """

    async def role_checker(current_user=Depends(get_current_user)):
        # TODO: Check current_user.roles against required roles
        # raise HTTPException(status_code=403, detail="Insufficient permissions")
        ...
>>>>>>> 3c40219 (chore: initial commit)

    return role_checker


<<<<<<< HEAD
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
=======
def require_permission(permission_codename: str):
    """Factory that returns a dependency requiring a specific permission.

    Usage:
        @router.delete("/course/{id}", dependencies=[Depends(require_permission("course:delete"))])

    TODO: Implement permission check against current user's aggregated permissions.
    """

    async def permission_checker(current_user=Depends(get_current_user)):
        # TODO: Check permission_codename in user's permission set
        ...
>>>>>>> 3c40219 (chore: initial commit)

    return permission_checker
