
import asyncio
from sqlalchemy import select
from src.infra.database.session import async_session_factory
from src.modules.users.models import User

async def verify_db() -> None:
    async with async_session_factory() as session:
        stmt = select(User).limit(5)
        result = await session.execute(stmt)
        users = result.scalars().all()
        
        for user in users:
            print(f"Email: {user.email}, Role: {user.role}, Phone: {user.phone_number}, Batch: {user.batch}")

if __name__ == "__main__":
    asyncio.run(verify_db())
