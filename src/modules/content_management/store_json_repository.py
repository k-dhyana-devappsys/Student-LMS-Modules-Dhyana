import uuid
from typing import Any

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
 
from src.shared.base_repository import BaseRepository
from src.shared.pagination import paginate_offset
from src.modules.content_management.models import StoreJson

class StoreJsonRepository(BaseRepository[StoreJson]):
    def __init__(self,session:AsyncSession) -> None:
        super().__init__(session, StoreJson)
    
    async def create(self, json_file: dict[str, Any]) -> StoreJson:
        record = StoreJson(json_file=json_file)
        self.session.add(record)
        await self.session.flush()
        await self.session.refresh(record)
        return record
    
    async def get_by_id(self, record_id: uuid.UUID) -> StoreJson | None:
        stmt = select(StoreJson).where(
            StoreJson.id == record_id,
            StoreJson.is_deleted.is_(False),
        )
        result = await self.session.execute(stmt)
        return result.scalar_one_or_none()
    
    async def list_all(self, *, page: int = 1, page_size: int = 20) -> dict:
        stmt = (
            select(StoreJson)
            .where(StoreJson.is_deleted.is_(False))
            .order_by(StoreJson.created_at.desc())
        )
        return await paginate_offset(self.session, stmt, page=page, page_size=page_size)
    
    async def soft_delete(self, record_id: uuid.UUID) -> bool:
        record = await self.get_by_id(record_id)
        if not record:
            return False
        record.is_deleted = True
        await self.session.flush()
        return True
    