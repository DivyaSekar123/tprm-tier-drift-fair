# ADR-005: Measurement Boundary and Declared FAIR Parameter Assumptions

- **Status:** Accepted
- **Date:** 2026-12-17

## Context

FAIR financial figures look authoritative, so every declared input assumption and sample-size
limit must be stated explicitly alongside measured counts.

## Decision

Publish explicit boundaries in this ADR and `README.md`:

1. **Resolution floors:** Across 120 vendors, minimum detectable non-zero drift rate is `1/120`
   (**0.83% resolution floor**). Across 70 benign stable vendors, `0` false drifts only bounds
   false-positive rate below `1/70` (**1.43% benign FP floor**).
2. **Declared vs. observed inputs:** Base threat event frequencies (`base_tef_by_exposure`),
   single-event loss magnitudes (`loss_magnitude_by_data_usd`), and `8.0` reassessment hours per
   vendor in `configs/policy.json` are declared policy calibrations, not actuarial claims data.
3. **Unobserved supply-chain hops:** Undisclosed 5th-party sub-processors missing from vendor
   DPAs and active zero-day compromises inside an otherwise compliant Tier 1 vendor cannot be
   inferred from portfolio JSON alone.
