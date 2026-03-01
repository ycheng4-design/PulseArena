from __future__ import annotations
import logging

import firebase_admin.auth
from fastapi import Header, HTTPException, status

logger = logging.getLogger(__name__)


async def require_auth(authorization: str = Header(...)) -> str:
    """Verify Firebase ID token. Returns uid on success."""
    if not authorization.startswith("Bearer "):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Missing Bearer token",
        )
    token = authorization[7:]
    try:
        decoded = firebase_admin.auth.verify_id_token(token)
        return decoded["uid"]
    except Exception as exc:
        logger.warning(f"Token verification failed: {exc}")
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or expired token",
        )
