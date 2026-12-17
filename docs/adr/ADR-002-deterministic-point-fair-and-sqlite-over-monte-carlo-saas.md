# ADR-002: Choose Deterministic Point-FAIR and SQLite Over Monte Carlo SaaS Platforms

- **Status:** Accepted
- **Date:** 2026-12-17
- **Category:** Boring-choice architectural decision

## Context

Commercial FAIR platforms often run stochastic 10,000-trial Monte Carlo simulations behind
authenticated SaaS APIs. While useful for board-level confidence intervals, stochastic runs shift
slightly between executions and prevent air-gapped CI gates from asserting exact tier-drift
regressions.

## Decision

Implement deterministic point-estimate FAIR calculations in Python 3.11+ stdlib paired with
SQLite (`data/tprm_schema.sql`) for persisted analytical views (`v_tier_drift_matrix`,
`v_fourth_party_concentration`, `v_top_ale_remediation`).

## Alternatives Rejected

- **Unseeded Monte Carlo simulation:** Breaks bit-for-bit reproducibility in CI and adds
  numerical library dependencies.
- **Commercial TPRM SaaS API connectors:** Require tenant credentials and cannot run offline.

## Consequences

- Zero external runtime dependencies and 100% deterministic outputs across Python 3.11, 3.12, and
  3.13.
- Tail-risk percentiles (90th/95th PERT distributions) are deferred to v2 (documented in ADR-005).
