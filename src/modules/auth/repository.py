<<<<<<< HEAD
import uuid
from datetime import datetime, timezone
from typing import Any

from sqlalchemy import select, func, update
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from src.shared.base_repository import BaseRepository
from src.modules.users.models import User, Role, Permission
from src.modules.auth.models import RefreshToken

class AuthRepository(BaseRepository[User]):
    """Repository for auth-related database operations."""
=======
"""Auth repository — data access layer for auth-related models.

Extends BaseRepository with auth-specific queries such as user lookup by email,
token validation, and role/permission checks.
"""

from sqlalchemy.ext.asyncio import AsyncSession

from src.shared.base_repository import BaseRepository
from src.modules.auth.models import User


class AuthRepository(BaseRepository[User]):
    """Repository for auth-related database operations.

    TODO: Add methods for token management, role lookups, permission checks.
    """
>>>>>>> 3c40219 (chore: initial commit)

    def __init__(self, session: AsyncSession) -> None:
        super().__init__(session, User)

<<<<<<< HEAD
    async def get_user_by_email(self, email: str) -> User | None:
        """Find a user by email address (case-insensitive)."""
        stmt = (
            select(User)
            .options(selectinload(User.roles))
            .where(
                func.lower(User.email) == email.lower(),
                User.is_deleted.is_(False)
            )
        )
        result = await self.session.execute(stmt)
        return result.scalar_one_or_none()

    async def get_user_by_id(self, user_id: uuid.UUID) -> User | None:
        """Lookup user for token validation with roles pre-loaded."""
        stmt = (
            select(User)
            .options(selectinload(User.roles))
            .where(User.id == user_id, User.is_deleted.is_(False))
        )
        result = await self.session.execute(stmt)
        return result.scalar_one_or_none()

    async def create_user(self, user_data: dict[str, Any]) -> User:
        """Insert a new user into the database."""
        user = User(**user_data)
        return await self.create(user)

    async def store_refresh_token(
        self, user_id: uuid.UUID, token_hash: str, expires_at: datetime
    ) -> RefreshToken:
        """Store a new refresh token for a user."""
        token = RefreshToken(
            user_id=user_id,
            token_hash=token_hash,
            expires_at=expires_at
        )
        self.session.add(token)
        await self.session.flush()
        return token

    async def revoke_refresh_token(self, token_hash: str) -> bool:
        """Revoke a refresh token by setting is_revoked to True."""
        stmt = (
            update(RefreshToken)
            .where(RefreshToken.token_hash == token_hash)
            .values(is_revoked=True)
        )
        result = await self.session.execute(stmt)
        await self.session.flush()
        return result.rowcount > 0

    async def get_refresh_token(self, token_hash: str) -> RefreshToken | None:
        """Retrieve an active refresh token by its hash."""
        stmt = select(RefreshToken).where(
            RefreshToken.token_hash == token_hash,
            RefreshToken.is_revoked.is_(False),
            RefreshToken.expires_at > datetime.now(timezone.utc)
        )
        result = await self.session.execute(stmt)
        return result.scalar_one_or_none()

    async def get_user_roles(self, user_id: uuid.UUID) -> list[Role]:
        """Fetch all roles assigned to a user."""
        stmt = (
            select(Role)
            .join(User.roles)
            .where(User.id == user_id, Role.is_deleted.is_(False))
        )
        result = await self.session.execute(stmt)
        return list(result.scalars().all())

    async def get_user_permissions(self, user_id: uuid.UUID) -> list[Permission]:
        """Fetch all unique permissions for a user across all roles."""
        stmt = (
            select(Permission)
            .distinct()
            .join(Permission.roles)
            .join(Role.users)
            .where(User.id == user_id, Permission.is_deleted.is_(False))
        )
        result = await self.session.execute(stmt)
        return list(result.scalars().all())
=======
    async def get_by_email(self, email: str) -> User | None:
        """Find a user by email address.

        TODO: Implement email lookup query with case-insensitive matching.
        """
        # TODO: Implement query
        ...

    async def get_user_roles(self, user_id) -> list:
        """Fetch all roles assigned to a user.

        TODO: Join through user_roles association table.
        """
        # TODO: Implement role lookup
        ...

    async def get_user_permissions(self, user_id) -> list:
        """Fetch all permissions for a user (aggregated from roles).

        TODO: Join roles -> role_permissions -> permissions.
        """
        # TODO: Implement permission aggregation
        ...
>>>>>>> 3c40219 (chore: initial commit)
