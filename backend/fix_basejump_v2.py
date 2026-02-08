#!/usr/bin/env python3
"""
Fix all remaining basejump schema access errors in sandbox/api.py
"""
import re

file_path = "/Users/robin.dieker/DiekSuna/suna/backend/core/sandbox/api.py"

# Read the file
with open(file_path, 'r') as f:
    lines = f.readlines()

# Track changes
changes_made = 0

# Process line by line
i = 0
while i < len(lines):
    line = lines[i]
    
    # Check if this line contains the basejump schema access
    if ".schema('basejump').from_('account_user').select('account_role').eq('user_id', user_id).eq('account_id', account_id).execute()" in line:
        # Get the indentation
        indent = len(line) - len(line.lstrip())
        indent_str = ' ' * indent
        
        # Replace this line and the next with the SQL version
        lines[i] = f"{indent_str}from core.services.db import execute_one\n"
        lines.insert(i+1, f"{indent_str}account_user_result = await execute_one(\n")
        lines.insert(i+2, f'{indent_str}    "SELECT account_role FROM basejump.account_user WHERE user_id = :uid AND account_id = :aid",\n')
        lines.insert(i+3, f'{indent_str}    {{"uid": user_id, "aid": account_id}}\n')
        lines.insert(i+4, f"{indent_str})\n")
        
        # Find and fix the next line with the check
        j = i + 5
        while j < min(i + 10, len(lines)):
            if "if not (account_user_result.data and len(account_user_result.data) > 0):" in lines[j]:
                check_indent = len(lines[j]) - len(lines[j].lstrip())
                check_indent_str = ' ' * check_indent
                lines[j] = f"{check_indent_str}if not account_user_result:\n"
                break
            j += 1
        
        changes_made += 1
        i += 5  # Skip the lines we just inserted
    
    # Check for the multi-line version (admin check)
    elif ".schema('basejump').from_('account_user').select(" in line:
        # Get the indentation
        indent = len(line) - len(line.lstrip())
        indent_str = ' ' * indent
        
        # Replace this line and next few lines
        lines[i] = f"{indent_str}from core.services.db import execute_one\n"
        
        # Skip the next line (continuation)
        if i + 1 < len(lines) and "'account_role'" in lines[i+1]:
            lines[i+1] = f"{indent_str}account_user_result = await execute_one(\n"
            
        # Skip the execute line
        if i + 2 < len(lines) and ").eq('user_id', user_id).execute()" in lines[i+2]:
            lines[i+2] = f'{indent_str}    "SELECT account_role FROM basejump.account_user WHERE user_id = :uid",\n'
            lines.insert(i+3, f'{indent_str}    {{"uid": user_id}}\n')
            lines.insert(i+4, f"{indent_str})\n")
            
            # Fix the check logic
            j = i + 5
            while j < min(i + 15, len(lines)):
                if "if account_user_result.data:" in lines[j]:
                    check_indent = len(lines[j]) - len(lines[j].lstrip())
                    check_indent_str = ' ' * check_indent
                    lines[j] = f"{check_indent_str}if account_user_result and account_user_result.get('account_role') == 'owner':\n"
                    # Remove the for loop and break
                    if j + 1 < len(lines) and "for row in account_user_result.data:" in lines[j+1]:
                        del lines[j+1:j+4]  # Remove for loop, if check, and break
                    break
                j += 1
            
            changes_made += 1
            i += 5
        else:
            i += 1
    else:
        i += 1

# Write back
with open(file_path, 'w') as f:
    f.writelines(lines)

print(f"✅ Fixed {changes_made} basejump schema access errors")
