
BEGIN;

CREATE TABLE IF NOT EXISTS
public.eligibility_screening_rules (

    scheme_id TEXT PRIMARY KEY
        REFERENCES public.government_schemes(id)
        ON DELETE CASCADE,

    rule_version TEXT NOT NULL DEFAULT '1.0',

    rules JSONB NOT NULL DEFAULT '[]'::jsonb
        CHECK (jsonb_typeof(rules) = 'array'),

    manual_checks TEXT[] NOT NULL
        DEFAULT ARRAY[]::TEXT[],

    source_url TEXT NOT NULL,

    is_enabled BOOLEAN NOT NULL DEFAULT TRUE,

    updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);


-- ==========================================
-- INITIAL SCREENING RULES
-- ==========================================

INSERT INTO public.eligibility_screening_rules (
    scheme_id,
    rule_version,
    rules,
    manual_checks,
    source_url
)

SELECT
    gs.id,
    '1.0',
    seed.rules,
    seed.manual_checks,
    gs.official_url

FROM (
    VALUES

    (
        'pm-usp-csss',

        '[
            {
                "field": "family_income",
                "operator": "lte",
                "value": 450000,
                "input": "answers",
                "description": "Gross annual parental or family income must not exceed Rs. 4,50,000."
            }
        ]'::JSONB,

        ARRAY[
            'Class XII board percentile',
            'Regular degree course',
            'Recognized educational institution',
            'Other scholarship benefits',
            'Fresh or renewal application conditions'
        ]
    ),

    (
        'pm-kisan',

        '[
            {
                "field": "landholding_farmer_family",
                "operator": "eq",
                "value": true,
                "input": "answers",
                "description": "Applicant must belong to a landholding farmer family."
            }
        ]'::JSONB,

        ARRAY[
            'Official land ownership records',
            'Government exclusion criteria',
            'Family beneficiary restrictions',
            'Official registration requirements'
        ]
    ),

    (
        'pm-vishwakarma',

        '[
            {
                "field": "age",
                "operator": "gte",
                "value": 18,
                "input": "profile",
                "description": "Applicant must be at least 18 years old."
            }
        ]'::JSONB,

        ARRAY[
            'Eligible traditional trade',
            'Family eligibility restrictions',
            'Previous government credit benefits',
            'Government employment restrictions'
        ]
    )

) AS seed(scheme_id, rules, manual_checks)

JOIN public.government_schemes gs
    ON gs.id = seed.scheme_id

ON CONFLICT (scheme_id) DO NOTHING;


-- ==========================================
-- DATABASE SECURITY
-- ==========================================

ALTER TABLE public.eligibility_screening_rules
ENABLE ROW LEVEL SECURITY;

REVOKE ALL ON public.eligibility_screening_rules
FROM PUBLIC, anon, authenticated;

GRANT SELECT, INSERT, UPDATE, DELETE
ON public.eligibility_screening_rules
TO service_role;

NOTIFY pgrst, 'reload schema';

COMMIT;
