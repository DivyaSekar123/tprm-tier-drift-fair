"""Generate committed dark-mode docs/banner.svg and light-background docs/architecture.svg."""
from __future__ import annotations

import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parent.parent


def render_banner(metrics: dict[str, object]) -> str:
    mis = metrics["mis_tiered_count"]
    total = metrics["total_vendors"]
    rate = metrics["mis_tiered_rate_pct"]
    ale = metrics["uncaptured_drift_ale_musd"]
    tests = metrics["tests_run"]
    cov = metrics["line_coverage_pct"]
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="1200" height="260" viewBox="0 0 1200 260" role="img" aria-label="tprm-tier-drift-fair hero banner">
  <defs>
    <linearGradient id="bgGrad" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="#0b1120"/>
      <stop offset="55%" stop-color="#131c31"/>
      <stop offset="100%" stop-color="#1e1b4b"/>
    </linearGradient>
    <linearGradient id="titleGrad" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="#fbbf24"/>
      <stop offset="50%" stop-color="#fb7185"/>
      <stop offset="100%" stop-color="#38bdf8"/>
    </linearGradient>
  </defs>
  <rect width="1200" height="260" rx="16" fill="url(#bgGrad)"/>
  <rect x="1.5" y="1.5" width="1197" height="257" rx="15" fill="none" stroke="#1e293b" stroke-width="2"/>
  <!-- Domain motif: Vendor-to-Subprocessor Concentration Graph -->
  <g transform="translate(880, 34)">
    <circle cx="145" cy="96" r="34" fill="#4c0519" stroke="#fb7185" stroke-width="2.4"/>
    <text x="145" y="92" text-anchor="middle" fill="#fda4af" font-family="ui-monospace, monospace" font-size="11" font-weight="700">cloud-alpha</text>
    <text x="145" y="109" text-anchor="middle" fill="#ffffff" font-family="ui-monospace, monospace" font-size="12" font-weight="700">44.17%</text>
    <line x1="42" y1="36" x2="116" y2="76" stroke="#64748b" stroke-width="1.8"/>
    <line x1="42" y1="96" x2="111" y2="96" stroke="#fb7185" stroke-width="2.2"/>
    <line x1="42" y1="156" x2="116" y2="116" stroke="#64748b" stroke-width="1.8"/>
    <line x1="248" y1="44" x2="175" y2="78" stroke="#38bdf8" stroke-width="1.8"/>
    <line x1="248" y1="148" x2="175" y2="114" stroke="#fbbf24" stroke-width="1.8"/>
    <circle cx="32" cy="36" r="14" fill="#0f172a" stroke="#38bdf8" stroke-width="1.8"/>
    <text x="32" y="40" text-anchor="middle" fill="#7dd3fc" font-family="monospace" font-size="10">T1</text>
    <circle cx="32" cy="96" r="14" fill="#4c0519" stroke="#fb7185" stroke-width="2"/>
    <text x="32" y="100" text-anchor="middle" fill="#fda4af" font-family="monospace" font-size="10">T3!</text>
    <circle cx="32" cy="156" r="14" fill="#0f172a" stroke="#fbbf24" stroke-width="1.8"/>
    <text x="32" y="160" text-anchor="middle" fill="#fde68a" font-family="monospace" font-size="10">T2</text>
    <circle cx="258" cy="44" r="14" fill="#0f172a" stroke="#34d399" stroke-width="1.8"/>
    <text x="258" y="48" text-anchor="middle" fill="#6ee7b7" font-family="monospace" font-size="10">ALE</text>
    <circle cx="258" cy="148" r="14" fill="#0f172a" stroke="#a78bfa" stroke-width="1.8"/>
    <text x="258" y="152" text-anchor="middle" fill="#ddd6fe" font-family="monospace" font-size="10">4th</text>
  </g>
  <text x="54" y="88" fill="url(#titleGrad)" font-family="-apple-system, BlinkMacSystemFont, 'Segoe UI', Helvetica, Arial, sans-serif" font-size="44" font-weight="800" letter-spacing="-0.5">tprm-tier-drift-fair</text>
  <text x="56" y="128" fill="#cbd5e1" font-family="-apple-system, BlinkMacSystemFont, 'Segoe UI', Helvetica, Arial, sans-serif" font-size="19" font-weight="500">FAIR-based TPRM tier-drift and 4th-party sub-processor concentration analyzer</text>
  <text x="56" y="158" fill="#94a3b8" font-family="-apple-system, BlinkMacSystemFont, 'Segoe UI', Helvetica, Arial, sans-serif" font-size="15">Onboarding questionnaires capture Day-1 intent. This engine prices runtime FAIR ALE drift and systemic 4th-party blast radius.</text>
  <g transform="translate(56, 186)" font-family="ui-monospace, SFMono-Regular, Menlo, monospace" font-size="13">
    <rect x="0" y="0" width="266" height="34" rx="8" fill="#4c0519" fill-opacity="0.7" stroke="#fb7185" stroke-width="1.2"/>
    <text x="14" y="22" fill="#fda4af" font-weight="700">{mis}/{total} DRIFT ({rate}%) | ${ale:.2f}M</text>
    <rect x="280" y="0" width="184" height="34" rx="8" fill="#064e3b" fill-opacity="0.6" stroke="#34d399" stroke-width="1.2"/>
    <text x="294" y="22" fill="#6ee7b7" font-weight="700">{tests} TESTS | {cov}% COV</text>
    <rect x="478" y="0" width="204" height="34" rx="8" fill="#0c4a6e" fill-opacity="0.6" stroke="#38bdf8" stroke-width="1.2"/>
    <text x="492" y="22" fill="#7dd3fc" font-weight="700">FAIR ALE | SQLITE VIEWS</text>
  </g>
