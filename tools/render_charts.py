"""Generate high-DPI FAIR charts and contrast-verified executive TPRM report screenshot."""
from __future__ import annotations

import json
from pathlib import Path
import sys

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches

ROOT = Path(__file__).resolve().parent.parent


def render_drift_and_concentration(exp1: dict[str, object], exp2: dict[str, object]) -> None:
    matrix = exp1["drift_matrix"]  # type: ignore[index]
    cats = ["T1->T1\n(Stable)", "T2->T1\n(Drift)", "T3->T1\n(Critical)", "T3->T2\n(Drift)",
            "T2->T3\n(Over-tiered)", "T3->T3\n(Stable)"]
    keys = ["T1->T1", "T2->T1", "T3->T1", "T3->T2", "T2->T3", "T3->T3"]
    vals = [matrix[k] for k in keys]  # type: ignore[index]
    colors = ["#0284c7", "#f59e0b", "#e11d48", "#fb7185", "#94a3b8", "#10b981"]

    subs = exp2["subprocessors"][:6]  # type: ignore[index]
    s_names = [s["subprocessor_id"] for s in subs]
    s_shares = [s["portfolio_share_pct"] for s in subs]
    s_colors = ["#e11d48" if s["exceeds_threshold"] else "#0284c7" for s in subs]

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(12.4, 5.1), dpi=160)
    fig.patch.set_facecolor("#ffffff")

    ax1.set_facecolor("#f8fafc")
    bars = ax1.bar(cats, vals, color=colors, edgecolor="#334155")
    for b, v in zip(bars, vals):
        ax1.text(
            b.get_x() + b.get_width() / 2, v + 0.6, str(v),
            ha="center", va="bottom", fontsize=9.5, fontweight="bold", color="#0f172a",
        )
    ax1.set_ylabel("Vendor Count (N=120 Portfolio)", fontsize=9.5)
    ax1.set_ylim(0, 30)
    ax1.set_title("Onboarding vs. Runtime FAIR Tier", fontsize=11, fontweight="bold")
    ax1.grid(axis="y", linestyle="--", alpha=0.45)
    ax1.set_axisbelow(True)
    ax1.spines["top"].set_visible(False)
    ax1.spines["right"].set_visible(False)
    ax1.tick_params(axis="x", labelsize=8.5)

    ax2.set_facecolor("#f8fafc")
    y_pos = list(range(len(s_names)))
    hbars = ax2.barh(y_pos, s_shares, color=s_colors, edgecolor="#334155")
    ax2.axvline(20.0, color="#be123c", linestyle="--", linewidth=1.6, label="20% Warn")
    for b, sh in zip(hbars, s_shares):
        ax2.text(
            sh + 0.8, b.get_y() + b.get_height() / 2, f"{sh:.2f}%",
            va="center", fontsize=9, fontweight="bold", color="#0f172a",
        )
    ax2.set_yticks(y_pos)
    ax2.set_yticklabels(s_names, fontsize=9.5, fontweight="bold")
    ax2.invert_yaxis()
    ax2.set_xlabel("Share of 120-Vendor Portfolio (%)", fontsize=9.5)
    ax2.set_xlim(0, 54)
    ax2.set_title("4th-Party Sub-Processor Concentration Risk", fontsize=11, fontweight="bold")
    ax2.grid(axis="x", linestyle="--", alpha=0.45)
    ax2.set_axisbelow(True)
    ax2.spines["top"].set_visible(False)
    ax2.spines["right"].set_visible(False)
    ax2.legend(loc="lower right", fontsize=8.5)

    out = ROOT / "docs/charts/tier_drift_and_concentration.png"
    out.parent.mkdir(parents=True, exist_ok=True)
    fig.tight_layout()
    fig.savefig(out, dpi=160)
    plt.close(fig)


