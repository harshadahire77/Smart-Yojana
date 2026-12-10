
import logging

from fastapi import (
    APIRouter,
    HTTPException,
    Query,
)

from postgrest.exceptions import APIError
from httpx import HTTPError

from app.services.vector_search_service import (
    search_vectors,
)


logger = logging.getLogger(__name__)


router = APIRouter(
    prefix="/api/search/vector",
    tags=["Vector Search"],
)


# ==========================================
# PGVECTOR SEARCH API
# ==========================================

@router.get("")
def vector_search(

    q: str = Query(
        ...,
        min_length=2,
        max_length=200,
        description="Natural-language search query",
    ),

    state: str | None = Query(
        default=None,
        max_length=100,
        description="Optional state filter",
    ),

    limit: int = Query(
        default=10,
        ge=1,
        le=50,
    ),

):

    query = q.strip()

    if len(query) < 2:

        raise HTTPException(
            status_code=422,
            detail="Enter a valid search query",
        )

    selected_state = (
        state.strip() or None
        if state
        else None
    )

    try:

        return search_vectors(

            query=query,

            state=selected_state,

            limit=limit,

        )

    except (
        APIError,
        HTTPError,
        RuntimeError,
        ValueError,
        OSError,
        ImportError,
    ) as exc:

        logger.error(
            "Vector search failed: %s",
            type(exc).__name__,
        )

        raise HTTPException(
            status_code=503,
            detail="Vector search service unavailable",
        ) from exc
