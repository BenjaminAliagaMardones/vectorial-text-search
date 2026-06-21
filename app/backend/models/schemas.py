"""Esquemas Pydantic para las peticiones y respuestas de la API."""

from pydantic import BaseModel, Field


# --------------------------- Búsqueda ---------------------------
class SearchRequest(BaseModel):
    query: str = Field(..., description="Consulta en lenguaje natural")
    match_count: int = Field(5, ge=1, le=50, description="Número de resultados")
    similarity_threshold: float = Field(
        0.0, ge=0.0, le=1.0, description="Umbral mínimo de similitud"
    )


class SearchResult(BaseModel):
    id: int
    content: str
    category: str | None = None
    similarity: float


class SearchResponse(BaseModel):
    query: str
    results: list[SearchResult]
    stats: dict


# --------------------------- Indexación ---------------------------
class IndexResponse(BaseModel):
    indexed: int
    message: str


class CountResponse(BaseModel):
    count: int


# --------------------------- Métricas ---------------------------
class CompareRequest(BaseModel):
    text_a: str
    text_b: str


class CompareResponse(BaseModel):
    cosine_similarity: float
    euclidean_distance: float
    dot_product: float


class MatrixRequest(BaseModel):
    texts: list[str] = Field(..., min_length=2, description="Textos a comparar")


class MatrixResponse(BaseModel):
    labels: list[str]
    matrix: list[list[float]]
