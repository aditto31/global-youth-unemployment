"""
build_interactive_dashboard.py
------------------------------
Generates a self-contained, zero-dependency, modern Power BI-style interactive
HTML executive dashboard (`reports/powerbi_executive_dashboard.html`) powered
directly by the cleaned warehouse CSVs in `data/processed/`.
"""

from __future__ import annotations

import json
from pathlib import Path
import pandas as pd

PROJECT_ROOT = Path(__file__).resolve().parents[1]
PROCESSED = PROJECT_ROOT / "data" / "processed"
OUT_HTML = PROJECT_ROOT / "reports" / "powerbi_executive_dashboard.html"


def main() -> None:
    countries = pd.read_csv(PROCESSED / "youth_unemployment_clean_countries.csv")
    aggregates = pd.read_csv(PROCESSED / "youth_unemployment_clean_aggregates.csv")
    summary = pd.read_csv(PROCESSED / "youth_unemployment_country_summary.csv")

    wld = (
        aggregates[aggregates["country_code"] == "WLD"][["year", "youth_unemployment_pct"]]
        .sort_values("year")
        .to_dict(orient="records")
    )
    fcv = (
        aggregates[aggregates["country_code"] == "FCV"][["year", "youth_unemployment_pct"]]
        .sort_values("year")
        .to_dict(orient="records")
    )

    country_records = countries[[
        "country_code", "country_name", "region", "income_group", "income_group_rank",
        "has_full_10yr_panel", "years_observed", "year", "period_era",
        "youth_unemployment_pct", "yoy_change_pct_pts", "change_vs_2019_pct_pts", "severity_tier"
    ]].copy()
    country_records["yoy_change_pct_pts"] = country_records["yoy_change_pct_pts"].where(
        country_records["yoy_change_pct_pts"].notna(), None
    )
    country_records["change_vs_2019_pct_pts"] = country_records["change_vs_2019_pct_pts"].where(
        country_records["change_vs_2019_pct_pts"].notna(), None
    )

    summary_records = summary.copy()
    for col in summary_records.select_dtypes(include="float").columns:
        summary_records[col] = summary_records[col].where(summary_records[col].notna(), None)

    payload = {
        "countries": json.loads(country_records.to_json(orient="records")),
        "summary": json.loads(summary_records.to_json(orient="records")),
        "world": wld,
        "fcv": fcv,
    }

    html = f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>Global Youth Unemployment (2016–2025) — Executive Power BI Report</title>
  <style>
    :root {{
      --bg: #f1f5f9;
      --surface: #ffffff;
      --surface-alt: #f8fafc;
      --border: #e2e8f0;
      --text: #0f172a;
      --muted: #475569;
      --subtle: #64748b;
      --primary: #2563eb;
      --teal: #0d9488;
      --amber: #d97706;
      --red: #dc2626;
      --green: #059669;
      --shadow: 0 2px 10px rgba(15, 23, 42, 0.06);
      --radius: 12px;
    }}
    body.dark {{
      --bg: #0b1120;
      --surface: #111827;
      --surface-alt: #1e293b;
      --border: #1f2937;
      --text: #f8fafc;
      --muted: #cbd5e1;
      --subtle: #94a3b8;
      --shadow: 0 4px 16px rgba(0, 0, 0, 0.35);
    }}
    * {{ box-sizing: border-box; margin: 0; padding: 0; }}
    body {{
      font-family: "Segoe UI", -apple-system, BlinkMacSystemFont, Roboto, sans-serif;
      background: var(--bg);
      color: var(--text);
      line-height: 1.45;
      transition: background 0.2s, color 0.2s;
    }}
    .topbar {{
      background: linear-gradient(135deg, #0f172a 0%, #1e3a8a 100%);
      color: #ffffff;
      padding: 16px 28px;
      display: flex;
      flex-wrap: wrap;
      align-items: center;
      justify-content: space-between;
      gap: 16px;
      box-shadow: 0 4px 18px rgba(15, 23, 42, 0.22);
    }}
    .brand h1 {{ font-size: 20px; font-weight: 700; letter-spacing: -0.01em; }}
    .brand p {{ font-size: 12.5px; color: #cbd5e1; margin-top: 2px; }}
    .topbar-actions {{ display: flex; align-items: center; gap: 10px; flex-wrap: wrap; }}
    .nav-tabs {{ display: flex; gap: 6px; background: rgba(255,255,255,0.1); padding: 4px; border-radius: 10px; }}
    .tab-btn {{
      border: none;
      background: transparent;
      color: #e2e8f0;
      padding: 7px 14px;
      border-radius: 7px;
      font-size: 12.5px;
      font-weight: 600;
      cursor: pointer;
      transition: all 0.15s;
    }}
    .tab-btn.active {{ background: #ffffff; color: #0f172a; }}
    .theme-btn {{
      border: 1px solid rgba(255,255,255,0.28);
      background: rgba(255,255,255,0.12);
      color: #fff;
      padding: 7px 12px;
      border-radius: 8px;
      font-size: 12px;
      font-weight: 600;
      cursor: pointer;
    }}
    .container {{ max-width: 1440px; margin: 0 auto; padding: 18px 24px 36px; }}
    .slicer-bar {{
      background: var(--surface);
      border: 1px solid var(--border);
      border-radius: var(--radius);
      padding: 12px 16px;
      display: grid;
      grid-template-columns: repeat(auto-fit, minmax(170px, 1fr));
      gap: 12px;
      align-items: end;
      box-shadow: var(--shadow);
      margin-bottom: 16px;
    }}
    .slicer label {{
      display: block;
      font-size: 11px;
      font-weight: 700;
      text-transform: uppercase;
      letter-spacing: 0.04em;
      color: var(--subtle);
      margin-bottom: 4px;
    }}
    .slicer select, .slicer input {{
      width: 100%;
      padding: 7px 10px;
      border: 1px solid var(--border);
      border-radius: 8px;
      background: var(--surface-alt);
      color: var(--text);
      font-size: 13px;
    }}
    .toggle-wrap {{
      display: flex;
      align-items: center;
      gap: 8px;
      padding: 7px 10px;
      border: 1px solid var(--border);
      border-radius: 8px;
      background: var(--surface-alt);
      font-size: 12.5px;
      font-weight: 600;
    }}
    .reset-btn {{
      padding: 8px 14px;
      border: none;
      border-radius: 8px;
      background: var(--primary);
      color: #fff;
      font-weight: 600;
      font-size: 12.5px;
      cursor: pointer;
    }}
    .kpi-grid {{
      display: grid;
      grid-template-columns: repeat(5, minmax(0, 1fr));
      gap: 14px;
      margin-bottom: 16px;
    }}
    @media (max-width: 1100px) {{ .kpi-grid {{ grid-template-columns: repeat(2, 1fr); }} }}
    .kpi-card {{
      background: var(--surface);
      border: 1px solid var(--border);
      border-top: 4px solid var(--primary);
      border-radius: var(--radius);
      padding: 14px 16px;
      box-shadow: var(--shadow);
    }}
    .kpi-card.teal {{ border-top-color: var(--teal); }}
    .kpi-card.amber {{ border-top-color: var(--amber); }}
    .kpi-card.red {{ border-top-color: var(--red); }}
    .kpi-card.green {{ border-top-color: var(--green); }}
    .kpi-label {{ font-size: 11.5px; font-weight: 700; color: var(--subtle); text-transform: uppercase; letter-spacing: 0.03em; }}
    .kpi-value {{ font-size: 28px; font-weight: 700; margin: 4px 0; letter-spacing: -0.02em; }}
    .kpi-sub {{ font-size: 12px; color: var(--muted); }}
    .grid-2 {{ display: grid; grid-template-columns: 1.45fr 1fr; gap: 16px; margin-bottom: 16px; }}
    .grid-equal {{ display: grid; grid-template-columns: 1fr 1fr; gap: 16px; margin-bottom: 16px; }}
    @media (max-width: 1024px) {{ .grid-2, .grid-equal {{ grid-template-columns: 1fr; }} }}
    .card {{
      background: var(--surface);
      border: 1px solid var(--border);
      border-radius: var(--radius);
      padding: 16px 18px;
      box-shadow: var(--shadow);
    }}
    .card-header {{ display: flex; justify-content: space-between; align-items: baseline; margin-bottom: 10px; gap: 10px; }}
    .card-title {{ font-size: 14.5px; font-weight: 700; }}
    .card-sub {{ font-size: 12px; color: var(--subtle); }}
    .page {{ display: none; }}
    .page.active {{ display: block; }}
    svg {{ width: 100%; height: auto; display: block; }}
    .tooltip {{
      position: fixed;
      pointer-events: none;
      background: rgba(15, 23, 42, 0.95);
      color: #f8fafc;
      padding: 8px 11px;
      border-radius: 8px;
      font-size: 12px;
      box-shadow: 0 8px 22px rgba(0,0,0,0.25);
      z-index: 9999;
      display: none;
      max-width: 260px;
    }}
    table {{ width: 100%; border-collapse: collapse; font-size: 12.5px; }}
    th, td {{ padding: 8px 10px; border-bottom: 1px solid var(--border); text-align: left; }}
    th {{ font-size: 11px; text-transform: uppercase; letter-spacing: 0.04em; color: var(--subtle); background: var(--surface-alt); cursor: pointer; }}
    .num {{ text-align: right; font-variant-numeric: tabular-nums; }}
    .pill {{
      display: inline-block;
      padding: 2px 8px;
      border-radius: 999px;
      font-size: 11px;
      font-weight: 700;
    }}
    .pill-low {{ background: #dcfce7; color: #166534; }}
    .pill-mod {{ background: #dbeafe; color: #1e40af; }}
    .pill-elev {{ background: #fef3c7; color: #92400e; }}
    .pill-crit {{ background: #fee2e2; color: #991b1b; }}
    .bar-bg {{ width: 110px; height: 8px; background: var(--border); border-radius: 99px; overflow: hidden; display: inline-block; vertical-align: middle; margin-right: 6px; }}
    .bar-fill {{ height: 100%; border-radius: 99px; }}
    .table-wrap {{ max-height: 410px; overflow-y: auto; border: 1px solid var(--border); border-radius: 8px; }}
    .audit-banner {{
      background: var(--surface-alt);
      border-left: 4px solid var(--amber);
      padding: 12px 14px;
      border-radius: 8px;
      font-size: 12.5px;
      color: var(--muted);
      margin-top: 10px;
    }}
  </style>
</head>
<body>
  <div class="topbar">
    <div class="brand">
      <h1>Global Youth Unemployment Analytics (Ages 15–24)</h1>
      <p id="subtitleLine">World Bank WDI (SL.UEM.1524.ZS / ILO Modelled Estimate) • 2016–2025 Executive Power BI Report</p>
    </div>
    <div class="topbar-actions">
      <div class="nav-tabs">
        <button class="tab-btn active" data-page="page1">1. Executive Overview</button>
        <button class="tab-btn" data-page="page2">2. Regional & Income</button>
        <button class="tab-btn" data-page="page3">3. Risk Matrix & Audit</button>
      </div>
      <button class="theme-btn" id="themeToggle">Toggle Dark Mode</button>
    </div>
  </div>

  <div class="container">
    <div class="slicer-bar">
      <div class="slicer">
        <label for="yearFilter">Selected Year</label>
        <select id="yearFilter"></select>
      </div>
      <div class="slicer">
        <label for="regionFilter">World Bank Region</label>
        <select id="regionFilter"></select>
      </div>
      <div class="slicer">
        <label for="incomeFilter">Income Group</label>
        <select id="incomeFilter"></select>
      </div>
      <div class="slicer">
        <label for="searchBox">Search Country</label>
        <input id="searchBox" type="text" placeholder="e.g., Greece, Djibouti..." />
      </div>
      <div class="slicer">
        <label>Panel Scope</label>
        <label class="toggle-wrap">
          <input type="checkbox" id="balancedToggle" checked />
          Balanced 10-Yr Panel (n=182)
        </label>
      </div>
      <div class="slicer">
        <button class="reset-btn" id="resetBtn">Reset All Slicers</button>
      </div>
    </div>

    <div class="kpi-grid">
      <div class="kpi-card">
        <div class="kpi-label">Country Mean (<span class="yr-lbl">2025</span>)</div>
        <div class="kpi-value" id="kpiMean">—</div>
        <div class="kpi-sub" id="kpiMeanSub">—</div>
      </div>
      <div class="kpi-card teal">
        <div class="kpi-label">World Benchmark (WLD)</div>
        <div class="kpi-value" id="kpiWorld">—</div>
        <div class="kpi-sub" id="kpiWorldSub">—</div>
      </div>
      <div class="kpi-card amber">
        <div class="kpi-label">Country Median</div>
        <div class="kpi-value" id="kpiMedian">—</div>
        <div class="kpi-sub" id="kpiMedianSub">—</div>
      </div>
      <div class="kpi-card red">
        <div class="kpi-label">Critical Tier (&ge;35%)</div>
        <div class="kpi-value" id="kpiCritical">—</div>
        <div class="kpi-sub" id="kpiCriticalSub">—</div>
      </div>
      <div class="kpi-card green">
        <div class="kpi-label">Reporting Countries</div>
        <div class="kpi-value" id="kpiCount">—</div>
        <div class="kpi-sub" id="kpiCountSub">—</div>
      </div>
    </div>

    <!-- PAGE 1 -->
    <div id="page1" class="page active">
      <div class="grid-2">
        <div class="card">
          <div class="card-header">
            <div>
              <div class="card-title">10-Year Trajectory vs. World Bank Benchmark (2016–2025)</div>
              <div class="card-sub">Filtered Country Mean, Median &amp; IQR Band vs. Official World Weighted Rate (WLD)</div>
            </div>
          </div>
          <svg id="trendSvg" viewBox="0 0 760 320"></svg>
        </div>
        <div class="card">
          <div class="card-header">
            <div>
              <div class="card-title">Top 10 Crisis Hotspots (<span class="yr-lbl">2025</span>)</div>
              <div class="card-sub">Highest youth unemployment rates in current slicer selection</div>
            </div>
          </div>
          <svg id="hotspotSvg" viewBox="0 0 500 320"></svg>
        </div>
      </div>
      <div class="card">
        <div class="card-header">
          <div>
            <div class="card-title">Country Performance Explorer (<span class="yr-lbl">2025</span>)</div>
            <div class="card-sub">Click column headers to sort • Conditional severity badges &amp; decade change</div>
          </div>
        </div>
        <div class="table-wrap">
          <table id="countryTable">
            <thead>
              <tr>
                <th data-col="country_name">Country</th>
                <th data-col="region">Region</th>
                <th data-col="income_group">Income Group</th>
                <th data-col="youth_unemployment_pct" class="num">Rate (%)</th>
                <th data-col="yoy_change_pct_pts" class="num">YoY (pp)</th>
                <th data-col="change_vs_2019_pct_pts" class="num">vs 2019 (pp)</th>
                <th>Severity</th>
              </tr>
            </thead>
            <tbody></tbody>
          </table>
        </div>
      </div>
    </div>

    <!-- PAGE 2 -->
    <div id="page2" class="page">
      <div class="grid-equal">
        <div class="card">
          <div class="card-header">
            <div>
              <div class="card-title">COVID-19 Shock &amp; Recovery by Region</div>
              <div class="card-sub">2019 Pre-COVID Baseline vs. Pandemic Peak vs. 2025 Rate</div>
            </div>
          </div>
          <svg id="regionBarSvg" viewBox="0 0 620 330"></svg>
        </div>
        <div class="card">
          <div class="card-header">
            <div>
              <div class="card-title">Income Group Structural Comparison (<span class="yr-lbl">2025</span>)</div>
              <div class="card-sub">Mean, Median &amp; Share &ge;20% across World Bank Income Tiers</div>
            </div>
          </div>
          <svg id="incomeBarSvg" viewBox="0 0 620 330"></svg>
        </div>
      </div>
      <div class="card">
        <div class="card-header">
          <div>
            <div class="card-title">Regional Intensity Heatmap (2016–2025)</div>
            <div class="card-sub">Unweighted regional average youth unemployment (%) across the decade</div>
          </div>
        </div>
        <div id="heatmapContainer" style="overflow-x:auto;"></div>
      </div>
    </div>

    <!-- PAGE 3 -->
    <div id="page3" class="page">
      <div class="grid-equal">
        <div class="card">
          <div class="card-header">
            <div>
              <div class="card-title">10-Year Level vs. Volatility Risk Matrix</div>
              <div class="card-sub">Quadrant thresholds: 20% 10-Yr Mean &amp; 3.0 pp 10-Yr Std Dev</div>
            </div>
          </div>
          <svg id="scatterSvg" viewBox="0 0 620 350"></svg>
        </div>
        <div class="card">
          <div class="card-header">
            <div>
              <div class="card-title">Biggest Decade Improvers &amp; Deteriorators (2016 → 2025)</div>
              <div class="card-sub">Top 8 structural reductions (teal/green) vs. Top 8 surges (amber/red)</div>
            </div>
          </div>
          <svg id="moversSvg" viewBox="0 0 620 350"></svg>
        </div>
      </div>
      <div class="card">
        <div class="card-header">
          <div>
            <div class="card-title">Data Governance &amp; Fragility-Conflict Reporting Gap Audit</div>
            <div class="card-sub">5 nations dropped out of ILO/WDI reporting between 2022–2024 due to conflict/crisis</div>
          </div>
        </div>
        <div id="auditTableWrap"></div>
        <div class="audit-banner">
          <strong>Senior Analyst Governance Note:</strong> Toggle <em>Balanced 10-Yr Panel (n=182)</em> in the slicer bar above to avoid composition/survivorship bias when comparing 2016 vs. 2025 regional averages.
        </div>
      </div>
    </div>
  </div>

  <div class="tooltip" id="tooltip"></div>

  <script>
    const DATA = {json.dumps(payload)};
    const NS = "http://www.w3.org/2000/svg";
    const tt = document.getElementById("tooltip");
    const fmt = (v, d=2) => v === null || v === undefined || Number.isNaN(v) ? "—" : Number(v).toFixed(d);
    const fmtSigned = (v, d=2) => v === null || v === undefined || Number.isNaN(v) ? "—" : (v > 0 ? "+" : "") + Number(v).toFixed(d);

    let state = {{
      year: 2025,
      region: "All",
      income: "All",
      search: "",
      balancedOnly: true,
      sortCol: "youth_unemployment_pct",
      sortAsc: false
    }};

    function initFilters() {{
      const years = [...new Set(DATA.countries.map(d => d.year))].sort((a,b) => b - a);
      const regions = ["All", ...new Set(DATA.countries.map(d => d.region))].sort((a,b) => a==="All"?-1:a.localeCompare(b));
      const incomes = ["All", "Low income", "Lower middle income", "Upper middle income", "High income"];

      const yf = document.getElementById("yearFilter");
      years.forEach(y => yf.add(new Option(y, y, y === 2025, y === 2025)));
      const rf = document.getElementById("regionFilter");
      regions.forEach(r => rf.add(new Option(r, r)));
      const inf = document.getElementById("incomeFilter");
      incomes.forEach(i => inf.add(new Option(i, i)));

      yf.onchange = e => {{ state.year = Number(e.target.value); render(); }};
      rf.onchange = e => {{ state.region = e.target.value; render(); }};
      inf.onchange = e => {{ state.income = e.target.value; render(); }};
      document.getElementById("searchBox").oninput = e => {{ state.search = e.target.value.trim().toLowerCase(); render(); }};
      document.getElementById("balancedToggle").onchange = e => {{ state.balancedOnly = e.target.checked; render(); }};
      document.getElementById("resetBtn").onclick = () => {{
        state = {{ ...state, year: 2025, region: "All", income: "All", search: "", balancedOnly: true }};
        yf.value = 2025; rf.value = "All"; inf.value = "All";
        document.getElementById("searchBox").value = "";
        document.getElementById("balancedToggle").checked = true;
        render();
      }};
    }}

    document.querySelectorAll(".tab-btn").forEach(btn => {{
      btn.onclick = () => {{
        document.querySelectorAll(".tab-btn").forEach(b => b.classList.remove("active"));
        document.querySelectorAll(".page").forEach(p => p.classList.remove("active"));
        btn.classList.add("active");
        document.getElementById(btn.dataset.page).classList.add("active");
      }};
    }});
    document.getElementById("themeToggle").onclick = () => document.body.classList.toggle("dark");

    document.querySelectorAll("#countryTable th[data-col]").forEach(th => {{
      th.onclick = () => {{
        const col = th.dataset.col;
        if (state.sortCol === col) state.sortAsc = !state.sortAsc;
        else {{ state.sortCol = col; state.sortAsc = col === "country_name" || col === "region" || col === "income_group"; }}
        renderTable(getFilteredYearRows());
      }};
    }});

    function showTip(evt, html) {{
      tt.innerHTML = html;
      tt.style.display = "block";
      tt.style.left = Math.min(window.innerWidth - 270, evt.clientX + 12) + "px";
      tt.style.top = Math.min(window.innerHeight - 100, evt.clientY + 12) + "px";
    }}
    function hideTip() {{ tt.style.display = "none"; }}

    function getFilteredAllYears() {{
      return DATA.countries.filter(d =>
        (state.region === "All" || d.region === state.region) &&
        (state.income === "All" || d.income_group === state.income) &&
        (!state.balancedOnly || d.has_full_10yr_panel) &&
        (!state.search || d.country_name.toLowerCase().includes(state.search) || d.country_code.toLowerCase().includes(state.search))
      );
    }}
    function getFilteredYearRows() {{
      return getFilteredAllYears().filter(d => d.year === state.year);
    }}

    function quantile(arr, q) {{
      if (!arr.length) return null;
      const s = [...arr].sort((a,b) => a - b);
      const pos = (s.length - 1) * q;
      const base = Math.floor(pos);
      const rest = pos - base;
      return s[base + 1] !== undefined ? s[base] + rest * (s[base + 1] - s[base]) : s[base];
    }}

    function el(tag, attrs={{}}, text=null) {{
      const node = document.createElementNS(NS, tag);
      for (const [k,v] of Object.entries(attrs)) node.setAttribute(k, v);
      if (text !== null) node.textContent = text;
      return node;
    }}

    function renderKPIs(rows) {{
      document.querySelectorAll(".yr-lbl").forEach(n => n.textContent = state.year);
      document.getElementById("subtitleLine").textContent =
        `Scope: ${{state.region}} | ${{state.income}} | Year: ${{state.year}} | Panel: ${{state.balancedOnly ? "Balanced 10-Yr (n=182)" : "All Reporting"}}`;

      const vals = rows.map(r => r.youth_unemployment_pct);
      const mean = vals.length ? vals.reduce((a,b)=>a+b,0)/vals.length : null;
      const med = quantile(vals, 0.5);
      const wldRow = DATA.world.find(w => w.year === state.year);
      const wldPrior = DATA.world.find(w => w.year === state.year - 1);
      const crit = rows.filter(r => r.youth_unemployment_pct >= 35).length;

      document.getElementById("kpiMean").textContent = mean !== null ? fmt(mean) + "%" : "—";
      document.getElementById("kpiMeanSub").textContent = wldRow && mean !== null ? `${{fmtSigned(mean - wldRow.youth_unemployment_pct)}} pp vs World` : "No matching rows";
      document.getElementById("kpiWorld").textContent = wldRow ? fmt(wldRow.youth_unemployment_pct) + "%" : "—";
      document.getElementById("kpiWorldSub").textContent = wldRow && wldPrior ? `${{fmtSigned(wldRow.youth_unemployment_pct - wldPrior.youth_unemployment_pct)}} pp YoY` : "Official WDI WLD";
      document.getElementById("kpiMedian").textContent = med !== null ? fmt(med) + "%" : "—";
      const iqr = vals.length ? quantile(vals, 0.75) - quantile(vals, 0.25) : null;
      document.getElementById("kpiMedianSub").textContent = iqr !== null ? `IQR spread: ${{fmt(iqr)}} pp` : "—";
      document.getElementById("kpiCritical").textContent = crit;
      document.getElementById("kpiCriticalSub").textContent = rows.length ? `${{fmt(100*crit/rows.length,1)}}% of selected nations` : "—";
      document.getElementById("kpiCount").textContent = rows.length;
      document.getElementById("kpiCountSub").textContent = state.balancedOnly ? "Full 10-yr panel active" : "Includes partial panels";
    }}

    function renderTrend(allRows) {{
      const svg = document.getElementById("trendSvg");
      svg.innerHTML = "";
      const W=760, H=320, m={{t:26, r:26, b:38, l:48}};
      const pw = W-m.l-m.r, ph = H-m.t-m.b;
      const years = [2016,2017,2018,2019,2020,2021,2022,2023,2024,2025];
      const stats = years.map(y => {{
        const arr = allRows.filter(d => d.year === y).map(d => d.youth_unemployment_pct);
        const wld = DATA.world.find(w => w.year === y)?.youth_unemployment_pct ?? null;
        return {{
          y,
          mean: arr.length ? arr.reduce((a,b)=>a+b,0)/arr.length : null,
          med: quantile(arr, 0.5),
          p25: quantile(arr, 0.25),
          p75: quantile(arr, 0.75),
          wld
        }};
      }});
      const maxVal = Math.max(30, ...stats.flatMap(s => [s.p75||0, s.mean||0, s.wld||0])) * 1.1;
      const x = yr => m.l + ((yr - 2016) / 9) * pw;
      const y = v => m.t + ph - (v / maxVal) * ph;

      // COVID band
      svg.appendChild(el("rect", {{ x: x(2019.6), y: m.t, width: x(2021.4)-x(2019.6), height: ph, fill: "#fecaca", opacity: 0.25 }}));
      svg.appendChild(el("text", {{ x: x(2020.5), y: m.t+14, "text-anchor":"middle", "font-size":"10", fill:"#b91c1c", "font-weight":"700" }}, "COVID-19 Shock"));

      for (let g=0; g<=4; g++) {{
        const val = (maxVal / 4) * g;
        svg.appendChild(el("line", {{ x1:m.l, x2:W-m.r, y1:y(val), y2:y(val), stroke:"#cbd5e1", "stroke-dasharray":"3,3" }}));
        svg.appendChild(el("text", {{ x:m.l-8, y:y(val)+4, "text-anchor":"end", "font-size":"11", fill:"#64748b" }}, Math.round(val)+"%"));
      }}
      years.forEach(yr => {{
        svg.appendChild(el("text", {{ x:x(yr), y:H-12, "text-anchor":"middle", "font-size":"11", fill: yr===state.year ? "#2563eb" : "#64748b", "font-weight": yr===state.year ? "700" : "400" }}, yr));
      }});

      const validIQR = stats.filter(s => s.p25 !== null && s.p75 !== null);
      if (validIQR.length > 1) {{
        const areaPts = [
          ...validIQR.map(s => `${{x(s.y)}},${{y(s.p75)}}`),
          ...[...validIQR].reverse().map(s => `${{x(s.y)}},${{y(s.p25)}}`)
        ].join(" ");
        svg.appendChild(el("polygon", {{ points: areaPts, fill: "#93c5fd", opacity: 0.28 }}));
      }}

      function drawLine(key, color, dash=null) {{
        const pts = stats.filter(s => s[key] !== null).map(s => `${{x(s.y)}},${{y(s[key])}}`).join(" ");
        if (!pts) return;
        const attrs = {{ points: pts, fill:"none", stroke:color, "stroke-width":"2.6" }};
        if (dash) attrs["stroke-dasharray"] = dash;
        svg.appendChild(el("polyline", attrs));
      }}
      drawLine("mean", "#2563eb");
      drawLine("wld", "#0d9488", "6,4");
      drawLine("med", "#d97706");

      stats.forEach(s => {{
        if (s.mean !== null) {{
          const c = el("circle", {{ cx:x(s.y), cy:y(s.mean), r: s.y===state.year ? 6 : 4, fill:"#2563eb", stroke:"#fff", "stroke-width":"1.5", style:"cursor:pointer" }});
          c.onmousemove = evt => showTip(evt, `<strong>${{s.y}}</strong><br>Country Mean: <b>${{fmt(s.mean)}}%</b><br>Median: <b>${{fmt(s.med)}}%</b><br>World (WLD): <b>${{fmt(s.wld)}}%</b>`);
          c.onmouseleave = hideTip;
          svg.appendChild(c);
        }}
      }});

      // Legend
      const leg = [ ["#2563eb","Country Mean"], ["#0d9488","World Benchmark (WLD)"], ["#d97706","Country Median"] ];
      leg.forEach((item, idx) => {{
        svg.appendChild(el("rect", {{ x: m.l + idx*175, y: 4, width: 12, height: 12, rx: 3, fill: item[0] }}));
        svg.appendChild(el("text", {{ x: m.l + idx*175 + 17, y: 14, "font-size":"11", fill:"#475569", "font-weight":"600" }}, item[1]));
      }});
    }}

    function renderHotspots(rows) {{
      const svg = document.getElementById("hotspotSvg");
      svg.innerHTML = "";
      const top10 = [...rows].sort((a,b) => b.youth_unemployment_pct - a.youth_unemployment_pct).slice(0, 10);
      if (!top10.length) {{ svg.appendChild(el("text", {{ x:250, y:160, "text-anchor":"middle", fill:"#64748b" }}, "No matching countries")); return; }}
      const W=500, H=320, m={{t:14, r:52, b:20, l:165}};
      const pw = W-m.l-m.r, ph = H-m.t-m.b;
      const maxV = Math.max(40, ...top10.map(d => d.youth_unemployment_pct)) * 1.08;
      const rowH = ph / top10.length;

      top10.forEach((d, i) => {{
        const cy = m.t + i * rowH + 4;
        const bh = Math.max(12, rowH - 8);
        const bw = (d.youth_unemployment_pct / maxV) * pw;
        const color = d.youth_unemployment_pct >= 35 ? "#dc2626" : d.youth_unemployment_pct >= 20 ? "#d97706" : "#2563eb";
        const label = d.country_name.length > 22 ? d.country_name.slice(0,20)+"…" : d.country_name;
        svg.appendChild(el("text", {{ x:m.l-8, y:cy+bh*0.72, "text-anchor":"end", "font-size":"11.5", fill:"#475569" }}, label));
        const r = el("rect", {{ x:m.l, y:cy, width:bw, height:bh, rx:4, fill:color, opacity:0.9, style:"cursor:pointer" }});
        r.onmousemove = evt => showTip(evt, `<strong>${{d.country_name}} (${{d.country_code}})</strong><br>${{d.region}} • ${{d.income_group}}<br>Rate: <b>${{fmt(d.youth_unemployment_pct)}}%</b>`);
        r.onmouseleave = hideTip;
        svg.appendChild(r);
        svg.appendChild(el("text", {{ x:m.l+bw+6, y:cy+bh*0.72, "font-size":"11", "font-weight":"700", fill:"#334155" }}, fmt(d.youth_unemployment_pct,1)+"%"));
      }});
    }}

    function renderTable(rows) {{
      const tbody = document.querySelector("#countryTable tbody");
      const sorted = [...rows].sort((a,b) => {{
        let va = a[state.sortCol], vb = b[state.sortCol];
        if (va === null) va = -9999; if (vb === null) vb = -9999;
        if (typeof va === "string") return state.sortAsc ? va.localeCompare(vb) : vb.localeCompare(va);
        return state.sortAsc ? va - vb : vb - va;
      }});
      tbody.innerHTML = sorted.map(d => {{
        const sevMap = {{
          low_under_10: ["Low <10%", "pill-low", "#059669"],
          moderate_10_to_20: ["Moderate 10-20%", "pill-mod", "#2563eb"],
          elevated_20_to_35: ["Elevated 20-35%", "pill-elev", "#d97706"],
          critical_35_plus: ["Critical >=35%", "pill-crit", "#dc2626"]
        }};
        const [sevLbl, sevCls, barCol] = sevMap[d.severity_tier] || ["—","pill-mod","#64748b"];
        const barW = Math.min(100, d.youth_unemployment_pct);
        return `<tr>
          <td><strong>${{d.country_name}}</strong> <span style="color:var(--subtle);font-size:11px">(${{d.country_code}})</span></td>
          <td>${{d.region}}</td>
          <td>${{d.income_group}}</td>
          <td class="num"><span class="bar-bg"><span class="bar-fill" style="width:${{barW}}%;background:${{barCol}}"></span></span><strong>${{fmt(d.youth_unemployment_pct)}}%</strong></td>
          <td class="num" style="color:${{d.yoy_change_pct_pts>0?'#dc2626':d.yoy_change_pct_pts<0?'#059669':'var(--subtle)'}}">${{fmtSigned(d.yoy_change_pct_pts)}}</td>
          <td class="num" style="color:${{d.change_vs_2019_pct_pts>0?'#dc2626':d.change_vs_2019_pct_pts<0?'#059669':'var(--subtle)'}}">${{fmtSigned(d.change_vs_2019_pct_pts)}}</td>
          <td><span class="pill ${{sevCls}}">${{sevLbl}}</span></td>
        </tr>`;
      }}).join("");
    }}

    function renderRegionAndIncome(allRows, yearRows) {{
      // Page 2 Left: 2019 vs Peak vs 2025 by Region
      const svgR = document.getElementById("regionBarSvg");
      svgR.innerHTML = "";
      const regions = [...new Set(allRows.map(d => d.region))];
      const regStats = regions.map(reg => {{
        const sub = allRows.filter(d => d.region === reg);
        const avgY = y => {{
          const a = sub.filter(d => d.year === y).map(d => d.youth_unemployment_pct);
          return a.length ? a.reduce((x,y)=>x+y,0)/a.length : 0;
        }};
        return {{ reg, r19: avgY(2019), peak: Math.max(avgY(2020), avgY(2021)), r25: avgY(2025) }};
      }}).sort((a,b) => b.r25 - a.r25);

      const W=620, H=330, m={{t:28, r:16, b:68, l:42}};
      const pw=W-m.l-m.r, ph=H-m.t-m.b;
      const maxR = Math.max(28, ...regStats.flatMap(d => [d.r19, d.peak, d.r25])) * 1.12;
      const y = v => m.t + ph - (v / maxR) * ph;
      const grpW = regStats.length ? pw / regStats.length : pw;

      for (let g=0; g<=4; g++) {{
        const val = (maxR/4)*g;
        svgR.appendChild(el("line", {{ x1:m.l, x2:W-m.r, y1:y(val), y2:y(val), stroke:"#cbd5e1", "stroke-dasharray":"3,3" }}));
        svgR.appendChild(el("text", {{ x:m.l-6, y:y(val)+4, "text-anchor":"end", "font-size":"10.5", fill:"#64748b" }}, Math.round(val)+"%"));
      }}
      regStats.forEach((d, i) => {{
        const gx = m.l + i*grpW + grpW*0.14;
        const bw = Math.max(8, grpW*0.22);
        [["r19","#64748b","2019 Baseline"], ["peak","#dc2626","COVID Peak"], ["r25","#2563eb","2025 Latest"]].forEach(([k,col,lbl], j) => {{
          const val = d[k];
          const rect = el("rect", {{ x:gx + j*(bw+3), y:y(val), width:bw, height:m.t+ph-y(val), rx:3, fill:col, style:"cursor:pointer" }});
          rect.onmousemove = evt => showTip(evt, `<strong>${{d.reg}}</strong><br>${{lbl}}: <b>${{fmt(val)}}%</b>`);
          rect.onmouseleave = hideTip;
          svgR.appendChild(rect);
        }});
        const shortReg = d.reg.replace("Middle East & North Africa","MENA").replace("Latin America & Caribbean","LAC").replace("Europe & Central Asia","Europe & CA").replace("Sub-Saharan Africa","Sub-Saharan").replace("East Asia & Pacific","East Asia");
        svgR.appendChild(el("text", {{ x:m.l + i*grpW + grpW/2, y:H-42, "text-anchor":"middle", "font-size":"10", fill:"#475569", transform:`rotate(-18, ${{m.l + i*grpW + grpW/2}}, ${{H-42}})` }}, shortReg));
      }});
      [["#64748b","2019 Baseline"],["#dc2626","2020-21 Peak"],["#2563eb","2025 Latest"]].forEach(([c,l],i) => {{
        svgR.appendChild(el("rect", {{ x:m.l+i*145, y:5, width:11, height:11, rx:2, fill:c }}));
        svgR.appendChild(el("text", {{ x:m.l+i*145+15, y:14, "font-size":"10.5", fill:"#475569", "font-weight":"600" }}, l));
      }});

      // Page 2 Right: Income Group Comparison
      const svgI = document.getElementById("incomeBarSvg");
      svgI.innerHTML = "";
      const order = ["Low income", "Lower middle income", "Upper middle income", "High income"];
      const incStats = order.map(inc => {{
        const arr = yearRows.filter(d => d.income_group === inc).map(d => d.youth_unemployment_pct);
        return {{
          inc,
          mean: arr.length ? arr.reduce((a,b)=>a+b,0)/arr.length : 0,
          med: quantile(arr, 0.5) || 0,
          n: arr.length
        }};
      }});
      const maxI = Math.max(25, ...incStats.map(d => d.mean)) * 1.15;
      const yI = v => m.t + ph - (v / maxI) * ph;
      const gW = pw / incStats.length;
      for (let g=0; g<=4; g++) {{
        const val = (maxI/4)*g;
        svgI.appendChild(el("line", {{ x1:m.l, x2:W-m.r, y1:yI(val), y2:yI(val), stroke:"#cbd5e1", "stroke-dasharray":"3,3" }}));
        svgI.appendChild(el("text", {{ x:m.l-6, y:yI(val)+4, "text-anchor":"end", "font-size":"10.5", fill:"#64748b" }}, Math.round(val)+"%"));
      }}
      incStats.forEach((d, i) => {{
        const gx = m.l + i*gW + gW*0.18;
        const bw = gW*0.28;
        [["mean","#0d9488","Mean"], ["med","#f59e0b","Median"]].forEach(([k,col,lbl], j) => {{
          const val = d[k];
          const rect = el("rect", {{ x:gx+j*(bw+5), y:yI(val), width:bw, height:m.t+ph-yI(val), rx:4, fill:col, style:"cursor:pointer" }});
          rect.onmousemove = evt => showTip(evt, `<strong>${{d.inc}}</strong> (n=${{d.n}})<br>${{lbl}}: <b>${{fmt(val)}}%</b>`);
          rect.onmouseleave = hideTip;
          svgI.appendChild(rect);
        }});
        svgI.appendChild(el("text", {{ x:m.l + i*gW + gW/2, y:H-42, "text-anchor":"middle", "font-size":"10.5", fill:"#475569" }}, d.inc.replace(" income","")));
      }});
      [["#0d9488","Mean Rate"],["#f59e0b","Median Rate"]].forEach(([c,l],i) => {{
        svgI.appendChild(el("rect", {{ x:m.l+i*130, y:5, width:11, height:11, rx:2, fill:c }}));
        svgI.appendChild(el("text", {{ x:m.l+i*130+15, y:14, "font-size":"10.5", fill:"#475569", "font-weight":"600" }}, l));
      }});

      // Heatmap table
      const years = [2016,2017,2018,2019,2020,2021,2022,2023,2024,2025];
      let html = `<table><thead><tr><th>Region</th>${{years.map(yr=>`<th class="num">${{yr}}</th>`).join("")}}</tr></thead><tbody>`;
      regStats.forEach(rs => {{
        const sub = allRows.filter(d => d.region === rs.reg);
        html += `<tr><td><strong>${{rs.reg}}</strong></td>`;
        years.forEach(yr => {{
          const arr = sub.filter(d => d.year === yr).map(d => d.youth_unemployment_pct);
          const avg = arr.length ? arr.reduce((a,b)=>a+b,0)/arr.length : null;
          const intensity = avg ? Math.min(1, Math.max(0, (avg - 8) / 20)) : 0;
          const bg = avg ? `rgba(220, 38, 38, ${{(0.08 + intensity * 0.55).toFixed(2)}})` : "transparent";
          html += `<td class="num" style="background:${{bg}};font-weight:600">${{avg ? fmt(avg,1)+"%" : "—"}}</td>`;
        }});
        html += `</tr>`;
      }});
      html += `</tbody></table>`;
      document.getElementById("heatmapContainer").innerHTML = html;
    }}

    function renderRiskAndAudit() {{
      const filteredSum = DATA.summary.filter(d =>
        (state.region === "All" || d.region === state.region) &&
        (state.income === "All" || d.income_group === state.income) &&
        (!state.balancedOnly || d.has_full_10yr_panel) &&
        (!state.search || d.country_name.toLowerCase().includes(state.search) || d.country_code.toLowerCase().includes(state.search))
      );

      // Scatter Plot
      const svgS = document.getElementById("scatterSvg");
      svgS.innerHTML = "";
      const W=620, H=350, m={{t:20, r:24, b:44, l:46}};
      const pw=W-m.l-m.r, ph=H-m.t-m.b;
      const maxX=80, maxY=11.5;
      const x = v => m.l + (v/maxX)*pw;
      const y = v => m.t + ph - (v/maxY)*ph;

      svgS.appendChild(el("line", {{ x1:x(20), x2:x(20), y1:m.t, y2:m.t+ph, stroke:"#64748b", "stroke-dasharray":"5,4" }}));
      svgS.appendChild(el("line", {{ x1:m.l, x2:W-m.r, y1:y(3), y2:y(3), stroke:"#64748b", "stroke-dasharray":"5,4" }}));
      [0,20,40,60,80].forEach(v => svgS.appendChild(el("text", {{ x:x(v), y:H-16, "text-anchor":"middle", "font-size":"10.5", fill:"#64748b" }}, v+"%")));
      [0,3,6,9].forEach(v => svgS.appendChild(el("text", {{ x:m.l-8, y:y(v)+4, "text-anchor":"end", "font-size":"10.5", fill:"#64748b" }}, v+" pp")));

      const quadCols = {{
        "1. Chronic High & Volatile": "#dc2626",
        "2. Chronic High & Sticky": "#d97706",
        "3. Moderate/Low & Shock-Sensitive": "#2563eb",
        "4. Low & Resilient": "#059669"
      }};
      filteredSum.forEach(d => {{
        if (d.avg_10yr_pct === null || d.std_dev_pct === null) return;
        const c = el("circle", {{
          cx: x(d.avg_10yr_pct),
          cy: y(d.std_dev_pct),
          r: Math.max(4, Math.min(12, (d.rate_2025_pct || 12) / 6)),
          fill: quadCols[d.risk_quadrant] || "#64748b",
          opacity: 0.78,
          stroke: "#fff",
          "stroke-width": 1,
          style: "cursor:pointer"
        }});
        c.onmousemove = evt => showTip(evt, `<strong>${{d.country_name}} (${{d.country_code}})</strong><br>${{d.risk_quadrant}}<br>10-Yr Mean: <b>${{fmt(d.avg_10yr_pct)}}%</b><br>Std Dev: <b>${{fmt(d.std_dev_pct)}} pp</b><br>2025 Rate: <b>${{fmt(d.rate_2025_pct)}}%</b>`);
        c.onmouseleave = hideTip;
        svgS.appendChild(c);
      }});

      // Movers Diverging Bars
      const svgM = document.getElementById("moversSvg");
      svgM.innerHTML = "";
      const withChange = filteredSum.filter(d => d.net_change_2016_2025_pct_pts !== null);
      const best = [...withChange].sort((a,b) => a.net_change_2016_2025_pct_pts - b.net_change_2016_2025_pct_pts).slice(0, 7);
      const worst = [...withChange].sort((a,b) => b.net_change_2016_2025_pct_pts - a.net_change_2016_2025_pct_pts).slice(0, 7);
      const movers = [...worst, ...best.reverse()];
      const W2=620, H2=350, m2={{t:14, r:45, b:24, l:165}};
      const pw2=W2-m2.l-m2.r, ph2=H2-m2.t-m2.b;
      const minV = Math.min(-10, ...movers.map(d => d.net_change_2016_2025_pct_pts));
      const maxV = Math.max(10, ...movers.map(d => d.net_change_2016_2025_pct_pts));
      const x2 = v => m2.l + ((v - minV) / (maxV - minV)) * pw2;
      svgM.appendChild(el("line", {{ x1:x2(0), x2:x2(0), y1:m2.t, y2:m2.t+ph2, stroke:"#334155", "stroke-width":1.5 }}));
      const rH = movers.length ? ph2 / movers.length : ph2;
      movers.forEach((d, i) => {{
        const val = d.net_change_2016_2025_pct_pts;
        const cy = m2.t + i*rH + 3;
        const bh = Math.max(10, rH - 6);
        const bx = val >= 0 ? x2(0) : x2(val);
        const bw = Math.abs(x2(val) - x2(0));
        const col = val < 0 ? "#059669" : "#d97706";
        const lbl = d.country_name.length > 21 ? d.country_name.slice(0,19)+"…" : d.country_name;
        svgM.appendChild(el("text", {{ x:m2.l-8, y:cy+bh*0.75, "text-anchor":"end", "font-size":"11", fill:"#475569" }}, lbl));
        const rect = el("rect", {{ x:bx, y:cy, width:bw, height:bh, rx:3, fill:col, style:"cursor:pointer" }});
        rect.onmousemove = evt => showTip(evt, `<strong>${{d.country_name}}</strong><br>2016: <b>${{fmt(d.rate_2016_pct)}}%</b> → 2025: <b>${{fmt(d.rate_2025_pct)}}%</b><br>Net Change: <b>${{fmtSigned(val)}} pp</b>`);
        rect.onmouseleave = hideTip;
        svgM.appendChild(rect);
        svgM.appendChild(el("text", {{ x: val>=0 ? bx+bw+5 : bx-5, y:cy+bh*0.75, "text-anchor": val>=0?"start":"end", "font-size":"10.5", "font-weight":"700", fill:col }}, fmtSigned(val,1)));
      }});

      // Fragility Audit Table
      const incomplete = DATA.summary.filter(d => !d.has_full_10yr_panel);
      const rowsHtml = incomplete.map(d => {{
        const sub = DATA.countries.filter(r => r.country_code === d.country_code).sort((a,b)=>b.year-a.year)[0];
        const fcvRow = DATA.fcv.find(f => f.year === sub.year);
        return `<tr>
          <td><strong>${{d.country_name}} (${{d.country_code}})</strong></td>
          <td>${{d.region}}</td>
          <td class="num">${{d.years_observed}} / 10</td>
          <td class="num">${{sub.year}}</td>
          <td class="num"><strong>${{fmt(sub.youth_unemployment_pct)}}%</strong></td>
          <td class="num">${{fcvRow ? fmt(fcvRow.youth_unemployment_pct)+"%" : "—"}}</td>
        </tr>`;
      }}).join("");
      document.getElementById("auditTableWrap").innerHTML = `
        <table>
          <thead><tr><th>Country</th><th>Region</th><th class="num">Years Observed</th><th class="num">Last Year</th><th class="num">Last Rate (%)</th><th class="num">FCV Benchmark</th></tr></thead>
          <tbody>${{rowsHtml}}</tbody>
        </table>`;
    }}

    function render() {{
      const allRows = getFilteredAllYears();
      const yearRows = getFilteredYearRows();
      renderKPIs(yearRows);
      renderTrend(allRows);
      renderHotspots(yearRows);
      renderTable(yearRows);
      renderRegionAndIncome(allRows, yearRows);
      renderRiskAndAudit();
    }}

    initFilters();
    render();
  </script>
</body>
</html>
"""
    OUT_HTML.write_text(html, encoding="utf-8")
    print(f"[INFO] Built interactive Power BI-style dashboard at {OUT_HTML} ({OUT_HTML.stat().st_size:,} bytes)")


if __name__ == "__main__":
    main()
