"""Endpoints de búsqueda semántica."""

from fastapi import APIRouter, HTTPException

from app.backend.models.schemas import SearchRequest, SearchResponse
from app.backend.tools import metrics, search_service

router = APIRouter(prefix="/search", tags=["search"])


@router.post("", response_model=SearchResponse)
def search_documents(req: SearchRequest) -> SearchResponse:
    """Busca documentos por significado y devuelve resultados + métricas."""
    try:
        results = search_service.search(
            req.query, req.match_count, req.similarity_threshold
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

    stats = metrics.result_stats([r["similarity"] for r in results])
    return SearchResponse(query=req.query, results=results, stats=stats)
