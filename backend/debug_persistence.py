
import asyncio
import os
import uuid
import datetime
from core.services.db import execute_one, execute_mutate
from core.threads.repo import create_new_thread_with_project

# Mock config to simulate local environment
os.environ["ENV_MODE"] = "local"

async def test_project_persistence():
    print("🧪 Testing Project Persistence...")
    
    # Use the valid user_id we found
    user_id = "f99f6328-c979-48d2-a662-6df7fbe8b630"
    account_id = user_id # In Basejump, personal account ID often matches user ID
    
    print(f"   Using User/Account ID: {account_id}")
    
    try:
        # 0. Ensure Account Exists
        print("   Ensuring account exists...")
        check_account = await execute_one("SELECT * FROM basejump.accounts WHERE id = :id", {"id": account_id})
        if not check_account:
            print("   ⚠️ Account not found, creating dummy account...")
            await execute_mutate("""
                INSERT INTO basejump.accounts (id, name, slug, personal_account, primary_owner_user_id, created_at, updated_at)
                VALUES (:id, :name, NULL, true, :id, NOW(), NOW())
            """, {
                "id": account_id,
                "name": "Debug Account"
            })
            print("   ✅ Dummy account created.")
        else:
            print("   ✅ Account exists.")

        # 1. Create Project & Thread (simulating api.py)
        print("   Calling create_new_thread_with_project...")
        result = await create_new_thread_with_project(account_id, "Persistence Test Project")
        
        project_id = result["project_id"]
        thread_id = result["thread_id"]
        
        print(f"   Created Project: {project_id}")
        print(f"   Created Thread: {thread_id}")
        
        # 2. Immediately check DB (simulating subsequent request)
        print("   Verifying existence in DB...")
        
        project_check = await execute_one(
            "SELECT project_id, name FROM projects WHERE project_id = :pid", 
            {"pid": project_id}
        )
        
        if project_check:
            print(f"   ✅ Project found in DB: {project_check['name']}")
        else:
            print(f"   ❌ Project NOT found in DB!")
            
        thread_check = await execute_one(
            "SELECT thread_id, name FROM threads WHERE thread_id = :tid", 
            {"tid": thread_id}
        )
        
        if thread_check:
            print(f"   ✅ Thread found in DB: {thread_check['name']}")
        else:
            print(f"   ❌ Thread NOT found in DB!")
            
    except Exception as e:
        print(f"   🚨 Error during test: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    asyncio.run(test_project_persistence())
