"""Deterministic seeded generator for 120 enterprise vendors and 8 shared 4th-party providers."""
from __future__ import annotations

import json
from pathlib import Path

from tprm_fair.models import VendorRecord

DEFAULT_DATA_DIR = Path(__file__).resolve().parents[2] / "data"

DOMAINS = (
    "claims_processing",
    "cloud_infra",
    "clinical_data",
    "hr_payroll",
    "marketing_ops",
)

SUBPROCESSORS = (
    "cloud-alpha",
    "id-broker-east",
    "clearinghouse-x",
    "pay-rail-prime",
    "cdn-edge-1",
    "sms-relay-2",
    "analytics-hub",
    "archive-vault",
)


def build_vendor_corpus() -> list[VendorRecord]:
    vendors: list[VendorRecord] = []
    for idx in range(1, 121):
        vid = f"VND-{idx:04d}"
        domain = DOMAINS[(idx - 1) % len(DOMAINS)]
        vname = f"{domain.replace('_', ' ').title()} Partner {idx:03d}"

        # Base portfolio split across onboarding tiers:
        # 1..24 Tier 1 (24), 25..72 Tier 2 (48), 73..120 Tier 3 (48)
        if idx <= 24:
            onboarding_tier = 1
            data_class = "ePHI" if idx % 2 == 0 else "CDE"
            exposure = "internet_facing"
            priv_write = True
            att_age = 180 if idx % 4 != 0 else 410
            mfa = True
            subs = ("cloud-alpha", "clearinghouse-x") if idx % 3 == 0 else ("cloud-alpha",)
            expected_tier = 1
        elif idx <= 72:
            onboarding_tier = 2
            # 24 Tier 2 vendors stay Tier 2; 24 silently drift up to Tier 1
            if idx <= 48:
                data_class = "PII"
                exposure = "vpn_partner"
                priv_write = False
                att_age = 210
                mfa = True
                subs = ("id-broker-east",) if idx % 2 == 0 else ("analytics-hub",)
                expected_tier = 2
            else:
                # Silent scope expansion into ePHI/CDE + stale SOC 2 or privileged write
                data_class = "ePHI" if idx % 2 == 0 else "CDE"
                exposure = "internet_facing"
                priv_write = True
                att_age = 445 if idx % 3 == 0 else 310
                mfa = idx % 4 != 0
                subs = ("cloud-alpha", "pay-rail-prime") if idx % 2 == 0 else ("id-broker-east",)
                expected_tier = 1
        else:
            onboarding_tier = 3
            # 73..80 (8 vendors): CRITICAL Tier 3 -> Tier 1 silent jump (ePHI/CDE + internet)
            if idx <= 80:
                data_class = "ePHI" if idx % 2 == 0 else "CDE"
                exposure = "internet_facing"
                priv_write = True
                att_age = 490
                mfa = False
                subs = ("cloud-alpha", "clearinghouse-x")
                expected_tier = 1
            # 81..98 (18 vendors): Silent Tier 3 -> Tier 2 drift (PII + vpn_partner + stale att)
            elif idx <= 98:
                data_class = "PII"
                exposure = "internet_facing"
                priv_write = False
                att_age = 420
                mfa = True
                subs = ("sms-relay-2",) if idx % 2 == 0 else ("cloud-alpha",)
                expected_tier = 2
            # 99..120 (22 vendors): Benign Tier 3 vendors that MUST stay Tier 3
            # Awkward case: 16 of them use cdn-edge-1 or archive-vault sub-processors!
            else:
                data_class = "INTERNAL" if idx <= 110 else "PUBLIC"
                exposure = "internet_facing" if idx <= 114 else "internal_only"
                priv_write = False
                att_age = 150
                mfa = True
                if idx <= 114:
                    subs = ("cdn-edge-1",) if idx % 2 == 0 else ("archive-vault",)
                else:
                    subs = ()
                expected_tier = 3

        vendors.append(
            VendorRecord(
                vendor_id=vid,
                vendor_name=vname,
                domain=domain,
                onboarding_tier=onboarding_tier,
                data_class=data_class,
                exposure_surface=exposure,
                privileged_api_write=priv_write,
                attestation_age_days=att_age,
                mfa_enforced=mfa,
                subprocessors=subs,
                expected_true_tier=expected_tier,
            )
        )
    return vendors


def write_committed_fixtures(data_dir: Path | None = None) -> Path:
    target = data_dir or DEFAULT_DATA_DIR
    target.mkdir(parents=True, exist_ok=True)
    out_path = target / "vendor_portfolio.json"
    payload = [
        {
            "vendor_id": v.vendor_id,
            "vendor_name": v.vendor_name,
            "domain": v.domain,
            "onboarding_tier": v.onboarding_tier,
            "data_class": v.data_class,
            "exposure_surface": v.exposure_surface,
            "privileged_api_write": v.privileged_api_write,
            "attestation_age_days": v.attestation_age_days,
            "mfa_enforced": v.mfa_enforced,
            "subprocessors": list(v.subprocessors),
            "expected_true_tier": v.expected_true_tier,
        }
        for v in build_vendor_corpus()
    ]
    out_path.write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")
    return out_path
