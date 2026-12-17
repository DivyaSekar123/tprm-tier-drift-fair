"""Property tests for offline vendor portfolio wire adapter validation."""
from __future__ import annotations

import json
from pathlib import Path
import tempfile
import unittest

from tprm_fair.adapter import load_vendor_portfolio
from tprm_fair.fixtures import write_committed_fixtures


class TestVendorAdapter(unittest.TestCase):
    def test_default_portfolio_loads_120_vendors(self) -> None:
        vendors = load_vendor_portfolio()
        self.assertEqual(len(vendors), 120)
        self.assertEqual(vendors[0].vendor_id, "VND-0001")
        self.assertEqual(vendors[-1].vendor_id, "VND-0120")

    def test_missing_portfolio_file_raises_value_error(self) -> None:
        with self.assertRaises(ValueError):
            load_vendor_portfolio(Path("/tmp/missing_portfolio_999.json"))

    def test_malformed_json_raises_value_error(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            p = Path(tmp) / "bad.json"
            p.write_text("{broken", encoding="utf-8")
            with self.assertRaises(ValueError):
                load_vendor_portfolio(p)

    def test_empty_portfolio_list_raises_value_error(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            p = Path(tmp) / "empty.json"
            p.write_text("[]", encoding="utf-8")
            with self.assertRaises(ValueError):
                load_vendor_portfolio(p)

    def test_non_object_entry_raises_value_error(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            p = Path(tmp) / "bad_item.json"
            p.write_text('["bad"]', encoding="utf-8")
            with self.assertRaises(ValueError):
                load_vendor_portfolio(p)

    def test_missing_required_keys_raises_value_error(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            p = Path(tmp) / "partial.json"
            p.write_text('[{"vendor_id": "VND-1"}]', encoding="utf-8")
            with self.assertRaises(ValueError):
                load_vendor_portfolio(p)

    def test_invalid_onboarding_tier_raises_value_error(self) -> None:
        sample = json.loads(
            (Path(__file__).resolve().parents[1] / "data" / "vendor_portfolio.json").read_text(
                "utf-8"
            )
        )[0]
        sample["onboarding_tier"] = 9
        with tempfile.TemporaryDirectory() as tmp:
            p = Path(tmp) / "tier.json"
            p.write_text(json.dumps([sample]), encoding="utf-8")
            with self.assertRaises(ValueError):
                load_vendor_portfolio(p)

    def test_unknown_data_class_raises_value_error(self) -> None:
        sample = json.loads(
            (Path(__file__).resolve().parents[1] / "data" / "vendor_portfolio.json").read_text(
                "utf-8"
            )
        )[0]
        sample["data_class"] = "TOP_SECRET"
        with tempfile.TemporaryDirectory() as tmp:
            p = Path(tmp) / "dc.json"
            p.write_text(json.dumps([sample]), encoding="utf-8")
            with self.assertRaises(ValueError):
                load_vendor_portfolio(p)

    def test_unknown_exposure_surface_raises_value_error(self) -> None:
        sample = json.loads(
            (Path(__file__).resolve().parents[1] / "data" / "vendor_portfolio.json").read_text(
                "utf-8"
            )
        )[0]
        sample["exposure_surface"] = "satellite"
        with tempfile.TemporaryDirectory() as tmp:
            p = Path(tmp) / "exp.json"
            p.write_text(json.dumps([sample]), encoding="utf-8")
            with self.assertRaises(ValueError):
                load_vendor_portfolio(p)

    def test_negative_attestation_age_raises_value_error(self) -> None:
        sample = json.loads(
            (Path(__file__).resolve().parents[1] / "data" / "vendor_portfolio.json").read_text(
                "utf-8"
            )
        )[0]
        sample["attestation_age_days"] = -5
        with tempfile.TemporaryDirectory() as tmp:
            p = Path(tmp) / "neg.json"
            p.write_text(json.dumps([sample]), encoding="utf-8")
            with self.assertRaises(ValueError):
                load_vendor_portfolio(p)

    def test_write_committed_fixtures_round_trips_cleanly(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            p = write_committed_fixtures(Path(tmp))
            self.assertEqual(len(load_vendor_portfolio(p)), 120)
