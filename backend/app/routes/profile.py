
import logging

from fastapi import APIRouter, Depends, HTTPException
from postgrest.exceptions import APIError
from httpx import HTTPError

from app.schemas.profile import ProfileUpdate
from app.services.clerk_auth import get_current_user
from app.services.profile_service import (
    get_profile,
    update_profile,
    delete_profile,
    calculate_completion,
)


logger = logging.getLogger(__name__)


router = APIRouter(
    prefix="/api/profile",
    tags=["Citizen Profile"],
)


def database_error(exc):

    logger.error(
        "Profile database operation failed: %s",
        type(exc).__name__,
    )

    return HTTPException(
        status_code=503,
        detail="Profile service temporarily unavailable",
    )


# Get citizen profile

@router.get("")
def read_profile(
    current_user: dict = Depends(get_current_user),
):

    try:
        profile = get_profile(current_user["user_id"])

        return {
            "success": True,
            "profile": profile,
            "completion": calculate_completion(profile),
        }

    except (APIError, HTTPError, RuntimeError) as exc:
        raise database_error(exc)


# Create or update citizen profile

@router.put("")
def save_profile(
    data: ProfileUpdate,
    current_user: dict = Depends(get_current_user),
):

    try:
        profile = update_profile(
            current_user["user_id"],
            data,
        )

        return {
            "success": True,
            "message": "Profile saved successfully",
            "profile": profile,
            "completion": calculate_completion(profile),
        }

    except (APIError, HTTPError, RuntimeError) as exc:
        raise database_error(exc)


# Calculate profile completion

@router.get("/completion")
def profile_completion(
    current_user: dict = Depends(get_current_user),
):

    try:
        profile = get_profile(current_user["user_id"])

        return {
            "success": True,
            **calculate_completion(profile),
        }

    except (APIError, HTTPError, RuntimeError) as exc:
        raise database_error(exc)


# Delete citizen profile

@router.delete("")
def remove_profile(
    current_user: dict = Depends(get_current_user),
):

    try:
        delete_profile(current_user["user_id"])

        return {
            "success": True,
            "message": "Profile deleted successfully",
        }

    except (APIError, HTTPError, RuntimeError) as exc:
        raise database_error(exc)
