
import logging

from fastapi import (
    APIRouter,
    Depends,
    HTTPException,
)

from postgrest.exceptions import APIError
from httpx import HTTPError

from app.services.clerk_auth import get_current_user

from app.services.profile_service import get_profile

from app.services.scheme_service import (
    public_scheme_query,
)

from app.services.saved_scheme_service import (
    get_saved_schemes,
    save_scheme,
    remove_saved_scheme,
)


logger = logging.getLogger(__name__)


router = APIRouter(
    prefix="/api/saved-schemes",
    tags=["Saved Schemes"],
)


def service_error(exc):

    logger.error(
        "Saved scheme service failed: %s",
        type(exc).__name__,
    )

    return HTTPException(
        status_code=503,
        detail="Saved schemes service unavailable",
    )


# ==========================================
# GET USER'S SAVED SCHEMES
# ==========================================

@router.get("")
def list_saved_schemes(

    current_user: dict = Depends(
        get_current_user
    ),

):

    try:

        result = get_saved_schemes(
            current_user["user_id"]
        )

        return {
            "success": True,
            **result,
        }

    except (
        APIError,
        HTTPError,
        RuntimeError,
    ) as exc:

        raise service_error(exc) from exc


# ==========================================
# SAVE SCHEME
# ==========================================

@router.put("/{scheme_id}")
def add_saved_scheme(

    scheme_id: str,

    current_user: dict = Depends(
        get_current_user
    ),

):

    try:

        user_id = current_user["user_id"]

        # Only published schemes may be saved.

        response = (
            public_scheme_query("id")
            .eq("id", scheme_id)
            .limit(1)
            .execute()
        )

        if not response.data:

            raise HTTPException(
                status_code=404,
                detail="Government scheme not found",
            )

        # Ensure the citizen profile exists.

        profile = get_profile(user_id)

        if profile is None:

            raise HTTPException(
                status_code=409,
                detail="Please create your citizen profile first",
            )

        result = save_scheme(
            user_id,
            scheme_id,
        )

        return {
            "success": True,
            "message": "Scheme saved successfully",
            **result,
        }

    except (
        APIError,
        HTTPError,
        RuntimeError,
    ) as exc:

        raise service_error(exc) from exc


# ==========================================
# REMOVE SAVED SCHEME
# ==========================================

@router.delete("/{scheme_id}")
def delete_saved_scheme(

    scheme_id: str,

    current_user: dict = Depends(
        get_current_user
    ),

):

    try:

        result = remove_saved_scheme(
            current_user["user_id"],
            scheme_id,
        )

        return {
            "success": True,
            "message": "Scheme removed successfully",
            **result,
        }

    except (
        APIError,
        HTTPError,
        RuntimeError,
    ) as exc:

        raise service_error(exc) from exc
