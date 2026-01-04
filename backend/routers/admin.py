# backend/routers/admin.py

from fastapi import APIRouter, HTTPException
from backend.db.supabase import supabase

router = APIRouter(prefix="/admin", tags=["Admin"])


@router.get("/usage")
def usage_summary(limit: int = 100):
    """
    Admin endpoint to view recent usage logs.
    """
    result = (
        supabase
        .table("usage_logs")
        .select("*")
        .order("created_at", desc=True)
        .limit(limit)
        .execute()
    )

    return result.data
