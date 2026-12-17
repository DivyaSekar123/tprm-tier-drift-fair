# Changelog

All notable changes to `tprm-tier-drift-fair` are documented in this file.

## [1.0.0] - 2026-12-17

### Added
- Full flagship `README.md` with 14 machine-checked anchored receipts (`tools/check_numbers.py`).
- Interactive zero-CDN GitHub Pages explorer (`docs/index.html` + `docs/.nojekyll`).
- Custom 1280x640 OpenGraph social preview (`assets/social-preview.png`).
- Real captured CLI stdout replay (`docs/demo.gif`, `docs/demo.mp4`, `docs/video/manifest.json`).
- High-DPI drift, concentration, and sweep charts (`docs/charts/*.png`) plus contrast-verified
  executive report screenshot (`docs/screenshots/tprm_report_preview.png`).
- Five Architecture Decision Records (`docs/adr/ADR-001` through `ADR-005`).
- Cross-version GitHub Actions CI matrix across Python 3.11, 3.12, and 3.13.

## [0.2.0] - 2026-12-17

### Added
- 91 property-named unit tests across 5 modules achieving 98.91% AST line coverage.
- Pinned regression test `test_regression_benign_cdn_archive_subprocessors_do_not_cause_tier_drift`.
- Four deterministic FAIR experiments (`experiments/run_all.py` -> `docs/experiments/*.json`).
- Strict phrase-anchored receipts tooling (`tools/collect_metrics.py`, `tools/check_numbers.py`).

## [0.1.1] - 2026-12-17

### Fixed
- Scoped sub-processor vulnerability amplification (`+0.15`) strictly to regulated data classes
  (`ePHI`, `CDE`, `PII`) or privileged API write access, dropping benign false drift from 12/70
  (17.14%) to 0/70 (1.43% benign FP floor).
- Added `compare_tiering_strategies()` pricing uncaptured drift ALE vs. analyst reassessment hours.

## [0.1.0] - 2026-12-17

### Added
- Core FAIR ALE evaluator (`engine.py`), offline JSON wire adapter (`adapter.py`), SQLite drift
  and 4th-party concentration views (`store.py`), 120-vendor corpus (`fixtures.py`), and CLI
  (`cli.py`) with exit codes 0/1/2.
