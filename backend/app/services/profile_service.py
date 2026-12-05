
from app.database import get_supabase
from app.schemas.profile import ProfileUpdate


TABLE = "citizen_profiles"


# Fields required for profile completion

REQUIRED_FIELDS = [
    "age",
    "state",
    "occupation",
    "education",
    "annual_income",
]


def get_profile(user_id: str):

    response = (
        get_supabase()
        .table(TABLE)
        .select("*")
        .eq("clerk_user_id", user_id)
        .limit(1)
        .execute()
    )

    return response.data[0] if response.data else None


def update_profile(
    user_id: str,
    profile: ProfileUpdate,
):

    data = profile.model_dump(mode="json")

    # Identity must come from the verified JWT
    data["clerk_user_id"] = user_id

    response = (
        get_supabase()
        .table(TABLE)
        .upsert(
            data,
            on_conflict="clerk_user_id",
        )
        .execute()
    )

    if not response.data:
        raise RuntimeError("Profile could not be saved")

    return response.data[0]


def delete_profile(user_id: str):

    (
        get_supabase()
        .table(TABLE)
        .delete()
        .eq("clerk_user_id", user_id)
        .execute()
    )


def calculate_completion(profile):

    profile = profile or {}

    completed_fields = []
    missing_fields = []

    for field in REQUIRED_FIELDS:

        value = profile.get(field)

        if value is None or (
            isinstance(value, str)
            and not value.strip()
        ):
            missing_fields.append(field)
        else:
            completed_fields.append(field)

    total = len(REQUIRED_FIELDS)

    percentage = round(
        len(completed_fields) / total * 100
    )

    return {
        "percentage": percentage,
        "completed_fields": len(completed_fields),
        "total_fields": total,
        "missing_fields": missing_fields,
        "is_complete": percentage == 100,
    }
