from fastapi import HTTPException, status
from app.storage.session_store import session_store
from app.config import get_settings

settings = get_settings()


def check_rate_limit(user_id: str):
    """Check rate limit for a user. Raises 429 if exceeded."""
    limited, message = session_store.is_rate_limited(
        user_id=user_id,
        per_minute=settings.RATE_LIMIT_PER_MINUTE,
        per_day=settings.RATE_LIMIT_PER_DAY,
    )
    if limited:
        raise HTTPException(
            status_code=status.HTTP_429_TOO_MANY_REQUESTS,
            detail=message,
            headers={"Retry-After": "60"},
        )
