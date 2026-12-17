"""Property and regression tests for FAIR ALE tier-drift and concentration engine."""
from __future__ import annotations

import unittest

from tprm_fair.adapter import load_vendor_portfolio
from tprm_fair.config import load_policy
from tprm_fair.engine import compare_tiering_strategies, evaluate_portfolio, evaluate_vendor
from tprm_fair.models import VendorRecord


class TestFairEngine(unittest.TestCase):
    def setUp(self) -> None:
        self.policy = load_policy()
        self.vendors = load_vendor_portfolio()

    def test_regression_benign_cdn_archive_subprocessors_do_not_cause_tier_drift(self) -> None:
        """Pinned war-story regression test from v0.1.0 flat sub-processor penalty bug."""
        benign = VendorRecord(
            vendor_id="VND-9001",
            vendor_name="Marketing CDN Partner",
            domain="marketing_ops",
            onboarding_tier=3,
            data_class="INTERNAL",
            exposure_surface="internet_facing",
            privileged_api_write=False,
            attestation_age_days=120,
            mfa_enforced=True,
            subprocessors=("cdn-edge-1", "archive-vault"),
            expected_true_tier=3,
        )
        ev = evaluate_vendor(benign, self.policy, naive_subprocessor_penalty=False)
        self.assertEqual(ev.runtime_tier, 3)
        self.assertFalse(ev.drifted)

    def test_naive_v010_penalty_reproduces_12_benign_false_drifts(self) -> None:
        _, naive_sum = evaluate_portfolio(
            self.vendors, self.policy, naive_subprocessor_penalty=True
        )
        self.assertEqual(naive_sum.benign_false_drift, 12)
        self.assertEqual(naive_sum.benign_fp_rate_pct, 17.14)

    def test_balanced_engine_measures_exact_portfolio_drift_and_concentration(self) -> None:
        _, summary = evaluate_portfolio(
            self.vendors, self.policy, naive_subprocessor_penalty=False
        )
        self.assertEqual(summary.total_vendors, 120)
        self.assertEqual(summary.mis_tiered_count, 50)
        self.assertEqual(summary.mis_tiered_rate_pct, 41.67)
        self.assertEqual(summary.tier3_to_tier1_jumps, 8)
        self.assertEqual(summary.benign_false_drift, 0)
        self.assertEqual(summary.top_subprocessor_id, "cloud-alpha")
        self.assertEqual(summary.top_subprocessor_share_pct, 44.17)
        self.assertEqual(summary.resolution_floor_pct, 0.83)

    def test_data_scope_expansion_without_other_flags_still_records_reason(self) -> None:
        v = VendorRecord(
            vendor_id="VND-9002",
            vendor_name="Clean Scope Expansion Vendor",
            domain="clinical_data",
            onboarding_tier=3,
            data_class="ePHI",
            exposure_surface="internet_facing",
            privileged_api_write=False,
            attestation_age_days=90,
            mfa_enforced=True,
            subprocessors=(),
            expected_true_tier=2,
        )
        ev = evaluate_vendor(v, self.policy)
        self.assertTrue(ev.drifted)
        self.assertEqual(ev.drift_reasons, ("data_scope_expansion(ePHI)",))

    def test_compare_tiering_strategies_prices_uncaptured_ale_and_hours(self) -> None:
        rows = compare_tiering_strategies(self.vendors, self.policy)
        self.assertEqual(len(rows), 4)
        by_name = {r["strategy"]: r for r in rows}
        self.assertEqual(
            by_name["onboarding_questionnaire_only"]["uncaptured_drift_ale_usd"], 55144800.0
        )
        self.assertEqual(by_name["continuous_fair_drift_gate"]["uncaptured_drift_ale_usd"], 0.0)
        self.assertEqual(by_name["continuous_fair_drift_gate"]["benign_false_reassessments"], 0)
        self.assertEqual(
            by_name["naive_subprocessor_penalty_v010"]["benign_false_reassessments"], 12
        )
        self.assertGreater(
            by_name["annual_tier1_tier2_only_review"]["uncaptured_drift_ale_usd"], 0.0
        )
