from fastapi import APIRouter, Depends, HTTPException, Request
from sqlalchemy.orm import Session
from ..db import get_db
from ..utils.webhooks import publish_event

router = APIRouter()

@router.post("/integrations/webhook")
async def inbound_webhook(req: Request, db: Session = Depends(get_db)):
    # MVP: apenas ecoa o payload
    payload = await req.json()
    # Você pode processar "approval.action" aqui, se vier de n8n/Teams/Slack
    # Ex: payload = {"event":"approval.action", "data":{"request_id":"...", "action":"approve"}}
    await publish_event(db, "integration.received", payload)
    return {"ok": True}
