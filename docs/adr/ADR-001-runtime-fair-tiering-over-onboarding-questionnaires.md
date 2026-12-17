# ADR-001: Re-Tier Vendors Continuously via Runtime FAIR ALE Over Onboarding Questionnaires

- **Status:** Accepted
- **Date:** 2026-12-17

## Context

Third-Party Risk Management (TPRM) programs typically assign vendor criticality tiers (Tier 1,
Tier 2, Tier 3) once during procurement onboarding using static SIG/CAIQ questionnaires. When a
Tier 3 vendor later expands into ePHI or PCI cardholder data, enables privileged API writes, or
lets its SOC 2 Type II / PCI AoC lapse past 365 days, the procurement tier never updates.

## Decision

Compute deterministic FAIR-style Annualized Loss Exposure (`ALE = TEF * Vulnerability *
LossMagnitude`) directly from observed runtime attributes (data classification, exposure surface,
privileged API write access, MFA enforcement, attestation age, and regulated sub-processor
chains) and compare the resulting runtime tier against `onboarding_tier`.

## Consequences

- On the committed 120-vendor portfolio, runtime FAIR evaluation exposes **50 under-tiered
  vendors (41.67%)** carrying **$55.14M in uncaptured FAIR ALE**, including **8 critical Tier 3
  to Tier 1 jumps** invisible to annual Tier 1/2-only reviews.
