
from decimal import Decimal, InvalidOperation


RULE_VERSION = "1.0"


# ==========================================
# OFFICIAL SOURCE REFERENCES
# ==========================================

SCHOLARSHIP_SOURCE = (
    "https://www.education.gov.in/sites/"
    "upload_files/mhrd/files/upload_document/"
    "PM_USP_CSSS_guidelines_updated.pdf"
)

KISAN_SOURCE = "https://pmkisan.gov.in/"

VISHWAKARMA_SOURCE = "https://pmvishwakarma.gov.in/"


# ==========================================
# ELIGIBILITY RULE REGISTRY
# ==========================================

RULES = {

    "pm-usp-csss": [
        {
            "field": "family_income",
            "operator": "lte",
            "value": 450000,
            "description": (
                "Gross annual parental or family "
                "income must not exceed Rs. 4,50,000."
            ),
            "source": SCHOLARSHIP_SOURCE,
            "input": "answers",
        }
    ],

    "pm-kisan": [
        {
            "field": "landholding_farmer_family",
            "operator": "eq",
            "value": True,
            "description": (
                "Applicant must belong to a "
                "landholding farmer family."
            ),
            "source": KISAN_SOURCE,
            "input": "answers",
        }
    ],

    "pm-vishwakarma": [
        {
            "field": "age",
            "operator": "gte",
            "value": 18,
            "description": (
                "Applicant must be at least "
                "18 years old."
            ),
            "source": VISHWAKARMA_SOURCE,
            "input": "profile",
        }
    ],
}


# ==========================================
# REMAINING UNCHECKED REQUIREMENTS
# ==========================================

MANUAL_CHECKS = {

    "pm-usp-csss": [
        "Class XII board percentile",
        "Regular degree course",
        "Recognized educational institution",
        "Other scholarship or fee reimbursement",
        "Fresh or renewal application conditions",
    ],

    "pm-kisan": [
        "Official land ownership records",
        "Government exclusion criteria",
        "Family beneficiary restrictions",
        "Official registration requirements",
    ],

    "pm-vishwakarma": [
        "Eligible traditional trade",
        "Citizenship requirements",
        "Family eligibility restrictions",
        "Previous government credit scheme benefits",
        "Government employment restrictions",
    ],
}


# ==========================================
# SINGLE RULE EVALUATION
# ==========================================

def evaluate_rule(rule, value):

    if value is None or value == "":
        return "missing"

    operator = rule["operator"]
    expected = rule["value"]

    if operator == "eq":

        if isinstance(expected, bool):
            if not isinstance(value, bool):
                return "missing"

        return "passed" if value == expected else "failed"

    try:

        actual_number = Decimal(str(value))
        expected_number = Decimal(str(expected))

        if not actual_number.is_finite():
            return "missing"

        if actual_number < 0:
            return "missing"

    except (InvalidOperation, ValueError, TypeError):
        return "missing"

    if operator == "gte":

        return (
            "passed"
            if actual_number >= expected_number
            else "failed"
        )

    if operator == "lte":

        return (
            "passed"
            if actual_number <= expected_number
            else "failed"
        )

    return "missing"


# ==========================================
# COMPLETE ELIGIBILITY EVALUATION
# ==========================================

def evaluate_eligibility(
    scheme_id: str,
    profile: dict,
    answers: dict | None = None,
):

    answers = answers or {}
    profile = profile or {}

    rules = RULES.get(scheme_id, [])

    passed = []
    failed = []
    missing = []

    for rule in rules:

        input_data = (
            profile
            if rule["input"] == "profile"
            else answers
        )

        value = input_data.get(rule["field"])

        status = evaluate_rule(rule, value)

        result = {
            "field": rule["field"],
            "description": rule["description"],
            "source": rule["source"],
            "status": status,
        }

        if status == "passed":
            passed.append(result)

        elif status == "failed":
            failed.append(result)

        else:
            missing.append(result)

    total = len(rules)

    # Initial rule sets are intentionally incomplete.

    if failed:
        status = "criteria_not_met"

    elif missing or not rules:
        status = "more_information_required"

    else:
        status = "criteria_matched"

    return {

        "scheme_id": scheme_id,

        "rule_version": RULE_VERSION,

        "status": status,

        "rules_complete": False,

        "total_rules": total,

        "passed_count": len(passed),

        "failed_count": len(failed),

        "missing_count": len(missing),

        "passed_rules": passed,

        "failed_rules": failed,

        "missing_rules": missing,

        "manual_checks": MANUAL_CHECKS.get(
            scheme_id,
            ["Complete official eligibility review"]
        ),

        "disclaimer": (
            "This is a preliminary eligibility "
            "screening based on incomplete rules "
            "and self-reported information. "
            "Final eligibility and approval must "
            "be confirmed by the government authority."
        ),
    }
