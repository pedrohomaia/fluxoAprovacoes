import httpx
from ..config import settings

async def notify_email_console(subject: str, body: str):
    # MVP: apenas imprime no console
    print(f"\n=== EMAIL ===\nSUBJECT: {subject}\n{body}\n============\n")

async def notify_slack(text: str):
    if not settings.SLACK_WEBHOOK_URL:
        print(f"[slack] {text}")
        return
    async with httpx.AsyncClient(timeout=5) as client:
        await client.post(settings.SLACK_WEBHOOK_URL, json={"text": text})

async def notify_teams(text: str):
    if not settings.TEAMS_WEBHOOK_URL:
        print(f"[teams] {text}")
        return
    async with httpx.AsyncClient(timeout=5) as client:
        await client.post(settings.TEAMS_WEBHOOK_URL, json={
            "type":"message",
            "attachments":[{
                "contentType":"application/vnd.microsoft.card.adaptive",
                "content":{
                    "$schema":"http://adaptivecards.io/schemas/adaptive-card.json",
                    "type":"AdaptiveCard","version":"1.4",
                    "body":[{"type":"TextBlock","text":text,"wrap":True}]
                }
            }]
        })
