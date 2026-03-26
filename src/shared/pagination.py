"""Pagination helpers for cursor-based and offset-based pagination."""

from typing import Any

from sqlalchemy import Select, func, select
from sqlalchemy.ext.asyncio import AsyncSession


async def paginate_offset(
    session: AsyncSession,
    stmt: Select[Any],
    page: int = 1,
    page_size: int = 20,
) -> dict[str, Any]:
    """Apply offset pagination and return items with metadata."""
    count_stmt = select(func.count()).select_from(stmt.subquery())
    total = (await session.execute(count_stmt)).scalar_one()

    offset = (page - 1) * page_size
    items_result = await session.execute(stmt.offset(offset).limit(page_size))
    items = list(items_result.scalars().all())

    return {
        "items": items,
        "total": total,
        "page": page,
        "page_size": page_size,
        "total_pages": (total + page_size - 1) // page_size,
    }
