
BEGIN;

INSERT INTO public.required_documents (
    scheme_id,
    document_name,
    description,
    is_required
)
VALUES
(
    'pm-vishwakarma',
    'Aadhaar information',
    'Keep Aadhaar information available for official registration at the Common Service Centre. Do not enter the number in Smart Yojana.',
    TRUE
),
(
    'pm-vishwakarma',
    'Bank account information',
    'Keep bank account information available for the official application process. Do not enter bank details in Smart Yojana.',
    TRUE
)

ON CONFLICT (scheme_id, document_name)
DO NOTHING;


INSERT INTO public.scheme_sources (
    scheme_id,
    source_name,
    source_url,
    data_source_id
)
VALUES
(
    'pm-vishwakarma',
    'Ministry of MSME - Registration FAQ',
    'https://ideas.msme.gov.in/Ministry-of-MSME/skills%2Cloan%2Ccredit_guarantee%2CPM-atmnirbhar-Economic-Package%2Celigibility_criteria%2Cguidelines_Schemes/query_questions_FAQs.htm',
    'pm-vishwakarma'
)

ON CONFLICT (scheme_id, source_url)
DO NOTHING;

COMMIT;
