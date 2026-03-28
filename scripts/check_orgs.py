import asyncio
import os
import sys
from sqlalchemy import text

# Add current directory to path
sys.path.append(os.getcwd())

from src.infra.database.session import async_session_factory

async def check_all_orgs():
    async with async_session_factory() as s:
        res = await s.execute(text("SELECT id, name, slug FROM organizations"))
        rows = res.fetchall()
        print(f"TOTAL_ORGS={len(rows)}")
        for row in rows:
            print(f"ID={row[0]} NAME={row[1]} SLUG={row[2]}")

if __name__ == "__main__":
    asyncio.run(check_all_orgs())
