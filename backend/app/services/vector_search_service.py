
import math

from app.database import get_supabase

from app.ml.embeddings import (
    MODEL_NAME,
    MODEL_VERSION,
    EMBEDDING_DIMENSION,
    embed_query,
)

from app.ml.sync_embeddings import (
    vector_to_payload,
)

from app.ml.search_engine import (
    detect_search_intent,
)


# ==========================================
# SUPABASE PGVECTOR SEARCH SERVICE
# ==========================================

def search_vectors(
    query: str,
    state: str | None = None,
    limit: int = 10,
):

    query = query.strip()

    if not query:
        raise ValueError(
            "Search query cannot be empty"
        )

    if not 1 <= limit <= 50:
        raise ValueError(
            "Search limit must be between 1 and 50"
        )

    # ======================================
    # GENERATE QUERY EMBEDDING
    # ======================================

    query_vector = embed_query(query)

    query_payload = vector_to_payload(
        query_vector
    )

    # ======================================
    # CONNECT TO SUPABASE
    # ======================================

    supabase = get_supabase()

    # ======================================
    # EXECUTE VECTOR SIMILARITY RPC
    # ======================================

    response = supabase.rpc(

        "match_government_schemes",

        {
            "p_query_embedding": query_payload,

            "p_model_version": MODEL_VERSION,

            "p_state": state,

            "p_limit": limit,
        },

    ).execute()

    rows = response.data or []

    # ======================================
    # DETECT SEARCH INTENT
    # ======================================

    detected_intent = detect_search_intent(
        query
    )

    results = []

    # ======================================
    # PROCESS VECTOR SEARCH RESULTS
    # ======================================

    for row in rows:

        similarity = float(
            row["semantic_similarity"]
        )

        if not math.isfinite(similarity):
            raise RuntimeError(
                "Invalid similarity returned by database"
            )

        similarity = max(
            -1.0,
            min(1.0, similarity),
        )

        if similarity <= 0:
            continue

        scheme = row["scheme"]

        scheme_category = str(
            scheme.get("category") or ""
        ).strip().casefold()

        intent_match = bool(
            detected_intent
            and scheme_category == detected_intent
        )

        reasons = [
            "Retrieved using stored multilingual "
            "government scheme embeddings"
        ]

        if intent_match:
            reasons.append(
                f"Matches your detected "
                f"{detected_intent} search intent"
            )

        if scheme.get("scope") == "central":
            reasons.append(
                "Central government scheme"
            )

        elif state:
            reasons.append(
                "Matches your selected state"
            )

        results.append({

            "scheme": scheme,

            "semantic_similarity": round(
                similarity, 6
            ),

            "relevance_score": round(
                similarity * 100, 2
            ),

            "detected_intent": detected_intent,

            "intent_match": intent_match,

            "reasons": reasons,

            "eligibility_status": "not_checked",

        })

    # ======================================
    # PREPARE FINAL API RESPONSE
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

        "model_name": MODEL_NAME,

        "model_version": MODEL_VERSION,

        "embedding_dimension": EMBEDDING_DIMENSION,

        "algorithm": (
            "Multilingual Transformer embeddings "
            "with PostgreSQL cosine similarity"
        ),

        "storage": "supabase-pgvector",

        "detected_intent": detected_intent,

        "results": results,

        "total": len(results),

        "disclaimer": (
            "Similarity scores represent ranked "
            "search candidates, not eligibility "
            "or probability of government approval. "
            "Verify official scheme requirements "
            "before applying."
        ),

    }
