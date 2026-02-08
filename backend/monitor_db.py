#!/usr/bin/env python3
"""
Real-time monitor for project/thread creation and deletion
Run this while creating a project in the UI to see what happens
"""
import asyncio
from core.services.db import execute
from datetime import datetime

async def monitor():
    print("🔍 Monitoring database for changes...")
    print("Create a project in the UI now!\n")
    
    last_projects = set()
    last_threads = set()
    
    while True:
        try:
            # Check projects
            projects = await execute('SELECT project_id, name FROM projects')
            current_projects = {(str(p['project_id']), p['name']) for p in projects}
            
            # Check threads
            threads = await execute('SELECT thread_id, project_id, name FROM threads')
            current_threads = {(str(t['thread_id']), str(t['project_id']), t['name']) for t in threads}
            
            # Detect new projects
            new_projects = current_projects - last_projects
            if new_projects:
                for pid, name in new_projects:
                    print(f"✅ [{datetime.now().strftime('%H:%M:%S')}] NEW PROJECT: {pid} - {name}")
            
            # Detect deleted projects
            deleted_projects = last_projects - current_projects
            if deleted_projects:
                for pid, name in deleted_projects:
                    print(f"❌ [{datetime.now().strftime('%H:%M:%S')}] DELETED PROJECT: {pid} - {name}")
            
            # Detect new threads
            new_threads = current_threads - last_threads
            if new_threads:
                for tid, pid, name in new_threads:
                    print(f"✅ [{datetime.now().strftime('%H:%M:%S')}] NEW THREAD: {tid} in project {pid} - {name}")
            
            # Detect deleted threads
            deleted_threads = last_threads - current_threads
            if deleted_threads:
                for tid, pid, name in deleted_threads:
                    print(f"❌ [{datetime.now().strftime('%H:%M:%S')}] DELETED THREAD: {tid} from project {pid} - {name}")
            
            last_projects = current_projects
            last_threads = current_threads
            
            await asyncio.sleep(0.5)  # Check every 500ms
            
        except KeyboardInterrupt:
            print("\n\n📊 Final state:")
            print(f"Projects: {len(current_projects)}")
            print(f"Threads: {len(current_threads)}")
            break
        except Exception as e:
            print(f"Error: {e}")
            await asyncio.sleep(1)

if __name__ == "__main__":
    import os
    os.environ["ENV_MODE"] = "local"
    asyncio.run(monitor())
