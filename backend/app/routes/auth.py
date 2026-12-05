
from fastapi import APIRouter, Depends

from app.services.clerk_auth import get_current_user


router = APIRouter(
    prefix="/api/auth",
    tags=["Authentication"],
)


@router.get("/me")
def get_authenticated_user(
    current_user: dict = Depends(get_current_user)
):
    return {
        "success": True,
        "message": "Authentication successful",
        "user": current_user,
    }