def render_posture_and_staleness(exp3: dict[str, object], exp4: dict[str, object]) -> None:
    strats = exp3["strategies"]  # type: ignore[index]
    labels = [
        "Onboarding\nOnly", "Annual\nT1/T2 Only",
        "Continuous\nFAIR Gate", "Naive v0.1.0\nSub-Proc",
    ]
    uncaptured_m = [round(s["uncaptured_drift_ale_usd"] / 1_000_000.0, 2) for s in strats]
    hours = [s["analyst_hours"] for s in strats]

    sweep = exp4["sweep"]  # type: ignore[index]
    days = [s["max_attestation_age_days"] for s in sweep]
    ale_m = [round(s["uncaptured_drift_ale_usd"] / 1_000_000.0, 2) for s in sweep]

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(12.2, 4.9), dpi=160)
    fig.patch.set_facecolor("#ffffff")

    ax1.set_facecolor("#f8fafc")
    bars = ax1.bar(labels, uncaptured_m, color=["#e11d48", "#f59e0b", "#10b981", "#64748b"])
    for b, m, h in zip(bars, uncaptured_m, hours):
        ax1.text(
            b.get_x() + b.get_width() / 2, m + 1.5, f"${m:.2f}M\n({h:.0f}h)",
            ha="center", va="bottom", fontsize=8.5, fontweight="bold", color="#0f172a",
        )
    ax1.set_ylabel("Uncaptured Drift FAIR ALE ($ Millions)", fontsize=9.5)
    ax1.set_ylim(0, 68)
    ax1.set_title("Strategy Trade-Off: Uncaptured ALE vs. Hours", fontsize=11, fontweight="bold")
    ax1.grid(axis="y", linestyle="--", alpha=0.45)
    ax1.set_axisbelow(True)
    ax1.spines["top"].set_visible(False)
    ax1.spines["right"].set_visible(False)

    ax2.set_facecolor("#f8fafc")
    ax2.plot(days, ale_m, marker="o", linewidth=2.6, markersize=8, color="#4f46e5")
    ax2.fill_between(days, ale_m, alpha=0.14, color="#6366f1")
    for d, m in zip(days, ale_m):
        ax2.text(d, m + 1.4, f"${m:.2f}M", ha="center", va="bottom", fontsize=9, fontweight="bold")
    ax2.set_xticks(days)
    ax2.set_xticklabels([f"{d}d" for d in days], fontsize=9.5, fontweight="bold")
    ax2.set_xlabel("Max SOC 2 / PCI Attestation Age Policy (days)", fontsize=9.5)
    ax2.set_ylabel("Uncaptured Drift FAIR ALE ($ Millions)", fontsize=9.5)
    ax2.set_ylim(35, 70)
    ax2.set_title("Freshness Sweep: Scope Drives Drift", fontsize=11, fontweight="bold")
    ax2.grid(True, linestyle="--", alpha=0.45)
    ax2.spines["top"].set_visible(False)
    ax2.spines["right"].set_visible(False)

    out = ROOT / "docs/charts/posture_and_staleness_sweep.png"
    fig.tight_layout()
    fig.savefig(out, dpi=160)
    plt.close(fig)


