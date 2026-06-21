"""Servicio de búsqueda e indexación sobre Supabase (pgvector)."""

import pandas as pd

from app.backend.core.database import get_client
from app.backend.tools.embeddings import embed


def index_dataframe(df: pd.DataFrame, content_col: str = "content",
                    category_col: str | None = "category") -> int:
    """Genera embeddings, reemplaza los documentos en Supabase y devuelve cuántos indexó."""
    client = get_client()
    client.table("documents").delete().neq("id", 0).execute()  # limpia antes de reindexar

    contents = df[content_col].astype(str).tolist()
    vectors = embed(contents)

    rows = []
    for i, content in enumerate(contents):
        row = {"content": content, "embedding": vectors[i].tolist()}
        if category_col and category_col in df.columns:
            row["category"] = str(df.iloc[i][category_col])
        rows.append(row)

    batch_size = 100
    for start in range(0, len(rows), batch_size):
        client.table("documents").insert(rows[start:start + batch_size]).execute()

    return len(rows)


def count_documents() -> int:
    client = get_client()
    res = client.table("documents").select("id", count="exact").execute()
    return res.count or 0


def search(query: str, match_count: int = 5,
           similarity_threshold: float = 0.0) -> list[dict]:
    """Busca los documentos más similares vía la función RPC `match_documents` (pgvector)."""
    client = get_client()
    query_vec = embed(query)[0].tolist()

    res = client.rpc(
        "match_documents",
        {
            "query_embedding": query_vec,
            "match_count": match_count,
            "similarity_threshold": similarity_threshold,
        },
    ).execute()

    return res.data or []
