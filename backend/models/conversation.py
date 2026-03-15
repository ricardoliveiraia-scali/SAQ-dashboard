from sqlalchemy import Column, String, DateTime, ForeignKey, Enum as SAEnum, Integer, Text, Float
from sqlalchemy.orm import relationship
from datetime import datetime, timezone
import enum
import uuid

from backend.database import Base


class ConversationStatus(str, enum.Enum):
    ACTIVE = "active"
    COMPLETED = "completed"
    ABANDONED = "abandoned"


class Conversation(Base):
    __tablename__ = "conversations"

    id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    agent_id = Column(String, ForeignKey("agents.id"), nullable=False)
    # Identificador do contacto externo (número WhatsApp, caller ID, etc.)
    contact_identifier = Column(String, nullable=False)
    contact_name = Column(String, nullable=True)
    status = Column(SAEnum(ConversationStatus), default=ConversationStatus.ACTIVE)
    duration_seconds = Column(Integer, nullable=True)  # Para chamadas de voz
    message_count = Column(Integer, default=0)
    started_at = Column(DateTime, default=lambda: datetime.now(timezone.utc))
    ended_at = Column(DateTime, nullable=True)
    # Pontuação de qualificação (0-100)
    qualification_score = Column(Float, nullable=True)
    metadata_ = Column("metadata", Text, nullable=True)  # JSON string para dados extra

    agent = relationship("Agent", back_populates="conversations")
    messages = relationship("Message", back_populates="conversation", cascade="all, delete-orphan")
    lead = relationship("Lead", back_populates="conversation", uselist=False)