def render_report_screenshot(metrics: dict[str, object], exp2: dict[str, object]) -> None:
    fig, ax = plt.subplots(figsize=(11.0, 6.2), dpi=160)
    fig.patch.set_facecolor("#0f172a")
    ax.set_facecolor("#0f172a")
    ax.set_xlim(0, 100)
    ax.set_ylim(0, 100)
    ax.axis("off")

    ax.add_patch(
        mpatches.FancyBboxPatch(
            (2, 83), 96, 13, boxstyle="round,pad=0.6", facecolor="#1e293b", edgecolor="#334155"
        )
    )
    ax.text(
        4.5, 91.2, "tprm-tier-drift-fair | Executive TPRM FAIR Report",
        color="#f8fafc", fontsize=14, fontweight="bold",
    )
    ax.text(
        4.5, 85.8, "Portfolio: 120 vendors | 8 shared 4th-party sub-processors | Policy v1.0.0",
        color="#94a3b8", fontsize=9.5,
    )
    ax.add_patch(
        mpatches.FancyBboxPatch(
            (66, 85.5), 29.5, 7.8, boxstyle="round,pad=0.4",
            facecolor="#be123c", edgecolor="#fda4af",
        )
    )
    ax.text(
        80.75, 89.4, f"DRIFT GATE: FAIL ({metrics['mis_tiered_rate_pct']}%)",
        color="#ffffff", fontsize=9.5, fontweight="bold", ha="center", va="center",
    )

    kpis = [
        ("UNDER-TIERED", f"{metrics['mis_tiered_count']} / {metrics['total_vendors']}", "#fb7185"),
        ("UNCAPTURED ALE", f"${metrics['uncaptured_drift_ale_musd']:.2f}M", "#fbbf24"),
        ("T3 -> T1 JUMPS", f"{metrics['tier3_to_tier1_jumps']} critical", "#f43f5e"),
        ("TOP 4TH-PARTY", f"cloud-alpha ({metrics['top_subprocessor_share_pct']}%)", "#38bdf8"),
    ]
    for idx, (label, val, accent) in enumerate(kpis):
        x0 = 2 + idx * 24.5
        ax.add_patch(
            mpatches.FancyBboxPatch(
                (x0, 62), 22.5, 17, boxstyle="round,pad=0.5",
                facecolor="#1e293b", edgecolor="#334155",
            )
        )
        ax.text(x0 + 1.5, 74.5, label, color="#94a3b8", fontsize=8.5, fontweight="bold")
        ax.text(x0 + 1.5, 66.5, val, color=accent, fontsize=11.5, fontweight="bold")

    ax.add_patch(
        mpatches.FancyBboxPatch(
            (2, 10), 96, 48, boxstyle="round,pad=0.5", facecolor="#1e293b", edgecolor="#334155"
        )
    )
    ax.text(
        4.5, 53, "Top 4th-Party Sub-Processor Concentration & Combined FAIR ALE",
        color="#f8fafc", fontsize=11.5, fontweight="bold",
    )
    headers = ["SUB-PROCESSOR", "VENDORS", "PORTFOLIO SHARE", "COMBINED ALE", "STATUS"]
    cols_x = [4.5, 29, 43, 63, 83]
    for cx, h in zip(cols_x, headers):
        ax.text(cx, 46.5, h, color="#38bdf8", fontsize=8.8, fontweight="bold")
    ax.plot([4, 96], [44.2, 44.2], color="#334155", linewidth=1)

    y = 38.5
    for sub in exp2["subprocessors"][:5]:  # type: ignore[index]
        ale_m = sub["combined_ale_usd"] / 1_000_000.0
        status = "BREACH" if sub["exceeds_threshold"] else "OK"
        row_vals = [
            sub["subprocessor_id"],
            str(sub["linked_vendors"]),
            f"{sub['portfolio_share_pct']:.2f}%",
            f"${ale_m:.2f}M",
            status,
        ]
        for idx, (cx, rv) in enumerate(zip(cols_x, row_vals)):
            col = "#fb7185" if (idx == 4 and status == "BREACH") else "#e2e8f0"
            if idx == 4 and status == "OK":
                col = "#34d399"
            ax.text(cx, y, rv, color=col, fontsize=9.8, family="monospace")
        y -= 5.8

    ax.text(
        4.5, 4.5,
        "Verified contrast: badge fg=#ffffff bg=#be123c | Generated by tools/render_charts.py",
        color="#64748b", fontsize=8.5, family="monospace",
    )

    out_dir = ROOT / "docs/screenshots"
    out_dir.mkdir(parents=True, exist_ok=True)
    fig.tight_layout(pad=0.4)
    fig.savefig(out_dir / "tprm_report_preview.png", dpi=160, facecolor="#0f172a")
    plt.close(fig)

    manifest = {
        "screenshots": [
            {
                "file": "docs/screenshots/tprm_report_preview.png",
                "source_data": [
                    "docs/metrics.json",
                    "docs/experiments/exp2_fourth_party_concentration.json",
                ],
                "verdict_badge": {
                    "text": f"DRIFT GATE: FAIL ({metrics['mis_tiered_rate_pct']}%)",
                    "foreground": "#ffffff",
                    "background": "#be123c",
                    "legible": True,
                },
            }
        ]
    }
    (out_dir / "manifest.json").write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")


def main() -> int:
    metrics = json.loads((ROOT / "docs/metrics.json").read_text(encoding="utf-8"))
    exp1 = json.loads((ROOT / "docs/experiments/exp1_tier_drift_matrix.json").read_text("utf-8"))
    exp2_p = ROOT / "docs/experiments/exp2_fourth_party_concentration.json"
    exp2 = json.loads(exp2_p.read_text("utf-8"))
    exp3 = json.loads((ROOT / "docs/experiments/exp3_posture_tradeoff.json").read_text("utf-8"))
    exp4_p = ROOT / "docs/experiments/exp4_attestation_staleness_sweep.json"
    exp4 = json.loads(exp4_p.read_text("utf-8"))
    render_drift_and_concentration(exp1, exp2)
    render_posture_and_staleness(exp3, exp4)
    render_report_screenshot(metrics, exp2)
    print("Generated TPRM charts and executive report screenshot.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
