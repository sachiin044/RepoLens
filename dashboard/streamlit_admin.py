# dashboard/streamlit_admin.py

import streamlit as st
from supabase import create_client
from dotenv import load_dotenv
import os
from pathlib import Path

# ----------------------------------
# FORCE LOAD .env USING ABSOLUTE PATH
# ----------------------------------

ROOT_DIR = Path(__file__).resolve().parents[1]   # RepoLens/
ENV_PATH = ROOT_DIR / ".env"

load_dotenv(dotenv_path=ENV_PATH)

SUPABASE_URL = os.getenv("SUPABASE_URL")
SUPABASE_SERVICE_ROLE_KEY = os.getenv("SUPABASE_SERVICE_ROLE_KEY")

# DEBUG (remove later if you want)
# st.write("ENV PATH:", ENV_PATH)
# st.write("SUPABASE_URL:", SUPABASE_URL)

if not SUPABASE_URL or not SUPABASE_SERVICE_ROLE_KEY:
    st.error("Supabase environment variables not found. Check .env file.")
    st.stop()

supabase = create_client(
    SUPABASE_URL,
    SUPABASE_SERVICE_ROLE_KEY
)

# ----------------------------------
# UI
# ----------------------------------

st.title("RepoLens Admin Dashboard")

st.header("API Keys")
keys = supabase.table("api_keys").select("*").execute().data
st.dataframe(keys)

st.header("Usage Logs")
logs = (
    supabase
    .table("usage_logs")
    .select("*")
    .order("created_at", desc=True)
    .limit(200)
    .execute()
    .data
)
st.dataframe(logs)
