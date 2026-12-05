
-- ==================================================
-- SMART YOJANA
-- Track: Glass Wall - GovTech
-- Problem Statement: GT04
-- Database: Supabase PostgreSQL
-- Authentication: Clerk
-- Schema Version: 2.0
-- ==================================================

BEGIN;

-- ==================================================
-- 1. CITIZEN PROFILES
-- ==================================================

CREATE TABLE IF NOT EXISTS public.citizen_profiles (
    clerk_user_id TEXT PRIMARY KEY,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

-- Expand the existing profile table

ALTER TABLE public.citizen_profiles
    ADD COLUMN IF NOT EXISTS full_name TEXT,
    ADD COLUMN IF NOT EXISTS age INTEGER
        CHECK (age BETWEEN 0 AND 120),
    ADD COLUMN IF NOT EXISTS gender TEXT,
    ADD COLUMN IF NOT EXISTS state TEXT,
    ADD COLUMN IF NOT EXISTS district TEXT,
    ADD COLUMN IF NOT EXISTS occupation TEXT,
    ADD COLUMN IF NOT EXISTS education TEXT,
    ADD COLUMN IF NOT EXISTS annual_income NUMERIC(14,2)
        CHECK (annual_income >= 0),
    ADD COLUMN IF NOT EXISTS social_category TEXT,
    ADD COLUMN IF NOT EXISTS disability_status BOOLEAN,
    ADD COLUMN IF NOT EXISTS preferred_language TEXT
        DEFAULT 'en';


-- ==================================================
-- 2. GOVERNMENT SCHEMES
-- ==================================================

CREATE TABLE IF NOT EXISTS public.government_schemes (
    id TEXT PRIMARY KEY,

    name TEXT NOT NULL,
    description TEXT NOT NULL,
    category TEXT NOT NULL,

    ministry TEXT,
    department TEXT,

    scope TEXT NOT NULL
        CHECK (scope IN ('central', 'state')),

    state TEXT,

    benefits TEXT,
    official_url TEXT NOT NULL,
    application_url TEXT,

    application_deadline DATE,

    is_active BOOLEAN NOT NULL DEFAULT TRUE,
    is_verified BOOLEAN NOT NULL DEFAULT FALSE,

    last_verified_at TIMESTAMPTZ,

    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),

    CHECK (scope <> 'state' OR state IS NOT NULL)
);


-- ==================================================
-- 3. ELIGIBILITY RULES
-- ==================================================

CREATE TABLE IF NOT EXISTS public.eligibility_rules (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),

    scheme_id TEXT NOT NULL
        REFERENCES public.government_schemes(id)
        ON DELETE CASCADE,

    field_name TEXT NOT NULL,

    operator TEXT NOT NULL
        CHECK (
            operator IN (
                'eq', 'neq', 'gt', 'gte',
                'lt', 'lte', 'in', 'between'
            )
        ),

    rule_value JSONB NOT NULL,

    description TEXT NOT NULL,
    source_url TEXT,

    is_mandatory BOOLEAN NOT NULL DEFAULT TRUE,

    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);


-- ==================================================
-- 4. REQUIRED DOCUMENTS
-- ==================================================

CREATE TABLE IF NOT EXISTS public.required_documents (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),

    scheme_id TEXT NOT NULL
        REFERENCES public.government_schemes(id)
        ON DELETE CASCADE,

    document_name TEXT NOT NULL,
    description TEXT,

    is_required BOOLEAN NOT NULL DEFAULT TRUE,

    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),

    UNIQUE (scheme_id, document_name)
);


-- ==================================================
-- 5. APPLICATION STEPS
-- ==================================================

CREATE TABLE IF NOT EXISTS public.application_steps (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),

    scheme_id TEXT NOT NULL
        REFERENCES public.government_schemes(id)
        ON DELETE CASCADE,

    step_number INTEGER NOT NULL
        CHECK (step_number > 0),

    title TEXT NOT NULL,
    description TEXT NOT NULL,

    action_url TEXT,

    UNIQUE (scheme_id, step_number)
);


-- ==================================================
-- 6. SAVED SCHEMES
-- ==================================================

CREATE TABLE IF NOT EXISTS public.saved_schemes (
    clerk_user_id TEXT NOT NULL
        REFERENCES public.citizen_profiles(clerk_user_id)
        ON DELETE CASCADE,

    scheme_id TEXT NOT NULL
        REFERENCES public.government_schemes(id)
        ON DELETE CASCADE,

    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),

    PRIMARY KEY (clerk_user_id, scheme_id)
);


-- ==================================================
-- 7. DOCUMENT CHECKLIST PROGRESS
-- ==================================================

