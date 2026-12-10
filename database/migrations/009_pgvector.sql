
BEGIN;

-- ==========================================
-- ENABLE PGVECTOR EXTENSION
-- ==========================================

CREATE EXTENSION IF NOT EXISTS vector
WITH SCHEMA extensions;


-- ==========================================
-- SCHEME EMBEDDINGS TABLE
-- ==========================================

CREATE TABLE IF NOT EXISTS public.scheme_embeddings (

    scheme_id TEXT NOT NULL
        REFERENCES public.government_schemes(id)
        ON DELETE CASCADE,

    model_version TEXT NOT NULL,

    embedding extensions.vector(384) NOT NULL,

    source_snapshot JSONB NOT NULL,

    updated_at TIMESTAMPTZ NOT NULL
        DEFAULT NOW(),

    PRIMARY KEY (
        scheme_id,
        model_version
    )

);


-- ==========================================
-- DATABASE SECURITY
-- ==========================================

ALTER TABLE public.scheme_embeddings
ENABLE ROW LEVEL SECURITY;


REVOKE ALL
ON public.scheme_embeddings
FROM PUBLIC, anon, authenticated;


GRANT SELECT, INSERT, UPDATE, DELETE
ON public.scheme_embeddings
TO service_role;


-- ==========================================
-- VECTOR SIMILARITY SEARCH FUNCTION
-- ==========================================

CREATE OR REPLACE FUNCTION public.match_government_schemes(

    p_query_embedding TEXT,

    p_model_version TEXT,

    p_state TEXT DEFAULT NULL,

    p_limit INTEGER DEFAULT 10

)

RETURNS TABLE (

    scheme JSONB,

    semantic_similarity DOUBLE PRECISION

)

LANGUAGE sql

STABLE

SECURITY INVOKER

SET search_path = pg_catalog, extensions

AS $$

    WITH ranked AS (

        SELECT

            e.source_snapshot ||

            jsonb_build_object(

                'id', s.id,

                'official_url', s.official_url,

                'application_url', s.application_url,

                'is_active', s.is_active,

                'is_verified', s.is_verified,

                'last_verified_at', s.last_verified_at

            ) AS scheme_data,

            e.embedding OPERATOR(extensions.<=>)
                p_query_embedding::extensions.vector(384)
                AS distance

        FROM public.scheme_embeddings e

        INNER JOIN public.government_schemes s
            ON s.id = e.scheme_id

        WHERE

            e.model_version = p_model_version

            AND s.is_active = TRUE

            AND s.is_verified = TRUE

            AND (

                s.scope = 'central'

                OR (

                    s.scope = 'state'

                    AND (

                        p_state IS NULL

                        OR LOWER(TRIM(s.state)) =
                           LOWER(TRIM(p_state))

                    )

                )

            )

            AND e.source_snapshot = jsonb_build_object(

                'name', s.name,

                'category', s.category,

                'description', s.description,

                'benefits', s.benefits,

                'ministry', s.ministry,

                'department', s.department,

                'scope', s.scope,

                'state', s.state

            )

    )

    SELECT

        scheme_data,

        (1.0 - distance)::DOUBLE PRECISION

    FROM ranked

    WHERE distance < 1.0

    ORDER BY

        distance ASC,

        scheme_data->>'id' ASC

    LIMIT LEAST(
        GREATEST(COALESCE(p_limit, 10), 1),
        50
    );

$$;


-- ==========================================
-- RESTRICT RPC EXECUTION
-- ==========================================

REVOKE ALL
ON FUNCTION public.match_government_schemes(
    TEXT, TEXT, TEXT, INTEGER
)
FROM PUBLIC, anon, authenticated;


GRANT EXECUTE
ON FUNCTION public.match_government_schemes(
    TEXT, TEXT, TEXT, INTEGER
)
TO service_role;


-- ==========================================
-- REFRESH POSTGREST SCHEMA CACHE
-- ==========================================

NOTIFY pgrst, 'reload schema';

COMMIT;
