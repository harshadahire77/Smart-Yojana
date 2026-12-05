
import argparse
import json

from pathlib import Path

from app.database import get_supabase
from app.ingestion.normalizer import normalize_scheme


PROJECT_ROOT = Path(__file__).resolve().parents[3]

DATASET_PATH = (
    PROJECT_ROOT
    / "datasets"
    / "processed"
    / "schemes.json"
)


def load_dataset():

    if not DATASET_PATH.exists():
        raise FileNotFoundError(
            f"Dataset not found: {DATASET_PATH}"
        )

    with DATASET_PATH.open(
        "r", encoding="utf-8"
    ) as file:

        raw_data = json.load(file)

    if not isinstance(raw_data, list):
        raise ValueError(
            "Dataset must be a JSON array"
        )

    records = [
        normalize_scheme(item)
        for item in raw_data
    ]

    ids = [record["id"] for record in records]

    if len(ids) != len(set(ids)):
        raise ValueError(
            "Duplicate scheme IDs in dataset"
        )

    return records


def import_schemes(apply=False):

    records = load_dataset()

    print("=" * 50)
    print("SMART YOJANA DATA INGESTION")
    print("=" * 50)

    print(f"Validated records: {len(records)}")

    if not apply:

        for record in records:
            print("[VALID]", record["name"])

        print("Validation completed.")
        print("No database changes made.")

        return

    supabase = get_supabase()

    # Verify that source IDs exist.

    result = (
        supabase
        .table("data_sources")
        .select("id")
        .execute()
    )

    registered_sources = {
        row["id"] for row in result.data
    }

    for record in records:

        for source in record["sources"]:

            if (
                source["data_source_id"]
                not in registered_sources
            ):
                raise ValueError(
                    "Unregistered source: "
                    + source["data_source_id"]
                )

    completed = 0

    for record in records:

        scheme = record.copy()

        sources = scheme.pop("sources")

        # Insert new schemes without overwriting
        # previously reviewed records.

        (
            supabase
            .table("government_schemes")
            .upsert(
                scheme,
                on_conflict="id",
                ignore_duplicates=True,
            )
            .execute()
        )

        # Store source references.

        for source in sources:

            source_data = {
                "scheme_id": scheme["id"],
                "source_name": source["source_name"],
                "source_url": source["source_url"],
                "data_source_id": source[
                    "data_source_id"
                ],
            }

            (
                supabase
                .table("scheme_sources")
                .upsert(
                    source_data,
                    on_conflict="scheme_id,source_url",
                    ignore_duplicates=True,
                )
                .execute()
            )

        completed += 1

        print(
            f"[OK] {scheme['name']}"
        )

    print("=" * 50)
    print(f"Records processed: {completed}")
    print("Import completed successfully.")
    print("=" * 50)


if __name__ == "__main__":

    parser = argparse.ArgumentParser()

    parser.add_argument(
        "--apply",
        action="store_true",
        help="Write validated records to Supabase",
    )

    args = parser.parse_args()

    import_schemes(apply=args.apply)
