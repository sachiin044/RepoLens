# # backend/routers/repo.py

# from fastapi import APIRouter, Depends, HTTPException
# from backend.core.auth import require_api_key
# from backend.rag import set_vectorstore
# from backend.ingest import build_vectorstore  # must return vectorstore

# router = APIRouter(
#     prefix="/repo",
#     tags=["Repository"]
# )


# @router.post("/index")
# def index_repo(payload: dict, _=Depends(require_api_key)):
#     repo_url = payload.get("repo_url")

#     if not repo_url:
#         raise HTTPException(
#             status_code=400,
#             detail="repo_url is required"
#         )

#     # 🔹 Build embeddings + vector DB
#     vectorstore = build_vectorstore(repo_url)

#     # 🔹 Store globally
#     set_vectorstore(vectorstore)

#     return {
#         "status": "indexed",
#         "repo_url": repo_url
#     }


# backend/routers/repo.py

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel

from backend.core.auth import require_api_key
from backend.ingest import clone_repo, read_repo_files
from backend.embed import create_vector_store
from backend import state

router = APIRouter(prefix="/repo", tags=["Repository"])


class RepoRequest(BaseModel):
    repo_url: str


@router.post("/index")
def index_repository(
    data: RepoRequest,
    api_key=Depends(require_api_key)
):
    """
    Clone a GitHub repo, read files, create embeddings,
    and store vectorstore in shared state.
    """

    try:
        repo_path = clone_repo(data.repo_url)
        documents, manifest = read_repo_files(repo_path)
        vectorstore = create_vector_store(documents)

        # ✅ STORE STATE HERE (NOT IN rag.py)
        state.REPO_PATH = repo_path
        state.REPO_MANIFEST = manifest
        state.VECTOR_STORE = vectorstore

        return {
            "status": "Repository indexed successfully",
            "files_indexed": len(manifest)
        }

    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=str(e)
        )
