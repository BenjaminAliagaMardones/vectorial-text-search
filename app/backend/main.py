from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.backend.core.config import get_settings
from app.backend.routes import index, metrics, search

app = FastAPI(
    title="Motor de Búsqueda Semántico",
    description="API de búsqueda por embeddings con Supabase (pgvector).",
    version="1.0.0",
)

# CORS abierto para que el frontend (Streamlit) consuma la API
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(search.router)
app.include_router(index.router)
app.include_router(metrics.router)


@app.get("/", tags=["health"])
def root() -> dict:
    settings = get_settings()
    return {
        "status": "ok",
        "service": "motor-busqueda-semantico",
        "model": settings.MODEL_NAME,
        "embedding_dim": settings.EMBEDDING_DIM,
        "docs": "/docs",
    }
