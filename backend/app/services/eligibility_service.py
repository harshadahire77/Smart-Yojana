
from decimal import Decimal, InvalidOperation
from typing import Literal

from pydantic import (
    BaseModel,
    ConfigDict,
    Field,
    HttpUrl,
    StrictBool,
    StrictInt,
    model_validator,
)

from app.database import get_supabase


# ==========================================
# RULE VALIDATION
# ==========================================

class ScreeningRule(BaseModel):

    model_config = ConfigDict(extra="forbid")

    field: Literal[
        "age",
        "family_income",
        "landholding_farmer_family",
    ]

    operator: Literal[
        "eq",
        "gte",
        "lte",
        "gt",
        "lt",
        "neq",
    ]

    value: StrictBool | StrictInt

    input: Literal["profile", "answers"]

    description: str = Field(min_length=1)

    @model_validator(mode="after")
    def validate_rule(self):

        expected_input = (
            "profile"
            if self.field == "age"
            else "answers"
        )

        if self.input != expected_input:
            raise ValueError("Invalid input source")

        if self.field == "landholding_farmer_family":

            if not isinstance(self.value, bool):
                raise ValueError("Boolean value required")

            if self.operator not in ("eq", "neq"):
                raise ValueError("Invalid Boolean operator")

        else:

            if isinstance(self.value, bool):
                raise ValueError("Numeric value required")

            if self.value < 0:
                raise ValueError("Invalid numeric threshold")

        return self


class ScreeningRuleSet(BaseModel):

    scheme_id: str

    rule_version: str

    rules: list[ScreeningRule]

    manual_checks: list[str]

    source_url: HttpUrl


# ==========================================
# FETCH RULES FROM SUPABASE
# ==========================================

def get_rule_set(scheme_id: str):

    response = (
        get_supabase()
        .table("eligibility_screening_rules")
        .select(
            "scheme_id,rule_version,rules,"
            "manual_checks,source_url"
        )
        .eq("scheme_id", scheme_id)
        .eq("is_enabled", True)
        .limit(1)
        .execute()
    )

    if not response.data:
        return None

    return ScreeningRuleSet.model_validate(
        response.data[0]
    )


# ==========================================
# EVALUATE INDIVIDUAL RULE
# ==========================================

def evaluate_rule(rule: ScreeningRule, value):

    if value is None or value == "":
        return "missing"

    operator = rule.operator
    expected = rule.value

    # Boolean comparisons

    if isinstance(expected, bool):

        if not isinstance(value, bool):
            return "missing"

        matched = (
            value == expected
            if operator == "eq"
            else value != expected
        )

        return "passed" if matched else "failed"

    # Numeric comparisons

    if isinstance(value, bool):
        return "missing"

    try:

        actual = Decimal(str(value))
        target = Decimal(str(expected))

        if not actual.is_finite() or actual < 0:
            return "missing"

        if rule.field == "age":

            if actual > 120:
                return "missing"

            if actual != actual.to_integral_value():
                return "missing"

    except (InvalidOperation, ValueError, TypeError):

        return "missing"

    comparisons = {
        "eq": actual == target,
        "neq": actual != target,
        "gte": actual >= target,
        "lte": actual <= target,
        "gt": actual > target,
        "lt": actual < target,
    }

    return (
        "passed"
        if comparisons[operator]
        else "failed"
    )


# ==========================================
# COMPLETE ELIGIBILITY EVALUATION
# ==========================================

def evaluate_eligibility(
    scheme_id: str,
    profile: dict,
    answers: dict | None = None,
    rule_set: ScreeningRuleSet | None = None,
):

    profile = profile or {}
    answers = answers or {}

    passed = []
    failed = []
    missing = []

    if rule_set and rule_set.scheme_id != scheme_id:
        raise ValueError("Scheme rule mismatch")

    rules = rule_set.rules if rule_set else []

    for rule in rules:

        input_data = (
            profile
            if rule.input == "profile"
            else answers
        )

        value = input_data.get(rule.field)

        status = evaluate_rule(rule, value)

        result = {
            "field": rule.field,
            "description": rule.description,
            "source": str(rule_set.source_url),
            "status": status,
        }

        if status == "passed":
            passed.append(result)

        elif status == "failed":
            failed.append(result)

        else:
            missing.append(result)

    # Determine preliminary screening result

    if failed:

        status = "criteria_not_met"

    elif missing or not rules:

        status = "more_information_required"

    else:

        status = "criteria_matched"

    return {

        "scheme_id": scheme_id,

        "rule_version": (
            rule_set.rule_version
            if rule_set
            else None
        ),

        "status": status,

        "rules_complete": False,

        "total_rules": len(rules),

        "passed_count": len(passed),

        "failed_count": len(failed),

        "missing_count": len(missing),

        "passed_rules": passed,

        "failed_rules": failed,

        "missing_rules": missing,

        "manual_checks": (
            rule_set.manual_checks
            if rule_set and rules
            else [
                "Complete official eligibility review"
            ]
        ),

        "disclaimer": (
            "This is a preliminary eligibility "
            "screening based on available rules "
            "and self-reported information. "
            "Final eligibility and approval must "
            "be confirmed by the government authority."
        ),
    }
