import asyncio
import os
import sys
from sqlalchemy import text
sys.path.append(os.getcwd())
from src.infra.database.session import async_session_factory
async def f():
    async with async_session_factory() as s:
        r = await s.execute(text('SELECT id FROM organizations'))
        org_id = r.scalar()
        with open('org_id.txt', 'w') as f:
            f.write(str(org_id))
if __name__ == "__main__":
    asyncio.run(f())
