from sqlalchemy.orm import Session
from sqlalchemy import select
from . import models
from .schemas import RequestCreate
from datetime import timedelta, datetime, timezone

def _now():
    return datetime.now(timezone.utc)

def create_request(db: Session, requester: models.User, data: RequestCreate) -> models.RequestModel:
    # pegar fluxo padrão se não informado
    flow = None
    if data.flow_id:
        flow = db.get(models.ApprovalFlow, data.flow_id)
    else:
        flow = db.execute(select(models.ApprovalFlow).order_by(models.ApprovalFlow.version.desc())).scalars().first()
    if not flow:
        raise ValueError("Approval flow not found")
    r = models.RequestModel(
        type=data.type,
        title=data.title,
        payload=data.payload,
        requester_id=requester.id,
        flow_id=flow.id,
        status="draft",
        current_step=1
    )
    db.add(r)
    db.flush()
    db.add(models.AuditLog(request_id=r.id, actor_id=requester.id, action="request.created", meta={"title": r.title}))
    return r

def submit_request(db: Session, requester: models.User, rid: str) -> models.RequestModel:
    r = db.get(models.RequestModel, rid)
    if not r: raise ValueError("Request not found")
    if r.requester_id != requester.id: raise PermissionError("Only requester can submit")
    if r.status != "draft": raise ValueError("Only draft can be submitted")
    r.status = "in_review"
    r.updated_at = _now()
    db.add(models.AuditLog(request_id=r.id, actor_id=requester.id, action="request.submitted", meta={}))
    return r

def _get_step_role(db: Session, r: models.RequestModel) -> str:
    step = db.execute(select(models.ApprovalStep).where(models.ApprovalStep.flow_id == r.flow_id, models.ApprovalStep.step_order == r.current_step)).scalar_one_or_none()
    if not step: return ""
    return step.approver_role

def approve_current_step(db: Session, actor: models.User, rid: str, comment: str | None):
    r = db.get(models.RequestModel, rid)
    if not r: raise ValueError("Request not found")
    if r.status != "in_review": raise ValueError("Request not in review")
    expected_role = _get_step_role(db, r)
    if actor.role != expected_role:
        raise PermissionError(f"Actor role must be {expected_role}")
    # registrar decisão
    dec = models.ApprovalDecision(request_id=r.id, step_order=r.current_step, decided_by=actor.id, decision="approved", comment=comment)
    db.add(dec)
    # próximo passo?
    next_step = db.execute(select(models.ApprovalStep).where(models.ApprovalStep.flow_id == r.flow_id, models.ApprovalStep.step_order == r.current_step + 1)).scalar_one_or_none()
    if next_step:
        r.current_step += 1
        db.add(models.AuditLog(request_id=r.id, actor_id=actor.id, action="request.step.approved", meta={"step": dec.step_order}))
    else:
        r.status = "approved"
        db.add(models.AuditLog(request_id=r.id, actor_id=actor.id, action="request.approved", meta={}))
    r.updated_at = _now()
    return r

def reject_request(db: Session, actor: models.User, rid: str, comment: str):
    r = db.get(models.RequestModel, rid)
    if not r: raise ValueError("Request not found")
    if r.status != "in_review": raise ValueError("Request not in review")
    expected_role = _get_step_role(db, r)
    if actor.role != expected_role:
        raise PermissionError(f"Actor role must be {expected_role}")
    dec = models.ApprovalDecision(request_id=r.id, step_order=r.current_step, decided_by=actor.id, decision="rejected", comment=comment)
    db.add(dec)
    r.status = "rejected"
    r.updated_at = _now()
    db.add(models.AuditLog(request_id=r.id, actor_id=actor.id, action="request.rejected", meta={"step": dec.step_order}))
    return r

def cancel_request(db: Session, actor: models.User, rid: str):
    r = db.get(models.RequestModel, rid)
    if not r: raise ValueError("Request not found")
    if actor.id != r.requester_id: raise PermissionError("Only requester can cancel")
    if r.status not in ("draft","in_review"): raise ValueError("Only draft or in_review can be cancelled")
    r.status = "cancelled"
    r.updated_at = _now()
    db.add(models.AuditLog(request_id=r.id, actor_id=actor.id, action="request.cancelled", meta={}))
    return r

def inbox_for_actor(db: Session, actor: models.User):
    # retorna pedidos no passo em que o papel do ator é o aprovador
    # e status in_review
    rows = db.execute(select(models.RequestModel).where(models.RequestModel.status == "in_review")).scalars().all()
    result = []
    for r in rows:
        role = _get_step_role(db, r)
        if role == actor.role:
            result.append({
                "id": r.id,
                "title": r.title,
                "type": r.type,
                "current_step": r.current_step
            })
    return result


