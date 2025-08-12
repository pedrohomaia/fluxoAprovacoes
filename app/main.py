from fastapi import FastAPI
from dotenv import load_dotenv
from .routers import requests as requests_router
from .routers import inbox as inbox_router
from .routers import integrations as integrations_router
from .db import Base, engine

load_dotenv()

# Cria tabelas (MVP) – em produção use Alembic
Base.metadata.create_all(bind=engine)

app = FastAPI(title="Fluxo de Aprovações (MVP)")

app.include_router(requests_router.router, prefix="/api/v1", tags=["requests"])
app.include_router(inbox_router.router, prefix="/api/v1", tags=["inbox"])
app.include_router(integrations_router.router, prefix="/api/v1", tags=["integrations"])

@app.get("/health")
def health():
    return {"status": "ok"}
