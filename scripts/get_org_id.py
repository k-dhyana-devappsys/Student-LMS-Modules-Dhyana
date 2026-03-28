import asyncio
import os
import sys

# Add current directory to path
sys.path.append(os.getcwd())

from src.infra.database.session import async_session_factory
from src.modules.users.models import Organization
from sqlalchemy import select

async def get_org():
    async with async_session_factory() as s:
        res = await s.execute(select(Organization).where(Organization.slug == 'acme-corp'))
        org = res.scalars().first()
        if org:
            print(f"ORG_UUID={org.id}")
        else:
            print("ORG_NOT_FOUND")

if __name__ == "__main__":
    asyncio.run(get_org())
