
BEGIN;

-- Enable Row Level Security

ALTER TABLE public.required_documents
ENABLE ROW LEVEL SECURITY;

ALTER TABLE public.document_progress
ENABLE ROW LEVEL SECURITY;


-- Restrict direct database access

REVOKE ALL ON public.required_documents
FROM PUBLIC, anon, authenticated;

REVOKE ALL ON public.document_progress
FROM PUBLIC, anon, authenticated;


-- Allow secure backend access

GRANT SELECT, INSERT, UPDATE, DELETE
ON public.required_documents
TO service_role;

GRANT SELECT, INSERT, UPDATE, DELETE
ON public.document_progress
TO service_role;


NOTIFY pgrst, 'reload schema';

COMMIT;
