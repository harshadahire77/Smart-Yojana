
-- Smart Yojana: Store citizen scheme interests

ALTER TABLE public.citizen_profiles
ADD COLUMN IF NOT EXISTS interest TEXT;

NOTIFY pgrst, 'reload schema';
