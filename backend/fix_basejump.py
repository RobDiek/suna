#!/usr/bin/env python3
"""
Fix all basejump schema access errors in sandbox/api.py
Replace PostgREST calls with direct SQL queries
"""
import re

file_path = "/Users/robin.dieker/DiekSuna/suna/backend/core/sandbox/api.py"

# Read the file
with open(file_path, 'r') as f:
    content = f.read()

# Pattern to match the basejump schema access
pattern = r"account_user_result = await client\.schema\('basejump'\)\.from_\('account_user'\)\.select\('account_role'\)\.eq\('user_id', user_id\)\.eq\('account_id', account_id\)\.execute\(\)"

# Replacement with direct SQL
replacement = """# Use direct SQL instead of PostgREST since basejump schema is not exposed
        from core.services.db import execute_one
        account_user_result = await execute_one(
            "SELECT account_role FROM basejump.account_user WHERE user_id = :uid AND account_id = :aid",
            {"uid": user_id, "aid": account_id}
        )"""

# Replace all occurrences
new_content = re.sub(pattern, replacement, content)

# Also fix the check pattern
old_check = r"if not \(account_user_result\.data and len\(account_user_result\.data\) > 0\):"
new_check = "if not account_user_result:"
new_content = re.sub(old_check, new_check, new_content)

# Write back
with open(file_path, 'w') as f:
    f.write(new_content)

print("✅ Fixed all basejump schema access errors")
print(f"Replaced {content.count(pattern)} instances")
