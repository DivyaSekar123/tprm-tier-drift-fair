# ADR-004: Scope Sub-Processor Amplification to Regulated Data and Keep Strict CI Opt-In

- **Status:** Accepted
- **Date:** 2026-12-17

## Context

In `v0.1.0` (commit `58aa669`), applying a flat `+0.85` vulnerability penalty whenever a vendor
declared any sub-processor flagged **12/70 benign stable vendors (17.14%)** using CDN or archive
sub-processors (`cdn-edge-1`, `archive-vault`) as false tier drift and inflated `Tier 3 -> Tier 1`
jumps from 8 to 26.

## Decision

1. Apply sub-processor vulnerability amplification (`+0.15`) only when the vendor processes
   regulated data (`ePHI`, `CDE`, `PII`) or holds privileged API write access.
2. Default `strict_mode` to `false` in `configs/policy.json` so TPRM teams baseline drift before
   enabling `--strict` CI enforcement.
3. Pin the fix permanently with
   `test_regression_benign_cdn_archive_subprocessors_do_not_cause_tier_drift`.

## Consequences

- Benign false drift drops from 12/70 (17.14%) to 0/70 (bounded by the 1.43% benign FP floor),
  saving 96.0 declared analyst reassessment hours while preserving 100% detection of true drift.
