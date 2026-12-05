
BEGIN;

CREATE TABLE IF NOT EXISTS public.data_sources (

    id TEXT PRIMARY KEY,

    name TEXT NOT NULL,

    website_url TEXT NOT NULL UNIQUE,

    purpose TEXT NOT NULL,

    integration_type TEXT NOT NULL,

    is_enabled BOOLEAN NOT NULL DEFAULT TRUE,

    sync_status TEXT NOT NULL DEFAULT 'pending'
        CHECK (
            sync_status IN (
                'pending',
                'running',
                'success',
                'failed'
            )
        ),

    last_synced_at TIMESTAMPTZ,

    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),

    updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);


INSERT INTO public.data_sources (
    id,
    name,
    website_url,
    purpose,
    integration_type
)
VALUES

(
    'myscheme',
    'myScheme',
    'https://www.myscheme.gov.in/',
    'Central and state government schemes',
    'authorized_api'
),

(
    'nsp',
    'National Scholarship Portal',
    'https://scholarships.gov.in/',
    'Educational scholarships',
    'official_guidelines'
),

(
    'mahadbt',
    'MahaDBT',
    'https://mahadbt.maharashtra.gov.in/',
    'Maharashtra government schemes',
    'reviewed_import'
),

(
    'pm-kisan',
    'PM-KISAN',
    'https://pmkisan.gov.in/',
    'Agricultural schemes',
    'official_guidelines'
),

(
    'pm-vishwakarma',
    'PM Vishwakarma',
    'https://pmvishwakarma.gov.in/',
    'Artisan and employment assistance',
    'official_guidelines'
),

(
    'data-gov-in',
    'Open Government Data',
    'https://data.gov.in/',
    'Government datasets and statistics',
    'rest_api'
)

ON CONFLICT (id) DO NOTHING;


ALTER TABLE public.scheme_sources

ADD COLUMN IF NOT EXISTS data_source_id TEXT

REFERENCES public.data_sources(id)
ON DELETE SET NULL;


CREATE INDEX IF NOT EXISTS idx_scheme_data_source
ON public.scheme_sources(data_source_id);


ALTER TABLE public.data_sources
ENABLE ROW LEVEL SECURITY;


REVOKE ALL ON public.data_sources
FROM PUBLIC, anon, authenticated;


GRANT SELECT, INSERT, UPDATE, DELETE
ON public.data_sources
TO service_role;


COMMIT;
