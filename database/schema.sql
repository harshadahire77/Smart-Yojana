
-- ==================================================
-- PROJECT: SMART YOJANA
-- TRACK: Glass Wall - GovTech
-- PROBLEM STATEMENT: GT04
-- DATABASE: Supabase PostgreSQL
-- AUTHENTICATION: Clerk
-- SCHEMA VERSION: 1.0
-- ==================================================


-- ==================================================
-- 1. CITIZEN PROFILES TABLE
-- ==================================================

CREATE TABLE IF NOT EXISTS public.citizen_profiles (
    clerk_user_id TEXT PRIMARY KEY,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);


-- ==================================================
-- 2. ROW-LEVEL SECURITY (RLS)
-- ==================================================

ALTER TABLE public.citizen_profiles
ENABLE ROW LEVEL SECURITY;


-- ==================================================
-- 3. RESTRICT DIRECT CLIENT ACCESS
-- ==================================================

REVOKE ALL ON public.citizen_profiles
FROM PUBLIC, anon, authenticated;


-- ==================================================
-- 4. BACKEND DATABASE PERMISSIONS
-- ==================================================

GRANT SELECT, INSERT, UPDATE, DELETE
ON public.citizen_profiles
TO service_role;


-- ==================================================
-- 5. TABLE DOCUMENTATION
-- ==================================================

COMMENT ON TABLE public.citizen_profiles IS
'Stores citizen profiles associated with Clerk user IDs.';

COMMENT ON COLUMN public.citizen_profiles.clerk_user_id IS
'Unique citizen identifier provided by Clerk authentication.';
