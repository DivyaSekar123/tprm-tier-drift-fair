"""Property tests for configs/policy.json loading and boundary validation."""
from __future__ import annotations

import json
from pathlib import Path
import tempfile
import unittest

from tprm_fair.config import load_policy


class TestFairPolicyConfig(unittest.TestCase):
    def test_default_policy_loads_with_expected_fair_thresholds(self) -> None:
        policy = load_policy()
        self.assertEqual(policy.policy_version, "1.0.0")
        self.assertFalse(policy.strict_mode)
        self.assertEqual(policy.tier1_ale_threshold_usd, 750000.0)
        self.assertEqual(policy.tier2_ale_threshold_usd, 200000.0)
        self.assertEqual(policy.max_attestation_age_days, 365)

    def test_missing_policy_file_raises_value_error(self) -> None:
        with self.assertRaises(ValueError):
            load_policy(Path("/tmp/missing_tprm_policy_999.json"))

    def test_missing_required_keys_raises_value_error(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            p = Path(tmp) / "bad.json"
            p.write_text(json.dumps({"policy_version": "1.0.0"}), encoding="utf-8")
            with self.assertRaises(ValueError):
                load_policy(p)

    def test_inverted_tier_thresholds_raise_value_error(self) -> None:
        base = json.loads(
            (Path(__file__).resolve().parents[1] / "configs" / "policy.json").read_text("utf-8")
        )
        base["tier1_ale_threshold_usd"] = 100000.0
        with tempfile.TemporaryDirectory() as tmp:
            p = Path(tmp) / "inv.json"
            p.write_text(json.dumps(base), encoding="utf-8")
            with self.assertRaises(ValueError):
                load_policy(p)

    def test_non_positive_attestation_age_raises_value_error(self) -> None:
        base = json.loads(
            (Path(__file__).resolve().parents[1] / "configs" / "policy.json").read_text("utf-8")
        )
        base["max_attestation_age_days"] = 0
        with tempfile.TemporaryDirectory() as tmp:
            p = Path(tmp) / "age.json"
            p.write_text(json.dumps(base), encoding="utf-8")
            with self.assertRaises(ValueError):
                load_policy(p)

    def test_invalid_max_mis_tiered_rate_raises_value_error(self) -> None:
        base = json.loads(
            (Path(__file__).resolve().parents[1] / "configs" / "policy.json").read_text("utf-8")
        )
        base["max_mis_tiered_rate_pct"] = 120.0
        with tempfile.TemporaryDirectory() as tmp:
            p = Path(tmp) / "rate.json"
            p.write_text(json.dumps(base), encoding="utf-8")
            with self.assertRaises(ValueError):
                load_policy(p)
