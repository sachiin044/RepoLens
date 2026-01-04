# backend/core/security.py

import secrets
import hashlib
import hmac
import os

# Prefix helps identify RepoLens keys easily
API_KEY_PREFIX = "rl_"


def generate_api_key() -> str:
    """
    Generates a secure API key.
    This key is shown ONLY ONCE to the user.
    """
    random_part = secrets.token_urlsafe(32)
    return f"{API_KEY_PREFIX}{random_part}"


def hash_api_key(api_key: str) -> str:
    """
    Hashes API key using HMAC + SHA256.
    This hash is stored in DB, never the raw key.
    """
    pepper = os.getenv("API_KEY_PEPPER")

    if not pepper:
        raise RuntimeError("API_KEY_PEPPER is not set in environment variables")

    return hmac.new(
        pepper.encode("utf-8"),
        api_key.encode("utf-8"),
        hashlib.sha256
    ).hexdigest()
