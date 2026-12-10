
from fastapi.testclient import TestClient

from app.main import app

from app.ml.search_engine import (
    search_schemes,
    detect_search_intent,
)

from app.services import search_service


client = TestClient(app)


# ==========================================
# SYNTHETIC TEST DATA
# ==========================================

def make_scheme(
    scheme_id,
    category,
    description,
    scope="central",
    state=None,
    verified=True,
    active=True,
):

    return {

        "id": scheme_id,

        "name": scheme_id,

        "category": category,

        "description": description,

        "benefits": "",

        "scope": scope,

        "state": state,

        "is_active": active,

        "is_verified": verified,

    }


SCHEMES = [

    make_scheme(

        "test-scholarship",

        "Education",

        "Education scholarship for "
        "undergraduate college students",

    ),

    make_scheme(

        "test-farmer",

        "Agriculture",

        "Financial assistance for farmers",

    ),

    make_scheme(

        "test-artisan",

        "Employment",

        "Skill development and training "
        "for traditional artisans",

    ),

]


# ==========================================
# TEST 1: EDUCATION SEARCH
# ==========================================

def test_education_search():

    results = search_schemes(
        "Scholarship for college students",
        SCHEMES,
    )

    assert results

    assert (
        results[0]["scheme"]["id"]
        == "test-scholarship"
    )

    assert (
        results[0]["detected_intent"]
        == "education"
    )

    assert results[0]["intent_match"] is True


# ==========================================
# TEST 2: AGRICULTURE SEARCH
# ==========================================

def test_agriculture_search():

    results = search_schemes(
        "Financial assistance for farmers",
        SCHEMES,
    )

    assert results

    assert (
        results[0]["scheme"]["id"]
        == "test-farmer"
    )

    assert (
        results[0]["detected_intent"]
        == "agriculture"
    )

    assert results[0]["intent_match"] is True


# ==========================================
# TEST 3: UNRELATED QUERY
# ==========================================

def test_unrelated_search():

    results = search_schemes(
        "Astronomy telescope",
        SCHEMES,
    )

    assert results == []


# ==========================================
# TEST 4: EMPTY QUERY
# ==========================================

def test_empty_query():

    assert search_schemes(
        "   ",
        SCHEMES,
    ) == []


# ==========================================
# TEST 5: EXCLUDE UNPUBLISHED SCHEMES
# ==========================================

def test_unpublished_schemes():

    schemes = [

        SCHEMES[0],

        make_scheme(

            "draft-scholarship",

            "Education",

            "Education scholarship",

            verified=False,

        ),

        make_scheme(

            "inactive-scholarship",

            "Education",

            "Education scholarship",

            active=False,

        ),

    ]

    results = search_schemes(
        "Education scholarship",
        schemes,
    )

    assert len(results) == 1

    assert (
        results[0]["scheme"]["id"]
        == "test-scholarship"
    )


# ==========================================
# TEST 6: STATE FILTER
# ==========================================

def test_state_filter():

    schemes = [

        SCHEMES[0],

        make_scheme(

            "mh-scholarship",

            "Education",

            "Education scholarship",

            scope="state",

            state="Maharashtra",

        ),

        make_scheme(

            "gj-scholarship",

            "Education",

            "Education scholarship",

            scope="state",

            state="Gujarat",

        ),

    ]

    results = search_schemes(

        "Education scholarship",

        schemes,

        state="Maharashtra",

    )

    ids = [

        item["scheme"]["id"]

        for item in results

    ]

    assert "test-scholarship" in ids

    assert "mh-scholarship" in ids

    assert "gj-scholarship" not in ids


# ==========================================
# TEST 7: NO STATE FILTER
# ==========================================

def test_no_state_filter():

    schemes = [

        make_scheme(

            "mh-scholarship",

            "Education",

            "Education scholarship",

            scope="state",

            state="Maharashtra",

        ),

        make_scheme(

            "gj-scholarship",

            "Education",

            "Education scholarship",

            scope="state",

            state="Gujarat",

        ),

    ]

    results = search_schemes(

        "Education scholarship",

        schemes,

    )

    assert len(results) == 2


# ==========================================
# TEST 8: RESULT LIMIT
# ==========================================

def test_result_limit():

    results = search_schemes(

        "Education farmers artisans",

        SCHEMES,

        limit=1,

    )

    assert len(results) == 1


# ==========================================
# TEST 9: SCORE AND EXPLAINABILITY
# ==========================================

def test_search_score():

    results = search_schemes(

        "Education scholarship",

        SCHEMES,

    )

    assert results

    for item in results:

        assert (
            0 < item["relevance_score"] <= 100
        )

        assert (
            0 <= item["text_similarity"] <= 100
        )

        assert item["matched_terms"]

        assert item["reasons"]

        assert isinstance(
            item["intent_match"],
            bool,
        )

        assert (
            item["eligibility_status"]
            == "not_checked"
        )

        assert "_ranking_score" not in item


# ==========================================
# TEST 10: PUBLIC SEARCH API
# ==========================================

def test_public_search_api(monkeypatch):

    monkeypatch.setattr(

        search_service,

        "load_published_schemes",

        lambda: SCHEMES,

    )

    response = client.get(

        "/api/search",

        params={

            "q": "Education scholarship"

        },

    )

    assert response.status_code == 200

    data = response.json()

    assert data["success"] is True

    assert data["status"] == "ready"

    assert data["total"] > 0

    assert (
        data["model_version"]
        == "tfidf-search-v2"
    )

    assert (
        data["detected_intent"]
        == "education"
    )

    assert (
        data["results"][0]["scheme"]["id"]
        == "test-scholarship"
    )

    assert (
        data["results"][0]["intent_match"]
        is True
    )


# ==========================================
# TEST 11: INVALID QUERY
# ==========================================

def test_invalid_query():

    response = client.get(

        "/api/search",

        params={"q": " "},

    )

    assert response.status_code == 422


# ==========================================
# TEST 12: INVALID LIMIT
# ==========================================

def test_invalid_limit():

    response = client.get(

        "/api/search",

        params={

            "q": "scholarship",

            "limit": 1000,

        },

    )

    assert response.status_code == 422


# ==========================================
# TEST 13: AGRICULTURE INTENT RANKING
# ==========================================

def test_agriculture_intent_ranking():

    schemes = [

        make_scheme(

            "scholarship",

            "Education",

            "Financial assistance for students",

        ),

        make_scheme(

            "farmer-support",

            "Agriculture",

            "Income support for farmers",

        ),

    ]

    results = search_schemes(

        "Financial assistance for farmers",

        schemes,

    )

    assert results

    assert (
        results[0]["scheme"]["id"]
        == "farmer-support"
    )

    assert (
        results[0]["detected_intent"]
        == "agriculture"
    )

    assert results[0]["intent_match"] is True


# ==========================================
# TEST 14: EDUCATION INTENT
# ==========================================

def test_education_intent():

    intent = detect_search_intent(

        "Scholarships for college students"

    )

    assert intent == "education"


# ==========================================
# TEST 15: AMBIGUOUS SEARCH INTENT
# ==========================================

def test_ambiguous_intent():

    intent = detect_search_intent(

        "Education scholarships for farmers"

    )

    assert intent is None

    results = search_schemes(

        "Education scholarships for farmers",

        SCHEMES,

    )

    assert results

    for item in results:

        assert item["detected_intent"] is None

        assert item["intent_match"] is False

        assert (
            item["relevance_score"]
            == item["text_similarity"]
        )
