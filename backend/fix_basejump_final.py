#!/usr/bin/env python3
"""
Fix ALL basejump schema access errors in sandbox/api.py - FINAL VERSION
This script properly handles all cases including admin checks
"""
import re

file_path = "/Users/robin.dieker/DiekSuna/suna/backend/core/sandbox/api.py"

with open(file_path, 'r') as f:
    content = f.read()

# Pattern 1: Standard single-line basejump access
pattern1 = r"account_user_result = await client\.schema\('basejump'\)\.from_\('account_user'\)\.select\('account_role'\)\.eq\('user_id', user_id\)\.eq\('account_id', account_id\)\.execute\(\)"
replacement1 = """from core.services.db import execute_one
        account_user_result = await execute_one(
            "SELECT account_role FROM basejump.account_user WHERE user_id = :uid AND account_id = :aid",
            {"uid": user_id, "aid": account_id}
        )"""

content = re.sub(pattern1, replacement1, content)

# Pattern 2: Multi-line basejump access for admin check
pattern2 = r"account_user_result = await client\.schema\('basejump'\)\.from_\('account_user'\)\.select\(\s+'account_role'\s+\)\.eq\('user_id', user_id\)\.execute\(\)"
replacement2 = """from core.services.db import execute_one
        account_user_result = await execute_one(
            "SELECT account_role FROM basejump.account_user WHERE user_id = :uid",
            {"uid": user_id}
        )"""

content = re.sub(pattern2, replacement2, content)

# Fix the check patterns
content = re.sub(
    r"if not \(account_user_result\.data and len\(account_user_result\.data\) > 0\):",
    "if not account_user_result:",
    content
)

# Fix admin check logic
content = re.sub(
    r"is_admin = False\s+if account_user_result\.data:\s+for row in account_user_result\.data:\s+if row\.get\('account_role'\) == 'owner':\s+is_admin = True\s+break",
    "is_admin = False\n        if account_user_result and account_user_result.get('account_role') == 'owner':\n            is_admin = True",
    content,
    flags=re.DOTALL
)

with open(file_path, 'w') as f:
    f.write(content)

print("✅ Fixed all basejump schema access errors")
