
import json

import numpy as np
import pytest

from unittest.mock import MagicMock

from app.ml import sync_embeddings as sync

from app.ml.embeddings import (
    EMBEDDING_DIMENSION,
    MODEL_VERSION,
)


# ==========================================
# TEST DATA
# ==========================================

SCHEME = {

    "id": "test-scholarship",

    "name": "Education Scholarship",

    "category": "Education",

    "description": (
        "Financial assistance for students"
    ),

    "benefits": "Education support",

    "ministry": "Ministry of Education",

    "department": None,

    "scope": "central",

    "state": None,

    "is_active": True,

    "is_verified": True,

}


def make_vector():

    vector = np.zeros(
        EMBEDDING_DIMENSION,
        dtype=np.float32,
    )

    vector[0] = 1.0

    return vector


# ==========================================
# TEST 1: VALID VECTOR
# ==========================================

def test_vector_serialization():

    payload = sync.vector_to_payload(
        make_vector()
    )

    values = json.loads(payload)

    assert len(values) == EMBEDDING_DIMENSION

    assert values[0] == 1.0


# ==========================================
# TEST 2: INVALID DIMENSIONS
# ==========================================

def test_invalid_vector_dimension():

    with pytest.raises(ValueError):

        sync.vector_to_payload(
            np.ones(100)
        )


# ==========================================
# TEST 3: INVALID NUMERICAL VALUES
# ==========================================

def test_non_finite_vector():

    vector = make_vector()

    vector[0] = np.nan

    with pytest.raises(ValueError):

        sync.vector_to_payload(vector)


# ==========================================
# TEST 4: ZERO VECTOR
# ==========================================

def test_zero_vector():

    with pytest.raises(ValueError):

        sync.vector_to_payload(
            np.zeros(EMBEDDING_DIMENSION)
        )


# ==========================================
# TEST 5: SOURCE SNAPSHOT
# ==========================================

def test_source_snapshot():

    snapshot = sync.build_source_snapshot(
        SCHEME
    )

    assert snapshot["name"] == (
        "Education Scholarship"
    )

    assert snapshot["category"] == "Education"

    assert snapshot["state"] is None

    assert "id" not in snapshot

    assert len(snapshot) == 8


# ==========================================
# TEST 6: DRY RUN
# ==========================================

def test_dry_run(monkeypatch):

    monkeypatch.setattr(

        sync,

        "load_published_schemes",

        lambda: [SCHEME],

    )

    fake_db = MagicMock()

    fake_model = MagicMock()

    monkeypatch.setattr(

        sync,

        "get_supabase",

        fake_db,

    )

    monkeypatch.setattr(

        sync,

        "embed_passages",

        fake_model,

    )

    result = sync.sync_embeddings(
        apply=False
    )

    assert result == 0

    fake_db.assert_not_called()

    fake_model.assert_not_called()


# ==========================================
# TEST 7: EMBEDDING SYNCHRONIZATION
# ==========================================

def test_apply_sync(monkeypatch):

    fake_supabase = MagicMock()

    monkeypatch.setattr(

        sync,

        "get_supabase",

        lambda: fake_supabase,

    )

    monkeypatch.setattr(

        sync,

        "load_published_schemes",

        lambda: [SCHEME],

    )

    monkeypatch.setattr(

        sync,

        "embed_passages",

        lambda documents: np.array([
            make_vector()
        ]),

    )

    result = sync.sync_embeddings(
        apply=True
    )

    assert result == 1

    fake_supabase.table.assert_called_with(
        "scheme_embeddings"
    )

    upsert = (
        fake_supabase.table
        .return_value.upsert
    )

    upsert.assert_called_once()

    records = upsert.call_args.args[0]

    assert len(records) == 1

    assert records[0]["scheme_id"] == (
        "test-scholarship"
    )

    assert records[0]["model_version"] == (
        MODEL_VERSION
    )

    assert len(
        json.loads(records[0]["embedding"])
    ) == EMBEDDING_DIMENSION

    assert upsert.call_args.kwargs[
        "on_conflict"
    ] == "scheme_id,model_version"

    upsert.return_value.execute.assert_called_once()


# ==========================================
# TEST 8: EXCLUDE DRAFT SCHEMES
# ==========================================

def test_exclude_draft_schemes(monkeypatch):

    draft = {

        **SCHEME,

        "id": "draft-scheme",

        "is_verified": False,

    }

    inactive = {

        **SCHEME,

        "id": "inactive-scheme",

        "is_active": False,

    }

    monkeypatch.setattr(

        sync,

        "load_published_schemes",

        lambda: [draft, inactive],

    )

    fake_db = MagicMock()

    fake_model = MagicMock()

    monkeypatch.setattr(

        sync,

        "get_supabase",

        fake_db,

    )

    monkeypatch.setattr(

        sync,

        "embed_passages",

        fake_model,

    )

    result = sync.sync_embeddings(
        apply=True
    )

    assert result == 0

    fake_db.assert_not_called()

    fake_model.assert_not_called()
