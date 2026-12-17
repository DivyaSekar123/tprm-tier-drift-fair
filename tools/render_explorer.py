"""Generate zero-CDN interactive GitHub Pages explorer at docs/index.html."""
from __future__ import annotations

import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "src"))

from tprm_fair.adapter import load_vendor_portfolio  # noqa: E402
from tprm_fair.config import load_policy  # noqa: E402
from tprm_fair.engine import evaluate_portfolio  # noqa: E402


def main() -> int:
    metrics = json.loads((ROOT / "docs/metrics.json").read_text(encoding="utf-8"))
    exp2 = json.loads((ROOT / "docs/experiments/exp2_fourth_party_concentration.json").read_text("utf-8"))
    exp3 = json.loads((ROOT / "docs/experiments/exp3_posture_tradeoff.json").read_text("utf-8"))

    policy = load_policy()
    vendors = load_vendor_portfolio()
    evals, _ = evaluate_portfolio(vendors, policy)
    drifted = [
        {
            "vendor_id": ev.vendor.vendor_id,
            "vendor_name": ev.vendor.vendor_name,
            "domain": ev.vendor.domain,
            "onboarding_tier": ev.vendor.onboarding_tier,
            "runtime_tier": ev.runtime_tier,
            "critical_jump": ev.critical_jump,
            "data_class": ev.vendor.data_class,
            "ale_usd": ev.ale_usd,
            "subprocessors": list(ev.vendor.subprocessors),
            "reasons": list(ev.drift_reasons),
        }
        for ev in evals
        if ev.drifted
    ]

    embedded = json.dumps(
        {
            "metrics": metrics,
            "subprocessors": exp2["subprocessors"],
            "strategies": exp3["strategies"],
            "drifted": drifted,
        }
    )

    html = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>tprm-tier-drift-fair | Interactive FAIR Explorer</title>
