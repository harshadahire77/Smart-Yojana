
from fastapi.testclient import TestClient

from app.main import app

from app.ml.hybrid_search import (
    fuse_search_results,
    MODEL_VERSION,
)

from app.services import hybrid_search_service


client = TestClient(app)


# ==========================================
# SYNTHETIC TEST DATA
# ==========================================

def make_scheme(scheme_id, category="Education"):

    return {

        "id": scheme_id,

        "name": scheme_id,

        "category": category,

        "scope": "central",

        "state": None,

        "is_active": True,

        "is_verified": True,

    }


def make_lexical(scheme, score=45.0):

    return {

        "scheme": scheme,

        "relevance_score": score,

        "text_similarity": 20.0,

        "detected_intent": "education",

        "matched_terms": ["education"],

    }


def make_semantic(scheme, similarity=0.90):

    return {

        "scheme": scheme,

        "semantic_similarity": similarity,

        "relevance_score": similarity * 100,

    }


SCHOLARSHIP = make_scheme(
    "test-scholarship"
)

FARMER = make_scheme(
    "test-farmer",
    "Agriculture",
)


# ==========================================
# TEST 1: FUSION AND DEDUPLICATION
# ==========================================

def test_hybrid_fusion():

    results = fuse_search_results(

        lexical_results=[
            make_lexical(SCHOLARSHIP),
            make_lexical(FARMER),
        ],

        semantic_results=[
            make_semantic(SCHOLARSHIP),
            make_semantic(FARMER),
        ],

    )

    assert len(results) == 2

    assert (
        results[0]["scheme"]["id"]
        == "test-scholarship"
    )

    assert (
        results[0]["retrieval_source"]
        == "hybrid"
    )

    assert results[0]["relevance_score"] == 100.0

    assert (
        results[0]["eligibility_status"]
        == "not_checked"
    )


# ==========================================
# TEST 2: LOW SEMANTIC SIMILARITY
# ==========================================

def test_semantic_threshold():

    results = fuse_search_results(

        lexical_results=[],

        semantic_results=[
            make_semantic(FARMER, 0.45),
        ],

    )

    assert results == []


# ==========================================
# TEST 3: SEMANTIC-ONLY RETRIEVAL
# ==========================================

def test_semantic_only_search():

    results = fuse_search_results(

        lexical_results=[],

        semantic_results=[
            make_semantic(SCHOLARSHIP, 0.92),
        ],

    )

    assert len(results) == 1

    assert (
        results[0]["retrieval_source"]
        == "semantic"
    )

    assert results[0]["matched_terms"] == []

    assert results[0]["lexical_rank"] is None


# ==========================================
# TEST 4: LEXICAL-ONLY RETRIEVAL
# ==========================================

def test_lexical_only_search():

    results = fuse_search_results(

        lexical_results=[
            make_lexical(SCHOLARSHIP),
        ],

        semantic_results=[],

    )

    assert len(results) == 1

    assert (
        results[0]["retrieval_source"]
        == "lexical"
    )

    assert results[0]["semantic_rank"] is None


# ==========================================
# TEST 5: RESULT LIMIT
# ==========================================

def test_hybrid_result_limit():

    results = fuse_search_results(

        lexical_results=[
            make_lexical(SCHOLARSHIP),
            make_lexical(FARMER),
        ],

        semantic_results=[
            make_semantic(SCHOLARSHIP),
            make_semantic(FARMER),
        ],

        limit=1,

    )

    assert len(results) == 1


# ==========================================
# TEST 6: HYBRID SEARCH API
# ==========================================

def test_hybrid_search_api(monkeypatch):

    def fake_lexical(**kwargs):

        assert kwargs["state"] == "Maharashtra"

        return {
            "results": [
                make_lexical(SCHOLARSHIP)
            ]
        }

    def fake_vector(**kwargs):

        assert kwargs["state"] == "Maharashtra"

        return {
            "results": [
                make_semantic(SCHOLARSHIP)
            ]
        }

    monkeypatch.setattr(
        hybrid_search_service,
        "search_government_schemes",
        fake_lexical,
    )

    monkeypatch.setattr(
        hybrid_search_service,
        "search_vectors",
        fake_vector,
    )

    response = client.get(

        "/api/search/hybrid",

        params={
            "q": "Education assistance",
            "state": "Maharashtra",
        },

    )

    assert response.status_code == 200

    data = response.json()

    assert data["success"] is True

    assert data["model_version"] == MODEL_VERSION

    assert data["retrieval_mode"] == "hybrid"

    assert data["vector_available"] is True

    assert data["total"] == 1

    assert data["detected_intent"] == "education"

    assert (
        data["results"][0]["retrieval_source"]
        == "hybrid"
    )


# ==========================================
# TEST 7: VECTOR SEARCH FALLBACK
# ==========================================

def test_hybrid_fallback(monkeypatch):

    monkeypatch.setattr(

        hybrid_search_service,

        "search_government_schemes",

        lambda **kwargs: {
            "results": [
                make_lexical(SCHOLARSHIP)
            ]
        },

    )

    def unavailable(**kwargs):

        raise RuntimeError(
            "Vector search unavailable"
        )

    monkeypatch.setattr(
        hybrid_search_service,
        "search_vectors",
        unavailable,
    )

    response = client.get(

        "/api/search/hybrid",

        params={
            "q": "Education assistance"
        },

    )

    assert response.status_code == 200

    data = response.json()

    assert (
        data["retrieval_mode"]
        == "lexical_fallback"
    )

    assert data["vector_available"] is False

    assert data["fallback_reason"]

    assert data["total"] == 1

    assert data["weights"]["lexical"] == 1.0

    assert data["weights"]["semantic"] == 0.0


# ==========================================
# TEST 8: LEXICAL SERVICE FAILURE
# ==========================================

def test_hybrid_service_failure(monkeypatch):

    def unavailable(**kwargs):

        raise RuntimeError(
            "Search database unavailable"
        )

    monkeypatch.setattr(
        hybrid_search_service,
        "search_government_schemes",
        unavailable,
    )

    response = client.get(

        "/api/search/hybrid",

        params={
            "q": "Education assistance"
        },

    )

    assert response.status_code == 503


# ==========================================
# TEST 9: INVALID QUERY
# ==========================================

def test_invalid_hybrid_query():

    response = client.get(

        "/api/search/hybrid",

        params={"q": "   "},

    )

    assert response.status_code == 422


# ==========================================
# TEST 10: INVALID LIMIT
# ==========================================

def test_invalid_hybrid_limit():

    response = client.get(

        "/api/search/hybrid",

        params={
            "q": "Education",
            "limit": 1000,
        },

    )

    assert response.status_code == 422
