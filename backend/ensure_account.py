"""
Utility to ensure user account exists in basejump schema
"""
from core.services.db import execute_one, execute_mutate
from core.utils.logger import logger


async def ensure_user_account(user_id: str) -> bool:
    """
    Ensure that a user has an account record and account_user link.
    Creates them if they don't exist.
    
    Args:
        user_id: The user's UUID
        
    Returns:
        True if account exists or was created successfully
    """
    try:
        account_id = user_id
        
        # Check if account exists
        account = await execute_one(
            "SELECT id FROM basejump.accounts WHERE id = :id",
            {"id": account_id}
        )
        
        if not account:
            logger.info(f"Creating missing account for user {user_id}")
            await execute_mutate("""
                INSERT INTO basejump.accounts (id, name, slug, personal_account, primary_owner_user_id, created_at, updated_at)
                VALUES (:id, :name, NULL, true, :id, NOW(), NOW())
            """, {
                "id": account_id,
                "name": "User Account"
            })
            logger.info(f"✅ Created account for user {user_id}")
        
        # Check if account_user link exists
        link = await execute_one(
            "SELECT account_id FROM basejump.account_user WHERE account_id = :aid AND user_id = :uid",
            {"aid": account_id, "uid": user_id}
        )
        
        if not link:
            logger.info(f"Creating missing account_user link for user {user_id}")
            await execute_mutate("""
                INSERT INTO basejump.account_user (account_id, user_id, account_role)
                VALUES (:aid, :uid, 'owner')
            """, {
                "aid": account_id,
                "uid": user_id
            })
            logger.info(f"✅ Created account_user link for user {user_id}")
        
        return True
        
    except Exception as e:
        logger.error(f"Failed to ensure account for user {user_id}: {e}")
        return False
