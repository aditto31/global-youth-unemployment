# Global Youth Unemployment (Ages 15–24) — End-to-End Data Analytics Project

**Role:** Senior Data Analyst Portfolio / Production Analytics Project  
**Dataset:** World Bank World Development Indicators (`SL.UEM.1524.ZS` — ILO Modelled Estimates, 2016–2025)  
**Stack:** Python (Pandas, NumPy, Matplotlib, Seaborn, Jupyter Notebook) • PostgreSQL 18 • Power BI Desktop + Interactive HTML Executive Report

---

## Project Folder Structure

```text
d:\NewProject\
├── data/
│   ├── raw/
│   │   └── youth_unemployment_raw.csv                 # Unmodified raw World Bank WDI / ILO extract (2,336 rows)
│   └── processed/
│       ├── dim_source_metadata.csv                    # Parsed indicator & lineage metadata
│       ├── dim_entity.csv                             # Entity dimension (187 countries + 48 WB aggregates)
│       ├── fact_youth_unemployment.csv                # Star-schema fact table (2,336 rows, engineered metrics)
│       ├── youth_unemployment_clean_countries.csv     # Flat sovereign country panel (1,856 rows)
│       ├── youth_unemployment_clean_aggregates.csv    # Flat World Bank macro aggregates (480 rows)
│       └── youth_unemployment_country_summary.csv     # Country-level KPIs, 10-yr volatility & risk quadrant
├── docs/
│   └── data_dictionary.md                             # Star-schema column specs, lineage & governance controls
├── notebooks/
│   └── 01_eda_and_data_cleaning.ipynb                 # Executed EDA, cleaning, snake_case standardization & charts
├── powerbi/
│   ├── executive_theme.json                           # Modern Slate & Cobalt Power BI JSON theme
│   ├── DAX_Measures.dax                               # Complete DAX measure library (KPIs, YoY, 2019 baseline)
│   ├── power_query_m_scripts.m                        # Power Query M ingestion (PostgreSQL 18 + CSV options)
│   └── PowerBI_Dashboard_Spec.md                      # 3-page Power BI Desktop canvas & visual blueprint
├── reports/
│   ├── figures/                                       # 6 publication-grade PNG charts from EDA notebook
│   ├── business_questions_analysis.md                 # Verified analytical tables for BQ1–BQ8
│   └── powerbi_executive_dashboard.html               # Self-contained interactive 3-page executive dashboard
├── scripts/
│   ├── generate_eda_notebook.py                       # Reproducible notebook builder & executor
│   ├── load_to_postgres.py                            # Automated PostgreSQL 18 schema & query runner
│   ├── compute_bq_summary.py                          # Analytical verification script for BQ1–BQ8
│   └── build_interactive_dashboard.py                 # Generates `reports/powerbi_executive_dashboard.html`
├── sql/
│   ├── 01_schema.sql                                  # PostgreSQL `analytics` star schema + semantic BI views
│   ├── 02_load_data.sql                               # `psql` `\copy` ingestion script
│   └── 03_business_questions.sql                      # 8 executive SQL queries (CTEs, window functions, quantiles)
├── .env.example                                       # PostgreSQL credentials template
├── .gitignore
├── requirements.txt
└── README.md
```

---

## Key Analytical Highlights (2016–2025)

1. **Global Post-COVID Normalization:** The World Bank population-weighted global benchmark (`WLD`) spiked from **15.25%** in 2019 to **17.10%** in 2020 (`+1.84 pp`), then declined to **13.30%** in 2024 and **13.41%** in 2025. Countries in the `Critical (>=35%)` tier dropped from **24** in 2020 to **13** in 2023–2025.
2. **Regional Recovery Split (Balanced Panel, n=182):** Five of seven regions recovered below their 2019 baseline by 2025 (`Middle East & North Africa`, `South Asia`, `Latin America & Caribbean`, `Europe & Central Asia`, `East Asia & Pacific`), while `Sub-Saharan Africa` (`+0.32 pp`) and `North America` (`+2.01 pp`) remain slightly above 2019 levels.
3. **Biggest Decade Improvers vs. Deteriorators:** `Bosnia and Herzegovina` (`-28.06 pp`), `Greece` (`-25.83 pp`), `St. Lucia` (`-25.63 pp`), `North Macedonia` (`-19.73 pp`), `Spain` (`-19.70 pp`), and `Saudi Arabia` (`-14.26 pp`, `-58.8%` relative drop) led global improvements, whereas `Botswana` (`+11.15 pp` to `46.00%`), `Iraq` (`+9.57 pp`), `Kenya` (`+7.91 pp`), and `Myanmar` (`+7.26 pp`, `+284.4%` relative surge) saw the sharpest deteriorations.
4. **Data Governance & Survivorship Bias Control:** Five conflict/crisis-affected countries (`UKR` 2021, `PSE` & `SDN` 2022, `LBN` & `SSD` 2023) exited statistical reporting prior to 2025. Both SQL queries and dashboard slicers isolate `has_full_10yr_panel = TRUE` to prevent composition bias.

---

## Quickstart Guide

### 1. Python EDA & Data Pipeline
```powershell
.venv\Scripts\python.exe scripts\generate_eda_notebook.py
.venv\Scripts\python.exe scripts\compute_bq_summary.py
.venv\Scripts\python.exe scripts\build_interactive_dashboard.py
```

### 2. PostgreSQL 18 Warehouse & Business Questions
1. Copy `.env.example` to `.env` and set your local `PGPASSWORD`.
2. Run the automated warehouse loader & SQL business question runner:
```powershell
.venv\Scripts\python.exe scripts\load_to_postgres.py
```
Or execute via `psql`:
```powershell
psql -h localhost -U postgres -d youth_unemployment_db -f sql\01_schema.sql
psql -h localhost -U postgres -d youth_unemployment_db -f sql\02_load_data.sql
psql -h localhost -U postgres -d youth_unemployment_db -f sql\03_business_questions.sql
```

### 3. Power BI Desktop & Interactive Executive Dashboard
- **Instant Interactive Preview:** Open `reports/powerbi_executive_dashboard.html` in any browser for the 3-page interactive Power BI-style dashboard with live Region/Income/Year/Panel slicers.
- **Power BI Desktop Build:** Connect Power BI Desktop using `powerbi/power_query_m_scripts.m` (PostgreSQL 18 or CSV), import `powerbi/executive_theme.json`, paste `powerbi/DAX_Measures.dax`, and follow `powerbi/PowerBI_Dashboard_Spec.md`.
