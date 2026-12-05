
import logging

from decimal import Decimal
from typing import Optional

from fastapi import (
    APIRouter,
    Depends,
    HTTPException,
)

from pydantic import (
    BaseModel,
    ConfigDict,
    Field,
    StrictBool,
)

from postgrest.exceptions import APIError
from httpx import HTTPError

from app.services.clerk_auth import get_current_user

from app.services.profile_service import get_profile

from app.services.scheme_service import public_scheme_query

from app.services.eligibility_service import (
    get_rule_set,
    evaluate_eligibility,
)


logger = logging.getLogger(__name__)


router = APIRouter(
    prefix="/api/eligibility",
    tags=["Eligibility Checker"],
)


class EligibilityAnswers(BaseModel):

    model_config = ConfigDict(extra="forbid")

    family_income: Optional[Decimal] = Field(
        default=None,
        ge=0,
        max_digits=14,
        decimal_places=2,
    )

    landholding_farmer_family: Optional[
        StrictBool
    ] = None


# ==========================================
# DYNAMIC ELIGIBILITY CHECKER
# ==========================================

@router.post("/{scheme_id}")
def check_eligibility(

    scheme_id: str,

    answers: EligibilityAnswers,

    current_user: dict = Depends(
        get_current_user
    ),

):

    try:

        response = (
            public_scheme_query(
                "id,name,official_url"
            )
            .eq("id", scheme_id)
            .limit(1)
            .execute()
        )

        if not response.data:

            raise HTTPException(
                status_code=404,
                detail="Published scheme not found",
            )

        scheme = response.data[0]

        # Load authenticated citizen profile

        user_id = current_user["user_id"]

        profile = get_profile(user_id) or {}

        # Load dynamic database rules

        rule_set = get_rule_set(scheme_id)

        # Evaluate eligibility

        result = evaluate_eligibility(

            scheme_id=scheme_id,

            profile=profile,

            answers=answers.model_dump(),

            rule_set=rule_set,

        )

        return {

            "success": True,

            "scheme_name": scheme["name"],

            "official_url": scheme["official_url"],

            "eligibility": result,

        }

    except (
        APIError,
        HTTPError,
        RuntimeError,
        ValueError,
    ) as exc:

        logger.error(
            "Eligibility service failed: %s",
            type(exc).__name__,
        )

        raise HTTPException(
            status_code=503,
            detail="Eligibility service unavailable",
        ) from exc
