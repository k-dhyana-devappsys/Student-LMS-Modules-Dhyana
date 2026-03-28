
import asyncio
from sqlalchemy import select
from src.shared.utils.security import verify_password
from src.infra.database.session import async_session_factory
from src.modules.users.models import User

async def verify_admin() -> None:
    async with async_session_factory() as session:
        stmt = select(User).where(User.email == "admin@lms.com")
        result = await session.execute(stmt)
        user = result.scalar_one_or_none()
        
        if user:
            is_valid = verify_password("admin123", user.hashed_password)
            print(f"User: {user.email}")
            print(f"Role: {user.role}")
            print(f"Hash in DB: {user.hashed_password}")
            print(f"Verify 'admin123': {is_valid}")
        else:
            print("User admin@lms.com not found.")

if __name__ == "__main__":
    asyncio.run(verify_admin())
