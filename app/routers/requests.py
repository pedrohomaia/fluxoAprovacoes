from fastapi import APIRouter, Depends, HTTPException, Header
from sqlalchemy.orm import Session
from ..db import get_db
from ..schemas import RequestCreate, ApproveBody, RejectBody
from ..utils.security import get_actor
from .. import crud
from ..utils.webhooks import publish_event
from ..utils.notifications import notify_email_console, notify_slack, notify_teams
import asyncio

router = APIRouter()

@router.post("/requests")
def create_request(data: RequestCreate, db: Session = Depends(get_db), x_actor_email: str | None = Header(None)):
    actor = get_actor(db, x_actor_email)
    try:
        r = crud.create_request(db, actor, data)
        db.commit()
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=400, detail=str(e))
    return {"id": r.id, "status": r.status}

@router.post("/requests/{rid}/submit")
async def submit_request(rid: str, db: Session = Depends(get_db), x_actor_email: str | None = Header(None)):
    actor = get_actor(db, x_actor_email)
    try:
        r = crud.submit_request(db, actor, rid)
        db.commit()
        await publish_event(db, "request.submitted", {"request_id": r.id})
        await notify_email_console(f"Ação requerida: {r.title}", f"Pedido {r.id} submetido. Aguardando aprovação do passo {r.current_step}.")
        await notify_slack(f"Ação requerida: {r.title} (passo {r.current_step})")
        await notify_teams(f"Ação requerida: {r.title} (passo {r.current_step})")
    except PermissionError as e:
        db.rollback()
        raise HTTPException(status_code=403, detail=str(e))
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=400, detail=str(e))
    return {"id": r.id, "status": r.status, "current_step": r.current_step}

@router.post("/requests/{rid}/approve")
async def approve_request(rid: str, body: ApproveBody, db: Session = Depends(get_db), x_actor_email: str | None = Header(None)):
    actor = get_actor(db, x_actor_email)
    try:
        r = crud.approve_current_step(db, actor, rid, body.comment)
        db.commit()
        await publish_event(db, "request.step.approved", {"request_id": r.id, "current_step": r.current_step, "status": r.status})
        await notify_slack(f"Passo aprovado por {actor.email}. Status: {r.status}.")
    except PermissionError as e:
        db.rollback()
        raise HTTPException(status_code=403, detail=str(e))
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=400, detail=str(e))
    return {"id": r.id, "status": r.status, "current_step": r.current_step}

@router.post("/requests/{rid}/reject")
async def reject_request(rid: str, body: RejectBody, db: Session = Depends(get_db), x_actor_email: str | None = Header(None)):
    actor = get_actor(db, x_actor_email)
    try:
        r = crud.reject_request(db, actor, rid, body.comment)
        db.commit()
        await publish_event(db, "request.step.rejected", {"request_id": r.id, "current_step": r.current_step, "status": r.status})
        await notify_slack(f"Pedido {r.title} reprovado por {actor.email}.")
    except PermissionError as e:
        db.rollback()
        raise HTTPException(status_code=403, detail=str(e))
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=400, detail=str(e))
    return {"id": r.id, "status": r.status}

@router.post("/requests/{rid}/cancel")
def cancel_request(rid: str, db: Session = Depends(get_db), x_actor_email: str | None = Header(None)):
    actor = get_actor(db, x_actor_email)
    try:
        r = crud.cancel_request(db, actor, rid)
        db.commit()
    except PermissionError as e:
        db.rollback()
        raise HTTPException(status_code=403, detail=str(e))
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=400, detail=str(e))
    return {"id": r.id, "status": r.status}
