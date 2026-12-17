"""Property tests for CLI exit codes, JSON export, and SQLite analytical views."""
from __future__ import annotations

import io
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from tprm_fair.adapter import load_vendor_portfolio
from tprm_fair.cli import main
from tprm_fair.config import load_policy
from tprm_fair.engine import evaluate_portfolio
from tprm_fair.store import export_tprm_db, query_view


class TestCliAndStore(unittest.TestCase):
    def test_cli_compare_exits_zero_in_advisory_mode(self) -> None:
        buf = io.StringIO()
        with patch("sys.stdout", buf):
            code = main(["audit", "--compare"])
        self.assertEqual(code, 0)
        self.assertIn("41.67%", buf.getvalue())
        self.assertIn("cloud-alpha", buf.getvalue())

    def test_cli_strict_mode_exits_one_when_drift_exceeds_policy(self) -> None:
        buf = io.StringIO()
        with patch("sys.stdout", buf):
            code = main(["audit", "--strict"])
        self.assertEqual(code, 1)

    def test_cli_unknown_domain_exits_two(self) -> None:
        err = io.StringIO()
        with patch("sys.stderr", err):
            code = main(["audit", "--domain", "nonexistent_domain"])
        self.assertEqual(code, 2)
        self.assertIn("ERROR:", err.getvalue())

    def test_cli_single_domain_filter_reports_24_vendors(self) -> None:
        buf = io.StringIO()
        with patch("sys.stdout", buf):
            code = main(["audit", "--domain", "claims_processing", "--compare"])
        self.assertEqual(code, 0)
        self.assertIn("Vendors: 24", buf.getvalue())

    def test_cli_exports_sqlite_views_and_json_summary(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            db_p = Path(tmp) / "tprm.sqlite3"
            js_p = Path(tmp) / "tprm.json"
            buf = io.StringIO()
            with patch("sys.stdout", buf):
                code = main(["audit", "--export-db", str(db_p), "--export-json", str(js_p)])
            self.assertEqual(code, 0)
            self.assertTrue(db_p.exists())
            self.assertTrue(js_p.exists())
            data = json.loads(js_p.read_text(encoding="utf-8"))
            self.assertEqual(data["summary"]["mis_tiered_count"], 50)
            self.assertEqual(len(data["drifted_vendors"]), 50)

            mat = query_view(db_p, "v_tier_drift_matrix")
            self.assertGreaterEqual(len(mat), 5)
            conc = query_view(db_p, "v_fourth_party_concentration")
            self.assertEqual(conc[0]["subprocessor_id"], "cloud-alpha")
            top = query_view(db_p, "v_top_ale_remediation")
            self.assertEqual(len(top), 50)

    def test_store_rejects_missing_schema_and_unsupported_view(self) -> None:
        policy = load_policy()
        vendors = load_vendor_portfolio()
        evals, _ = evaluate_portfolio(vendors, policy)
        with tempfile.TemporaryDirectory() as tmp:
            db_p = Path(tmp) / "test.sqlite3"
            with self.assertRaises(ValueError):
                export_tprm_db(db_p, evals, schema_path=Path("/tmp/no_schema_999.sql"))
            export_tprm_db(db_p, evals)
            with self.assertRaises(ValueError):
                query_view(db_p, "v_bad; DROP TABLE vendor_evaluations;")
