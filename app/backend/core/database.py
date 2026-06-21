"""Conexión a Supabase."""

from functools import lru_cache

from supabase import Client, create_client

from app.backend.core.config import get_settings


@lru_cache(maxsize=1)
def get_client() -> Client:
    settings = get_settings()
    settings.validate_supabase()
    return create_client(settings.SUPABASE_URL, settings.SUPABASE_KEY)
