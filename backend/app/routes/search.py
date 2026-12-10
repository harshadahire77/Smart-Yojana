
import logging

from fastapi import (
    APIRouter,
    HTTPException,
    Query,
)

from postgrest.exceptions import APIError
from httpx import HTTPError

from app.services.search_service import (
    search_government_schemes,
)


logger = logging.getLogger(__name__)


router = APIRouter(
    prefix="/api/search",
    tags=["NLP Search"],
)


# ==========================================
# NATURAL LANGUAGE SEARCH ENDPOINT
# ==========================================

@router.get("")
def natural_language_search(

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

        return search_government_schemes(
            query=query,
            state=selected_state,
            limit=limit,
        )

    except (
        APIError,
        HTTPError,
        RuntimeError,
        ValueError,
    ) as exc:

        logger.error(
            "NLP search failed: %s",
            type(exc).__name__,
        )

        raise HTTPException(
            status_code=503,
            detail="Search service unavailable",
        ) from exc
