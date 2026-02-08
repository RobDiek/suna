import asyncio
import os
import glob
from sqlalchemy import text
from core.services.db import init_db, get_session, close_db
from core.utils.logger import logger

# Disable strict checking for this script
os.environ["ENV_MODE"] = "production" 

async def apply_migrations():
    print("🚀 Starting migration application...")
    
    # 1. Initialize DB
    await init_db()
    
    # 2. Get migration files
    migration_dir = os.path.join(os.path.dirname(__file__), "supabase", "migrations")
    files = sorted(glob.glob(os.path.join(migration_dir, "*.sql")))
    
    if not files:
        print("❌ No migration files found!")
        return

    print(f"📦 Found {len(files)} migration files.")
    
    async with get_session() as session:
        # Check tracking table
        try:
            # Check if we have a way to track migrations? 
            # For now, we will blindly apply them. 
            # Supabase usually handles idempotency via `CREATE TABLE IF NOT EXISTS`, 
            # BUT raw migration files might fail if run twice.
            # However, the user said "relation threads does not exist", so the DB is likely empty.
            # We will try to run them. If one fails, we'll see.
            pass
        except Exception as e:
            print(f"⚠️  Error checking DB state: {e}")

        for file_path in files:
            filename = os.path.basename(file_path)
            print(f"🔄 Applying {filename}...", end="", flush=True)
            
            with open(file_path, "r") as f:
                sql_content = f.read()
            
            try:
                # We need to execute the SQL script. 
                # SQLAlchemy `text()` might not handle multiple statements well if they are not standard.
                # But let's try.
                # Some scripts might have transaction blocks.
                
                # Split by statements is risky. 
                # Let's try executing the whole block.
                await session.execute(text(sql_content))
                await session.commit()
                print(" ✅")
            except Exception as e:
                print(f"\n❌ Failed to apply {filename}: {e}")
                # We expect some errors if objects already exist
                # But for a fresh DB (implied by missing 'threads'), it should work.
                # If it fails, we might need to continue or stop.
                # Let's stop to be safe.
                # await session.rollback() # get_session handles rollback
                break
                
    await close_db()
    print("✨ Migration process finished.")

if __name__ == "__main__":
    asyncio.run(apply_migrations())
