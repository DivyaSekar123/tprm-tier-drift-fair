"""SQLite persistence layer applying data/tprm_schema.sql and querying drift views."""
from __future__ import annotations

from pathlib import Path
import sqlite3

from tprm_fair.models import VendorEvaluation

DEFAULT_SCHEMA_PATH = Path(__file__).resolve().parents[2] / "data" / "tprm_schema.sql"


def export_tprm_db(
    db_path: Path,
    evaluations: list[VendorEvaluation],
    schema_path: Path | None = None,
) -> Path:
    schema_file = schema_path or DEFAULT_SCHEMA_PATH
    if not schema_file.exists():
        raise ValueError(f"SQL schema file not found: {schema_file}")
    db_path.parent.mkdir(parents=True, exist_ok=True)
    if db_path.exists():
        db_path.unlink()

    conn = sqlite3.connect(str(db_path))
    try:
        conn.executescript(schema_file.read_text(encoding="utf-8"))
        conn.executemany(
            "INSERT INTO vendor_evaluations VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)",
            [
                (
                    ev.vendor.vendor_id,
                    ev.vendor.vendor_name,
                    ev.vendor.domain,
                    ev.vendor.onboarding_tier,
                    ev.runtime_tier,
                    1 if ev.drifted else 0,
                    1 if ev.critical_jump else 0,
                    ev.vendor.data_class,
                    ev.vendor.attestation_age_days,
                    ev.ale_usd,
                    ",".join(ev.drift_reasons),
                )
                for ev in evaluations
            ],
        )
        sub_rows = [
            (
                ev.vendor.vendor_id,
                sub_id,
                "CRITICAL" if ev.runtime_tier == 1 else "STANDARD",
            )
            for ev in evaluations
            for sub_id in ev.vendor.subprocessors
        ]
        conn.executemany("INSERT INTO subprocessor_links VALUES (?, ?, ?)", sub_rows)
        conn.commit()
    finally:
        conn.close()
    return db_path


def query_view(db_path: Path, view_name: str) -> list[dict[str, object]]:
    allowed = {
        "v_tier_drift_matrix",
        "v_fourth_party_concentration",
        "v_top_ale_remediation",
    }
    if view_name not in allowed:
        raise ValueError(f"Unsupported TPRM view: {view_name}")
    conn = sqlite3.connect(str(db_path))
    conn.row_factory = sqlite3.Row
    try:
        rows = conn.execute(f"SELECT * FROM {view_name}").fetchall()
        return [dict(r) for r in rows]
    finally:
        conn.close()
