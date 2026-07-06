from typing import Optional, List, Dict, Any
from fastapi import APIRouter, Depends, HTTPException, Body
from sqlalchemy.orm import Session
from pydantic import BaseModel

from app.db.session import get_db
from app.ai.agent_orchestrator import orchestrate_agent_query, generate_command_center_briefing
from app.ai.text_to_sql import generate_sql_from_question, execute_read_only_sql
from app.ai.rag_engine import answer_policy_question

router = APIRouter(tags=["AI Agent & Chat"])


class QuestionPayload(BaseModel):
    question: str
    top_k: Optional[int] = 3


@router.post("/api/chat", summary="Ask CivicPulse AI Agent")
@router.post("/ai/chat", summary="Ask CivicPulse AI Agent (Alias)")
async def ask_civicpulse_agent(payload: QuestionPayload, db: Session = Depends(get_db)):
    """Main entrypoint for city officials asking natural language questions.
    Dynamically routes to Text-to-SQL, RAG SOP retrieval, Anomaly spikes, or Prophet forecasts.
    Suggests chart type (bar, line, pie) for dynamic visual rendering.
    """
    if not payload.question or not payload.question.strip():
        raise HTTPException(status_code=400, detail="Question cannot be empty")

    result = await orchestrate_agent_query(db, payload.question)
    return result


@router.post("/ai/sql", summary="Execute Text-to-SQL Directly")
async def execute_text_to_sql(payload: QuestionPayload, db: Session = Depends(get_db)):
    """Directly test Text-to-SQL generation and read-only execution."""
    if not payload.question or not payload.question.strip():
        raise HTTPException(status_code=400, detail="Question cannot be empty")

    sql_info = await generate_sql_from_question(payload.question)
    sql_query = sql_info.get("sql", "")
    explanation = sql_info.get("explanation", "")

    try:
        rows = execute_read_only_sql(db, sql_query)
        return {
            "sql": sql_query,
            "explanation": explanation,
            "row_count": len(rows),
            "data": rows
        }
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"SQL execution error: {str(e)}")


@router.post("/ai/rag", summary="Execute Policy RAG Directly")
async def execute_policy_rag(payload: QuestionPayload, db: Session = Depends(get_db)):
    """Directly test RAG retrieval and answer synthesis over municipal policy SOPs."""
    if not payload.question or not payload.question.strip():
        raise HTTPException(status_code=400, detail="Question cannot be empty")

    res = await answer_policy_question(db, payload.question, top_k=payload.top_k or 3)
    return res


@router.get("/ai/summary", summary="Get Daily Executive Briefing")
async def get_briefing_summary(db: Session = Depends(get_db)):
    """Generate comprehensive executive morning briefing for the Staff Command Center."""
    briefing = await generate_command_center_briefing(db)
    return briefing
