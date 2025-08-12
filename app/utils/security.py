from fastapi import Header, HTTPException, status
from sqlalchemy.orm import Session
from .. import models

def get_actor(db: Session, x_actor_email: str | None):
    if not x_actor_email:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Missing X-Actor-Email header")
    user = db.query(models.User).filter(models.User.email == x_actor_email).first()
    if not user or not user.is_active:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Actor not allowed")
    return user
