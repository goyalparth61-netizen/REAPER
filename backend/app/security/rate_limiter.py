import time
from collections import defaultdict, deque
from threading import Lock
from fastapi import HTTPException, Request
from app.core.config import settings

# Local-process rate limits; deploy with a shared gateway for multiple workers.
_windows = defaultdict(deque)
_lock = Lock()


def _limit(key, count, period=60):
    now = time.monotonic()
    with _lock:
        window = _windows[key]
        while window and window[0] <= now - period:
            window.popleft()
        if len(window) >= count:
            raise HTTPException(429, "Too many requests. Please wait before trying again.", headers={"Retry-After": str(period)})
        window.append(now)
        # Keep data bounded even when new client identities continually arrive.
        if len(_windows) > 4096:
            stale = [k for k, v in _windows.items() if not v or v[-1] <= now - period]
            for k in stale:
                del _windows[k]
            while len(_windows) > 4096:
                _windows.pop(next(iter(_windows)))


def check_rate_limit(request: Request):
    _limit(("general", request.client.host if request.client else "unknown"), settings.RATE_LIMIT_PER_MINUTE)


def check_auth_rate_limit(request: Request):
    _limit(("auth", request.client.host if request.client else "unknown"), 10)


def check_repair_rate_limit(user_id: str):
    _limit(("repair", user_id), settings.REPAIR_SUBMISSIONS_PER_MINUTE)
