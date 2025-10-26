"""API dependencies for future authentication."""

from typing import Dict


async def get_current_user() -> Dict[str, str]:
    """
    Get current user (placeholder for future auth).
    
    TODO: Implement when authentication is added.
    """
    return {"user_id": "default"}


async def get_user_from_ws_token(token: str) -> Dict[str, str]:
    """
    Get user from WebSocket token (placeholder for future auth).
    
    TODO: Implement token validation when auth is added.
    """
    return {"user_id": "default"}

