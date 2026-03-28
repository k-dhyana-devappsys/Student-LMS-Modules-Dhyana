<<<<<<< HEAD


=======
>>>>>>> 3c40219 (chore: initial commit)
"""Generic typed CRUD repository — services never touch SQLAlchemy directly."""

import uuid
from typing import Any

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from src.shared.base_model import BaseModel


class BaseRepository[T: BaseModel]:
    """Generic async CRUD repository for any SQLAlchemy model."""

    def __init__(self, session: AsyncSession, model: type[T]) -> None:
        self.session = session
        self.model = model

<<<<<<< HEAD
    async def get_by_id(self, entity_id: uuid.UUID, options: list[Any] | None = None) -> T | None:
        """Fetch by ID with an optional list of loader options (selectinload, etc)."""
=======
    async def get_by_id(self, entity_id: uuid.UUID) -> T | None:
>>>>>>> 3c40219 (chore: initial commit)
        stmt = select(self.model).where(
            self.model.id == entity_id,
            self.model.is_deleted.is_(False),
        )
<<<<<<< HEAD
        if options:
            stmt = stmt.options(*options)
        
        result = await self.session.execute(stmt)
        return result.scalar_one_or_none()

    async def list_all_paginated(
        self, *, page: int = 1, page_size: int = 20, options: list[Any] | None = None, **filters: Any
    ) -> dict[str, Any]:
        """Generic paginated listing with filters. Uses shared pagination utility."""
        from src.shared.pagination import paginate_offset
        stmt = select(self.model).where(self.model.is_deleted.is_(False))
        
        if options:
            stmt = stmt.options(*options)
            
        for field, value in filters.items():
            if hasattr(self.model, field) and value is not None:
                stmt = stmt.where(getattr(self.model, field) == value)
        
        # Default order by created_at desc if it exists
        if hasattr(self.model, "created_at"):
            stmt = stmt.order_by(getattr(self.model, "created_at").desc())
            
        return await paginate_offset(self.session, stmt, page=page, page_size=page_size)

    async def create(self, data: dict[str, Any]) -> T:
        """Instantiate from dict, add to session, and flush."""
        entity = self.model(**data)
        self.session.add(entity)
        await self.session.flush()
        await self.session.refresh(entity)
        return entity

    async def update(self, entity_id: uuid.UUID, data: dict[str, Any]) -> T | None:
        """Partial update by ID. Returns updated entity or None."""
        entity = await self.get_by_id(entity_id)
        if not entity:
            return None
        
        for field, value in data.items():
            if hasattr(entity, field) and value is not None:
                setattr(entity, field, value)
        
        await self.session.flush()
        await self.session.refresh(entity)
        return entity

    async def soft_delete(self, entity_id: uuid.UUID) -> bool:
        """Set is_deleted=True. Returns True if found."""
=======
        result = await self.session.execute(stmt)
        return result.scalar_one_or_none()

    async def list_all(
        self, *, offset: int = 0, limit: int = 20, **filters: Any
    ) -> list[T]:
        stmt = select(self.model).where(self.model.is_deleted.is_(False))
        for field, value in filters.items():
            if hasattr(self.model, field):
                stmt = stmt.where(getattr(self.model, field) == value)
        stmt = stmt.offset(offset).limit(limit)
        result = await self.session.execute(stmt)
        return list(result.scalars().all())

    async def create(self, entity: T) -> T:
        self.session.add(entity)
        await self.session.flush()
        return entity

    async def update(self, entity: T) -> T:
        await self.session.flush()
        return entity

    async def soft_delete(self, entity_id: uuid.UUID) -> None:
>>>>>>> 3c40219 (chore: initial commit)
        entity = await self.get_by_id(entity_id)
        if entity:
            entity.is_deleted = True  # type: ignore[assignment]
            await self.session.flush()
<<<<<<< HEAD
            return True
        return False
=======
>>>>>>> 3c40219 (chore: initial commit)
