
import json

import numpy as np
import pytest

from types import SimpleNamespace

from unittest.mock import MagicMock

from fastapi.testclient import TestClient

from app.main import app

from app.ml.embeddings import (
    EMBEDDING_DIMENSION,
    MODEL_VERSION,
)

from app.services import vector_search_service


client = TestClient(app)


# ==========================================
# SYNTHETIC EMBEDDING
# ==========================================

def make_vector():

    vector = np.zeros(
        EMBEDDING_DIMENSION,
        dtype=np.float32,
    )

    vector[0] = 1.0

    return vector


# ==========================================
# MOCK SUPABASE
# ==========================================

@pytest.fixture
def mock_vector_search(monkeypatch):

    fake_supabase = MagicMock()

    monkeypatch.setattr(
        vector_search_service,
        "get_supabase",
        lambda: fake_supabase,
    )

    monkeypatch.setattr(
        vector_search_service,
        "embed_query",
        lambda query: make_vector(),
    )

    return fake_supabase


# ==========================================
# TEST 1: VECTOR SEARCH API
# ==========================================

def test_vector_search_api(mock_vector_search):

    mock_vector_search.rpc.return_value.execute.return_value = (
        SimpleNamespace(

            data=[{

                "scheme": {

                    "id": "test-scholarship",

                    "name": "Education Scholarship",

                    "category": "Education",

                    "scope": "central",

                    "is_active": True,

                    "is_verified": True,

                },

                "semantic_similarity": 0.85,

            }]

        )
    )

    response = client.get(

        "/api/search/vector",

        params={
            "q": "Education assistance",
            "state": "Maharashtra",
            "limit": 5,
        },

    )

    assert response.status_code == 200

    data = response.json()

    assert data["success"] is True

    assert data["status"] == "ready"

    assert data["storage"] == "supabase-pgvector"

    assert data["embedding_dimension"] == 384

    assert data["model_version"] == MODEL_VERSION

    assert data["total"] == 1

    assert data["detected_intent"] == "education"

    result = data["results"][0]

    assert result["relevance_score"] == 85.0

    assert result["intent_match"] is True

    assert result["eligibility_status"] == "not_checked"

    args = mock_vector_search.rpc.call_args.args

    assert args[0] == "match_government_schemes"

    assert args[1]["p_state"] == "Maharashtra"

    assert args[1]["p_limit"] == 5

    assert args[1]["p_model_version"] == MODEL_VERSION

    assert len(
        json.loads(args[1]["p_query_embedding"])
    ) == EMBEDDING_DIMENSION


# ==========================================
# TEST 2: NO MATCHING RESULTS
# ==========================================

def test_empty_vector_results(mock_vector_search):

    mock_vector_search.rpc.return_value.execute.return_value = (
        SimpleNamespace(data=[])
    )

    response = client.get(

        "/api/search/vector",

        params={
            "q": "Education assistance"
        },

    )

    assert response.status_code == 200

    data = response.json()

    assert data["success"] is True

    assert data["status"] == "no_matches"

    assert data["total"] == 0

    assert data["results"] == []


# ==========================================
# TEST 3: INVALID SEARCH QUERY
# ==========================================

def test_invalid_vector_query():

    response = client.get(

        "/api/search/vector",

        params={"q": "   "},

    )

    assert response.status_code == 422


# ==========================================
# TEST 4: INVALID SEARCH LIMIT
# ==========================================

def test_invalid_vector_limit():

    response = client.get(

        "/api/search/vector",

        params={
            "q": "Education",
            "limit": 1000,
        },

    )

    assert response.status_code == 422


# ==========================================
# TEST 5: DATABASE FAILURE
# ==========================================

def test_vector_search_failure(mock_vector_search):

    mock_vector_search.rpc.return_value.execute.side_effect = (
        RuntimeError("Database unavailable")
    )

    response = client.get(

        "/api/search/vector",

        params={
            "q": "Education assistance"
        },

    )

    assert response.status_code == 503

    assert response.json()["detail"] == (
        "Vector search service unavailable"
    )
