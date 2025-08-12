from pydantic import BaseModel, Field
from typing import Optional, Any

class RequestCreate(BaseModel):
    type: str
    title: str
    payload: dict
    flow_id: Optional[str] = None

class ApproveBody(BaseModel):
    comment: Optional[str] = None

class RejectBody(BaseModel):
    comment: str = Field(..., min_length=1)
