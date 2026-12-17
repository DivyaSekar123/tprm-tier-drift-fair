"""Collect verified measurements from coverage.json and docs/experiments into docs/metrics.json."""
from __future__ import annotations

import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parent.parent


def main() -> int:
    cov = json.loads((ROOT / "coverage.json").read_text(encoding="utf-8"))
    exp1 = json.loads((ROOT / "docs/experiments/exp1_tier_drift_matrix.json").read_text("utf-8"))
    exp2_p = ROOT / "docs/experiments/exp2_fourth_party_concentration.json"
    exp2 = json.loads(exp2_p.read_text("utf-8"))
    exp3 = json.loads((ROOT / "docs/experiments/exp3_posture_tradeoff.json").read_text("utf-8"))
    exp4_p = ROOT / "docs/experiments/exp4_attestation_staleness_sweep.json"
    exp4 = json.loads(exp4_p.read_text("utf-8"))

    top_sub = exp2["subprocessors"][0]
    sweep_by_d = {s["max_attestation_age_days"]: s for s in exp4["sweep"]}
    strat_by_name = {s["strategy"]: s for s in exp3["strategies"]}

    uncaptured_m = round(exp1["uncaptured_drift_ale_usd"] / 1_000_000.0, 2)
    total_m = round(exp1["total_ale_usd"] / 1_000_000.0, 2)
    t3_missed_m = round(
        strat_by_name["annual_tier1_tier2_only_review"]["uncaptured_drift_ale_usd"] / 1_000_000.0,
        2,
    )

    metrics = {
        "repository": "tprm-tier-drift-fair",
        "tests_run": cov["tests_run"],
        "line_coverage_pct": cov["line_coverage_pct"],
        "total_vendors": exp1["total_vendors"],
        "mis_tiered_count": exp1["mis_tiered_count"],
        "mis_tiered_rate_pct": exp1["mis_tiered_rate_pct"],
        "tier3_to_tier1_jumps": exp1["tier3_to_tier1_jumps"],
        "stale_attestation_count": exp1["stale_attestation_count"],
        "total_ale_musd": total_m,
        "uncaptured_drift_ale_musd": uncaptured_m,
        "uncaptured_ale_share_pct": exp1["uncaptured_ale_share_pct"],
        "annual_t12_missed_ale_musd": t3_missed_m,
        "resolution_floor_pct": exp1["resolution_floor_pct"],
        "top_subprocessor_id": top_sub["subprocessor_id"],
        "top_subprocessor_vendors": top_sub["linked_vendors"],
        "top_subprocessor_share_pct": top_sub["portfolio_share_pct"],
        "v010_naive_false_drift": exp3["v010_naive_false_drift"],
        "v010_naive_fp_rate_pct": exp3["v010_naive_fp_rate_pct"],
        "balanced_false_drift": exp3["balanced_false_drift"],
        "benign_resolution_floor_pct": exp3["benign_resolution_floor_pct"],
        "stale_180d_mis_tiered": sweep_by_d[180]["mis_tiered_count"],
        "stale_540d_mis_tiered": sweep_by_d[540]["mis_tiered_count"],
        "readme_anchors": [
            f"{exp1['total_vendors']} enterprise vendors",
            f"{exp1['mis_tiered_count']} under-tiered vendors",
            f"{exp1['mis_tiered_rate_pct']}% of portfolio",
            f"{exp1['tier3_to_tier1_jumps']} critical Tier 3 to Tier 1 jumps",
            f"${uncaptured_m:.2f}M uncaptured FAIR ALE",
            f"{exp1['uncaptured_ale_share_pct']}% of total portfolio ALE",
            (
                f"{top_sub['subprocessor_id']} "
                f"({top_sub['linked_vendors']} vendors, {top_sub['portfolio_share_pct']}%)"
            ),
            f"{exp3['v010_naive_false_drift']}/70 benign stable vendors",
            f"{exp1['resolution_floor_pct']}% resolution floor",
            f"{exp3['benign_resolution_floor_pct']}% benign FP floor",
            f"{sweep_by_d[180]['mis_tiered_count']} mis-tiered at 180d",
            f"{sweep_by_d[540]['mis_tiered_count']} at 540d",
            f"{cov['tests_run']} tests",
            f"{cov['line_coverage_pct']}% line coverage",
        ],
    }
    (ROOT / "docs" / "metrics.json").write_text(json.dumps(metrics, indent=2) + "\n", "utf-8")
    print(f"Collected {len(metrics['readme_anchors'])} anchored metrics into docs/metrics.json.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
