"""
Normaliza payloads de diferentes providers para um formato interno único.
Suporta: GHL (GoHighLevel), Evolution API
"""
from dataclasses import dataclass, field
from datetime import datetime, timezone
from typing import Optional


@dataclass
class NormalizedMessage:
    provider: str                    # "ghl" | "evolution"
    contact_phone: str               # número internacional, ex: 351912345678
    contact_name: Optional[str]
    message_body: str
    message_id: str                  # ID externo da mensagem
    conversation_id: Optional[str]   # ID externo da conversa (se disponível)
    direction: str                   # "inbound" | "outbound"
    timestamp: datetime
    raw: dict = field(default_factory=dict)  # payload original completo


def normalize_ghl(payload: dict) -> Optional[NormalizedMessage]:
    """
    Normaliza webhook do GoHighLevel.
    Eventos suportados: InboundMessage, OutboundMessage, ConversationUpdate
    """
    msg_type = payload.get("type", "")
    if msg_type not in ("InboundMessage", "OutboundMessage"):
        return None

    body = payload.get("body", "") or payload.get("message", {}).get("body", "")
    phone = (
        payload.get("phone")
        or payload.get("contactPhone")
        or payload.get("contact", {}).get("phone", "")
    )
    # Normaliza número (remove +, espaços)
    phone = phone.replace("+", "").replace(" ", "").replace("-", "")

    return NormalizedMessage(
        provider="ghl",
        contact_phone=phone,
        contact_name=payload.get("contactName") or payload.get("contact", {}).get("name"),
        message_body=body,
        message_id=payload.get("messageId") or payload.get("id", ""),
        conversation_id=payload.get("conversationId"),
        direction="inbound" if msg_type == "InboundMessage" else "outbound",
        timestamp=datetime.now(timezone.utc),
        raw=payload,
    )


def normalize_evolution(payload: dict) -> Optional[NormalizedMessage]:
    """
    Normaliza webhook da Evolution API.
    Evento principal: messages.upsert
    """
    event = payload.get("event", "")
    if event != "messages.upsert":
        return None

    data = payload.get("data", {})
    key = data.get("key", {})
    msg = data.get("message", {})

    # Extrai corpo da mensagem (texto simples ou conversa)
    body = (
        msg.get("conversation")
        or msg.get("extendedTextMessage", {}).get("text")
        or msg.get("imageMessage", {}).get("caption")
        or "[media]"
    )

    # remoteJid formato: 351912345678@s.whatsapp.net
    remote_jid = key.get("remoteJid", "")
    phone = remote_jid.split("@")[0].replace("+", "")

    push_name = data.get("pushName")
    direction = "outbound" if key.get("fromMe", False) else "inbound"

    return NormalizedMessage(
        provider="evolution",
        contact_phone=phone,
        contact_name=push_name,
        message_body=body,
        message_id=key.get("id", ""),
        conversation_id=None,  # Evolution não tem conceito de conversa no webhook
        direction=direction,
        timestamp=datetime.fromtimestamp(
            data.get("messageTimestamp", 0), tz=timezone.utc
        ),
        raw=payload,
    )
