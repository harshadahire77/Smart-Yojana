
import logging

from httpx import HTTPError
from postgrest.exceptions import APIError

from app.ml.hybrid_search import (
    MODEL_VERSION,
    LEXICAL_WEIGHT,
    SEMANTIC_WEIGHT,
    MIN_SEMANTIC_SIMILARITY,
    CANDIDATE_LIMIT,
    fuse_search_results,
    filter_semantic_results,
)

from app.ml.search_engine import (
    detect_search_intent,
)

from app.services.search_service import (
    search_government_schemes,
)

from app.services.vector_search_service import (
    search_vectors,
)


logger = logging.getLogger(__name__)


# ==========================================
# ADVANCED HYBRID SEARCH SERVICE
# ==========================================

def search_hybrid(
    query: str,
    state: str | None = None,
    limit: int = 10,
):

    query = query.strip()

    if len(query) < 2:

        raise ValueError(
            "Enter a valid search query"
        )

    if not 1 <= limit <= 50:

        raise ValueError(
            "Search limit must be between 1 and 50"
        )

    # ======================================
    # LEXICAL SEARCH
    # ======================================

    lexical_response = search_government_schemes(

        query=query,

        state=state,

        limit=CANDIDATE_LIMIT,

    )

    lexical_results = (
        lexical_response.get("results") or []
    )

    # ======================================
    # SEMANTIC VECTOR SEARCH
    # ======================================

    vector_available = True

    semantic_results = []

    fallback_reason = None

    try:

        vector_response = search_vectors(

            query=query,

            state=state,

            limit=CANDIDATE_LIMIT,

        )

        semantic_results = (
            vector_response.get("results")
            or []
        )

    except (

        APIError,

        HTTPError,

        RuntimeError,

        ValueError,

        OSError,

        ImportError,

    ) as exc:

        logger.warning(

            "Vector retrieval unavailable: %s",

            type(exc).__name__,

        )

        vector_available = False

        fallback_reason = (
            "Semantic search is temporarily "
            "unavailable. Showing keyword-based results."
        )

    # ======================================
    # FUSE BOTH RANKINGS
    # ======================================

    results = fuse_search_results(

        lexical_results=lexical_results,

        semantic_results=semantic_results,

        limit=limit,

        vector_available=vector_available,

    )

    detected_intent = detect_search_intent(
        query
    )

    # ======================================
    # PREPARE API RESPONSE
    # ======================================

    return {

        "success": True,

        "query": query,

        "state": state,

        "status": (
            "ready"
            if results
            else "no_matches"
        ),

        "model_version": MODEL_VERSION,

        "algorithm": (
            "Weighted Reciprocal Rank Fusion "
            "of TF-IDF and pgvector retrieval"
        ),

        "retrieval_mode": (
            "hybrid"
            if vector_available
            else "lexical_fallback"
        ),

        "vector_available": vector_available,

        "detected_intent": detected_intent,

        "weights": {

            "lexical": (
                LEXICAL_WEIGHT
                if vector_available else 1.0
            ),

            "semantic": (
                SEMANTIC_WEIGHT
                if vector_available else 0.0
            ),

        },

        "semantic_threshold": (
            MIN_SEMANTIC_SIMILARITY
        ),

        "lexical_candidates": len(
            lexical_results
        ),

        "semantic_candidates": len(
            semantic_results
        ),

        "accepted_semantic_candidates": len(
            filter_semantic_results(
                semantic_results
            )
        ),

        "fallback_reason": fallback_reason,

        "results": results,

        "total": len(results),

        "disclaimer": (
            "Hybrid ranking scores represent "
            "relative retrieval rankings, not "
            "eligibility or approval probabilities. "
            "Verify official scheme requirements "
            "before applying."
        ),

    }
