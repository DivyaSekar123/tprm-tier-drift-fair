<p align="center">
  <img src="docs/banner.svg" alt="tprm-tier-drift-fair hero banner" width="100%">
</p>

<p align="center">
  <a href="https://github.com/DivyaSekar123/tprm-tier-drift-fair/actions/workflows/ci.yml"><img src="https://github.com/DivyaSekar123/tprm-tier-drift-fair/actions/workflows/ci.yml/badge.svg" alt="CI"></a>
  <a href="https://DivyaSekar123.github.io/tprm-tier-drift-fair/"><img src="https://img.shields.io/badge/Interactive-Explorer-0284c7" alt="Interactive Explorer"></a>
  <a href="pyproject.toml"><img src="https://img.shields.io/badge/Python-3.11%20|%203.12%20|%203.13-3776ab" alt="Python"></a>
  <a href="docs/metrics.json"><img src="https://img.shields.io/badge/Tests-91%20passing-16a34a" alt="Tests"></a>
  <a href="docs/metrics.json"><img src="https://img.shields.io/badge/Coverage-98.91%25-16a34a" alt="Coverage"></a>
  <a href="LICENSE"><img src="https://img.shields.io/badge/License-MIT-475569" alt="License"></a>
</p>

<p align="center">
  <strong>A deterministic FAIR-based Third-Party Risk Management (TPRM) analyzer that exposes silent vendor tier drift and 4th-party sub-processor concentration hidden behind Day-1 onboarding questionnaires.</strong>
</p>

## The structural impossibility

A procurement onboarding questionnaire records what a third party *claimed* on Day 1, so it cannot tell you when post-onboarding data scope expansion (`ePHI`, `CDE`, `PII`), privileged API write access, expired SOC 2/PCI attestations, or shared 4th-party sub-processors silently promote a low-tier vendor into Tier 1 financial loss exposure. Four questions this repository answers that a static vendor inventory cannot:

1. Which "Tier 2" and "Tier 3" vendors have silently crossed Tier 1 FAIR Annualized Loss Exposure (ALE) thresholds without triggering a reassessment?
2. How much financial exposure (`$M` in uncaptured FAIR ALE) slips past an annual Tier 1/Tier 2-only review cycle because Tier 3 vendors are never re-checked?
3. Which shared 4th-party sub-processors create systemic single-point-of-failure concentration above the 20% portfolio threshold?
4. Does tightening SOC 2/PCI attestation freshness (`180d` vs. `540d`) actually reduce tier drift, or is silent data-scope expansion the real driver?

## Uncomfortable numbers first

On the committed 5-domain portfolio (**120 enterprise vendors**, 8 shared 4th-party sub-processors, zero external runtime dependencies):

- **50 under-tiered vendors** (**41.67% of portfolio**) sit below their runtime FAIR tier, carrying **$55.14M uncaptured FAIR ALE** (**62.28% of total portfolio ALE** of `$88.55M`).
- **8 critical Tier 3 to Tier 1 jumps** operate under minimal Tier 3 oversight while handling internet-facing `ePHI` or `CDE` with privileged API write access and lapsed attestations.
- **Systemic 4th-party concentration:** **cloud-alpha (53 vendors, 44.17%)** exceeds the 20% concentration warning threshold by more than 2x (`$65.68M` combined ALE blast radius), and `id-broker-east` sits right at `20.00%` (`24` vendors).
- **Every zero carries a resolution floor:** across 120 vendors, minimum detectable non-zero drift rate is `1/120` (**0.83% resolution floor**). Across the 70 benign stable vendors, `0` false drifts bounds false-positive rate at `1/70` (**1.43% benign FP floor**).

All figures are verified by **91 tests** at **98.91% line coverage** and four deterministic experiments, re-checked directly against this README by `tools/check_numbers.py` in CI.

## Quickstart

Prerequisites: Python 3.11+ (zero external runtime packages; `pyyaml` is optional for workflow YAML validation, and `matplotlib`/`pillow`/`ffmpeg` are only required to regenerate charts, social preview cards, and terminal replay videos).

```bash
git clone https://github.com/DivyaSekar123/tprm-tier-drift-fair.git
cd tprm-tier-drift-fair

# 1. Print the onboarding-vs-runtime FAIR drift matrix and 4th-party concentration table
PYTHONPATH=src python3 -m tprm_fair.cli audit --compare

# 2. Enforce strict CI drift gate (exits 1 when drift rate exceeds policy threshold)
PYTHONPATH=src python3 -m tprm_fair.cli audit --strict

# 3. Export findings to SQLite and query drift and concentration views
PYTHONPATH=src python3 -m tprm_fair.cli audit --export-db /tmp/tprm.sqlite3

# 4. Run the complete offline verification gate (Unix/macOS or Windows cmd.exe)
make verify
# On Windows without GNU make:
verify.bat
```

