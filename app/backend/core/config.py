"""Configuración leída desde variables de entorno (.env)."""

import os
from functools import lru_cache

from dotenv import load_dotenv

load_dotenv()


class Settings:
    # Modelo multilingüe: necesario para que funcione con español.
    MODEL_NAME: str = os.environ.get(
        "MODEL_NAME", "paraphrase-multilingual-MiniLM-L12-v2"
    )
    EMBEDDING_DIM: int = 384

    SUPABASE_URL: str | None = os.environ.get("SUPABASE_URL")
    SUPABASE_KEY: str | None = os.environ.get("SUPABASE_KEY")

    SAMPLE_DATA_PATH: str = os.environ.get(
        "SAMPLE_DATA_PATH", "data/sample_documents.csv"
    )

    def validate_supabase(self) -> None:
        if not self.SUPABASE_URL or not self.SUPABASE_KEY:
            raise RuntimeError(
                "Faltan SUPABASE_URL o SUPABASE_KEY. "
                "Define ambas en tu archivo .env."
            )


@lru_cache(maxsize=1)
def get_settings() -> Settings:
    return Settings()
