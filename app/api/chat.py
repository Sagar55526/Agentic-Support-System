# app/api/chat.py
import uuid
from typing import Optional, List, Literal, Dict

from fastapi import APIRouter, BackgroundTasks, HTTPException
from pydantic import BaseModel, Field

from app.agents.router import route_and_answer

router = APIRouter()

# Simple in-memory store (replace with Redis/DB in prod)
QUERY_DB: Dict[str, dict] = {}


class QueryRequest(BaseModel):
    question: str = Field(..., description="User query in Marathi")
    user_id: Optional[str] = Field(None, description="Optional user identifier")


class QueryInitResponse(BaseModel):
    query_id: str
    status: Literal["queued", "completed"]
    answer_preview: Optional[str] = None


class QueryStatusResponse(BaseModel):
    query_id: str
    status: Literal["queued", "processing", "completed", "error"]
    answer: Optional[str] = None
    category: Optional[str] = None
    sources: Optional[List[str]] = None
    error_message: Optional[str] = None


def _process_query_background(query_id: str, question: str):
    """Background task: orchestrator → category agent → answer."""
    try:
        QUERY_DB[query_id]["status"] = "processing"
        answer, category, sources = route_and_answer(question)
        QUERY_DB[query_id]["status"] = "completed"
        QUERY_DB[query_id]["answer"] = answer
        QUERY_DB[query_id]["category"] = category
        QUERY_DB[query_id]["sources"] = sources
    except Exception as e:
        QUERY_DB[query_id]["status"] = "error"
        QUERY_DB[query_id]["error_message"] = str(e)


@router.post("/query", response_model=QueryInitResponse)
async def submit_query(payload: QueryRequest, background_tasks: BackgroundTasks):
    """
    Accept user query, return query_id immediately.
    Actual LLM work happens in background.
    """
    query_id = str(uuid.uuid4())
    QUERY_DB[query_id] = {
        "status": "queued",
        "question": payload.question,
        "answer": None,
        "category": None,
        "sources": None,
        "error_message": None,
    }

    background_tasks.add_task(_process_query_background, query_id, payload.question)

    return QueryInitResponse(
        query_id=query_id,
        status="queued",
        answer_preview=None,
    )


@router.get("/response", response_model=QueryStatusResponse)
async def get_response(query_id: str):
    """
    Poll for the response using query_id.
    """
    if query_id not in QUERY_DB:
        raise HTTPException(status_code=404, detail="query_id not found")

    record = QUERY_DB[query_id]
    return QueryStatusResponse(
        query_id=query_id,
        status=record["status"],
        answer=record["answer"],
        category=record["category"],
        sources=record["sources"],
        error_message=record["error_message"],
    )