## 1. Silent tier drift hides $55.14M across 50 under-tiered vendors

Evaluating all 120 vendors under Day-1 onboarding tier versus runtime FAIR ALE (`docs/experiments/exp1_tier_drift_matrix.json`) reveals both dangerous under-tiering (50 vendors) and wasted Tier 2 over-tiering (24 low-risk VPN PII vendors):

| Onboarding -> Runtime | Vendors | Classification | Governance Consequence |
| --- | ---: | --- | --- |
| `T1 -> T1` | 24 | Stable Tier 1 | Correctly monitored under Tier 1 cadence |
| `T2 -> T1` | 24 | Silent upward drift | High-impact `ePHI`/`CDE` expansion under Tier 2 oversight |
| `T3 -> T1` | 8 | Critical 2-tier jump | Internet-facing `ePHI`/`CDE` with no MFA and 490d stale SOC 2 |
| `T3 -> T2` | 18 | Silent upward drift | Internet-facing `PII` with 420d stale attestations |
| `T2 -> T3` | 24 | Over-tiered (stable) | Low-risk VPN `PII` (`$158k` ALE) consuming unnecessary Tier 2 effort |
| `T3 -> T3` | 22 | Stable Tier 3 | Benign `INTERNAL`/`PUBLIC` vendors correctly kept at Tier 3 |

## 2. Two 4th-party sub-processors breach the 20% systemic concentration limit

Aggregating sub-processor links across all 120 vendors (`docs/experiments/exp2_fourth_party_concentration.json`) exposes correlated outage and breach blast radius invisible in per-vendor questionnaires:

| Sub-Processor | Linked Vendors | Portfolio Share | Combined FAIR ALE | Threshold (>=20%) |
| --- | ---: | ---: | ---: | --- |
| `cloud-alpha` | 53 | 44.17% | $65.68M | BREACH |
| `id-broker-east` | 24 | 20.00% | $15.57M | BREACH |
| `clearinghouse-x` | 16 | 13.33% | $23.69M | OK |
| `pay-rail-prime` | 12 | 10.00% | $17.96M | OK |
| `analytics-hub` | 12 | 10.00% | $1.90M | OK |
| `sms-relay-2` | 9 | 7.50% | $4.74M | OK |
| `archive-vault` | 8 | 6.67% | $0.32M | OK |
| `cdn-edge-1` | 8 | 6.67% | $0.32M | OK |

## 3. Pricing the TPRM strategy trade-off: uncaptured ALE vs. analyst reassessment load

Comparing four TPRM operating postures (`docs/experiments/exp3_posture_tradeoff.json`, using the declared policy assumption of `8.0` analyst hours per vendor reassessment in `configs/policy.json`):

| Strategy | Reassessments | Uncaptured Drift ALE | Benign False Reassessments | Analyst Hours (Declared) |
| --- | ---: | ---: | ---: | ---: |
| `onboarding_questionnaire_only` | 0 | $55.14M | 0 | 0.0h |
| `annual_tier1_tier2_only_review` | 24 | $23.52M | 0 | 192.0h |
| `continuous_fair_drift_gate` | 50 | $0.00M | 0 | 400.0h |
| `naive_subprocessor_penalty_v010` | 62 | $0.00M | 12 | 496.0h |

Annual Tier 1/Tier 2-only reviews leave `$23.52M` of Tier 3 drift unexamined, while the naive `v0.1.0` sub-processor penalty wasted `96.0h` reassessing 12 benign Tier 3 vendors.

## 4. Attestation freshness sweeps prove data-scope expansion drives drift

Sweeping `max_attestation_age_days` across `180d`, `270d`, `365d`, and `540d` (`docs/experiments/exp4_attestation_staleness_sweep.json`) shows **50 mis-tiered at 180d** (`80` stale attestations, `$61.64M` uncaptured ALE) and still **50 at 540d** (`0` stale attestations, `$45.73M` uncaptured ALE). Even with zero expired SOC 2/PCI reports, silent data-scope expansion (`ePHI`/`CDE`/`PII`) keeps all 50 vendors above their onboarding tiers.

## The bug the measurement found

