
import asyncio
import os
import uuid
from core.services.db import execute_one, execute_mutate

# Mock config to simulate local environment
os.environ["ENV_MODE"] = "local"

async def fix_account_link():
    print("🔧 Fixing User-Account Link...")
    
    user_id = "f99f6328-c979-48d2-a662-6df7fbe8b630"
    account_id = user_id
    
    print(f"   User ID: {user_id}")
    print(f"   Account ID: {account_id}")
    
    try:
        # Check if link exists
        check = await execute_one(
            "SELECT * FROM basejump.account_user WHERE account_id = :aid AND user_id = :uid",
            {"aid": account_id, "uid": user_id}
        )
        
        if check:
            print("   ✅ Link already exists!")
            return
            
        print("   ⚠️ Link missing. Creating it...")
        
        # Insert link
        await execute_mutate("""
            INSERT INTO basejump.account_user (account_id, user_id, account_role)
            VALUES (:aid, :uid, 'owner')
        """, {
            "aid": account_id,
            "uid": user_id
        })
        
        print("   ✅ Link created successfully.")
        
    except Exception as e:
        print(f"   🚨 Error: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    asyncio.run(fix_account_link())
