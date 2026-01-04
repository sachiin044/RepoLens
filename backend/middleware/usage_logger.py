# backend/middleware/usage_logger.py

import time
from fastapi import Request
from backend.db.supabase import supabase


async def usage_logger(request: Request, call_next):
    start_time = time.time()

    response = await call_next(request)

    duration_ms = int((time.time() - start_time) * 1000)

    api_key_id = getattr(request.state, "api_key_id", None)

    # Log only if API key exists
    if api_key_id:
        supabase.table("usage_logs").insert({
            "api_key_id": api_key_id,
            "endpoint": request.url.path,
            "status_code": response.status_code,
            "latency_ms": duration_ms
        }).execute()

        # Update last_used timestamp
        supabase.table("api_keys").update({
            "last_used": "now()"
        }).eq("id", api_key_id).execute()

    return response
