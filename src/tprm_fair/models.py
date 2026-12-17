"""Typed domain models for vendors, 4th-party sub-processors, FAIR policy, and drift findings."""
from __future__ import annotations

from dataclasses import dataclass, field


@dataclass(frozen=True)
class VendorRecord:
    vendor_id: str
    vendor_name: str
    domain: str
    onboarding_tier: int
    data_class: str
    exposure_surface: str
    privileged_api_write: bool
    attestation_age_days: int
    mfa_enforced: bool
    subprocessors: tuple[str, ...]
    expected_true_tier: int


@dataclass(frozen=True)
class FairPolicy:
    policy_version: str
    strict_mode: bool
    max_mis_tiered_rate_pct: float
    tier1_ale_threshold_usd: float
    tier2_ale_threshold_usd: float
    max_attestation_age_days: int
    concentration_warn_pct: float
    reassessment_hours_per_vendor: float
    base_tef_by_exposure: dict[str, float]
    loss_magnitude_by_data_usd: dict[str, float]


@dataclass(frozen=True)
class VendorEvaluation:
    vendor: VendorRecord
    tef: float
    vulnerability: float
    loss_magnitude_usd: float
    ale_usd: float
    runtime_tier: int
    drifted: bool
    critical_jump: bool
    drift_reasons: tuple[str, ...]


@dataclass(frozen=True)
class ConcentrationRow:
    subprocessor_id: str
    linked_vendors: int
    portfolio_share_pct: float
    combined_ale_usd: float
    exceeds_threshold: bool


@dataclass(frozen=True)
class PortfolioSummary:
    total_vendors: int
    mis_tiered_count: int
    mis_tiered_rate_pct: float
    tier3_to_tier1_jumps: int
    stale_attestation_count: int
    total_ale_usd: float
    uncaptured_drift_ale_usd: float
    resolution_floor_pct: float
    benign_stable_total: int
    benign_false_drift: int
    benign_fp_rate_pct: float
    top_subprocessor_id: str
    top_subprocessor_share_pct: float
    concentration_rows: tuple[ConcentrationRow, ...] = ()
    drift_matrix: dict[str, int] = field(default_factory=dict)
