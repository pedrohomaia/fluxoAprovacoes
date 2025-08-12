import hmac, hashlib, json, httpx
from sqlalchemy.orm import Session
from ..models import WebhookSubscription
from ..config import settings

async def publish_event(db: Session, event: str, data: dict):
    subs = db.query(WebhookSubscription).filter(WebhookSubscription.is_active == True, WebhookSubscription.event == event).all()
    if not subs:
        print(f"[event] {event} -> {data}")
        return
    payload = {"event": event, "data": data}
    body = json.dumps(payload, separators=(",", ":"), ensure_ascii=False).encode("utf-8")
    async with httpx.AsyncClient(timeout=5) as client:
        for s in subs:
            sig = hmac.new(s.secret.encode(), body, hashlib.sha256).hexdigest()
            try:
                r = await client.post(s.target_url, content=body, headers={"X-Signature": sig, "Content-Type":"application/json"})
                print(f"[webhook] {s.target_url} -> {r.status_code}")
            except Exception as e:
                print(f"[webhook:error] {s.target_url} -> {e}")
