"""Offline JSON wire adapter for vendor portfolios with strict boundary validation."""
from __future__ import annotations

import json
from pathlib import Path

from tprm_fair.models import VendorRecord

DEFAULT_PORTFOLIO_PATH = Path(__file__).resolve().parents[2] / "data" / "vendor_portfolio.json"
VALID_DATA_CLASSES = {"ePHI", "CDE", "PII", "INTERNAL", "PUBLIC"}
VALID_EXPOSURES = {"internet_facing", "vpn_partner", "internal_only"}


def load_vendor_portfolio(path: Path | None = None) -> list[VendorRecord]:
    target = path or DEFAULT_PORTFOLIO_PATH
    if not target.exists():
        raise ValueError(f"Vendor portfolio file not found: {target}")
    try:
        raw = json.loads(target.read_text(encoding="utf-8"))
    except json.JSONDecodeError as exc:
        raise ValueError(f"Malformed vendor portfolio JSON: {exc.msg}") from exc
    if not isinstance(raw, list) or not raw:
        raise ValueError("Vendor portfolio JSON must be a non-empty list")

    required = (
        "vendor_id",
        "vendor_name",
        "domain",
        "onboarding_tier",
        "data_class",
        "exposure_surface",
        "privileged_api_write",
        "attestation_age_days",
        "mfa_enforced",
        "subprocessors",
    )
    records: list[VendorRecord] = []
    for idx, item in enumerate(raw):
        if not isinstance(item, dict):
            raise ValueError(f"Vendor entry {idx} must be a JSON object")
        missing = [k for k in required if k not in item]
        if missing:
            raise ValueError(f"Vendor entry {idx} missing keys: {', '.join(missing)}")
        tier = int(item["onboarding_tier"])
        if tier not in (1, 2, 3):
            raise ValueError(f"Vendor {item['vendor_id']} has invalid onboarding_tier {tier}")
        dclass = str(item["data_class"])
        if dclass not in VALID_DATA_CLASSES:
            raise ValueError(f"Vendor {item['vendor_id']} has unknown data_class '{dclass}'")
        exp = str(item["exposure_surface"])
        if exp not in VALID_EXPOSURES:
            raise ValueError(f"Vendor {item['vendor_id']} has unknown exposure_surface '{exp}'")
        age = int(item["attestation_age_days"])
        if age < 0:
            raise ValueError(f"Vendor {item['vendor_id']} has negative attestation_age_days")
        records.append(
            VendorRecord(
                vendor_id=str(item["vendor_id"]),
                vendor_name=str(item["vendor_name"]),
                domain=str(item["domain"]),
                onboarding_tier=tier,
                data_class=dclass,
                exposure_surface=exp,
                privileged_api_write=bool(item["privileged_api_write"]),
                attestation_age_days=age,
                mfa_enforced=bool(item["mfa_enforced"]),
                subprocessors=tuple(str(s) for s in item["subprocessors"]),
                expected_true_tier=int(item.get("expected_true_tier", tier)),
            )
        )
    return records
