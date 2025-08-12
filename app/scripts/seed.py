from sqlalchemy.orm import Session
from ..db import SessionLocal, engine
from ..models import User, ApprovalFlow, ApprovalStep
from ..db import Base

def seed():
    db: Session = SessionLocal()
    try:
        # users
        if not db.query(User).filter(User.email=="solicitante@example.com").first():
            db.add(User(email="solicitante@example.com", name="Solicitante", role="requester"))
        if not db.query(User).filter(User.email=="gestor@example.com").first():
            db.add(User(email="gestor@example.com", name="Gestor", role="manager"))
        if not db.query(User).filter(User.email=="financeiro@example.com").first():
            db.add(User(email="financeiro@example.com", name="Financeiro", role="finance"))

        # flow
        flow = db.query(ApprovalFlow).first()
        if not flow:
            flow = ApprovalFlow(name="Padrão", version=1)
            db.add(flow)
            db.flush()
            db.add(ApprovalStep(flow_id=flow.id, step_order=1, approver_role="manager", sla_hours=12))
            db.add(ApprovalStep(flow_id=flow.id, step_order=2, approver_role="finance", sla_hours=24))
        db.commit()
        print("Seed concluído.")
    except Exception as e:
        db.rollback()
        print("Seed falhou:", e)
    finally:
        db.close()

if __name__ == "__main__":
    seed()