</svg>
"""


def render_architecture() -> str:
    return """<svg xmlns="http://www.w3.org/2000/svg" width="1080" height="430" viewBox="0 0 1080 430" role="img" aria-label="Architecture diagram of tprm-tier-drift-fair">
  <defs>
    <marker id="arrow" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse">
      <path d="M 0 1 L 10 5 L 0 9 z" fill="#475569"/>
    </marker>
  </defs>
  <rect width="1080" height="430" rx="14" fill="#f8fafc" stroke="#cbd5e1" stroke-width="1.5"/>
  <text x="32" y="38" fill="#0f172a" font-family="-apple-system, BlinkMacSystemFont, 'Segoe UI', Arial, sans-serif" font-size="18" font-weight="700">tprm-tier-drift-fair Architecture: Vendor Portfolio to FAIR ALE &amp; 4th-Party Graph</text>
  <text x="32" y="58" fill="#475569" font-family="-apple-system, BlinkMacSystemFont, 'Segoe UI', Arial, sans-serif" font-size="12.5">Offline Python 3.11+ stdlib | Exit 0 (advisory/pass), Exit 1 (drift exceeds policy), Exit 2 (input contract error)</text>

  <!-- Inputs -->
  <rect x="30" y="96" width="215" height="96" rx="10" fill="#ffffff" stroke="#0284c7" stroke-width="1.8"/>
  <text x="46" y="124" fill="#0369a1" font-family="ui-monospace, monospace" font-size="12" font-weight="700">data/vendor_portfolio.json</text>
  <text x="46" y="146" fill="#334155" font-family="sans-serif" font-size="11.5">120 vendors across 5 domains</text>
  <text x="46" y="164" fill="#64748b" font-family="sans-serif" font-size="11">Onboarding tier, data class,</text>
  <text x="46" y="180" fill="#64748b" font-family="sans-serif" font-size="11">SOC 2/PCI age, sub-processors</text>

  <rect x="30" y="220" width="215" height="96" rx="10" fill="#ffffff" stroke="#0f766e" stroke-width="1.8"/>
  <text x="46" y="248" fill="#0f766e" font-family="ui-monospace, monospace" font-size="12" font-weight="700">configs/policy.json</text>
  <text x="46" y="270" fill="#334155" font-family="sans-serif" font-size="11.5">FAIR TEF &amp; Loss Magnitude</text>
  <text x="46" y="288" fill="#64748b" font-family="sans-serif" font-size="11">Tier 1 ($750k) / Tier 2 ($200k)</text>
  <text x="46" y="304" fill="#64748b" font-family="sans-serif" font-size="11">365d freshness, 20% conc warn</text>

  <!-- Boundary Adapter -->
  <rect x="290" y="130" width="180" height="162" rx="10" fill="#eff6ff" stroke="#2563eb" stroke-width="1.8"/>
  <text x="306" y="158" fill="#1d4ed8" font-family="ui-monospace, monospace" font-size="12.5" font-weight="700">adapter.py + config.py</text>
  <text x="306" y="182" fill="#1e293b" font-family="sans-serif" font-size="11.5">Boundary Validation</text>
  <text x="306" y="204" fill="#475569" font-family="sans-serif" font-size="11">- Enum &amp; tier checks</text>
  <text x="306" y="222" fill="#475569" font-family="sans-serif" font-size="11">- Non-negative ages</text>
  <rect x="306" y="244" width="148" height="32" rx="6" fill="#fee2e2" stroke="#dc2626" stroke-width="1"/>
  <text x="380" y="264" text-anchor="middle" fill="#991b1b" font-family="ui-monospace, monospace" font-size="11" font-weight="700">Invalid -&gt; exit 2</text>

  <!-- Core FAIR Engine -->
  <rect x="515" y="92" width="258" height="270" rx="12" fill="#ffffff" stroke="#4f46e5" stroke-width="2"/>
  <text x="533" y="120" fill="#3730a3" font-family="ui-monospace, monospace" font-size="13" font-weight="700">engine.py (FAIR Drift Core)</text>

  <rect x="533" y="136" width="222" height="58" rx="7" fill="#fef3c7" stroke="#d97706" stroke-width="1.2"/>
  <text x="545" y="157" fill="#92400e" font-family="ui-monospace, monospace" font-size="11.5" font-weight="700">ALE = TEF x Vuln x LossMag</text>
  <text x="545" y="175" fill="#78350f" font-family="sans-serif" font-size="10.5">Data-scoped sub-processor risk</text>
  <text x="545" y="189" fill="#78350f" font-family="sans-serif" font-size="10.5">+ MFA, API write, stale SOC 2</text>

  <rect x="533" y="206" width="222" height="54" rx="7" fill="#ffe4e6" stroke="#e11d48" stroke-width="1.2"/>
  <text x="545" y="227" fill="#9f1239" font-family="ui-monospace, monospace" font-size="11.5" font-weight="700">Tier Drift &amp; T3-&gt;T1 Jumps</text>
  <text x="545" y="245" fill="#881337" font-family="sans-serif" font-size="10.5">Compare runtime vs onboarding</text>

  <rect x="533" y="272" width="222" height="54" rx="7" fill="#ede9fe" stroke="#7c3aed" stroke-width="1.2"/>
  <text x="545" y="293" fill="#5b21b6" font-family="ui-monospace, monospace" font-size="11.5" font-weight="700">4th-Party Concentration</text>
  <text x="545" y="311" fill="#4c1d95" font-family="sans-serif" font-size="10.5">Portfolio share &amp; combined ALE</text>

  <text x="533" y="348" fill="#475569" font-family="sans-serif" font-size="11">+ Strategy &amp; freshness sweeps</text>

  <!-- Outputs -->
  <rect x="820" y="92" width="230" height="76" rx="10" fill="#ffffff" stroke="#0f172a" stroke-width="1.6"/>
  <text x="836" y="118" fill="#0f172a" font-family="ui-monospace, monospace" font-size="12" font-weight="700">cli.py (CI Drift Gate)</text>
  <text x="836" y="138" fill="#334155" font-family="sans-serif" font-size="11">Matrix &amp; concentration table</text>
  <text x="836" y="155" fill="#dc2626" font-family="ui-monospace, monospace" font-size="10.5" font-weight="700">--strict -&gt; exit 1 on breach</text>

  <rect x="820" y="186" width="230" height="84" rx="10" fill="#ffffff" stroke="#059669" stroke-width="1.6"/>
  <text x="836" y="212" fill="#047857" font-family="ui-monospace, monospace" font-size="12" font-weight="700">store.py (SQLite Views)</text>
  <text x="836" y="232" fill="#334155" font-family="sans-serif" font-size="11">v_tier_drift_matrix</text>
  <text x="836" y="248" fill="#334155" font-family="sans-serif" font-size="11">v_fourth_party_concentration</text>
  <text x="836" y="263" fill="#334155" font-family="sans-serif" font-size="11">v_top_ale_remediation</text>

  <rect x="820" y="288" width="230" height="76" rx="10" fill="#ffffff" stroke="#0284c7" stroke-width="1.6"/>
  <text x="836" y="314" fill="#0369a1" font-family="ui-monospace, monospace" font-size="12" font-weight="700">Receipts &amp; Pages Explorer</text>
  <text x="836" y="334" fill="#334155" font-family="sans-serif" font-size="11">docs/metrics.json (14 anchors)</text>
  <text x="836" y="350" fill="#334155" font-family="sans-serif" font-size="11">docs/index.html + charts + GIF</text>

  <!-- Arrows -->
  <line x1="245" y1="144" x2="288" y2="184" stroke="#475569" stroke-width="1.8" marker-end="url(#arrow)"/>
  <line x1="245" y1="268" x2="288" y2="236" stroke="#475569" stroke-width="1.8" marker-end="url(#arrow)"/>
  <line x1="470" y1="211" x2="513" y2="211" stroke="#475569" stroke-width="2" marker-end="url(#arrow)"/>
  <line x1="773" y1="160" x2="818" y2="130" stroke="#475569" stroke-width="1.8" marker-end="url(#arrow)"/>
  <line x1="773" y1="228" x2="818" y2="228" stroke="#475569" stroke-width="1.8" marker-end="url(#arrow)"/>
  <line x1="773" y1="296" x2="818" y2="326" stroke="#475569" stroke-width="1.8" marker-end="url(#arrow)"/>

  <text x="32" y="406" fill="#64748b" font-family="ui-monospace, monospace" font-size="11">Rendered deterministically by tools/render_diagrams.py | Verified offline via make verify &amp; verify.bat</text>
</svg>
"""


def main() -> int:
    metrics = json.loads((ROOT / "docs/metrics.json").read_text(encoding="utf-8"))
    (ROOT / "docs/banner.svg").write_text(render_banner(metrics), encoding="utf-8")
    (ROOT / "docs/architecture.svg").write_text(render_architecture(), encoding="utf-8")
    print("Generated docs/banner.svg and docs/architecture.svg.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
