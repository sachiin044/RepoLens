import streamlit as st
import requests

API_BASE = "http://127.0.0.1:8000"

st.set_page_config(page_title="RepoLens", layout="wide")
st.title("RepoLens – Ask Your Repository")

# -------------------------------------------------
# Session State
# -------------------------------------------------
if "api_key" not in st.session_state:
    st.session_state.api_key = None

if "authenticated" not in st.session_state:
    st.session_state.authenticated = False

if "repo_indexed" not in st.session_state:
    st.session_state.repo_indexed = False

# =================================================
# 1️⃣ AUTHENTICATION
# =================================================
st.subheader("1. Authenticate")

if not st.session_state.authenticated:
    api_key = st.text_input(
        "Enter your API key",
        type="password",
        placeholder="rl_live_..."
    )

    if st.button("Authenticate"):
        with st.spinner("Authenticating API key..."):
            res = requests.post(
                f"{API_BASE}/auth/verify",
                headers={"x-api-key": api_key},
                timeout=10
            )

        if res.status_code == 200:
            st.session_state.api_key = api_key
            st.session_state.authenticated = True
            st.success("Authentication successful")
        else:
            st.error("Invalid API key")
            st.stop()
else:
    st.success("Authenticated")

# =================================================
# 2️⃣ REPOSITORY INDEXING
# =================================================
if st.session_state.authenticated:
    st.divider()
    st.subheader("2. Index Repository")

    repo_url = st.text_input(
        "GitHub Repository URL",
        placeholder="https://github.com/user/repo"
    )

    if st.button("Index Repository"):
        if not repo_url.strip():
            st.warning("Please enter a repository URL")
            st.stop()

        with st.spinner("Indexing repository..."):
            res = requests.post(
                f"{API_BASE}/repo/index",
                headers={"x-api-key": st.session_state.api_key},
                json={"repo_url": repo_url},
                timeout=120
            )

        if res.status_code == 200:
            st.session_state.repo_indexed = True
            st.success("Repository indexed successfully")
        else:
            st.error(res.text)
            st.stop()

# =================================================
# 3️⃣ ASK QUESTIONS
# =================================================
if st.session_state.repo_indexed:
    st.divider()
    st.subheader("3. Ask Questions")

    question = st.text_area(
        "Your question",
        placeholder="What does main.py do?"
    )

    if st.button("Ask RepoLens"):
        if not question.strip():
            st.warning("Enter a question")
            st.stop()

        with st.spinner("Thinking..."):
            res = requests.post(
                f"{API_BASE}/query",
                headers={"x-api-key": st.session_state.api_key},
                json={"question": question},
                timeout=60
            )

        if res.status_code == 200:
            data = res.json()

            st.markdown("### Answer")
            st.write(data.get("answer", data))

            if "code" in data:
                st.markdown("### Code")
                st.code(data["code"])
        else:
            st.error(res.text)
