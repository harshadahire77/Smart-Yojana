
from app.database import get_supabase


TABLE = "saved_schemes"


# ==========================================
# GET SAVED SCHEMES
# ==========================================

def get_saved_schemes(user_id: str):

    supabase = get_supabase()

    scheme_ids = []

    offset = 0
    batch_size = 100

    while True:

        response = (
            supabase
            .table(TABLE)
            .select("scheme_id")
            .eq("clerk_user_id", user_id)
            .order("scheme_id")
            .range(
                offset,
                offset + batch_size - 1
            )
            .execute()
        )

        rows = response.data or []

        scheme_ids.extend(
            row["scheme_id"]
            for row in rows
        )

        if len(rows) < batch_size:
            break

        offset += batch_size

    return {
        "saved_scheme_ids": scheme_ids,
        "total": len(scheme_ids),
    }


# ==========================================
# SAVE GOVERNMENT SCHEME
# ==========================================

def save_scheme(
    user_id: str,
    scheme_id: str,
):

    supabase = get_supabase()

    (
        supabase
        .table(TABLE)
        .upsert(
            {
                "clerk_user_id": user_id,
                "scheme_id": scheme_id,
            },
            on_conflict="clerk_user_id,scheme_id",
            ignore_duplicates=True,
        )
        .execute()
    )

    return {
        "scheme_id": scheme_id,
        "saved": True,
    }


# ==========================================
# REMOVE SAVED GOVERNMENT SCHEME
# ==========================================

def remove_saved_scheme(
    user_id: str,
    scheme_id: str,
):

    supabase = get_supabase()

    (
        supabase
        .table(TABLE)
        .delete()
        .eq("clerk_user_id", user_id)
        .eq("scheme_id", scheme_id)
        .execute()
    )

    return {
        "scheme_id": scheme_id,
        "saved": False,
    }
