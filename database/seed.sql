
-- =============================================
-- SMART YOJANA
-- Government Scheme Dataset
-- Version: 1.0
-- Track: Glass Wall - GovTech
-- Problem Statement: GT04
-- =============================================

BEGIN;

INSERT INTO public.government_schemes (
    id,
    name,
    description,
    category,
    ministry,
    scope,
    state,
    benefits,
    official_url,
    application_url,
    is_active,
    is_verified,
    last_verified_at
)
VALUES

-- 1. EDUCATION

(
    'pm-usp-csss',
    'PM-USP Central Sector Scholarship',
    'Financial assistance for meritorious students from lower-income families pursuing higher education.',
    'Education',
    'Ministry of Education',
    'central',
    NULL,
    'Rs. 12,000 per year for the first three undergraduate years and Rs. 20,000 at applicable later stages, subject to scheme conditions.',
    'https://www.education.gov.in/sites/upload_files/mhrd/files/upload_document/PM_USP_CSSS_guidelines.pdf',
    'https://scholarships.gov.in/',
    TRUE,
    TRUE,
    '2026-12-06T00:00:00+05:30'
),

-- 2. AGRICULTURE

(
    'pm-kisan',
    'Pradhan Mantri Kisan Samman Nidhi',
    'Income support for eligible landholding farmer families, subject to government exclusion criteria.',
    'Agriculture',
    'Ministry of Agriculture and Farmers Welfare',
    'central',
    NULL,
    'Rs. 6,000 per year in three equal installments.',
    'https://pmkisan.gov.in/',
    'https://pmkisan.gov.in/',
    TRUE,
    TRUE,
    '2026-12-06T00:00:00+05:30'
),

-- 3. EMPLOYMENT

(
    'pm-vishwakarma',
    'PM Vishwakarma',
    'Support for traditional artisans and craftspeople working in eligible notified trades.',
    'Employment',
    'Ministry of Micro, Small and Medium Enterprises',
    'central',
    NULL,
    'Skill training, toolkit assistance up to Rs. 15,000 and concessional loans subject to scheme conditions.',
    'https://www.pib.gov.in/Pressreleaseshare.aspx?PRID=1959098&lang=2&reg=48',
    'https://pmvishwakarma.gov.in/',
    TRUE,
    TRUE,
    '2026-12-06T00:00:00+05:30'
)

ON CONFLICT (id) DO NOTHING;


-- =============================================
-- OFFICIAL GOVERNMENT SOURCES
-- =============================================

INSERT INTO public.scheme_sources (
    scheme_id,
    source_name,
    source_url,
    verified_at
)
VALUES
(
    'pm-usp-csss',
    'Ministry of Education',
    'https://www.education.gov.in/sites/upload_files/mhrd/files/upload_document/PM_USP_CSSS_guidelines.pdf',
    '2026-12-06T00:00:00+05:30'
),
(
    'pm-kisan',
    'PM-KISAN Official Portal',
    'https://pmkisan.gov.in/',
    '2026-12-06T00:00:00+05:30'
),
(
    'pm-vishwakarma',
    'Press Information Bureau',
    'https://www.pib.gov.in/Pressreleaseshare.aspx?PRID=1959098&lang=2&reg=48',
    '2026-12-06T00:00:00+05:30'
)

ON CONFLICT (scheme_id, source_url)
DO NOTHING;

COMMIT;
