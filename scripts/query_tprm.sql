-- Reusable SQL queries for inspecting exported TPRM FAIR audit databases.

-- 1. Onboarding tier vs runtime FAIR tier drift matrix
SELECT * FROM v_tier_drift_matrix;

-- 2. Fourth-party sub-processor concentration and combined ALE blast radius
SELECT * FROM v_fourth_party_concentration;

-- 3. Top 10 highest-ALE drifted vendors for immediate TPRM reassessment
SELECT * FROM v_top_ale_remediation LIMIT 10;
