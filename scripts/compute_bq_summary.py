"""
compute_bq_summary.py
---------------------
Simple Python script that computes the same 8 Business Question tables
as sql/03_business_questions.sql and saves them to reports/business_questions_analysis.md.
"""

from pathlib import Path
import pandas as pd

project_root = Path(__file__).resolve().parent.parent
processed = project_root / "data" / "processed"
out_path = project_root / "reports" / "business_questions_analysis.md"

# Load cleaned tables
dim_entity = pd.read_csv(processed / "dim_entity.csv")
fact = pd.read_csv(processed / "fact_youth_unemployment.csv")
summary = pd.read_csv(processed / "youth_unemployment_country_summary.csv")

df = fact.merge(dim_entity, on="country_code", how="left")
countries = df[df["entity_type"] == "country"].copy()
balanced = countries[countries["has_full_10yr_panel"] == True].copy()

lines = [
    "# Business Questions — Analytical Summary",
    "",
    "Matching SQL queries are in [03_business_questions.sql](file:///d:/NewProject/sql/03_business_questions.sql).",
    "",
]

# BQ1: Global trend vs World benchmark
wld = df[df["country_code"] == "WLD"][["year", "youth_unemployment_pct"]].rename(
    columns={"youth_unemployment_pct": "world_benchmark_pct"}
)
bq1 = countries.groupby("year").agg(
    total_countries=("country_code", "count"),
    avg_country_rate_pct=("youth_unemployment_pct", "mean"),
    critical_countries=("severity_tier", lambda s: (s == "critical_35_plus").sum()),
).reset_index().merge(wld, on="year").round(2)
lines += ["## BQ1: Global Youth Unemployment Trend (2016–2025)", "", bq1.to_markdown(index=False), ""]

# BQ2: Regional COVID-19 shock and recovery
reg_piv = balanced.pivot_table(index="region", columns="year", values="youth_unemployment_pct", aggfunc="mean")
reg_cnt = balanced.groupby("region")["country_code"].nunique()
bq2 = pd.DataFrame({
    "region": reg_piv.index,
    "country_count": reg_cnt.reindex(reg_piv.index).values,
    "avg_2016_pct": reg_piv[2016].round(2).values,
    "avg_2019_pct": reg_piv[2019].round(2).values,
    "avg_2020_pct": reg_piv[2020].round(2).values,
    "avg_2025_pct": reg_piv[2025].round(2).values,
})
bq2["change_2025_vs_2019_pts"] = (bq2["avg_2025_pct"] - bq2["avg_2019_pct"]).round(2)
bq2 = bq2.sort_values("avg_2025_pct", ascending=False)
lines += ["## BQ2: COVID-19 Shock & Recovery by Region (Balanced Panel)", "", bq2.to_markdown(index=False), ""]

# BQ3: Income group comparison in 2025
c25 = countries[countries["year"] == 2025].copy()
bq3 = c25.groupby(["income_group_rank", "income_group"]).agg(
    country_count=("country_code", "count"),
    avg_rate_pct=("youth_unemployment_pct", "mean"),
    min_rate_pct=("youth_unemployment_pct", "min"),
    max_rate_pct=("youth_unemployment_pct", "max"),
    countries_above_20_pct=("youth_unemployment_pct", lambda s: (s >= 20).sum()),
).reset_index().sort_values("income_group_rank").drop(columns=["income_group_rank"]).round(2)
lines += ["## BQ3: 2025 Youth Unemployment by Income Group", "", bq3.to_markdown(index=False), ""]

# BQ4A: Top 10 highest in 2025
bq4a = summary.sort_values("rate_2025_pct", ascending=False).head(10)[
    ["country_code", "country_name", "region", "income_group", "rate_2025_pct"]
].round(2)
lines += ["## BQ4A: Top 10 Highest Youth Unemployment Countries (2025)", "", bq4a.to_markdown(index=False), ""]

# BQ4B & BQ5: Top 10 improvers and Top 10 deteriorators
full_sum = summary[summary["has_full_10yr_panel"] == True].copy()
bq4b = full_sum.sort_values("net_change_2016_2025_pct_pts").head(10)[
    ["country_code", "country_name", "region", "rate_2016_pct", "rate_2025_pct", "net_change_2016_2025_pct_pts"]
].round(2)
bq5 = full_sum.sort_values("net_change_2016_2025_pct_pts", ascending=False).head(10)[
    ["country_code", "country_name", "region", "rate_2016_pct", "rate_2025_pct", "net_change_2016_2025_pct_pts"]
].round(2)
lines += ["## BQ4B: Top 10 Most Improved Countries (2016–2025)", "", bq4b.to_markdown(index=False), ""]
lines += ["## BQ5: Top 10 Most Worsened Countries (2016–2025)", "", bq5.to_markdown(index=False), ""]

# BQ6: Regional spread in 2025
bq6 = c25.groupby("region").agg(
    regional_avg_pct=("youth_unemployment_pct", "mean"),
    lowest_rate_pct=("youth_unemployment_pct", "min"),
    highest_rate_pct=("youth_unemployment_pct", "max"),
).reset_index()
bq6["spread_pts"] = (bq6["highest_rate_pct"] - bq6["lowest_rate_pct"]).round(2)
bq6 = bq6.sort_values("spread_pts", ascending=False).round(2)
lines += ["## BQ6: Regional Min, Max & Spread (2025)", "", bq6.to_markdown(index=False), ""]

# BQ7: Still higher in 2022-2025 than pre-COVID 2016-2019
era = balanced.pivot_table(index=["country_code", "country_name", "region"], columns="period_era", values="youth_unemployment_pct", aggfunc="mean").reset_index()
era["increase_pts"] = (era["post_pandemic_2022_2025"] - era["pre_pandemic_2016_2019"]).round(2)
bq7 = era[era["increase_pts"] > 0].sort_values("increase_pts", ascending=False).head(15)[
    ["country_code", "country_name", "region", "pre_pandemic_2016_2019", "post_pandemic_2022_2025", "increase_pts"]
].round(2)
lines += ["## BQ7: Countries Still Above Pre-COVID Average (2022–2025 vs 2016–2019)", "", bq7.to_markdown(index=False), ""]

# BQ8: Incomplete panel countries
incomplete = countries[(countries["has_full_10yr_panel"] == False) & (countries["year"] == countries["last_year_observed"])]
bq8 = incomplete[
    ["country_code", "country_name", "region", "years_observed", "first_year_observed", "last_year_observed", "youth_unemployment_pct"]
].rename(columns={"youth_unemployment_pct": "last_observed_rate_pct"}).sort_values("last_observed_rate_pct", ascending=False).round(2)
lines += ["## BQ8: Countries Missing Recent Years (Incomplete Panel)", "", bq8.to_markdown(index=False), ""]

out_path.write_text("\n".join(lines), encoding="utf-8")
print("Saved beginner-friendly summary to:", out_path)