<style>
  :root {{ --bg:#0b1120; --card:#111c33; --border:#1e293b; --text:#f8fafc; --muted:#94a3b8; --accent:#fbbf24; --danger:#fb7185; --ok:#34d399; --blue:#38bdf8; }}
  * {{ box-sizing:border-box; }}
  body {{ margin:0; font-family:-apple-system,BlinkMacSystemFont,"Segoe UI",Roboto,sans-serif; background:var(--bg); color:var(--text); line-height:1.5; }}
  .wrap {{ max-width:1120px; margin:0 auto; padding:28px 20px 60px; }}
  header {{ display:flex; flex-wrap:wrap; justify-content:space-between; align-items:center; gap:12px; border-bottom:1px solid var(--border); padding-bottom:18px; margin-bottom:24px; }}
  h1 {{ margin:0; font-size:26px; color:var(--accent); }}
  .sub {{ color:var(--muted); font-size:14px; margin-top:4px; }}
  .badge {{ background:#be123c; color:#ffffff; padding:8px 14px; border-radius:8px; font-weight:700; font-family:monospace; font-size:13px; }}
  .grid {{ display:grid; grid-template-columns:repeat(auto-fit,minmax(210px,1fr)); gap:14px; margin-bottom:24px; }}
  .card {{ background:var(--card); border:1px solid var(--border); border-radius:12px; padding:16px; }}
  .kpi-label {{ font-size:11.5px; text-transform:uppercase; letter-spacing:0.06em; color:var(--muted); font-weight:700; }}
  .kpi-val {{ font-size:23px; font-weight:800; margin-top:6px; }}
  .controls {{ display:flex; flex-wrap:wrap; gap:10px; margin-bottom:16px; align-items:center; }}
  select, input {{ background:#0f172a; color:var(--text); border:1px solid #334155; border-radius:8px; padding:8px 12px; font-size:13.5px; }}
  table {{ width:100%; border-collapse:collapse; font-size:13.5px; }}
  th, td {{ padding:10px 12px; border-bottom:1px solid var(--border); text-align:left; vertical-align:top; }}
  th {{ color:var(--blue); font-size:12px; text-transform:uppercase; }}
  .pill {{ display:inline-block; padding:2px 8px; border-radius:999px; font-size:11px; font-weight:700; margin:2px 4px 2px 0; background:#1e293b; color:#e2e8f0; border:1px solid #334155; }}
  .pill.crit {{ background:#4c0519; color:#fda4af; border-color:#be123c; }}
  section {{ margin-top:28px; }}
  h2 {{ font-size:18px; margin:0 0 12px; color:#e2e8f0; }}
  footer {{ margin-top:40px; color:var(--muted); font-size:12.5px; border-top:1px solid var(--border); padding-top:16px; }}
</style>
</head>
<body>
<div class="wrap">
  <header>
    <div>
      <h1>tprm-tier-drift-fair</h1>
      <div class="sub">Interactive FAIR ALE tier-drift and 4th-party sub-processor concentration explorer</div>
    </div>
    <div class="badge">DRIFT GATE: {metrics['mis_tiered_count']}/{metrics['total_vendors']} UNDER-TIERED ({metrics['mis_tiered_rate_pct']}%)</div>
  </header>

  <div class="grid">
    <div class="card"><div class="kpi-label">Uncaptured FAIR ALE</div><div class="kpi-val" style="color:var(--danger)">${metrics['uncaptured_drift_ale_musd']:.2f}M ({metrics['uncaptured_ale_share_pct']}%)</div></div>
    <div class="card"><div class="kpi-label">Critical T3 -&gt; T1 Jumps</div><div class="kpi-val" style="color:var(--accent)">{metrics['tier3_to_tier1_jumps']} vendors</div></div>
    <div class="card"><div class="kpi-label">Top 4th-Party Share</div><div class="kpi-val" style="color:var(--danger)">cloud-alpha ({metrics['top_subprocessor_share_pct']}%)</div></div>
    <div class="card"><div class="kpi-label">Verified Suite</div><div class="kpi-val" style="color:var(--blue)">{metrics['tests_run']} tests | {metrics['line_coverage_pct']}%</div></div>
  </div>

  <section class="card">
    <h2>Filter Under-Tiered Vendors</h2>
    <div class="controls">
      <select id="jumpFilter">
        <option value="ALL">All drifted vendors</option>
        <option value="T3->T1">Critical T3 -&gt; T1 jumps only</option>
        <option value="T2->T1">T2 -&gt; T1 drift</option>
        <option value="T3->T2">T3 -&gt; T2 drift</option>
      </select>
      <select id="subFilter"><option value="ALL">All sub-processors</option></select>
      <input id="searchBox" type="search" placeholder="Search vendor ID, domain, or data class...">
      <span id="countLabel" style="color:var(--muted);font-size:13px;"></span>
    </div>
    <table>
      <thead><tr><th>Vendor</th><th>Domain</th><th>Tier Drift</th><th>Data</th><th>FAIR ALE</th><th>Sub-Processors</th><th>Drivers</th></tr></thead>
      <tbody id="vendorBody"></tbody>
    </table>
  </section>

  <section class="card">
    <h2>4th-Party Sub-Processor Concentration</h2>
    <table>
      <thead><tr><th>Sub-Processor</th><th>Linked Vendors</th><th>Portfolio Share</th><th>Combined ALE</th><th>Threshold (&gt;=20%)</th></tr></thead>
      <tbody id="subBody"></tbody>
    </table>
  </section>

  <footer>Zero external CDNs. Data embedded directly from committed <code>docs/metrics.json</code> and <code>docs/experiments/*.json</code>.</footer>
</div>
<script>
const DATA = {embedded};
const jumpSel = document.getElementById("jumpFilter");
const subSel = document.getElementById("subFilter");
const searchBox = document.getElementById("searchBox");

DATA.subprocessors.forEach(s => {{
  const opt = document.createElement("option");
  opt.value = s.subprocessor_id;
  opt.textContent = `${{s.subprocessor_id}} (${{s.portfolio_share_pct}}%)`;
  subSel.appendChild(opt);
}});

function renderVendors() {{
  const jf = jumpSel.value;
  const sf = subSel.value;
  const q = searchBox.value.toLowerCase();
  const rows = DATA.drifted.filter(v => {{
    const label = `T${{v.onboarding_tier}}->T${{v.runtime_tier}}`;
    if (jf !== "ALL" && label !== jf) return false;
    if (sf !== "ALL" && !v.subprocessors.includes(sf)) return false;
    if (q && !(v.vendor_id.toLowerCase().includes(q) || v.domain.toLowerCase().includes(q) || v.data_class.toLowerCase().includes(q))) return false;
    return true;
  }});
  document.getElementById("countLabel").textContent = `Showing ${{rows.length}} of ${{DATA.drifted.length}} under-tiered vendors`;
  document.getElementById("vendorBody").innerHTML = rows.map(r => `<tr>
    <td><code>${{r.vendor_id}}</code></td>
    <td>${{r.domain}}</td>
    <td><span class="pill ${{r.critical_jump ? 'crit' : ''}}">T${{r.onboarding_tier}} -&gt; T${{r.runtime_tier}}</span></td>
    <td><code>${{r.data_class}}</code></td>
    <td>$${{(r.ale_usd / 1e6).toFixed(2)}}M</td>
    <td>${{r.subprocessors.join(", ") || "none"}}</td>
    <td>${{r.reasons.join(", ")}}</td>
  </tr>`).join("");
}}

document.getElementById("subBody").innerHTML = DATA.subprocessors.map(s => `<tr>
  <td><code>${{s.subprocessor_id}}</code></td>
  <td>${{s.linked_vendors}}</td>
  <td style="font-weight:700;color:${{s.exceeds_threshold ? '#fb7185' : '#e2e8f0'}}">${{s.portfolio_share_pct.toFixed(2)}}%</td>
  <td>$${{(s.combined_ale_usd / 1e6).toFixed(2)}}M</td>
  <td><span class="pill ${{s.exceeds_threshold ? 'crit' : ''}}">${{s.exceeds_threshold ? 'BREACH' : 'OK'}}</span></td>
</tr>`).join("");

jumpSel.addEventListener("change", renderVendors);
subSel.addEventListener("change", renderVendors);
searchBox.addEventListener("input", renderVendors);
renderVendors();
</script>
</body>
</html>
"""
    (ROOT / "docs/index.html").write_text(html, encoding="utf-8")
    print(f"Generated interactive zero-CDN docs/index.html ({len(drifted)} drifted vendors).")
    return 0


if __name__ == "__main__":
    sys.exit(main())
