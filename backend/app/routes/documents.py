
import logging

from uuid import UUID

from fastapi import (
    APIRouter,
    Depends,
    HTTPException,
)

from postgrest.exceptions import APIError
from httpx import HTTPError

from app.schemas.document import DocumentUpdate

from app.services.clerk_auth import (
    get_current_user,
)

from app.services.profile_service import (
    get_profile,
)

from app.services.scheme_service import (
    public_scheme_query,
)

from app.services.document_service import (
    get_document_checklist,
    update_document_progress,
    reset_document_progress,
)


logger = logging.getLogger(__name__)


router = APIRouter(
    prefix="/api/documents",
    tags=["Document Checklist"],
)


def service_error(exc):

    logger.error(
        "Document service failed: %s",
        type(exc).__name__,
    )

    return HTTPException(
        status_code=503,
        detail="Document checklist service unavailable",
    )


# ==========================================
# VERIFY PUBLISHED SCHEME
# ==========================================

def require_scheme(scheme_id):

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
            detail="Government scheme not found",
        )

    return response.data[0]


# ==========================================
# GET DOCUMENT CHECKLIST
# ==========================================

@router.get("/{scheme_id}")
def list_documents(

    scheme_id: str,

    current_user: dict = Depends(
        get_current_user
    ),

):

    try:

        scheme = require_scheme(scheme_id)

        result = get_document_checklist(
            current_user["user_id"],
            scheme_id,
        )

        return {
            "success": True,
            "scheme_name": scheme["name"],
            "official_url": scheme["official_url"],
            **result,
        }

    except (
        APIError,
        HTTPError,
        RuntimeError,
    ) as exc:

        raise service_error(exc) from exc


# ==========================================
# GET DOCUMENT READINESS
# ==========================================

@router.get("/{scheme_id}/progress")
def document_readiness(

    scheme_id: str,

    current_user: dict = Depends(
        get_current_user
    ),

):

    try:

        require_scheme(scheme_id)

        result = get_document_checklist(
            current_user["user_id"],
            scheme_id,
        )

        return {
            "success": True,
            "scheme_id": scheme_id,
            **result["progress"],
        }

    except (
        APIError,
        HTTPError,
        RuntimeError,
    ) as exc:

        raise service_error(exc) from exc


# ==========================================
# RESET DOCUMENT CHECKLIST
# ==========================================

@router.delete("/{scheme_id}/progress")
def reset_checklist(

    scheme_id: str,

    current_user: dict = Depends(
        get_current_user
    ),

):

    try:

        require_scheme(scheme_id)

        result = reset_document_progress(
            current_user["user_id"],
            scheme_id,
        )

        return {
            "success": True,
            "message": "Checklist reset successfully",
            **result,
        }

    except (
        APIError,
        HTTPError,
        RuntimeError,
    ) as exc:

        raise service_error(exc) from exc


# ==========================================
# UPDATE DOCUMENT STATUS
# ==========================================

@router.put("/{scheme_id}/{document_id}")
def mark_document(

    scheme_id: str,

    document_id: UUID,

    payload: DocumentUpdate,

    current_user: dict = Depends(
        get_current_user
    ),

):

    try:

        require_scheme(scheme_id)

        user_id = current_user["user_id"]

        if get_profile(user_id) is None:

            raise HTTPException(
                status_code=409,
                detail="Please create your citizen profile first",
            )

        result = update_document_progress(

            user_id=user_id,

            scheme_id=scheme_id,

            document_id=str(document_id),

            completed=payload.completed,

        )

        if result is None:

            raise HTTPException(
                status_code=404,
                detail="Document not found in this scheme",
            )

        return {
            "success": True,

            "message": (
                "Document status updated"
            ),

            **result,
        }

    except (
        APIError,
        HTTPError,
        RuntimeError,
    ) as exc:

        raise service_error(exc) from exc
