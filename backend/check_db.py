import asyncio
from sqlalchemy import text
from core.services.db import init_db, get_session, close_db
import os

# Disable strict checking for this script
os.environ["ENV_MODE"] = "production"

async def check_threads():
    await init_db()
    async with get_session() as session:
        try:
            result = await session.execute(text("SELECT count(*) FROM threads"))
            print(f"✅ 'threads' table exists. Count: {result.scalar()}")
        except Exception as e:
            print(f"❌ 'threads' table check failed: {e}")
    await close_db()

if __name__ == "__main__":
    asyncio.run(check_threads())