In `v0.1.0` (commit `58aa669`), `evaluate_vendor()` added a flat `+0.85` FAIR vulnerability penalty whenever a vendor declared any sub-processor. Running `audit --compare` exposed an immediate false-positive defect: **12/70 benign stable vendors** (`17.14%`) handling `INTERNAL` data via `cdn-edge-1` or `archive-vault` were falsely promoted out of Tier 3, inflating `Tier 3 -> Tier 1` jumps from `8` to `26` and wasting `96.0` analyst hours.

Commit `c0740dd` scoped sub-processor amplification (`+0.15`) strictly to vendors handling regulated data (`ePHI`, `CDE`, `PII`) or holding privileged API write access. Benign false drift dropped from `12/70` to `0/70` (bounded by the **1.43% benign FP floor**), and `test_regression_benign_cdn_archive_subprocessors_do_not_cause_tier_drift` permanently pins the fix (see [`ADR-004`](docs/adr/ADR-004-data-scoped-subprocessor-amplification-and-strict-ci.md)).

## Architecture

<p align="center">
  <img src="docs/architecture.svg" alt="Architecture diagram of tprm-tier-drift-fair" width="100%">
</p>

```text
data/vendor_portfolio.json --+
configs/policy.json        --+--> adapter.py + config.py (exit 2 on invalid schema)
                                       |
                                       v
                                  engine.py (FAIR ALE + Tier Drift + 4th-Party Graph)
                                    |---> cli.py (--compare, --strict exit 0/1)
                                    |---> store.py (SQLite views: v_tier_drift_matrix, ...)
                                    |---> docs/metrics.json + docs/index.html (Pages Explorer)
```

## Evidence

### Tier drift distribution, 4th-party concentration, and policy sweeps

<p align="center">
  <img src="docs/charts/tier_drift_and_concentration.png" alt="Onboarding vs runtime FAIR tier distribution and 4th-party concentration" width="100%">
</p>

<p align="center">
  <img src="docs/charts/posture_and_staleness_sweep.png" alt="TPRM strategy trade-off and SOC 2 attestation staleness sweep" width="100%">
</p>

### Executive TPRM FAIR report preview (contrast-verified verdict badge)

Generated directly from `docs/metrics.json` and `docs/experiments/exp2_fourth_party_concentration.json` by `tools/render_charts.py`, recording verified verdict-badge contrast (`#ffffff` on `#be123c`) in [`docs/screenshots/manifest.json`](docs/screenshots/manifest.json):

<p align="center">
  <img src="docs/screenshots/tprm_report_preview.png" alt="Executive TPRM FAIR report preview with verified verdict badge" width="100%">
</p>

### Real captured CLI stdout replay

Generated from real captured stdout by `tools/record_demo.py`, paced by measured wall time (see [`docs/video/manifest.json`](docs/video/manifest.json) for exact commands, exit codes, and durations, or download [`docs/demo.mp4`](docs/demo.mp4)):

<p align="center">
  <img src="docs/demo.gif" alt="Real CLI stdout replay showing FAIR drift matrix, strict exit code 1, domain filter, and receipts check" width="100%">
</p>

## Corpus and awkward cases

The committed portfolio (`data/vendor_portfolio.json`, 120 vendors across 5 domains and 8 shared sub-processors) includes non-trivial TPRM edge cases:

- **Benign sub-processor lookalikes:** 16 stable Tier 3 `INTERNAL`/`PUBLIC` vendors rely on `cdn-edge-1` or `archive-vault`, catching naive sub-processor rules that ignore data classification.
- **Over-tiered Tier 2 vendors:** 24 VPN-only `PII` vendors sit below the `$200k` Tier 2 ALE floor (`$158k`), distinguishing upward risk drift from conservative onboarding over-tiering.
- **Compounding Tier 3 -> Tier 1 jumps:** 8 Tier 3 vendors combine `ePHI`/`CDE` scope expansion, internet exposure, missing MFA, and 490-day lapsed attestations.

## What this cannot measure

Recorded in full in [`ADR-005`](docs/adr/ADR-005-measurement-boundary-and-fair-parameter-assumptions.md):

- **Sample-size resolution bounds:** A zero false-drift count across 70 benign stable vendors bounds false-positive rate at `1/70` (**1.43% benign FP floor**), and 120 vendors cap portfolio resolution at `1/120` (**0.83% resolution floor**).
- **Declared FAIR parameters:** Base TEF rates, single-event loss magnitudes, and `8.0h` reassessment effort in `configs/policy.json` are declared policy calibrations, not actuarial breach claims.
- **Undisclosed 5th-party hops:** Sub-processors omitted from vendor DPAs and live zero-day breaches inside compliant Tier 1 vendors cannot be observed from static portfolio JSON.

