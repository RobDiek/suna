#!/usr/bin/env python3
"""
Test script to simulate project creation and verify persistence
"""
import asyncio
import os
from core.threads.repo import create_new_thread_with_project
from core.services.db import execute_one

os.environ["ENV_MODE"] = "local"

async def test_create_project():
    user_id = "f99f6328-c979-48d2-a662-6df7fbe8b630"
    account_id = user_id
    
    print(f"Creating project for account: {account_id}")
    
    try:
        # Create project
        result = await create_new_thread_with_project(account_id, "Test Project Creation")
        project_id = result["project_id"]
        thread_id = result["thread_id"]
        
        print(f"✅ Created project: {project_id}")
        print(f"✅ Created thread: {thread_id}")
        
        # Immediately verify it exists
        project_check = await execute_one(
            "SELECT project_id, name, account_id FROM projects WHERE project_id = :pid",
            {"pid": project_id}
        )
        
        if project_check:
            print(f"✅ Project verified in DB: {project_check['name']}")
            print(f"   Account ID: {project_check['account_id']}")
        else:
            print(f"❌ Project NOT found in DB immediately after creation!")
            
    except Exception as e:
        print(f"❌ Error: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    asyncio.run(test_create_project())
