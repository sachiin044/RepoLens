# backend/core/auth.py

import os
import hashlib
from fastapi import Header, HTTPException
from backend.db.supabase import supabase

MASTER_API_KEY = os.getenv("MASTER_API_KEY")
API_KEY_PEPPER = os.getenv("API_KEY_PEPPER", "")


def hash_key(raw_key: str) -> str:
    """
    Hash API key with pepper before storing/comparing
    """
    return hashlib.sha256(f"{raw_key}{API_KEY_PEPPER}".encode()).hexdigest()


def require_api_key(x_api_key: str = Header(...)):
    """
    Dependency used by protected APIs
    """

    # 1️⃣ Allow master key (admin / bootstrap)
    if MASTER_API_KEY and x_api_key == MASTER_API_KEY:
        return {
            "role": "admin",
            "key_type": "master"
        }

    # 2️⃣ Validate normal user API key
    key_hash = hash_key(x_api_key)

    res = (
        supabase.table("api_keys")
        .select("*")
        .eq("key_hash", key_hash)
        .eq("is_active", True)
        .limit(1)
        .execute()
    )

    if not res.data:
        raise HTTPException(
            status_code=401,
            detail="Invalid or inactive API key"
        )

    return {
        "role": "user",
        "key_id": res.data[0]["id"],
        "key_name": res.data[0]["name"]
    }
