#Generación de embeddings con SentenceTransformers

from functools import lru_cache

import numpy as np
from sentence_transformers import SentenceTransformer

from app.backend.core.config import get_settings


@lru_cache(maxsize=1)
def get_model() -> SentenceTransformer:
    """Carga el modelo una sola vez y lo mantiene en memoria."""
    return SentenceTransformer(get_settings().MODEL_NAME)


def embed(texts) -> np.ndarray:
    """Convierte texto(s) en un array (n, dim) normalizado para similitud coseno."""
    if isinstance(texts, str):
        texts = [texts]
    model = get_model()
    vectors = model.encode(
        texts,
        normalize_embeddings=True,
        show_progress_bar=False,
    )
    return np.asarray(vectors, dtype=np.float32)
