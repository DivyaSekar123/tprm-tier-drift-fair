-- SQLite schema for tprm-tier-drift-fair portfolio drift and 4th-party concentration.

CREATE TABLE IF NOT EXISTS vendor_evaluations (
    vendor_id TEXT PRIMARY KEY,
    vendor_name TEXT NOT NULL,
    domain TEXT NOT NULL,
    onboarding_tier INTEGER NOT NULL,
    runtime_tier INTEGER NOT NULL,
    drifted INTEGER NOT NULL,
    critical_jump INTEGER NOT NULL,
    data_class TEXT NOT NULL,
    attestation_age_days INTEGER NOT NULL,
    ale_usd REAL NOT NULL,
    drift_reasons TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS subprocessor_links (
    vendor_id TEXT NOT NULL,
    subprocessor_id TEXT NOT NULL,
    criticality TEXT NOT NULL,
    PRIMARY KEY (vendor_id, subprocessor_id),
    FOREIGN KEY (vendor_id) REFERENCES vendor_evaluations(vendor_id)
);

CREATE VIEW IF NOT EXISTS v_tier_drift_matrix AS
SELECT
    onboarding_tier,
    runtime_tier,
    COUNT(*) AS vendor_count,
    ROUND(SUM(ale_usd), 2) AS total_ale_usd
FROM vendor_evaluations
GROUP BY onboarding_tier, runtime_tier
ORDER BY onboarding_tier ASC, runtime_tier ASC;

CREATE VIEW IF NOT EXISTS v_fourth_party_concentration AS
SELECT
    s.subprocessor_id,
    COUNT(DISTINCT s.vendor_id) AS linked_vendors,
    ROUND(100.0 * COUNT(DISTINCT s.vendor_id) / (SELECT COUNT(*) FROM vendor_evaluations), 2)
        AS portfolio_share_pct,
    ROUND(SUM(v.ale_usd), 2) AS combined_ale_usd
FROM subprocessor_links s
JOIN vendor_evaluations v ON v.vendor_id = s.vendor_id
GROUP BY s.subprocessor_id
ORDER BY linked_vendors DESC, combined_ale_usd DESC;

CREATE VIEW IF NOT EXISTS v_top_ale_remediation AS
SELECT
    vendor_id,
    vendor_name,
    onboarding_tier,
    runtime_tier,
    data_class,
    attestation_age_days,
    ROUND(ale_usd, 2) AS ale_usd,
    drift_reasons
FROM vendor_evaluations
WHERE drifted = 1
ORDER BY critical_jump DESC, ale_usd DESC, vendor_id ASC;
