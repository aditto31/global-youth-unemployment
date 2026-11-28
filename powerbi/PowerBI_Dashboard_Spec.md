# Modern Power BI Executive Report Blueprint

## 1. Semantic Model Architecture (Star Schema)
- **Fact Table:** `fact_youth_unemployment` (2,336 rows, 2016–2025)
- **Dimension Tables:**
  - `dim_entity` (235 rows: 187 countries + 48 WB aggregates) — *1:Many single-direction filter* -> `fact_youth_unemployment[country_code]`
  - `dim_source_metadata` (1 row) — *1:Many* -> `fact_youth_unemployment[source_id]`
- **Theme:** Import [executive_theme.json](file:///d:/NewProject/powerbi/executive_theme.json) via **View -> Themes -> Browse for themes**.
- **Measures:** Paste [DAX_Measures.dax](file:///d:/NewProject/powerbi/DAX_Measures.dax) into a dedicated `_Measures` calculation table.

---

## 2. Three-Page Report Architecture (16:9 Canvas, `1280 x 720`)

### Page 1: Executive Overview & Global Recovery
- **Header Banner:** Report title + `[Dynamic Page Subtitle]` + Slicers (`Year`, `Region`, `Income Group`, `has_full_10yr_panel`).
- **Top KPI Row (5 New Card Visuals with Accent Bars):**
  1. `Latest Youth Unemployment %` (with `YoY Change (pp)` reference label)
  2. `World Weighted Benchmark %` (`WLD` benchmark)
  3. `Gap vs World Benchmark (pp)`
  4. `Critical Tier Countries (>=35%)`
  5. `Reporting Countries Count` (alerts user when incomplete conflict-affected countries drop off)
- **Main Left (60%):** Multi-line Area/Line Chart — *Unweighted Country Mean vs. World Benchmark (WLD) vs. Median (2016–2025)* with shaded 2020–2021 COVID-19 constant lines.
- **Main Right (40%):** Horizontal Bar Chart — *Top 10 Crisis Hotspots (2025)* with conditional color rules (`>=35%` Crimson, `20–35%` Amber).
- **Bottom Strip:** Interactive Sparkline Matrix by `Region` showing `2016`, `2019`, `2020 Peak`, `2025`, and `Recovery Gap vs 2019 (pp)`.

### Page 2: Regional & Income Group Benchmarks
- **Left Visual:** Clustered Column + Line Combo Chart — *2019 Baseline vs. Pandemic Peak vs. 2025 Rate by Region* (filtered to `has_full_10yr_panel = TRUE`).
- **Right Visual:** Box & Whisker / Error-Bar Comparison — *Youth Unemployment Distribution by Income Group* (sorted by `income_group_rank`).
- **Bottom Visual:** Decomposition / Heatmap Matrix — `Region` (rows) × `Year` (columns) with background color gradient (`#FEF3C7` -> `#DC2626`).

### Page 3: Country Risk Matrix, Decade Movers & Data Audit
- **Top-Left:** Scatter Chart — *10-Year Mean (`Avg Youth Unemployment %`) vs. Volatility (`Rate 10Yr StdDev (pp)`)*, bubble size = `Latest Youth Unemployment %`, dashed quadrant lines at `X=20%` and `Y=3.0 pp`.
- **Top-Right:** Diverging Bar Chart — *Top 10 Decade Improvers & Deteriorators (2016 -> 2025)* colored via `[Change Direction Color]`.
- **Bottom:** Searchable Country Detail Table + dedicated **Fragility & Reporting Gap Callout Card** (`UKR`, `PSE`, `SDN`, `LBN`, `SSD`) explaining 2022–2024 statistical drop-offs.
