"""Run all 4 deterministic TPRM FAIR experiments and write docs/experiments/*.json."""
from __future__ import annotations

from dataclasses import asdict, replace
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "src"))

from tprm_fair.adapter import load_vendor_portfolio  # noqa: E402
from tprm_fair.config import load_policy  # noqa: E402
from tprm_fair.engine import compare_tiering_strategies, evaluate_portfolio  # noqa: E402

OUT_DIR = ROOT / "docs" / "experiments"


def _write(name: str, payload: dict[str, object]) -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    (OUT_DIR / name).write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")


def main() -> int:
    policy = load_policy()
    vendors = load_vendor_portfolio()
    _, summary = evaluate_portfolio(vendors, policy, naive_subprocessor_penalty=False)
    _, naive_sum = evaluate_portfolio(vendors, policy, naive_subprocessor_penalty=True)

    # Experiment 1: Onboarding vs Runtime FAIR Tier Drift Matrix
    exp1 = {
        "experiment": "exp1_tier_drift_matrix",
        "total_vendors": summary.total_vendors,
        "mis_tiered_count": summary.mis_tiered_count,
        "mis_tiered_rate_pct": summary.mis_tiered_rate_pct,
        "tier3_to_tier1_jumps": summary.tier3_to_tier1_jumps,
        "stale_attestation_count": summary.stale_attestation_count,
        "total_ale_usd": summary.total_ale_usd,
        "uncaptured_drift_ale_usd": summary.uncaptured_drift_ale_usd,
        "uncaptured_ale_share_pct": round(
            100.0 * summary.uncaptured_drift_ale_usd / summary.total_ale_usd, 2
        ),
        "resolution_floor_pct": summary.resolution_floor_pct,
        "drift_matrix": summary.drift_matrix,
    }
    _write("exp1_tier_drift_matrix.json", exp1)

    # Experiment 2: Fourth-Party Sub-Processor Concentration
    exp2 = {
        "experiment": "exp2_fourth_party_concentration",
        "concentration_warn_pct": policy.concentration_warn_pct,
        "top_subprocessor_id": summary.top_subprocessor_id,
        "top_subprocessor_share_pct": summary.top_subprocessor_share_pct,
        "subprocessors": [asdict(r) for r in summary.concentration_rows],
    }
    _write("exp2_fourth_party_concentration.json", exp2)

    # Experiment 3: TPRM Governance Strategy Trade-Off
    strategies = compare_tiering_strategies(vendors, policy)
    exp3 = {
        "experiment": "exp3_posture_tradeoff",
        "v010_naive_false_drift": naive_sum.benign_false_drift,
        "v010_naive_fp_rate_pct": naive_sum.benign_fp_rate_pct,
        "balanced_false_drift": summary.benign_false_drift,
        "benign_stable_total": summary.benign_stable_total,
        "benign_resolution_floor_pct": round(100.0 / summary.benign_stable_total, 2),
        "strategies": strategies,
    }
    _write("exp3_posture_tradeoff.json", exp3)

    # Experiment 4: Attestation Freshness Policy Sweep (180d, 270d, 365d, 540d)
    sweep_rows = []
    for days in (180, 270, 365, 540):
        p_mod = replace(policy, max_attestation_age_days=days)
        _, s_mod = evaluate_portfolio(vendors, p_mod, naive_subprocessor_penalty=False)
        sweep_rows.append(
            {
                "max_attestation_age_days": days,
                "stale_attestations": s_mod.stale_attestation_count,
                "mis_tiered_count": s_mod.mis_tiered_count,
                "mis_tiered_rate_pct": s_mod.mis_tiered_rate_pct,
                "uncaptured_drift_ale_usd": s_mod.uncaptured_drift_ale_usd,
            }
        )
    exp4 = {
        "experiment": "exp4_attestation_staleness_sweep",
        "sweep": sweep_rows,
    }
    _write("exp4_attestation_staleness_sweep.json", exp4)

    print(
        f"Experiments complete: {summary.mis_tiered_count}/{summary.total_vendors} mis-tiered "
        f"({summary.mis_tiered_rate_pct:.2f}%), T3->T1={summary.tier3_to_tier1_jumps}, "
        f"top sub={summary.top_subprocessor_id} ({summary.top_subprocessor_share_pct:.2f}%)."
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
