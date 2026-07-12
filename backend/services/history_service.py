"""
Conversation + message persistence for the History page and for feeding
conversation context back into the chat pipeline.
"""
import sys
from pathlib import Path

from sqlalchemy.orm import Session

sys.path.append(str(Path(__file__).resolve().parent.parent))
from database.models import Conversation, Message


def create_conversation(db: Session, title: str = "New Conversation") -> Conversation:
    conv = Conversation(title=title)
    db.add(conv)
    db.commit()
    db.refresh(conv)
    return conv


def get_conversation(db: Session, conversation_id: str) -> Conversation | None:
    return db.query(Conversation).filter(Conversation.id == conversation_id).first()


def list_conversations(db: Session, limit: int = 50) -> list[Conversation]:
    return (
        db.query(Conversation)
        .order_by(Conversation.updated_at.desc())
        .limit(limit)
        .all()
    )


def add_message(db: Session, conversation_id: str, role: str, content: str, meta: dict | None = None) -> Message:
    msg = Message(conversation_id=conversation_id, role=role, content=content, meta=meta)
    db.add(msg)

    conv = get_conversation(db, conversation_id)
    if conv:
        # Auto-title the conversation from the first user message.
        if conv.title == "New Conversation" and role == "user":
            conv.title = content[:60] + ("..." if len(content) > 60 else "")

    db.commit()
    db.refresh(msg)
    return msg


def get_history_as_list(db: Session, conversation_id: str) -> list[dict]:
    conv = get_conversation(db, conversation_id)
    if not conv:
        return []
    return [{"role": m.role, "content": m.content} for m in conv.messages]


def delete_conversation(db: Session, conversation_id: str) -> bool:
    conv = get_conversation(db, conversation_id)
    if not conv:
        return False
    db.delete(conv)
    db.commit()
    return True
