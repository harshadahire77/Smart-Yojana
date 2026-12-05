
from functools import lru_cache

from supabase import create_client, Client

from app.config import (
    SUPABASE_URL,
    SUPABASE_SECRET_KEY,
)


# ==========================================
# SUPABASE DATABASE CONNECTION
# ==========================================

@lru_cache(maxsize=1)
def get_supabase() -> Client:

    if not SUPABASE_URL:
        raise RuntimeError(
            "SUPABASE_URL is not configured"
        )

    if not SUPABASE_SECRET_KEY:
        raise RuntimeError(
            "SUPABASE_SECRET_KEY is not configured"
        )

    return create_client(
        SUPABASE_URL,
        SUPABASE_SECRET_KEY,
    )
