from fastapi import APIRouter, Depends, Header
from sqlalchemy.orm import Session
from ..db import get_db
from ..utils.security import get_actor
from .. import crud

router = APIRouter()

@router.get("/inbox")
def inbox(db: Session = Depends(get_db), x_actor_email: str | None = Header(None)):
    actor = get_actor(db, x_actor_email)
    items = crud.inbox_for_actor(db, actor)
    return items
