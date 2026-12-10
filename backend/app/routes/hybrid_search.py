
import logging

from fastapi import (
    APIRouter,
    HTTPException,
    Query,
)

from httpx import HTTPError
from postgrest.exceptions import APIError

from app.services.hybrid_search_service import (
    search_hybrid,
)


logger = logging.getLogger(__name__)


router = APIRouter(

    prefix="/api/search/hybrid",

    tags=["Advanced Hybrid Search"],

)


# ==========================================
# UNIFIED HYBRID SEARCH ENDPOINT
# ==========================================

@router.get("")
def hybrid_search(

    q: str = Query(

        ...,

        min_length=2,

        max_length=200,

        description="Natural-language search query",

    ),

    state: str | None = Query(

        default=None,

        max_length=100,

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
        if state else None
    )

    try:

        return search_hybrid(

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

            "Hybrid search failed: %s",

            type(exc).__name__,

        )

        raise HTTPException(

            status_code=503,

            detail="Hybrid search service unavailable",

        ) from exc
