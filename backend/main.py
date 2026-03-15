"""
SAQ Dashboard — FastAPI entry point.
Inicia a aplicação, cria as tabelas na DB e regista todos os routers.
"""
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from backend.database import engine, Base
from backend.webhooks.ghl import router as ghl_router
from backend.webhooks.evolution import router as evolution_router

# Cria todas as tabelas na DB (se ainda não existirem)
Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="SAQ Dashboard API",
    description="Backend do dashboard de agentes IA para Sales & Qualification",
    version="0.1.0",
)

# CORS — permite que o frontend local aceda à API
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Em produção: restringir ao domínio do frontend
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Webhooks
app.include_router(ghl_router)
app.include_router(evolution_router)


@app.get("/health")
def health_check():
    return {"status": "ok", "version": "0.1.0"}
