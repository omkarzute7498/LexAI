import sys
from pathlib import Path

from fastapi import APIRouter, Depends
from pydantic import BaseModel
from sqlalchemy.orm import Session

sys.path.append(str(Path(__file__).resolve().parent.parent))
from database.engine import get_db
from services import history_service
from services.chat_service import handle_chat_message

router = APIRouter(prefix="/api/chat", tags=["chat"])


class ChatRequest(BaseModel):
    message: str
    conversation_id: str | None = None


class ChatResponse(BaseModel):
    conversation_id: str
    summary: str
    reasoning: str
    possible_legal_area: str
    possible_applicable_provisions: list
    relevant_knowledge_source: list
    recommended_documents: list[str]
    suggested_next_steps: list[str]
    confidence: str
    legal_disclaimer: str


@router.post("", response_model=ChatResponse)
def chat(request: ChatRequest, db: Session = Depends(get_db)):
    # Get or create the conversation
    if request.conversation_id:
        conv = history_service.get_conversation(db, request.conversation_id)
        if not conv:
            conv = history_service.create_conversation(db)
    else:
        conv = history_service.create_conversation(db)

    history = history_service.get_history_as_list(db, conv.id)

    result = handle_chat_message(request.message, history=history)

    # Persist both turns
    history_service.add_message(db, conv.id, "user", request.message)
    history_service.add_message(
        db, conv.id, "assistant", result["summary"],
        meta={k: v for k, v in result.items() if k not in ("summary", "nlp_debug")},
    )

    return {
        "conversation_id": conv.id,
        "summary": result["summary"],
        "reasoning": result["reasoning"],
        "possible_legal_area": result["possible_legal_area"],
        "possible_applicable_provisions": result["possible_applicable_provisions"],
        "relevant_knowledge_source": result["relevant_knowledge_source"],
        "recommended_documents": result["recommended_documents"],
        "suggested_next_steps": result["suggested_next_steps"],
        "confidence": result["confidence"],
        "legal_disclaimer": result["legal_disclaimer"],
    }
