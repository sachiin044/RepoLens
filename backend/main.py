# backend/main.py

from fastapi import FastAPI, Depends
from pydantic import BaseModel
from dotenv import load_dotenv
import os

import os
print("SUPABASE_URL:", os.getenv("SUPABASE_URL"))


# ----------- SECURITY & MIDDLEWARE -----------
from backend.core.auth import require_api_key
from backend.middleware.usage_logger import usage_logger

# ----------- CORE REPOLENS LOGIC (UNCHANGED) -----------
from backend.ingest import clone_repo, read_repo_files
from backend.embed import create_vector_store
from backend.rag import ask_question
from backend.router import route_question
from backend.followups import generate_followups

from backend.routers.keys import router as keys_router
from backend.routers.admin import router as admin_router

# ----------- ENV SETUP -----------
load_dotenv()

# ----------- APP INIT -----------
app = FastAPI(
    title="RepoLens API",
    description="API-first access layer for RepoLens",
    version="1.0.0"
)

# Attach usage logging middleware
app.middleware("http")(usage_logger)
app.include_router(keys_router)
app.include_router(admin_router)

# ----------- GLOBAL STATE -----------
VECTOR_STORE = None
REPO_MANIFEST = None
REPO_PATH = None

# ----------- REQUEST MODELS -----------

class RepoRequest(BaseModel):
    repo_url: str


class ChatRequest(BaseModel):
    question: str

# ----------- HELPER FUNCTIONS -----------

def find_file_entry(filename: str):
    for f in REPO_MANIFEST["files"]:
        if f["path"].endswith(filename):
            return f
    return None


def format_code_snippet(code: str, language: str = "python"):
    return f"```{language}\n{code}\n```"


def format_directory_tree(structure: dict):
    lines = []

    for directory in sorted(structure.keys()):
        if directory.startswith(".git"):
            continue

        indent_level = 0 if directory == "." else directory.count(os.sep)
        indent = "│   " * indent_level

        dir_name = "." if directory == "." else directory.split(os.sep)[-1]
        lines.append(f"{indent}📁 {dir_name}/")

        for file in sorted(structure[directory]):
            lines.append(f"{indent}│   📄 {file}")

    return "\n".join(lines)

# ----------- ROUTES -----------

@app.post("/upload-repo")
def upload_repo(
    data: RepoRequest,
    api_key=Depends(require_api_key)
):
    """
    Clone and index a GitHub repository.
    Protected by API key.
    """
    global VECTOR_STORE, REPO_MANIFEST, REPO_PATH

    REPO_PATH = clone_repo(data.repo_url)
    documents, REPO_MANIFEST = read_repo_files(REPO_PATH)
    VECTOR_STORE = create_vector_store(documents)

    return {"status": "Repository indexed successfully"}


@app.post("/chat")
def chat(
    data: ChatRequest,
    api_key=Depends(require_api_key)
):
    """
    Ask questions about the indexed repository.
    Supports structural, content, and semantic (RAG) queries.
    Protected by API key.
    """

    if VECTOR_STORE is None:
        return {
            "answer": "No repository indexed yet.",
            "follow_ups": []
        }

    question = data.question
    q = question.lower()
    route = route_question(q)

    # -------- STRUCTURAL QUERIES --------
    if route == "STRUCTURAL":

        if "structure" in q or "list files" in q:
            tree = format_directory_tree(REPO_MANIFEST["structure"])
            answer = format_code_snippet(tree, "text")

        elif "how many functions" in q:
            count = sum(len(f["functions"]) for f in REPO_MANIFEST["files"])
            answer = f"Total functions in the repository: {count}"

        elif "functions in" in q and ".py" in q:
            filename = next((w for w in q.split() if w.endswith(".py")), None)
            file_entry = find_file_entry(filename)

            if file_entry:
                answer = (
                    f"File: {filename}\n\n"
                    f"Functions:\n- " + "\n- ".join(file_entry["functions"]) +
                    (
                        "\n\nClasses:\n- " + "\n- ".join(file_entry["classes"])
                        if file_entry["classes"]
                        else "\n\nClasses: None"
                    )
                )
            else:
                answer = "File not found."

        else:
            answer = "Structural information is available, but the query format is unsupported."

        follow_ups = generate_followups(question, answer)
        return {"answer": answer, "follow_ups": follow_ups}

    # -------- CONTENT QUERIES --------
    if route == "CONTENT":
        filename = next((w for w in q.split() if w.endswith(".py")), None)

        if filename:
            path = os.path.join(REPO_PATH, filename)
            if os.path.exists(path):
                with open(path, "r", encoding="utf-8") as f:
                    raw_code = f.read()
                answer = format_code_snippet(raw_code, "python")
            else:
                answer = "Requested file not found."
        else:
            answer = "No file specified."

        follow_ups = generate_followups(question, answer)
        return {"answer": answer, "follow_ups": follow_ups}

    # -------- SEMANTIC (RAG) --------
    return ask_question(VECTOR_STORE, question)
