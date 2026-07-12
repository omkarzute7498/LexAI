import uuid
from datetime import datetime, timezone

from sqlalchemy import Column, String, Text, DateTime, ForeignKey, Float, Integer, JSON
from sqlalchemy.orm import relationship

from database.engine import Base


def _uuid() -> str:
    return str(uuid.uuid4())


def _now() -> datetime:
    return datetime.now(timezone.utc)


class Conversation(Base):
    __tablename__ = "conversations"

    id = Column(String, primary_key=True, default=_uuid)
    title = Column(String, default="New Conversation")
    created_at = Column(DateTime, default=_now)
    updated_at = Column(DateTime, default=_now, onupdate=_now)

    messages = relationship("Message", back_populates="conversation", cascade="all, delete-orphan")


class Message(Base):
    __tablename__ = "messages"

    id = Column(String, primary_key=True, default=_uuid)
    conversation_id = Column(String, ForeignKey("conversations.id"), nullable=False)
    role = Column(String, nullable=False)  # "user" | "assistant"
    content = Column(Text, nullable=False)

    # Structured metadata for assistant messages (intent, retrieved sources,
    # confidence, etc.) stored as JSON so the frontend can render the full
    # structured response format without re-deriving it.
    meta = Column(JSON, nullable=True)

    created_at = Column(DateTime, default=_now)

    conversation = relationship("Conversation", back_populates="messages")


class Report(Base):
    """Generated markdown reports (crime analysis, contract analysis summaries)."""
    __tablename__ = "reports"

    id = Column(String, primary_key=True, default=_uuid)
    report_type = Column(String, nullable=False)  # "crime_analysis" | "contract_analysis"
    title = Column(String, nullable=False)
    content_markdown = Column(Text, nullable=False)
    conversation_id = Column(String, ForeignKey("conversations.id"), nullable=True)
    created_at = Column(DateTime, default=_now)


class UploadedContract(Base):
    """Metadata for contracts uploaded to the Contract Analyzer (Phase 2)."""
    __tablename__ = "uploaded_contracts"

    id = Column(String, primary_key=True, default=_uuid)
    original_filename = Column(String, nullable=False)
    stored_path = Column(String, nullable=False)
    contract_type = Column(String, nullable=True)
    risk_score = Column(Float, nullable=True)
    analysis_json = Column(JSON, nullable=True)
    created_at = Column(DateTime, default=_now)
