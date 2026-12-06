
BEGIN;

ALTER TABLE public.saved_schemes
ENABLE ROW LEVEL SECURITY;

REVOKE ALL ON public.saved_schemes
FROM PUBLIC, anon, authenticated;

GRANT SELECT, INSERT, UPDATE, DELETE
ON public.saved_schemes
TO service_role;

COMMIT;
