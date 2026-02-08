
import asyncio
from sqlalchemy import text
from core.services.db import init_db, get_session, close_db
import os

os.environ["ENV_MODE"] = "production"

async def check_basejump():
    await init_db()
    async with get_session() as session:
        try:
            # Check schema existence
            res = await session.execute(text("SELECT schema_name FROM information_schema.schemata WHERE schema_name = 'basejump'"))
            schema_exists = res.scalar()
            if schema_exists:
                print("✅ 'basejump' schema exists.")
            else:
                print("❌ 'basejump' schema is MISSING.")
                return

            # Check accounts table
            result = await session.execute(text("SELECT count(*) FROM basejump.accounts"))
            print(f"✅ 'basejump.accounts' table exists. Count: {result.scalar()}")
            
            # Check account_user table
            result = await session.execute(text("SELECT count(*) FROM basejump.account_user"))
            print(f"✅ 'basejump.account_user' table exists. Count: {result.scalar()}")
            
        except Exception as e:
            print(f"❌ Basejump check failed: {e}")
    await close_db()

if __name__ == "__main__":
    asyncio.run(check_basejump())
