"""Configuration loader for configs/policy.json with strict boundary validation."""
from __future__ import annotations

import json
from pathlib import Path

from tprm_fair.models import FairPolicy

DEFAULT_POLICY_PATH = Path(__file__).resolve().parents[2] / "configs" / "policy.json"


def load_policy(path: Path | None = None) -> FairPolicy:
    target = path or DEFAULT_POLICY_PATH
    if not target.exists():
        raise ValueError(f"Policy file not found: {target}")
    raw = json.loads(target.read_text(encoding="utf-8"))
    required = (
        "policy_version",
        "strict_mode",
        "max_mis_tiered_rate_pct",
        "tier1_ale_threshold_usd",
        "tier2_ale_threshold_usd",
        "max_attestation_age_days",
        "concentration_warn_pct",
        "reassessment_hours_per_vendor",
        "base_tef_by_exposure",
        "loss_magnitude_by_data_usd",
    )
    missing = [k for k in required if k not in raw]
    if missing:
        raise ValueError(f"Policy missing required keys: {', '.join(missing)}")

    t1 = float(raw["tier1_ale_threshold_usd"])
    t2 = float(raw["tier2_ale_threshold_usd"])
    if t1 <= t2 or t2 <= 0:
        raise ValueError("tier1_ale_threshold_usd must exceed positive tier2_ale_threshold_usd")
    max_age = int(raw["max_attestation_age_days"])
    if max_age <= 0:
        raise ValueError("max_attestation_age_days must be positive")
    max_rate = float(raw["max_mis_tiered_rate_pct"])
    if max_rate < 0.0 or max_rate > 100.0:
        raise ValueError("max_mis_tiered_rate_pct must be between 0.0 and 100.0")

    return FairPolicy(
        policy_version=str(raw["policy_version"]),
        strict_mode=bool(raw["strict_mode"]),
        max_mis_tiered_rate_pct=max_rate,
        tier1_ale_threshold_usd=t1,
        tier2_ale_threshold_usd=t2,
        max_attestation_age_days=max_age,
        concentration_warn_pct=float(raw["concentration_warn_pct"]),
        reassessment_hours_per_vendor=float(raw["reassessment_hours_per_vendor"]),
        base_tef_by_exposure={str(k): float(v) for k, v in raw["base_tef_by_exposure"].items()},
        loss_magnitude_by_data_usd={
            str(k): float(v) for k, v in raw["loss_magnitude_by_data_usd"].items()
        },
    )
