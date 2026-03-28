import asyncio
import os
import sys
from sqlalchemy import text

# Add current directory to path
sys.path.append(os.getcwd())

from src.infra.database.session import async_session_factory

async def get_org_raw():
    async with async_session_factory() as s:
        res = await s.execute(text("SELECT id FROM organizations WHERE slug = 'acme-corp'"))
        row = res.fetchone()
        if row:
            print(f"ORG_UUID={row[0]}")
        else:
            print("ORG_NOT_FOUND")

if __name__ == "__main__":
    asyncio.run(get_org_raw())
