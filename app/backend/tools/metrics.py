"""Métricas de similitud para analizar la calidad del motor de búsqueda."""

import numpy as np

from app.backend.tools.embeddings import embed


def cosine_similarity(a: np.ndarray, b: np.ndarray) -> float:
    """Coseno del ángulo entre dos vectores. Rango [-1, 1]; 1 = idénticos."""
    denom = (np.linalg.norm(a) * np.linalg.norm(b)) + 1e-12
    return float(np.dot(a, b) / denom)


def euclidean_distance(a: np.ndarray, b: np.ndarray) -> float:
    """Distancia euclidiana (L2). 0 = idénticos; mayor = más lejanos."""
    return float(np.linalg.norm(a - b))


def dot_product(a: np.ndarray, b: np.ndarray) -> float:
    """Producto punto. Con vectores normalizados equivale al coseno."""
    return float(np.dot(a, b))


def compare_texts(text_a: str, text_b: str) -> dict:
    """Calcula las tres métricas entre dos textos."""
    va = embed(text_a)[0]
    vb = embed(text_b)[0]
    return {
        "cosine_similarity": round(cosine_similarity(va, vb), 4),
        "euclidean_distance": round(euclidean_distance(va, vb), 4),
        "dot_product": round(dot_product(va, vb), 4),
    }


def result_stats(similarities: list[float]) -> dict:
    """Estadísticas descriptivas de los scores de una búsqueda."""
    if not similarities:
        return {}
    arr = np.asarray(similarities, dtype=float)
    return {
        "n_resultados": len(arr),
        "similitud_maxima": round(float(arr.max()), 4),
        "similitud_minima": round(float(arr.min()), 4),
        "similitud_media": round(float(arr.mean()), 4),
        "desviacion_estandar": round(float(arr.std()), 4),
        "rango": round(float(arr.max() - arr.min()), 4),
    }


def similarity_matrix(texts: list[str]) -> dict:
    """Matriz de similitud coseno entre todos los pares de textos (para heatmap)."""
    vectors = embed(texts)
    matrix = (vectors @ vectors.T).tolist()  # producto punto = coseno (normalizados)
    labels = [t[:40] + ("…" if len(t) > 40 else "") for t in texts]
    return {"labels": labels, "matrix": matrix}
