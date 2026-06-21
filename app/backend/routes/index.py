"""Endpoints de indexación de documentos."""

import pandas as pd
from fastapi import APIRouter, HTTPException

from app.backend.core.config import get_settings
from app.backend.models.schemas import CountResponse, IndexResponse
from app.backend.tools import search_service

router = APIRouter(prefix="/index", tags=["index"])


@router.post("/sample", response_model=IndexResponse)
def index_sample() -> IndexResponse:
    """Indexa el dataset de ejemplo incluido en el proyecto."""
    try:
        df = pd.read_csv(get_settings().SAMPLE_DATA_PATH)
        n = search_service.index_dataframe(df, "content", "category")
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
    return IndexResponse(indexed=n, message=f"{n} documentos indexados.")


@router.get("/count", response_model=CountResponse)
def count() -> CountResponse:
    """Devuelve cuántos documentos hay indexados en Supabase."""
    try:
        return CountResponse(count=search_service.count_documents())
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
