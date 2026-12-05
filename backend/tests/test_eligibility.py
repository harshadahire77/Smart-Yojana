
from app.services.eligibility_service import (
    evaluate_eligibility,
)


def test_scholarship_income_pass():

    result = evaluate_eligibility(
        "pm-usp-csss",
        {},
        {"family_income": 150000},
    )

    assert result["status"] == "criteria_matched"
    assert result["passed_count"] == 1
    assert result["rules_complete"] is False


def test_scholarship_income_boundary():

    result = evaluate_eligibility(
        "pm-usp-csss",
        {},
        {"family_income": 450000},
    )

    assert result["passed_count"] == 1


def test_scholarship_income_fail():

    result = evaluate_eligibility(
        "pm-usp-csss",
        {},
        {"family_income": 450001},
    )

    assert result["status"] == "criteria_not_met"


def test_scholarship_missing_income():

    result = evaluate_eligibility(
        "pm-usp-csss",
        {"annual_income": 150000},
    )

    assert result["status"] == (
        "more_information_required"
    )


def test_vishwakarma_age_pass():

    result = evaluate_eligibility(
        "pm-vishwakarma",
        {"age": 18},
    )

    assert result["passed_count"] == 1


def test_vishwakarma_age_fail():

    result = evaluate_eligibility(
        "pm-vishwakarma",
        {"age": 17},
    )

    assert result["failed_count"] == 1


def test_kisan_landholding_pass():

    result = evaluate_eligibility(
        "pm-kisan",
        {},
        {"landholding_farmer_family": True},
    )

    assert result["passed_count"] == 1


def test_kisan_landholding_fail():

    result = evaluate_eligibility(
        "pm-kisan",
        {},
        {"landholding_farmer_family": False},
    )

    assert result["failed_count"] == 1


def test_kisan_missing_information():

    result = evaluate_eligibility(
        "pm-kisan",
        {},
    )

    assert result["missing_count"] == 1


def test_unknown_scheme():

    result = evaluate_eligibility(
        "unknown-scheme",
        {},
    )

    assert result["status"] == (
        "more_information_required"
    )

    assert result["rules_complete"] is False
