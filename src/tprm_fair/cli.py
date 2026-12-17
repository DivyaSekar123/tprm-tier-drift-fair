"""CLI for tprm-tier-drift-fair with comparison tables and CI exit codes (0/1/2)."""
from __future__ import annotations

import argparse
from dataclasses import asdict
import json
from pathlib import Path
import sys

from tprm_fair.adapter import load_vendor_portfolio
from tprm_fair.config import load_policy
from tprm_fair.engine import evaluate_portfolio
from tprm_fair.models import PortfolioSummary
from tprm_fair.store import export_tprm_db


def format_comparison_table(summary: PortfolioSummary) -> str:
    lines = [
        "TPRM FAIR TIER-DRIFT & 4TH-PARTY CONCENTRATION REPORT",
        "=" * 78,
        f"Vendors: {summary.total_vendors} | Mis-tiered: {summary.mis_tiered_count} "
        f"({summary.mis_tiered_rate_pct:.2f}%) | Tier 3->1 jumps: {summary.tier3_to_tier1_jumps}",
        f"Total Portfolio ALE: ${summary.total_ale_usd:,.0f} | "
        f"Uncaptured Drift ALE: ${summary.uncaptured_drift_ale_usd:,.0f}",
        f"Benign stable false drift: {summary.benign_false_drift}/{summary.benign_stable_total} "
        f"({summary.benign_fp_rate_pct:.2f}%) | "
        f"Resolution floor: {summary.resolution_floor_pct:.2f}%",
        "-" * 78,
        f"{'Onboarding -> Runtime':<26} {'Vendors':>10} | {'Top Sub-Processors':<24} {'Share':>9}",
        "-" * 78,
    ]
    matrix_keys = ("T1->T1", "T2->T1", "T2->T2", "T3->T1", "T3->T2", "T3->T3")
    for idx, mkey in enumerate(matrix_keys):
        cnt = summary.drift_matrix.get(mkey, 0)
        if idx < len(summary.concentration_rows):
            crow = summary.concentration_rows[idx]
            sub_col = f"{crow.subprocessor_id:<24} {crow.portfolio_share_pct:>8.2f}%"
        else:
            sub_col = ""
        lines.append(f"{mkey:<26} {cnt:>10} | {sub_col}")
    lines.append("=" * 78)
    return "\n".join(lines)


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="tprm-fair",
        description="FAIR-based TPRM tier-drift and 4th-party concentration analyzer.",
    )
    sub = parser.add_subparsers(dest="command", required=True)
    audit = sub.add_parser("audit", help="Evaluate vendor portfolio for tier drift and FAIR ALE.")
    audit.add_argument(
        "--portfolio", type=Path, default=None, help="Path to vendor portfolio JSON."
    )
    audit.add_argument("--policy", type=Path, default=None, help="Path to FAIR policy JSON.")
    audit.add_argument("--domain", type=str, default=None, help="Filter to a single domain.")
    audit.add_argument("--compare", action="store_true", help="Print tier-drift comparison table.")
    audit.add_argument("--strict", action="store_true", help="Exit 1 if drift rate exceeds policy.")
    audit.add_argument("--export-db", type=Path, default=None, help="Export SQLite audit database.")
    audit.add_argument("--export-json", type=Path, default=None, help="Export JSON summary report.")
    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    if args.command != "audit":
        return 2

    try:
        policy = load_policy(args.policy)
        vendors = load_vendor_portfolio(args.portfolio)
        if args.domain:
            vendors = [v for v in vendors if v.domain == args.domain]
            if not vendors:
                raise ValueError(f"No vendors matched domain '{args.domain}'")
    except ValueError as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 2

    evaluations, summary = evaluate_portfolio(vendors, policy)
    if args.export_db:
        export_tprm_db(args.export_db, evaluations)
    if args.export_json:
        args.export_json.parent.mkdir(parents=True, exist_ok=True)
        payload = {
            "summary": asdict(summary),
            "drifted_vendors": [
                {
                    "vendor_id": ev.vendor.vendor_id,
                    "vendor_name": ev.vendor.vendor_name,
                    "onboarding_tier": ev.vendor.onboarding_tier,
                    "runtime_tier": ev.runtime_tier,
                    "ale_usd": ev.ale_usd,
                    "drift_reasons": list(ev.drift_reasons),
                }
                for ev in evaluations
                if ev.drifted
            ],
        }
        args.export_json.write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")

    if args.compare or not args.export_json:
        print(format_comparison_table(summary))

    enforce = args.strict or policy.strict_mode
    if enforce and summary.mis_tiered_rate_pct > policy.max_mis_tiered_rate_pct:
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