CREATE TABLE IF NOT EXISTS public.document_progress (
    clerk_user_id TEXT NOT NULL
        REFERENCES public.citizen_profiles(clerk_user_id)
        ON DELETE CASCADE,

    document_id UUID NOT NULL
        REFERENCES public.required_documents(id)
        ON DELETE CASCADE,

    completed BOOLEAN NOT NULL DEFAULT FALSE,

    updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),

    PRIMARY KEY (clerk_user_id, document_id)
);


-- ==================================================
-- 8. GOVERNMENT SCHEME SOURCES
-- ==================================================

CREATE TABLE IF NOT EXISTS public.scheme_sources (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),

    scheme_id TEXT NOT NULL
        REFERENCES public.government_schemes(id)
        ON DELETE CASCADE,

    source_name TEXT NOT NULL,
    source_url TEXT NOT NULL,

    retrieved_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),

    verified_at TIMESTAMPTZ,

    UNIQUE (scheme_id, source_url)
);


-- ==================================================
-- 9. DATABASE INDEXES
-- ==================================================

CREATE INDEX IF NOT EXISTS idx_schemes_category
ON public.government_schemes(category);

CREATE INDEX IF NOT EXISTS idx_schemes_state
ON public.government_schemes(state);

CREATE INDEX IF NOT EXISTS idx_schemes_scope
ON public.government_schemes(scope);

CREATE INDEX IF NOT EXISTS idx_eligibility_scheme
ON public.eligibility_rules(scheme_id);

CREATE INDEX IF NOT EXISTS idx_saved_scheme
ON public.saved_schemes(scheme_id);

CREATE INDEX IF NOT EXISTS idx_progress_document
ON public.document_progress(document_id);


-- ==================================================
-- 10. AUTOMATIC UPDATED_AT TIMESTAMPS
-- ==================================================

CREATE OR REPLACE FUNCTION public.set_updated_at()
RETURNS TRIGGER
LANGUAGE plpgsql
SET search_path = ''
AS $$
BEGIN
    NEW.updated_at = NOW();
    RETURN NEW;
END;
$$;

DROP TRIGGER IF EXISTS profiles_updated_at
ON public.citizen_profiles;

CREATE TRIGGER profiles_updated_at
BEFORE UPDATE ON public.citizen_profiles
FOR EACH ROW
EXECUTE FUNCTION public.set_updated_at();

DROP TRIGGER IF EXISTS schemes_updated_at
ON public.government_schemes;

CREATE TRIGGER schemes_updated_at
BEFORE UPDATE ON public.government_schemes
FOR EACH ROW
EXECUTE FUNCTION public.set_updated_at();

DROP TRIGGER IF EXISTS progress_updated_at
ON public.document_progress;

CREATE TRIGGER progress_updated_at
BEFORE UPDATE ON public.document_progress
FOR EACH ROW
EXECUTE FUNCTION public.set_updated_at();


-- ==================================================
-- 11. ROW-LEVEL SECURITY
-- ==================================================

ALTER TABLE public.citizen_profiles
ENABLE ROW LEVEL SECURITY;

ALTER TABLE public.government_schemes
ENABLE ROW LEVEL SECURITY;

ALTER TABLE public.eligibility_rules
ENABLE ROW LEVEL SECURITY;

ALTER TABLE public.required_documents
ENABLE ROW LEVEL SECURITY;

ALTER TABLE public.application_steps
ENABLE ROW LEVEL SECURITY;

ALTER TABLE public.saved_schemes
ENABLE ROW LEVEL SECURITY;

ALTER TABLE public.document_progress
ENABLE ROW LEVEL SECURITY;

ALTER TABLE public.scheme_sources
ENABLE ROW LEVEL SECURITY;


-- ==================================================
-- 12. RESTRICT DIRECT CLIENT ACCESS
-- ==================================================

REVOKE ALL ON TABLE
    public.citizen_profiles,
    public.government_schemes,
    public.eligibility_rules,
    public.required_documents,
    public.application_steps,
    public.saved_schemes,
    public.document_progress,
    public.scheme_sources
FROM PUBLIC, anon, authenticated;


-- ==================================================
-- 13. FASTAPI BACKEND PERMISSIONS
-- ==================================================

GRANT SELECT, INSERT, UPDATE, DELETE ON TABLE
    public.citizen_profiles,
    public.government_schemes,
    public.eligibility_rules,
    public.required_documents,
    public.application_steps,
    public.saved_schemes,
    public.document_progress,
    public.scheme_sources
TO service_role;


-- ==================================================
-- 14. DATABASE DOCUMENTATION
-- ==================================================

COMMENT ON TABLE public.citizen_profiles IS
'Citizen profiles linked to Clerk authenticated users';

COMMENT ON TABLE public.government_schemes IS
'Government schemes with official source verification';

COMMENT ON TABLE public.eligibility_rules IS
'Structured rules for the scheme eligibility engine';

COMMENT ON TABLE public.saved_schemes IS
'Personalized citizen scheme bookmarks';

COMMENT ON TABLE public.document_progress IS
'Document checklist completion without document uploads';

COMMIT;
