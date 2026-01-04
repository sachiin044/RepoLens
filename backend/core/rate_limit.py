# backend/core/rate_limit.py

import time
from fastapi import HTTPException

REQUEST_LIMIT = 100
WINDOW_SECONDS = 60

_cache = {}


def check_rate_limit(api_key_id: str):
    now = time.time()

    record = _cache.get(api_key_id, {"count": 0, "start": now})

    if now - record["start"] > WINDOW_SECONDS:
        record = {"count": 0, "start": now}

    record["count"] += 1
    _cache[api_key_id] = record

    if record["count"] > REQUEST_LIMIT:
        raise HTTPException(
            status_code=429,
            detail="Rate limit exceeded"
        )
