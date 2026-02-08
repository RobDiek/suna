"""
Ensure basejump account exists for a user (Fix B: avoid FK violations when creating threads).
Users in auth.users may not have a row in basejump.accounts if they were created via admin/dev sign-in.
"""
from core.utils.logger import logger
from core.notifications.presence_repo import validate_account_exists


async def ensure_user_account(account_id: str) -> None:
    """
    Ensure basejump.accounts has a personal account for this user.
    If missing, create it (and basejump.account_user) so thread/project inserts do not hit FK violations.
    """
    if not account_id:
        return
    try:
        exists = await validate_account_exists(account_id)
        if exists:
            return
        from core.services.db import execute_mutate
        from datetime import datetime, timezone
        now = datetime.now(timezone.utc)
        # Personal account: id = primary_owner_user_id = account_id (user id from JWT)
        sql_account = """
        INSERT INTO basejump.accounts (id, primary_owner_user_id, personal_account, name, created_at, updated_at)
        VALUES (:id, :primary_owner_user_id, true, 'Personal', :now, :now)
        ON CONFLICT (id) DO NOTHING
        """
        await execute_mutate(sql_account, {
            "id": account_id,
            "primary_owner_user_id": account_id,
            "now": now,
        })
        # Link user to account as owner (PK is user_id, account_id)
        sql_member = """
        INSERT INTO basejump.account_user (account_id, user_id, account_role)
        VALUES (:account_id, :user_id, 'owner')
        ON CONFLICT (user_id, account_id) DO NOTHING
        """
        await execute_mutate(sql_member, {"account_id": account_id, "user_id": account_id})
        logger.info(f"✅ [ensure_user_account] Created basejump account for {account_id[:8]}...")
    except Exception as e:
        logger.warning(f"[ensure_user_account] Failed for {account_id}: {e}")
        raise
