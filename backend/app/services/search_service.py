
from app.ml.search_engine import (
    MODEL_VERSION,
    search_schemes,
    detect_search_intent,
)

from app.services.recommendation_service import (
    load_published_schemes,
)


# ==========================================
# GOVERNMENT SCHEME SEARCH SERVICE
# ==========================================

def search_government_schemes(
    query: str,
    state: str | None = None,
    limit: int = 10,
):

    query = query.strip()

    # Load active and verified schemes.

    schemes = load_published_schemes()

    # Detect the citizen's search intent.

    detected_intent = detect_search_intent(
        query
    )

    # Perform hybrid NLP search.

    results = search_schemes(

        query=query,

        schemes=schemes,

        state=state,

        limit=limit,

    )

    # Prepare the API response.

    return {

        "success": True,

        "query": query,

        "state": state,

        "model_version": MODEL_VERSION,

        "algorithm": (
            "TF-IDF cosine similarity with "
            "domain-aware intent ranking"
        ),

        "detected_intent": detected_intent,

        "status": (
            "ready"
            if results
            else "no_matches"
        ),

        "results": results,

        "total": len(results),

        "disclaimer": (
            "Search scores represent textual "
            "and category relevance, not eligibility "
            "or probability of government approval. "
            "Verify official scheme requirements "
            "before applying."
        ),

    }
