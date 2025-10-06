from slowapi import Limiter, _rate_limit_exceeded_handler
from slowapi.util import get_remote_address
from slowapi.errors import RateLimitExceeded
from fastapi import Request
from app.core.config import settings

limiter = Limiter(key_func=get_remote_address)

async def init_rate_limiter():
    """Initialize rate limiter."""
    pass  # slowapi doesn't need initialization

def rate_limit(times: int = None, seconds: int = 60):
    """Rate limiter dependency."""
    if times is None:
        times = settings.RATE_LIMIT_PER_MINUTE
    
    def _rate_limit_dependency():
        return limiter.limit(f"{times}/{seconds}second")
    
    return _rate_limit_dependency