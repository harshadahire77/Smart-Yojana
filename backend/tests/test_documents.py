
import pytest

from pydantic import ValidationError

from fastapi.testclient import TestClient

from app.main import app

from app.schemas.document import DocumentUpdate

from app.services.document_service import (
    calculate_progress,
)


client = TestClient(app)


def test_empty_checklist():

    result = calculate_progress([])

    assert result["percentage"] is None
    assert result["checklist_available"] is False
    assert result["checklist_complete"] is False


def test_zero_progress():

    result = calculate_progress([
        {
            "is_required": True,
            "completed": False,
        },
        {
            "is_required": True,
            "completed": False,
        },
    ])

    assert result["percentage"] == 0
    assert result["pending_documents"] == 2


def test_partial_progress():

    result = calculate_progress([
        {
            "is_required": True,
            "completed": True,
        },
        {
            "is_required": True,
            "completed": False,
        },
    ])

    assert result["percentage"] == 50
    assert result["completed_documents"] == 1


def test_complete_progress():

    result = calculate_progress([
        {
            "is_required": True,
            "completed": True,
        }
    ])

    assert result["percentage"] == 100
    assert result["checklist_complete"] is True

    # Full application requirements remain unverified.
    assert result["requirements_complete"] is False


def test_optional_documents():

    result = calculate_progress([
        {
            "is_required": True,
            "completed": True,
        },
        {
            "is_required": False,
            "completed": False,
        },
    ])

    assert result["percentage"] == 100
    assert result["required_documents"] == 1


def test_invalid_document_status():

    with pytest.raises(ValidationError):

        DocumentUpdate(
            completed="yes"
        )


def test_unauthenticated_checklist():

    response = client.get(
        "/api/documents/pm-vishwakarma"
    )

    assert response.status_code == 401


def test_unauthenticated_reset():

    response = client.delete(
        "/api/documents/pm-vishwakarma/progress"
    )

    assert response.status_code == 401
