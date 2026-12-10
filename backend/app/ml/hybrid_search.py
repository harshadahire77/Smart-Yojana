
import math


# ==========================================
# HYBRID MODEL CONFIGURATION
# ==========================================

MODEL_VERSION = "hybrid-rrf-v1"

LEXICAL_WEIGHT = 0.45

SEMANTIC_WEIGHT = 0.55

RRF_K = 10

MIN_SEMANTIC_SIMILARITY = 0.80

CANDIDATE_LIMIT = 50


# ==========================================
# VALIDATE SEMANTIC RESULTS
# ==========================================

def filter_semantic_results(results):

    accepted = []

    for item in results:

        similarity = float(
            item.get("semantic_similarity", 0)
        )

        if not math.isfinite(similarity):
            continue

        if MIN_SEMANTIC_SIMILARITY <= similarity <= 1:

            accepted.append(item)

    return accepted


# ==========================================
# INDEX RESULTS BY SCHEME ID
# ==========================================

def index_results(results):

    indexed = {}

    for rank, item in enumerate(
        results,
        start=1,
    ):

        scheme = item["scheme"]

        if scheme.get("is_active") is not True:
            continue

        if scheme.get("is_verified") is not True:
            continue

        scheme_id = scheme["id"]

        if scheme_id not in indexed:

            indexed[scheme_id] = {
                "rank": rank,
                "item": item,
            }

    return indexed


# ==========================================
# WEIGHTED RECIPROCAL RANK FUSION
# ==========================================

def fuse_search_results(
    lexical_results: list,
    semantic_results: list,
    limit: int = 10,
    vector_available: bool = True,
):

    if limit <= 0:
        return []

    lexical_index = index_results(
        lexical_results
    )

    semantic_index = index_results(
        filter_semantic_results(
            semantic_results
        )
        if vector_available
        else []
    )

    scheme_ids = (
        set(lexical_index)
        | set(semantic_index)
    )

    if not scheme_ids:
        return []

    lexical_weight = (
        LEXICAL_WEIGHT
        if vector_available
        else 1.0
    )

    semantic_weight = (
        SEMANTIC_WEIGHT
        if vector_available
        else 0.0
    )

    maximum_score = (
        lexical_weight + semantic_weight
    ) / (RRF_K + 1)

    results = []

    # ======================================
    # COMBINE RETRIEVAL RANKINGS
    # ======================================

    for scheme_id in scheme_ids:

        lexical = lexical_index.get(
            scheme_id
        )

        semantic = semantic_index.get(
            scheme_id
        )

        lexical_item = (
            lexical["item"]
            if lexical else {}
        )

        semantic_item = (
            semantic["item"]
            if semantic else {}
        )

        scheme = (
            lexical_item.get("scheme")
            or semantic_item["scheme"]
        )

        lexical_rank = (
            lexical["rank"]
            if lexical else None
        )

        semantic_rank = (
            semantic["rank"]
            if semantic else None
        )

        lexical_component = (
            lexical_weight / (RRF_K + lexical_rank)
            if lexical_rank is not None
            else 0.0
        )

        semantic_component = (
            semantic_weight / (RRF_K + semantic_rank)
            if semantic_rank is not None
            else 0.0
        )

        fusion_score = (
            lexical_component
            + semantic_component
        )

        ranking_score = (
            fusion_score / maximum_score
        ) * 100

        # ==================================
        # IDENTIFY RETRIEVAL SOURCE
        # ==================================

        if lexical and semantic:

            retrieval_source = "hybrid"

        elif lexical:

            retrieval_source = "lexical"

        else:

            retrieval_source = "semantic"

        # ==================================
        # SEARCH EXPLANATIONS
        # ==================================

        reasons = []

        if lexical and semantic:

            reasons.append(
                "Retrieved by both lexical "
                "and semantic search engines"
            )

        elif lexical:

            reasons.append(
                "Retrieved using lexical "
                "and domain-aware search"
            )

        else:

            reasons.append(
                "Retrieved using multilingual "
                "semantic similarity"
            )

        matched_terms = (
            lexical_item.get("matched_terms")
            or []
        )

        detected_intent = (
            lexical_item.get("detected_intent")
            or semantic_item.get("detected_intent")
        )

        intent_match = bool(
            detected_intent
            and str(
                scheme.get("category") or ""
            ).strip().casefold()
            == detected_intent
        )

        if intent_match:

            reasons.append(
                f"Matches your detected "
                f"{detected_intent} search intent"
            )

        if matched_terms:

            reasons.append(
                "Matched search terms: "
                + ", ".join(matched_terms)
            )

        if scheme.get("scope") == "central":

            reasons.append(
                "Central government scheme"
            )

        # ==================================
        # FINAL SEARCH RESULT
        # ==================================

        results.append({

            "scheme": scheme,

            "relevance_score": round(
                ranking_score, 2
            ),

            "lexical_score": (
                lexical_item.get("relevance_score")
            ),

            "text_similarity": (
                lexical_item.get("text_similarity")
            ),

            "semantic_similarity": (
                semantic_item.get("semantic_similarity")
            ),

            "lexical_rank": lexical_rank,

            "semantic_rank": semantic_rank,

            "retrieval_source": retrieval_source,

            "detected_intent": detected_intent,

            "intent_match": intent_match,

            "matched_terms": matched_terms,

            "reasons": reasons,

            "eligibility_status": "not_checked",

            "_fusion_score": fusion_score,

        })

    # ======================================
    # SORT FINAL RESULTS
    # ======================================

    results.sort(

        key=lambda item: (

            -item["_fusion_score"],

            item["scheme"].get(
                "name", ""
            ).casefold(),

            item["scheme"]["id"],

        )

    )

    results = results[:limit]

    for item in results:

        item.pop("_fusion_score", None)

    return results
