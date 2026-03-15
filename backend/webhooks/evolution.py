"""
Endpoint de webhook para Evolution API.
Recebe eventos de mensagens WhatsApp via instância Evolution self-hosted.
"""
from fastapi import APIRouter, Request, HTTPException, Depends
from sqlalchemy.orm import Session

from backend.database import get_db
from backend.webhooks.normalizer import normalize_evolution

router = APIRouter(prefix="/webhooks/evolution", tags=["Webhooks Evolution"])


@router.post("/message")
async def evolution_message_webhook(request: Request, db: Session = Depends(get_db)):
    """
    Recebe evento messages.upsert da Evolution API.
    Configurar na Evolution em: POST /webhook/set/{instance}
    Body: { "url": "https://<teu-dominio>/webhooks/evolution/message", "events": ["messages.upsert"] }
    """
    try:
        payload = await request.json()
    except Exception:
        raise HTTPException(status_code=400, detail="Payload inválido")

    normalized = normalize_evolution(payload)
    if normalized is None:
        return {"status": "ignored", "event": payload.get("event")}

    # TODO: guardar mensagem na DB e actualizar conversa
    return {
        "status": "received",
        "provider": normalized.provider,
        "direction": normalized.direction,
        "contact": normalized.contact_phone,
        "contact_name": normalized.contact_name,
        "message": normalized.message_body,
    }


@router.post("/status")
async def evolution_status_webhook(request: Request):
    """
    Recebe eventos de status da instância Evolution (connection.update, qr.updated, etc.).
    """
    try:
        payload = await request.json()
    except Exception:
        raise HTTPException(status_code=400, detail="Payload inválido")

    event = payload.get("event", "")
    instance = payload.get("instance", "")

    # Log de estado da instância (útil para monitorizar conexão WA)
    return {"status": "received", "event": event, "instance": instance}