## Layout, exit codes, and reproduction

```text
configs/policy.json          # Commented FAIR TEF, loss magnitudes, tier thresholds, strict_mode
data/tprm_schema.sql         # SQLite schema + 3 analytical views
data/vendor_portfolio.json   # Committed 120-vendor deterministic portfolio
scripts/query_tprm.sql       # Reusable SQL queries for exported TPRM audit DBs
scripts/verify_offline.sh    # Unix offline verification wrapper
verify.bat                   # Windows Command Prompt offline verification script
src/tprm_fair/               # Core library (models, config, fixtures, adapter, engine, store, cli)
experiments/run_all.py       # 4 deterministic FAIR experiments -> docs/experiments/*.json
tools/                       # Test runner, linter, hygiene gate, receipts, renderers, demo recorder
docs/                        # Banner, architecture SVG, charts, screenshot, demo GIF/MP4, ADRs, Explorer
```

CLI exit codes:

- `0`: Portfolio evaluated in advisory mode, or mis-tiered rate within configured policy threshold.
- `1`: Strict drift breach (`--strict` or `"strict_mode": true` when mis-tiered rate exceeds `max_mis_tiered_rate_pct`).
- `2`: Input contract error (missing file, malformed JSON, unknown enum, invalid tier, or unknown domain).

```bash
make hygiene      # Em dashes, AI trailers, forbidden filenames, YAML validity, badge URL casing
make lint         # AST syntax validation + 100-char line length check
make test         # 91 property-named unittest cases + AST line coverage (junit.xml, coverage.json)
make receipts     # Regenerate docs/metrics.json and verify anchored phrases in README.md
make verify       # Runs hygiene, lint, test, and check_numbers.py against committed docs/metrics.json
```

`tools/check_numbers.py` matches complete anchored phrases from `docs/metrics.json` directly against `README.md` so mutating any published figure fails CI.

## Tech stack and ADRs

| Component | Role | Why chosen here |
| --- | --- | --- |
| Python 3.11+ stdlib | FAIR ALE engine & CLI | Zero runtime dependencies for air-gapped audit laptops and bit-for-bit reproducible CI |
| SQLite (`tprm_schema.sql`) | Persisted drift & concentration views | Enables ad-hoc SQL prioritization without standing up a cloud warehouse |
| JSON wire adapter (`adapter.py`) | Vendor portfolio boundary | Decouples FAIR math from OneTrust/Archer/ServiceNow API credentials |
| Matplotlib, Pillow & FFmpeg | Charts, screenshot, social card, demo replay | Reproducible offline visual evidence and real stdout replay with zero browser flakes |

- [ADR-001: Re-Tier Vendors Continuously via Runtime FAIR ALE Over Onboarding Questionnaires](docs/adr/ADR-001-runtime-fair-tiering-over-onboarding-questionnaires.md)
- [ADR-002: Choose Deterministic Point-FAIR and SQLite Over Monte Carlo SaaS Platforms](docs/adr/ADR-002-deterministic-point-fair-and-sqlite-over-monte-carlo-saas.md)
- [ADR-003: Decouple Vendor Telemetry via an Offline JSON Wire Adapter](docs/adr/ADR-003-offline-vendor-portfolio-wire-adapter.md)
- [ADR-004: Scope Sub-Processor Amplification to Regulated Data and Keep Strict CI Opt-In](docs/adr/ADR-004-data-scoped-subprocessor-amplification-and-strict-ci.md)
- [ADR-005: Measurement Boundary and Declared FAIR Parameter Assumptions](docs/adr/ADR-005-measurement-boundary-and-fair-parameter-assumptions.md)

## The Pivot and future work

**Out of scope (the Pivot):** Live connectors to commercial TPRM platforms (OneTrust, Archer, BitSight, SecurityScorecard) and stochastic Monte Carlo PERT distributions are intentionally excluded. Trigger condition to add them: a vendor portfolio exceeding roughly 1,000 active third parties where quarterly JSON export normalization becomes the primary bottleneck.

Next logical v2 milestones:

- Add optional seeded PERT 90th-percentile tail-loss bands alongside deterministic point ALE.
- Model multi-hop 4th-to-5th-party dependency edges for regional cloud outage simulations.
- Track first v2 operational metric: **days from scope-expansion detection to completed Tier 1 reassessment**.
