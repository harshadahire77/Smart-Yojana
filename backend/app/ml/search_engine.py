
import re

from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

from app.ml.recommender import (
    normalize_text,
    build_scheme_text,
)


# ==========================================
# MODEL CONFIGURATION
# ==========================================

MODEL_VERSION = "tfidf-search-v2"

SIMILARITY_WEIGHT = 0.70
INTENT_WEIGHT = 0.30


# ==========================================
# CATEGORY KEYWORDS
# ==========================================

CATEGORY_KEYWORDS = {

    "education": {
        "education",
        "student",
        "students",
        "scholarship",
        "scholarships",
        "college",
        "undergraduate",
        "postgraduate",
        "school",
        "university",
        "tuition",
    },

    "agriculture": {
        "agriculture",
        "farmer",
        "farmers",
        "farming",
        "farm",
        "crop",
        "crops",
        "kisan",
        "cultivation",
        "agricultural",
        "irrigation",
    },

    "employment": {
        "employment",
        "unemployed",
        "unemployment",
        "job",
        "jobs",
        "artisan",
        "artisans",
        "skill",
        "skills",
        "training",
        "vishwakarma",
        "craftsman",
        "craftsmen",
    },

}


# ==========================================
# DETECT SEARCH INTENT
# ==========================================

def detect_search_intent(query: str):

    query = normalize_text(query)

    tokens = set(
        re.findall(
            r"[^\W_]+",
            query
        )
    )

    matched_categories = [

        category

        for category, keywords
        in CATEGORY_KEYWORDS.items()

        if tokens.intersection(keywords)

    ]

    # Apply category boosting only when
    # exactly one category is detected.

    if len(matched_categories) == 1:

        return matched_categories[0]

    # Ambiguous queries use normal
    # TF-IDF similarity ranking.

    return None


# ==========================================
# FILTER PUBLISHED GOVERNMENT SCHEMES
# ==========================================

def filter_search_schemes(
    schemes,
    state=None,
):

    selected_state = normalize_text(state)

    candidates = []

    for scheme in schemes:

        # Exclude inactive schemes.

        if scheme.get("is_active") is not True:

            continue

        # Exclude unverified schemes.

        if scheme.get("is_verified") is not True:

            continue

        scope = normalize_text(
            scheme.get("scope")
        )

        scheme_state = normalize_text(
            scheme.get("state")
        )

        # Central schemes are included
        # regardless of state selection.

        if scope == "central":

            candidates.append(scheme)

        elif scope == "state":

            # No state filter selected.

            if not selected_state:

                candidates.append(scheme)

            # Include matching state schemes.

            elif selected_state == scheme_state:

                candidates.append(scheme)

    return candidates


# ==========================================
# BUILD SEARCH CORPUS
# ==========================================

def build_search_text(scheme):

    fields = [

        build_scheme_text(scheme),

        normalize_text(
            scheme.get("ministry")
        ),

        normalize_text(
            scheme.get("department")
        ),

    ]

    return " ".join(
        field for field in fields
        if field
    ).strip()


# ==========================================
# HYBRID NLP SEARCH ENGINE
# ==========================================

def search_schemes(
    query: str,
    schemes: list,
    state: str | None = None,
    limit: int = 10,
):

    # Normalize the search query.

    query = normalize_text(query)

    if not query or limit <= 0:

        return []

    # Detect the user's search intent.

    query_intent = detect_search_intent(
        query
    )

    # Filter published government schemes.

    candidates = filter_search_schemes(
        schemes,
        state,
    )

    if not candidates:

        return []

    # Build the government scheme corpus.

    corpus = [

        build_search_text(scheme)

        for scheme in candidates

    ]

    # ======================================
    # TF-IDF VECTORIZATION
    # ======================================

    vectorizer = TfidfVectorizer(

        lowercase=True,

        stop_words="english",

        ngram_range=(1, 2),

        sublinear_tf=True,

        norm="l2",

    )

    try:

        scheme_matrix = (
            vectorizer.fit_transform(corpus)
        )

    except ValueError as exc:

        if "empty vocabulary" in str(exc):

            return []

        raise

    # Convert the query into a TF-IDF vector.

    query_vector = vectorizer.transform(
        [query]
    )

    # No known vocabulary matches.

    if query_vector.nnz == 0:

        return []

    # ======================================
    # COSINE SIMILARITY
    # ======================================

    similarities = cosine_similarity(

        query_vector,

        scheme_matrix,

    ).flatten()

    feature_names = (
        vectorizer.get_feature_names_out()
    )

    results = []

    # ======================================
    # HYBRID RANKING
    # ======================================

    for index, scheme in enumerate(candidates):

        similarity = max(

            0.0,

            min(
                1.0,
                float(similarities[index])
            ),

        )

        # Ignore schemes with no textual match.

        if similarity <= 0:

            continue

        scheme_category = normalize_text(
            scheme.get("category")
        )

        # Check whether the scheme category
        # matches the detected search intent.

        intent_match = bool(

            query_intent

            and scheme_category == query_intent

        )

        # Hybrid relevance calculation:
        # 70% textual similarity
        # 30% category intent match

        if query_intent:

            relevance = (

                SIMILARITY_WEIGHT * similarity

                + INTENT_WEIGHT * int(intent_match)

            )

        else:

            # Ambiguous or unknown intent:
            # use cosine similarity only.

            relevance = similarity

        # ==================================
        # IDENTIFY MATCHED SEARCH TERMS
        # ==================================

        overlap = (

            scheme_matrix[index]

            .multiply(query_vector)

            .tocoo()

        )

        ranked_terms = sorted(

            zip(
                overlap.col,
                overlap.data
            ),

            key=lambda item: (

                -item[1],

                feature_names[item[0]],

            ),

        )

        matched_terms = [

            str(feature_names[column])

            for column, weight
            in ranked_terms[:5]

            if weight > 0

        ]

        # ==================================
        # SEARCH EXPLANATIONS
        # ==================================

        reasons = []

        if intent_match:

            reasons.append(
                "Matches your detected "
                f"{query_intent} search intent"
            )

        if matched_terms:

            reasons.append(
                "Matched search terms: "
                + ", ".join(matched_terms)
            )

        if normalize_text(
            scheme.get("scope")
        ) == "central":

            reasons.append(
                "Central government scheme"
            )

        elif state:

            reasons.append(
                "Matches your selected state"
            )

        # ==================================
        # BUILD SEARCH RESULT
        # ==================================

        results.append({

            "scheme": scheme,

            "relevance_score": round(
                relevance * 100,
                2
            ),

            "text_similarity": round(
                similarity * 100,
                2
            ),

            "detected_intent": query_intent,

            "intent_match": intent_match,

            "matched_terms": matched_terms,

            "reasons": reasons,

            "eligibility_status": "not_checked",

            "_ranking_score": relevance,

        })

    # ======================================
    # SORT SEARCH RESULTS
    # ======================================

    results.sort(

        key=lambda item: (

            -item["_ranking_score"],

            item["scheme"].get(
                "name", ""
            ).casefold(),

            item["scheme"]["id"],

        )

    )

    # Apply the requested result limit.

    results = results[:limit]

    # Remove the internal sorting field.

    for item in results:

        item.pop("_ranking_score", None)

    return results
