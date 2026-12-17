"""Deterministic FAIR ALE tier-drift and 4th-party concentration evaluator."""
from __future__ import annotations

from tprm_fair.models import (
    ConcentrationRow,
    FairPolicy,
    PortfolioSummary,
    VendorEvaluation,
    VendorRecord,
)

REGULATED_CLASSES = {"ePHI", "CDE", "PII"}


def evaluate_vendor(
    vendor: VendorRecord,
    policy: FairPolicy,
    naive_subprocessor_penalty: bool = False,
) -> VendorEvaluation:
    tef = policy.base_tef_by_exposure[vendor.exposure_surface]
    loss_mag = policy.loss_magnitude_by_data_usd[vendor.data_class]

    vuln = 0.25
    reasons: list[str] = []
    if vendor.privileged_api_write:
        vuln += 0.22
        reasons.append("privileged_api_write")
    if vendor.attestation_age_days > policy.max_attestation_age_days:
        vuln += 0.25
        reasons.append(f"stale_attestation({vendor.attestation_age_days}d)")
    if not vendor.mfa_enforced:
        vuln += 0.20
        reasons.append("missing_mfa")

    if vendor.subprocessors:
        if naive_subprocessor_penalty:
            vuln += 0.85
            reasons.append("subprocessor_chain")
        elif vendor.data_class in REGULATED_CLASSES or vendor.privileged_api_write:
            vuln += 0.15
            reasons.append("regulated_subprocessor_chain")

    vuln = min(1.0, round(vuln, 4))
    ale_usd = round(tef * vuln * loss_mag, 2)

    if ale_usd >= policy.tier1_ale_threshold_usd:
        runtime_tier = 1
    elif ale_usd >= policy.tier2_ale_threshold_usd:
        runtime_tier = 2
    else:
        runtime_tier = 3

    drifted = runtime_tier < vendor.onboarding_tier
    critical_jump = vendor.onboarding_tier == 3 and runtime_tier == 1
    if drifted and not reasons:
        reasons.append(f"data_scope_expansion({vendor.data_class})")

    return VendorEvaluation(
        vendor=vendor,
        tef=tef,
        vulnerability=vuln,
        loss_magnitude_usd=loss_mag,
        ale_usd=ale_usd,
        runtime_tier=runtime_tier,
        drifted=drifted,
        critical_jump=critical_jump,
        drift_reasons=tuple(reasons),
    )


