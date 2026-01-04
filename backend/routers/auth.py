# auth.py

from fastapi import Header, HTTPException, status
from typing import Optional
import hmac
import hashlib
import os

from backend.db.supabase import supabase


# ==============================
# CONFIG
# ==============================

API_KEY_HEADER = "x-api-key"
API_KEY_PEPPER = os.getenv("API_KEY_PEPPER")

if not API_KEY_PEPPER:
    raise RuntimeError("API_KEY_PEPPER not set in environment")


# ==============================
# HELPERS
# ==============================

def hash_api_key(api_key: str) -> str:
    """
    Hash API key using HMAC + SHA256.
    This hash is what we store and compare in DB.
    """
    return hmac.new(
        API_KEY_PEPPER.encode(),
        api_key.encode(),
        hashlib.sha256
    ).hexdigest()


# ==============================
# AUTH DEPENDENCY
# ==============================

def require_api_key(
    x_api_key: Optional[str] = Header(None)
):
    """
    FastAPI dependency to protect endpoints with API key auth.
    """

    if not x_api_key:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Missing API key"
        )

    # --------------------------------------------------
    # 🚨 TEMPORARY BOOTSTRAP (REMOVE AFTER FIRST KEY)
    # --------------------------------------------------
    if x_api_key == "bootstrap":
        return {
            "id": "bootstrap",
            "name": "bootstrap-admin",
            "user_id": None,
            "is_bootstrap": True
        }

    # --------------------------------------------------
    # NORMAL AUTH FLOW
    # --------------------------------------------------
    hashed_key = hash_api_key(x_api_key)

    response = (
        supabase
        .table("api_keys")
        .select("*")
        .eq("key_hash", hashed_key)
        .eq("is_active", True)
        .execute()
    )

    if not response.data:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or revoked API key"
        )

    key = response.data[0]

    # Update last_used timestamp (best-effort, non-blocking)
    try:
        supabase.table("api_keys").update(
            {"last_used": "now()"}
        ).eq("id", key["id"]).execute()
    except Exception:
        pass

    return {
        "id": key["id"],
        "name": key.get("name"),
        "user_id": key.get("user_id"),
        "is_bootstrap": False
    }
