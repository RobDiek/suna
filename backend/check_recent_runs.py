
import asyncio
import os
import sys

# Add the current directory to sys.path to allow importing from core
sys.path.append(os.getcwd())

from core.services.db import execute, execute_one
from core.utils.config import config

async def check():
    print(f"Checking DB: {config.ENV_MODE}")
    
    # Check 10 most recent agent runs
    sql_runs = "SELECT id, thread_id, status, created_at FROM agent_runs ORDER BY created_at DESC LIMIT 10"
    runs = await execute(sql_runs, {})
    print("\nRecent Agent Runs:")
    for run in runs:
        print(f"Run ID: {run['id']}, Thread ID: {run['thread_id']}, Status: {run['status']}, Created At: {run['created_at']}")
        
    # Check 10 most recent threads
    sql_threads = "SELECT thread_id, project_id, account_id, name, created_at FROM threads ORDER BY created_at DESC LIMIT 10"
    threads = await execute(sql_threads, {})
    print("\nRecent Threads:")
    for t in threads:
        print(f"Thread ID: {t['thread_id']}, Project: {t['project_id']}, Owner: {t['account_id']}, Name: {t['name']}, Created: {t['created_at']}")

    # Check for runs without threads
    sql_orphans = """
    SELECT ar.id, ar.thread_id 
    FROM agent_runs ar
    LEFT JOIN threads t ON ar.thread_id = t.thread_id
    WHERE t.thread_id IS NULL
    LIMIT 10
    """
    orphans = await execute(sql_orphans, {})
    if orphans:
        print("\nOrphaned Runs (Exist in agent_runs but not in threads):")
        for o in orphans:
            print(f"Run ID: {o['id']}, Thread ID: {o['thread_id']}")
    else:
        print("\nNo orphaned runs found.")

if __name__ == "__main__":
    asyncio.run(check())
