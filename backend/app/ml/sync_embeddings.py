
import argparse
import json

from datetime import datetime, timezone

import numpy as np

from app.database import get_supabase

from app.ml.embeddings import (
    MODEL_NAME,
    MODEL_VERSION,
    EMBEDDING_DIMENSION,
    embed_passages,
)

from app.ml.semantic_search import (
    build_semantic_document,
)

from app.services.recommendation_service import (
    load_published_schemes,
)


# ==========================================
# CONFIGURATION
# ==========================================

SYNC_BATCH_SIZE = 16

SOURCE_FIELDS = (
    "name",
    "category",
    "description",
    "benefits",
    "ministry",
    "department",
    "scope",
    "state",
)


# ==========================================
# BUILD SOURCE SNAPSHOT
# ==========================================

def build_source_snapshot(scheme: dict):

    return {
        field: scheme.get(field)
        for field in SOURCE_FIELDS
    }


# ==========================================
# VALIDATE AND SERIALIZE EMBEDDING
# ==========================================

def vector_to_payload(vector):

    vector = np.asarray(
        vector,
        dtype=np.float32,
    )

    if vector.shape != (EMBEDDING_DIMENSION,):

        raise ValueError(
            "Invalid embedding dimension"
        )

    if not np.isfinite(vector).all():

        raise ValueError(
            "Embedding contains invalid values"
        )

    if np.linalg.norm(vector) == 0:

        raise ValueError(
            "Embedding cannot be a zero vector"
        )

    return json.dumps(
        vector.tolist(),
        allow_nan=False,
        separators=(",", ":"),
    )


# ==========================================
# SYNCHRONIZE GOVERNMENT SCHEME EMBEDDINGS
# ==========================================

def sync_embeddings(apply=False):

    print("=" * 60)

    print("SMART YOJANA - EMBEDDING SYNCHRONIZATION")

    print("=" * 60)

    print(f"Model: {MODEL_NAME}")

    print(f"Model version: {MODEL_VERSION}")

    print(f"Dimensions: {EMBEDDING_DIMENSION}")

    # Load published schemes only.

    schemes = load_published_schemes()

    schemes = [
        scheme
        for scheme in schemes
        if scheme.get("is_active") is True
        and scheme.get("is_verified") is True
    ]

    print(f"Published schemes: {len(schemes)}")

    if not schemes:

        print("No published schemes found.")

        return 0

    # ======================================
    # DRY RUN
    # ======================================

    if not apply:

        print("\nDRY RUN - No database changes")

        for scheme in schemes:

            print(
                f"- {scheme['id']} | "
                f"{scheme['name']}"
            )

        print(
            "\nUse --apply to generate "
            "and store embeddings."
        )

        return 0

    # ======================================
    # DATABASE CONNECTION
    # ======================================

    supabase = get_supabase()

    total_synced = 0

    # ======================================
    # PROCESS SCHEMES IN BATCHES
    # ======================================

    for offset in range(
        0,
        len(schemes),
        SYNC_BATCH_SIZE,
    ):

        batch = schemes[
            offset:offset + SYNC_BATCH_SIZE
        ]

        documents = [
            build_semantic_document(scheme)
            for scheme in batch
        ]

        if any(
            not document.strip()
            for document in documents
        ):

            raise ValueError(
                "Empty scheme document detected"
            )

        print(
            f"\nGenerating embeddings for "
            f"{len(batch)} schemes..."
        )

        vectors = embed_passages(
            documents
        )

        records = []

        # ==================================
        # PREPARE DATABASE RECORDS
        # ==================================

        for scheme, vector in zip(
            batch,
            vectors,
            strict=True,
        ):

            records.append({

                "scheme_id": scheme["id"],

                "model_version": MODEL_VERSION,

                "embedding": vector_to_payload(
                    vector
                ),

                "source_snapshot": (
                    build_source_snapshot(
                        scheme
                    )
                ),

                "updated_at": datetime.now(
                    timezone.utc
                ).isoformat(),

            })

        # ==================================
        # UPSERT EMBEDDINGS INTO SUPABASE
        # ==================================

        supabase.table(
            "scheme_embeddings"
        ).upsert(

            records,

            on_conflict=(
                "scheme_id,model_version"
            ),

        ).execute()

        total_synced += len(records)

        print(
            f"Synced {total_synced}"
            f"/{len(schemes)} schemes"
        )

    # ======================================
    # FINAL SUMMARY
    # ======================================

    print("\n" + "=" * 60)

    print("EMBEDDING SYNCHRONIZATION COMPLETED")

    print("=" * 60)

    print(f"Model: {MODEL_VERSION}")

    print(f"Dimensions: {EMBEDDING_DIMENSION}")

    print(f"Total synced: {total_synced}")

    return total_synced


# ==========================================
# COMMAND LINE ENTRY POINT
# ==========================================

if __name__ == "__main__":

    parser = argparse.ArgumentParser(

        description=(
            "Generate and synchronize "
            "Smart Yojana government scheme "
            "embeddings"
        ),

    )

    parser.add_argument(

        "--apply",

        action="store_true",

        help=(
            "Generate embeddings and "
            "save them to Supabase"
        ),

    )

    args = parser.parse_args()

    sync_embeddings(
        apply=args.apply
    )
