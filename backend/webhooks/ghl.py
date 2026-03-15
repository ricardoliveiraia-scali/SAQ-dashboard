"""
Endpoint de webhook para GoHighLevel (GHL).
Recebe eventos de mensagens WhatsApp e conversas do GHL.
"""
from fastapi import APIRouter, Request, HTTPException, Depends
from sqlalchemy.orm import Session

from backend.database import get_db
from backend.webhooks.normalizer import normalize_ghl

router = APIRouter(prefix="/webhooks/ghl", tags=["Webhooks GHL"])


@router.post("/message")
async def ghl_message_webhook(request: Request, db: Session = Depends(get_db)):
    """
    Recebe eventos InboundMessage / OutboundMessage do GHL.
    Configurar em GHL → Settings → Integrations → Webhooks.
    """
    try:
        payload = await request.json()
    except Exception:
        raise HTTPException(status_code=400, detail="Payload inválido")

    normalized = normalize_ghl(payload)
    if normalized is None:
        # Evento que não processamos (ex: ConversationUpdate) — responder 200 na mesma
        return {"status": "ignored", "event": payload.get("type")}

    # TODO: guardar mensagem na DB e actualizar conversa
    # Por agora devolve o normalizado para validação
    return {
        "status": "received",
        "provider": normalized.provider,
        "direction": normalized.direction,
        "contact": normalized.contact_phone,
        "message": normalized.message_body,
    }


@router.post("/contact")
async def ghl_contact_webhook(request: Request, db: Session = Depends(get_db)):
    """
    Recebe eventos de criação/actualização de contactos do GHL.
    Útil para sincronizar leads.
    """
    try:
        payload = await request.json()
    except Exception:
        raise HTTPException(status_code=400, detail="Payload inválido")

    return {"status": "received", "event": payload.get("type"), "contactId": payload.get("id")}
