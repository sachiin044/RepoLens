# backend/routers/query.py

from fastapi import APIRouter, Depends, HTTPException
from backend.core.auth import require_api_key
from backend.rag import ask_question

router = APIRouter(
    prefix="/query",
    tags=["Query"]
)


@router.post("")
def query_repo(payload: dict, _=Depends(require_api_key)):
    question = payload.get("question")

    if not question:
        raise HTTPException(
            status_code=400,
            detail="question is required"
        )

    return ask_question(question)
