
from app.database import get_supabase


TABLES = [
    "citizen_profiles",
    "government_schemes",
    "eligibility_rules",
    "required_documents",
    "application_steps",
    "saved_schemes",
    "document_progress",
    "scheme_sources",
]


def test_database_tables():
    supabase = get_supabase()

    for table in TABLES:
        response = (
            supabase
            .table(table)
            .select("*")
            .limit(1)
            .execute()
        )

        assert isinstance(response.data, list)

        print(f"[PASS] {table}")
