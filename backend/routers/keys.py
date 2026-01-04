# backend/routers/keys.py

from fastapi import APIRouter, Depends, HTTPException
from backend.core.security import generate_api_key, hash_api_key
from backend.db.supabase import supabase
from backend.core.auth import require_api_key

router = APIRouter(prefix="/keys", tags=["API Keys"])


@router.post("/generate")
def generate_key(
    name: str = "default",
    api_key=Depends(require_api_key)
):
    """
    Generate a new API key for the authenticated user.
    """
    raw_key = generate_api_key()
    key_hash = hash_api_key(raw_key)

    supabase.table("api_keys").insert({
        "user_id": api_key["user_id"],
        "key_hash": key_hash,
        "name": name,
        "is_active": True
    }).execute()

    # SHOW ONLY ONCE
    return {
        "api_key": raw_key,
        "warning": "Store this key securely. You will not see it again."
    }


@router.post("/revoke")
def revoke_key(
    key_id: str,
    api_key=Depends(require_api_key)
):
    """
    Revoke an existing API key.
    """
    supabase.table("api_keys").update({
        "is_active": False
    }).eq("id", key_id).eq("user_id", api_key["user_id"]).execute()

    return {"status": "API key revoked"}
