"""Endpoints de análisis con métricas de similitud."""

from fastapi import APIRouter, HTTPException

from app.backend.models.schemas import (
    CompareRequest,
    CompareResponse,
    MatrixRequest,
    MatrixResponse,
)
from app.backend.tools import metrics as metric_tools

router = APIRouter(prefix="/metrics", tags=["metrics"])


@router.post("/compare", response_model=CompareResponse)
def compare(req: CompareRequest) -> CompareResponse:
    """Compara dos textos con coseno, distancia euclidiana y producto punto."""
    try:
        return CompareResponse(**metric_tools.compare_texts(req.text_a, req.text_b))
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/matrix", response_model=MatrixResponse)
def matrix(req: MatrixRequest) -> MatrixResponse:
    """Matriz de similitud coseno entre varios textos (para heatmap)."""
    try:
        return MatrixResponse(**metric_tools.similarity_matrix(req.texts))
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
