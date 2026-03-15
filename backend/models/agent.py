from sqlalchemy import Column, String, DateTime, Enum as SAEnum, Boolean, Text
from sqlalchemy.orm import relationship
from datetime import datetime, timezone
import enum
import uuid

from backend.database import Base


class AgentType(str, enum.Enum):
    TEXT = "text"
    VOICE = "voice"


class AgentChannel(str, enum.Enum):
    WHATSAPP_GHL = "whatsapp_ghl"        # WhatsApp via GoHighLevel
    WHATSAPP_EVOLUTION = "whatsapp_evolution"  # WhatsApp via Evolution API
    PHONE = "phone"
    WEB_CHAT = "web_chat"
    OTHER = "other"


class AgentProvider(str, enum.Enum):
    GHL = "ghl"              # GoHighLevel (texto + WhatsApp nativo)
    EVOLUTION = "evolution"  # Evolution API (WhatsApp self-hosted)
    VAPI = "vapi"            # Vapi (voz)
    OTHER = "other"


class Agent(Base):
    __tablename__ = "agents"

    id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    name = Column(String, nullable=False)
    type = Column(SAEnum(AgentType), nullable=False)
    channel = Column(SAEnum(AgentChannel), nullable=False)
    provider = Column(SAEnum(AgentProvider), nullable=False, default=AgentProvider.GHL)
    description = Column(Text, nullable=True)
    is_active = Column(Boolean, default=True)
    external_id = Column(String, nullable=True, unique=True)  # ID no sistema externo (ex: Vapi, WABA)
    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc))
    updated_at = Column(DateTime, default=lambda: datetime.now(timezone.utc), onupdate=lambda: datetime.now(timezone.utc))

    conversations = relationship("Conversation", back_populates="agent")
