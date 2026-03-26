"""Service layer for StoreJson — generic JSON blob storage."""

import uuid
from typing import Any

from fastapi import HTTPException,status
from sqlalchemy.ext.asyncio import AsyncSession

from src.modules.content_management.store_json_repository import StoreJsonRepository
from src.modules.content_management.schemas import StoreJsonCreate, StoreJsonResponse

from src.modules.content_management.exceptions import StoreJsonNotFoundError


class StoreJsonService:
    def __init__(self, db: AsyncSession) -> None:
        self._repo = StoreJsonRepository(db)

    async def upload(self, payload: StoreJsonCreate) -> StoreJsonResponse:
        """Store a raw JSON blob uploaded by admin."""
        record = await self._repo.create(payload.json_file)
        return StoreJsonResponse.model_validate(record)

    async def get(self, record_id: uuid.UUID) -> StoreJsonResponse:
        """Retrieve a stored JSON blob by ID."""
        record = await self._repo.get(record_id)
        if not record:
            raise StoreJsonNotFoundError(str(record_id))
        return StoreJsonResponse.model_validate(record)

    async def list(self, page: int = 1, page_size: int = 20) -> dict:
        """List stored JSON blobs with pagination."""
        return await self._repo.list_all(page=page, page_size=page_size)

    async def delete(self, record_id: uuid.UUID) -> None:
        """Delete a stored JSON blob by ID."""
        record = await self._repo.get(record_id)
        if not record:
            raise StoreJsonNotFoundError(str(record_id))
        await self._repo.delete(record_id)

 
    

    