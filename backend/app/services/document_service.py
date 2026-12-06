
from datetime import datetime, timezone

from app.database import get_supabase


# ==========================================
# GET REQUIRED DOCUMENTS
# ==========================================

def get_required_documents(scheme_id: str):

    supabase = get_supabase()

    documents = []
    offset = 0
    batch_size = 100

    while True:

        response = (
            supabase
            .table("required_documents")
            .select(
                "id,scheme_id,document_name,"
                "description,is_required"
            )
            .eq("scheme_id", scheme_id)
            .order("document_name")
            .order("id")
            .range(
                offset,
                offset + batch_size - 1
            )
            .execute()
        )

        rows = response.data or []

        documents.extend(rows)

        if len(rows) < batch_size:
            break

        offset += batch_size

    return documents


# ==========================================
# CALCULATE DOCUMENT READINESS
# ==========================================

def calculate_progress(documents):

    required = [
        document
        for document in documents
        if document["is_required"]
    ]

    total = len(required)

    completed = sum(
        1
        for document in required
        if document.get("completed") is True
    )

    percentage = (
        round(completed / total * 100)
        if total > 0
        else None
    )

    return {
        "total_documents": len(documents),

        "required_documents": total,

        "completed_documents": completed,

        "pending_documents": total - completed,

        "percentage": percentage,

        "checklist_available": bool(documents),

        "checklist_complete": (
            total > 0 and completed == total
        ),

        "requirements_complete": False,
    }


# ==========================================
# GET PERSONALIZED DOCUMENT CHECKLIST
# ==========================================

def get_document_checklist(
    user_id: str,
    scheme_id: str,
):

    supabase = get_supabase()

    documents = get_required_documents(
        scheme_id
    )

    document_ids = [
        document["id"]
        for document in documents
    ]

    completed_ids = set()

    for start in range(
        0, len(document_ids), 100
    ):

        batch = document_ids[start:start + 100]

        response = (
            supabase
            .table("document_progress")
            .select("document_id,completed")
            .eq("clerk_user_id", user_id)
            .in_("document_id", batch)
            .execute()
        )

        completed_ids.update(
            row["document_id"]
            for row in response.data or []
            if row["completed"] is True
        )

    checklist = [

        {
            **document,

            "completed": (
                document["id"] in completed_ids
            ),
        }

        for document in documents
    ]

    return {
        "scheme_id": scheme_id,

        "documents": checklist,

        "progress": calculate_progress(
            checklist
        ),

        "disclaimer": (
            "Document readiness is self-reported. "
            "This checklist may be incomplete. "
            "It does not establish eligibility "
            "or government approval."
        ),
    }


# ==========================================
# UPDATE DOCUMENT STATUS
# ==========================================

def update_document_progress(
    user_id: str,
    scheme_id: str,
    document_id: str,
    completed: bool,
):

    supabase = get_supabase()

    document = (
        supabase
        .table("required_documents")
        .select("id")
        .eq("scheme_id", scheme_id)
        .eq("id", document_id)
        .limit(1)
        .execute()
    )

    if not document.data:
        return None

    (
        supabase
        .table("document_progress")
        .upsert(
            {
                "clerk_user_id": user_id,

                "document_id": document_id,

                "completed": completed,

                "updated_at": datetime.now(
                    timezone.utc
                ).isoformat(),
            },

            on_conflict=(
                "clerk_user_id,document_id"
            ),
        )
        .execute()
    )

    return get_document_checklist(
        user_id,
        scheme_id,
    )


# ==========================================
# RESET CHECKLIST PROGRESS
# ==========================================

def reset_document_progress(
    user_id: str,
    scheme_id: str,
):

    supabase = get_supabase()

    documents = get_required_documents(
        scheme_id
    )

    document_ids = [
        document["id"]
        for document in documents
    ]

    for start in range(
        0, len(document_ids), 100
    ):

        batch = document_ids[start:start + 100]

        (
            supabase
            .table("document_progress")
            .delete()
            .eq("clerk_user_id", user_id)
            .in_("document_id", batch)
            .execute()
        )

    return get_document_checklist(
        user_id,
        scheme_id,
    )
