
import pytest

from pydantic import ValidationError

from app.services.eligibility_service import (
    ScreeningRuleSet,
    evaluate_eligibility,
)


def make_rule_set(
    scheme_id,
    field,
    operator,
    value,
    input_type,
):

    return ScreeningRuleSet.model_validate({
        "scheme_id": scheme_id,
        "rule_version": "1.0",
        "source_url": "https://www.myscheme.gov.in/",
        "manual_checks": [
            "Additional official verification"
        ],
        "rules": [
            {
                "field": field,
                "operator": operator,
                "value": value,
                "input": input_type,
                "description": "Test eligibility condition",
            }
        ],
    })


def scholarship(income):

    rules = make_rule_set(
        "pm-usp-csss",
        "family_income",
        "lte",
        450000,
        "answers",
    )

    return evaluate_eligibility(
        "pm-usp-csss",
        {},
        {"family_income": income},
        rules,
    )


def artisan(age):

    rules = make_rule_set(
        "pm-vishwakarma",
        "age",
        "gte",
        18,
        "profile",
    )

    return evaluate_eligibility(
        "pm-vishwakarma",
        {"age": age},
        {},
        rules,
    )


def farmer(landholding):

    rules = make_rule_set(
        "pm-kisan",
        "landholding_farmer_family",
        "eq",
        True,
        "answers",
    )

    return evaluate_eligibility(
        "pm-kisan",
        {},
        {
            "landholding_farmer_family": landholding
        },
        rules,
    )


@pytest.mark.parametrize(
    "income,expected",
    [
        (150000, "criteria_matched"),
        (450000, "criteria_matched"),
        (450001, "criteria_not_met"),
        (None, "more_information_required"),
    ],
)
def test_scholarship(income, expected):

    result = scholarship(income)

    assert result["status"] == expected
    assert result["rules_complete"] is False


@pytest.mark.parametrize(
    "age,expected",
    [
        (18, "criteria_matched"),
        (17, "criteria_not_met"),
        (None, "more_information_required"),
    ],
)
def test_artisan(age, expected):

    assert artisan(age)["status"] == expected


@pytest.mark.parametrize(
    "landholding,expected",
    [
        (True, "criteria_matched"),
        (False, "criteria_not_met"),
        (None, "more_information_required"),
    ],
)
def test_farmer(landholding, expected):

    assert farmer(landholding)["status"] == expected


def test_unknown_scheme():

    result = evaluate_eligibility(
        "unknown-scheme",
        {},
    )

    assert result["status"] == (
        "more_information_required"
    )

    assert result["total_rules"] == 0


def test_invalid_operator():

    with pytest.raises(ValidationError):

        make_rule_set(
            "pm-usp-csss",
            "family_income",
            "invalid",
            450000,
            "answers",
        )


def test_multiple_rules():

    rules = make_rule_set(
        "test-scheme",
        "age",
        "gte",
        18,
        "profile",
    )

    income_rules = make_rule_set(
        "test-scheme",
        "family_income",
        "lte",
        450000,
        "answers",
    )

    rules.rules.extend(income_rules.rules)

    result = evaluate_eligibility(
        "test-scheme",
        {"age": 21},
        {"family_income": 600000},
        rules,
    )

    assert result["total_rules"] == 2
    assert result["passed_count"] == 1
    assert result["failed_count"] == 1
    assert result["status"] == "criteria_not_met"


def test_invalid_numeric_value():

    result = scholarship("invalid")

    assert result["missing_count"] == 1


def test_invalid_boolean_value():

    result = farmer("yes")

    assert result["missing_count"] == 1


def test_scheme_rule_mismatch():

    rules = make_rule_set(
        "pm-vishwakarma",
        "age",
        "gte",
        18,
        "profile",
    )

    with pytest.raises(ValueError):

        evaluate_eligibility(
            "pm-kisan",
            {},
            {},
            rules,
        )
