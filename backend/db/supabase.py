# backend/db/supabase.py

import os
from dotenv import load_dotenv
load_dotenv()
from supabase import create_client, Client
import os
print("SUPABASE_URL =", os.getenv("SUPABASE_URL"))

# 🔑 LOAD ENV VARIABLES HERE (VERY IMPORTANT)

SUPABASE_URL = os.getenv("SUPABASE_URL")
SUPABASE_SERVICE_ROLE_KEY = os.getenv("SUPABASE_SERVICE_ROLE_KEY")

if not SUPABASE_URL or not SUPABASE_SERVICE_ROLE_KEY:
    raise RuntimeError("Supabase environment variables not set")

supabase: Client = create_client(
    SUPABASE_URL,
    SUPABASE_SERVICE_ROLE_KEY
)
