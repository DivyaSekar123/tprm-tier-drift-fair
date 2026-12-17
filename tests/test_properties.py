"""Parameterized invariant and determinism tests across the 120-vendor portfolio."""
from __future__ import annotations

import unittest

from tprm_fair.adapter import load_vendor_portfolio
from tprm_fair.config import load_policy
from tprm_fair.engine import evaluate_portfolio, evaluate_vendor


class TestFairInvariants(unittest.TestCase):
    def setUp(self) -> None:
        self.policy = load_policy()
        self.vendors = load_vendor_portfolio()

    def test_portfolio_evaluation_is_strictly_deterministic(self) -> None:
        _, s1 = evaluate_portfolio(self.vendors, self.policy)
        _, s2 = evaluate_portfolio(self.vendors, self.policy)
        self.assertEqual(s1, s2)

    def test_drift_matrix_cells_sum_to_total_vendor_count(self) -> None:
        _, summary = evaluate_portfolio(self.vendors, self.policy)
        self.assertEqual(sum(summary.drift_matrix.values()), summary.total_vendors)

    def test_uncaptured_drift_ale_never_exceeds_total_portfolio_ale(self) -> None:
        _, summary = evaluate_portfolio(self.vendors, self.policy)
        self.assertLessEqual(summary.uncaptured_drift_ale_usd, summary.total_ale_usd)
        self.assertGreater(summary.uncaptured_drift_ale_usd, 0.0)


def _make_vendor_property_test(vendor_idx: int):
    def _test(self: TestFairInvariants) -> None:
        v = self.vendors[vendor_idx]
        ev = evaluate_vendor(v, self.policy)
        self.assertGreaterEqual(ev.vulnerability, 0.25)
        self.assertLessEqual(ev.vulnerability, 1.0)
        self.assertGreater(ev.ale_usd, 0.0)
        if v.expected_true_tier == v.onboarding_tier:
            self.assertFalse(ev.drifted, f"Stable vendor {v.vendor_id} should not drift upward")
    return _test


for _idx in range(0, 120, 2):
    setattr(
        TestFairInvariants,
        f"test_vendor_fair_contract_index_{_idx:03d}",
        _make_vendor_property_test(_idx),
    )