def evaluate_portfolio(
    vendors: list[VendorRecord],
    policy: FairPolicy,
    naive_subprocessor_penalty: bool = False,
) -> tuple[list[VendorEvaluation], PortfolioSummary]:
    evals = [
        evaluate_vendor(v, policy, naive_subprocessor_penalty=naive_subprocessor_penalty)
        for v in vendors
    ]
    total = len(evals)
    mis_tiered = sum(1 for e in evals if e.drifted)
    mis_rate = round(100.0 * mis_tiered / total, 2) if total else 0.0
    t3_to_t1 = sum(1 for e in evals if e.critical_jump)
    stale = sum(1 for e in evals if e.vendor.attestation_age_days > policy.max_attestation_age_days)
    total_ale = round(sum(e.ale_usd for e in evals), 2)
    uncaptured_ale = round(sum(e.ale_usd for e in evals if e.drifted), 2)
    res_floor = round(100.0 / total, 2) if total else 0.0

    benign_stable = [e for e in evals if e.vendor.expected_true_tier == e.vendor.onboarding_tier]
    benign_fp = sum(1 for e in benign_stable if e.drifted)
    benign_fp_rate = round(100.0 * benign_fp / len(benign_stable), 2) if benign_stable else 0.0

    matrix: dict[str, int] = {}
    for o_t in (1, 2, 3):
        for r_t in (1, 2, 3):
            matrix[f"T{o_t}->T{r_t}"] = sum(
                1 for e in evals if e.vendor.onboarding_tier == o_t and e.runtime_tier == r_t
            )

    sub_map: dict[str, list[VendorEvaluation]] = {}
    for ev in evals:
        for sub in ev.vendor.subprocessors:
            sub_map.setdefault(sub, []).append(ev)

    conc_rows: list[ConcentrationRow] = []
    for sub_id, linked in sub_map.items():
        share = round(100.0 * len(linked) / total, 2) if total else 0.0
        comb_ale = round(sum(e.ale_usd for e in linked), 2)
        conc_rows.append(
            ConcentrationRow(
                subprocessor_id=sub_id,
                linked_vendors=len(linked),
                portfolio_share_pct=share,
                combined_ale_usd=comb_ale,
                exceeds_threshold=share >= policy.concentration_warn_pct,
            )
        )
    conc_rows.sort(key=lambda r: (-r.linked_vendors, -r.combined_ale_usd, r.subprocessor_id))
    top_id = conc_rows[0].subprocessor_id if conc_rows else "none"
    top_share = conc_rows[0].portfolio_share_pct if conc_rows else 0.0

    summary = PortfolioSummary(
        total_vendors=total,
        mis_tiered_count=mis_tiered,
        mis_tiered_rate_pct=mis_rate,
        tier3_to_tier1_jumps=t3_to_t1,
        stale_attestation_count=stale,
        total_ale_usd=total_ale,
        uncaptured_drift_ale_usd=uncaptured_ale,
        resolution_floor_pct=res_floor,
        benign_stable_total=len(benign_stable),
        benign_false_drift=benign_fp,
        benign_fp_rate_pct=benign_fp_rate,
        top_subprocessor_id=top_id,
        top_subprocessor_share_pct=top_share,
        concentration_rows=tuple(conc_rows),
        drift_matrix=matrix,
    )
    return evals, summary


def compare_tiering_strategies(
    vendors: list[VendorRecord],
    policy: FairPolicy,
) -> list[dict[str, object]]:
    """Compare 4 TPRM strategies on uncaptured drift ALE vs false-positive reassessments."""
    evals_bal, sum_bal = evaluate_portfolio(vendors, policy, naive_subprocessor_penalty=False)
    evals_naive, sum_naive = evaluate_portfolio(vendors, policy, naive_subprocessor_penalty=True)
    hrs = policy.reassessment_hours_per_vendor

    # Annual Tier 1 & 2 review catches T2->T1 drift but misses all Tier 3 -> Tier 1/2 jumps
    t3_missed = [e for e in evals_bal if e.drifted and e.vendor.onboarding_tier == 3]
    t2_caught = [e for e in evals_bal if e.drifted and e.vendor.onboarding_tier == 2]

    return [
        {
            "strategy": "onboarding_questionnaire_only",
            "reassessments_triggered": 0,
            "uncaptured_drift_ale_usd": sum_bal.uncaptured_drift_ale_usd,
            "benign_false_reassessments": 0,
            "analyst_hours": 0.0,
        },
        {
            "strategy": "annual_tier1_tier2_only_review",
            "reassessments_triggered": len(t2_caught),
            "uncaptured_drift_ale_usd": round(sum(e.ale_usd for e in t3_missed), 2),
            "benign_false_reassessments": 0,
            "analyst_hours": round(len(t2_caught) * hrs, 1),
        },
        {
            "strategy": "continuous_fair_drift_gate",
            "reassessments_triggered": sum_bal.mis_tiered_count,
            "uncaptured_drift_ale_usd": 0.0,
            "benign_false_reassessments": sum_bal.benign_false_drift,
            "analyst_hours": round(sum_bal.mis_tiered_count * hrs, 1),
        },
        {
            "strategy": "naive_subprocessor_penalty_v010",
            "reassessments_triggered": sum_naive.mis_tiered_count,
            "uncaptured_drift_ale_usd": 0.0,
            "benign_false_reassessments": sum_naive.benign_false_drift,
            "analyst_hours": round(sum_naive.mis_tiered_count * hrs, 1),
        },
    ]
