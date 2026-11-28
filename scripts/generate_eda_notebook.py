"""
generate_eda_notebook.py
------------------------
Builds and runs the beginner-friendly EDA & data cleaning notebook:
notebooks/01_eda_and_data_cleaning.ipynb
"""

from pathlib import Path
import nbformat as nbf
from nbconvert.preprocessors import ExecutePreprocessor

PROJECT_ROOT = Path(__file__).resolve().parent.parent
NB_PATH = PROJECT_ROOT / "notebooks" / "01_eda_and_data_cleaning.ipynb"


def build_notebook():
    nb = nbf.v4.new_notebook()
    cells = []

    def add_md(text):
        cells.append(nbf.v4.new_markdown_cell(text.strip()))

    def add_code(text):
        cells.append(nbf.v4.new_code_cell(text.strip()))

    add_md(
        """
# Global Youth Unemployment Analysis (2016–2025)
## Exploratory Data Analysis & Data Cleaning

**Dataset:** World Bank WDI — Youth Unemployment (ages 15–24, %)  
**Goal:** Load the raw CSV, inspect data quality, clean and convert text into `snake_case`, remove any duplicates, create helpful new columns, save clean files for PostgreSQL & Power BI, and make easy-to-read charts.
        """
    )

    add_md("## 1. Import Libraries & Load Raw Data")
    add_code(
        """
import os
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns

# Set a clean visual style for plots
sns.set_style("whitegrid")

# Load the raw dataset
raw_file = "../data/raw/youth_unemployment_raw.csv"
df = pd.read_csv(raw_file)

print("Rows and columns:", df.shape)
df.head(10)
        """
    )

    add_md("## 2. Check Data Types, Missing Values & Duplicates")
    add_code(
        """
# View column names and data types
df.info()
        """
    )

    add_code(
        """
# Check missing values in each column
print("Missing values per column:")
print(df.isnull().sum())

# Check duplicate rows
print("\\nExact duplicate rows:", df.duplicated().sum())
print("Duplicate (country_code, year) pairs:", df.duplicated(subset=["country_code", "year"]).sum())

# Check summary statistics
df.describe()
        """
    )

    add_code(
        """
# Check how many rows are countries vs World Bank regional/income aggregates
print("Counts by is_aggregate:")
print(df["is_aggregate"].value_counts())

# Check if any real country is missing region or income_group
countries_only = df[df["is_aggregate"] == False]
print("\\nMissing values in real countries:")
print(countries_only.isnull().sum())

# Check how many years each country has (should be 10 years: 2016-2025)
years_per_country = countries_only.groupby("country")["year"].count()
print("\\nCountries with fewer than 10 years of data:")
print(years_per_country[years_per_country < 10])
        """
    )

    add_md(
        """
### What We Found in Step 2:
1. The dataset has **2,336 rows** and **8 columns**.
2. There are **480 missing values** in `region` and `income_group`, and **all 480** belong to World Bank aggregate rows (`is_aggregate == True`). Real countries (`is_aggregate == False`) have **zero missing values**.
3. Five countries (`Lebanon`, `Sudan`, `South Sudan`, `Ukraine`, `West Bank and Gaza`) have fewer than 10 years of data.
        """
    )

    add_md("## 3. Data Cleaning, Formatting & Snake Case Standardization")
    add_code(
        """
# Make a clean copy of the raw dataframe
df_clean = df.copy()

# 1. Convert all column names to clean snake_case
df_clean.columns = (
    df_clean.columns
    .str.strip()
    .str.lower()
    .str.replace(" ", "_", regex=False)
    .str.replace("-", "_", regex=False)
)

# Rename two columns for cleaner naming
df_clean = df_clean.rename(columns={
    "country": "country_name",
    "youth_unemployment_15_24_pct": "youth_unemployment_pct"
})

print("Cleaned column names:", list(df_clean.columns))
        """
    )

    add_code(
        """
# 2. Remove extra spaces from text columns
text_cols = ["country_name", "country_code", "region", "income_group", "source"]
for col in text_cols:
    df_clean[col] = df_clean[col].astype(str).str.strip()

# Make sure country_code is always uppercase (e.g., USA, BGD)
df_clean["country_code"] = df_clean["country_code"].str.upper()

# Replace 'nan' strings (created by astype(str) on nulls) in region & income_group
df_clean["region"] = df_clean["region"].replace("nan", "World Bank Aggregate")
df_clean["income_group"] = df_clean["income_group"].replace("nan", "World Bank Aggregate")

# 3. Remove duplicates (if any exist)
before = len(df_clean)
df_clean = df_clean.drop_duplicates()
df_clean = df_clean.drop_duplicates(subset=["country_code", "year"], keep="first")
after = len(df_clean)
print("Rows removed during duplicate check:", before - after)

# 4. Add a simple entity_type column ('country' or 'aggregate')
df_clean["entity_type"] = "country"
df_clean.loc[df_clean["is_aggregate"] == True, "entity_type"] = "aggregate"

# 5. Create simple snake_case slug columns for country and region
def make_snake_case(text):
    text = str(text).strip().lower()
    for ch in [" ", "-", ",", ".", "&", "(", ")", "'", ":"]:
        text = text.replace(ch, "_")
    while "__" in text:
        text = text.replace("__", "_")
    return text.strip("_")

df_clean["country_slug"] = df_clean["country_name"].apply(make_snake_case)
df_clean["region_slug"] = df_clean["region"].apply(make_snake_case)
df_clean["income_group_slug"] = df_clean["income_group"].apply(make_snake_case)

# 6. Fix data types & round percentage to 2 decimal places for clean display (keep 4 decimals for precision)
df_clean["year"] = df_clean["year"].astype(int)
df_clean["youth_unemployment_pct"] = pd.to_numeric(df_clean["youth_unemployment_pct"]).round(4)

print("\\nMissing values after cleaning:")
print(df_clean.isnull().sum())
df_clean.head(5)
        """
    )

    add_md("## 4. Create Helpful New Features (Transformations)")
    add_code(
        """
# Sort by country_code and year before calculating year-over-year changes
df_clean = df_clean.sort_values(["country_code", "year"]).reset_index(drop=True)

# 1. Year-over-Year change in percentage points and percent change
df_clean["yoy_change_pct_pts"] = df_clean.groupby("country_code")["youth_unemployment_pct"].diff().round(4)
df_clean["yoy_pct_change"] = (df_clean.groupby("country_code")["youth_unemployment_pct"].pct_change() * 100).round(4)

# 2. Change compared to 2019 (pre-COVID baseline)
rates_2019 = df_clean[df_clean["year"] == 2019][["country_code", "youth_unemployment_pct"]]
rates_2019 = rates_2019.rename(columns={"youth_unemployment_pct": "rate_2019_pct"})
df_clean = df_clean.merge(rates_2019, on="country_code", how="left")
df_clean["change_vs_2019_pct_pts"] = (df_clean["youth_unemployment_pct"] - df_clean["rate_2019_pct"]).round(4)

# 3. Assign period_era using a simple beginner function
def get_period_era(year):
    if year <= 2019:
        return "pre_pandemic_2016_2019"
    elif year <= 2021:
        return "pandemic_shock_2020_2021"
    else:
        return "post_pandemic_2022_2025"

df_clean["period_era"] = df_clean["year"].apply(get_period_era)

# 4. Assign severity_tier using a simple beginner function
def get_severity_tier(rate):
    if rate < 10:
        return "low_under_10"
    elif rate < 20:
        return "moderate_10_to_20"
    elif rate < 35:
        return "elevated_20_to_35"
    else:
        return "critical_35_plus"

df_clean["severity_tier"] = df_clean["youth_unemployment_pct"].apply(get_severity_tier)

# 5. Add income group sorting rank
income_ranks = {
    "Low income": 1,
    "Lower middle income": 2,
    "Upper middle income": 3,
    "High income": 4,
    "World Bank Aggregate": 0
}
df_clean["income_group_rank"] = df_clean["income_group"].map(income_ranks)

# 6. Check how many years each entity has (10 = full 10-year panel)
year_counts = df_clean.groupby("country_code")["year"].agg(["count", "min", "max"]).reset_index()
year_counts = year_counts.rename(columns={
    "count": "years_observed",
    "min": "first_year_observed",
    "max": "last_year_observed"
})
year_counts["has_full_10yr_panel"] = year_counts["years_observed"] == 10
df_clean = df_clean.merge(year_counts, on="country_code", how="left")

# 7. Flag the peak COVID year (2020 or 2021) for each entity
covid_years = df_clean[df_clean["year"].isin([2020, 2021])]
peak_rows = covid_years.groupby("country_code")["youth_unemployment_pct"].idxmax()
df_clean["is_covid_peak_year"] = False
df_clean.loc[peak_rows, "is_covid_peak_year"] = True

df_clean[["country_code", "year", "youth_unemployment_pct", "yoy_change_pct_pts", "severity_tier", "period_era"]].head(10)
        """
    )

    add_md("## 5. Save Cleaned Datasets for PostgreSQL & Power BI")
    add_code(
        """
os.makedirs("../data/processed", exist_ok=True)
os.makedirs("../reports/figures", exist_ok=True)

# Metadata table (simple 1-row table for source info)
dim_source_metadata = pd.DataFrame([{
    "indicator_code": "SL.UEM.1524.ZS",
    "indicator_name": "Unemployment, youth total (% of total labor force ages 15-24) (modeled ILO estimate)",
    "source_organization": "World Bank WDI / International Labour Organization (ILO)",
    "file_last_updated": "2026-11-11",
    "ilo_data_accessed": "2026-01-17",
    "raw_source_text": df_clean["source"].iloc[0]
}])
df_clean["source_id"] = 1

# Entity dimension table
dim_entity = df_clean[[
    "country_code", "country_name", "country_slug", "entity_type", "is_aggregate",
    "region", "region_slug", "income_group", "income_group_rank",
    "has_full_10yr_panel", "years_observed", "first_year_observed", "last_year_observed"
]].drop_duplicates(subset=["country_code"]).sort_values(["entity_type", "country_code"])

# Fact table
fact_youth_unemployment = df_clean[[
    "country_code", "source_id", "year", "period_era", "youth_unemployment_pct",
    "yoy_change_pct_pts", "yoy_pct_change", "change_vs_2019_pct_pts",
    "severity_tier", "is_covid_peak_year"
]]

# Save warehouse tables
dim_source_metadata.to_csv("../data/processed/dim_source_metadata.csv", index=False)
dim_entity.to_csv("../data/processed/dim_entity.csv", index=False)
fact_youth_unemployment.to_csv("../data/processed/fact_youth_unemployment.csv", index=False)

# Also save separate clean files for Countries vs Aggregates
countries_df = df_clean[df_clean["entity_type"] == "country"].drop(columns=["source", "rate_2019_pct"])
aggregates_df = df_clean[df_clean["entity_type"] == "aggregate"].drop(columns=["source", "rate_2019_pct"])

countries_df.to_csv("../data/processed/youth_unemployment_clean_countries.csv", index=False)
aggregates_df.to_csv("../data/processed/youth_unemployment_clean_aggregates.csv", index=False)

# Save a 1-row-per-country summary file for scatter charts & KPIs
country_summary = countries_df.groupby([
    "country_code", "country_name", "region", "income_group",
    "income_group_rank", "has_full_10yr_panel", "years_observed"
]).agg(
    min_rate_pct=("youth_unemployment_pct", "min"),
    max_rate_pct=("youth_unemployment_pct", "max"),
    avg_10yr_pct=("youth_unemployment_pct", "mean"),
    std_dev_pct=("youth_unemployment_pct", "std")
).round(4).reset_index()

for yr in [2016, 2019, 2020, 2021, 2025]:
    temp = countries_df[countries_df["year"] == yr][["country_code", "youth_unemployment_pct"]]
    temp = temp.rename(columns={"youth_unemployment_pct": f"rate_{yr}_pct"})
    country_summary = country_summary.merge(temp, on="country_code", how="left")

country_summary["net_change_2016_2025_pct_pts"] = (country_summary["rate_2025_pct"] - country_summary["rate_2016_pct"]).round(4)
country_summary["net_change_vs_2019_pct_pts"] = (country_summary["rate_2025_pct"] - country_summary["rate_2019_pct"]).round(4)

def get_risk_quadrant(row):
    if row["avg_10yr_pct"] >= 20 and row["std_dev_pct"] >= 3:
        return "1. Chronic High & Volatile"
    elif row["avg_10yr_pct"] >= 20 and row["std_dev_pct"] < 3:
        return "2. Chronic High & Sticky"
    elif row["avg_10yr_pct"] < 20 and row["std_dev_pct"] >= 3:
        return "3. Moderate/Low & Shock-Sensitive"
    else:
        return "4. Low & Resilient"

country_summary["risk_quadrant"] = country_summary.apply(get_risk_quadrant, axis=1)
country_summary.to_csv("../data/processed/youth_unemployment_country_summary.csv", index=False)

print("All processed CSV files saved successfully!")
        """
    )

    add_md("## 6. Exploratory Data Analysis (EDA) Visualizations")

    add_md("### 6.1 Global Trend vs. World Benchmark (2016–2025)")
    add_code(
        """
# Calculate yearly average and median across countries
yearly_country = countries_df.groupby("year")["youth_unemployment_pct"].agg(["mean", "median"]).round(2)
world_trend = aggregates_df[aggregates_df["country_code"] == "WLD"].set_index("year")["youth_unemployment_pct"].round(2)
yearly_country["world_benchmark"] = world_trend
print(yearly_country)

# Plot line chart
plt.figure(figsize=(10, 5))
plt.plot(yearly_country.index, yearly_country["mean"], marker="o", label="Country Average")
plt.plot(yearly_country.index, yearly_country["world_benchmark"], marker="s", linestyle="--", label="World Benchmark (WLD)")
plt.plot(yearly_country.index, yearly_country["median"], marker="^", label="Country Median")
plt.title("Global Youth Unemployment Trend (2016–2025)")
plt.xlabel("Year")
plt.ylabel("Youth Unemployment Rate (%)")
plt.xticks(range(2016, 2026))
plt.legend()
plt.tight_layout()
plt.savefig("../reports/figures/01_global_trend_and_pandemic_shock.png", dpi=150)
plt.show()
        """
    )

    add_md("### 6.2 Regional Trends (Balanced 10-Year Panel)")
    add_code(
        """
# Keep only countries with all 10 years so regional trends are fair across years
balanced_df = countries_df[countries_df["has_full_10yr_panel"] == True]
reg_yearly = balanced_df.groupby(["region", "year"])["youth_unemployment_pct"].mean().reset_index()

plt.figure(figsize=(11, 5.5))
sns.lineplot(data=reg_yearly, x="year", y="youth_unemployment_pct", hue="region", marker="o")
plt.title("Regional Youth Unemployment Trends (2016–2025, Balanced Panel)")
plt.xlabel("Year")
plt.ylabel("Average Youth Unemployment Rate (%)")
plt.xticks(range(2016, 2026))
plt.legend(bbox_to_anchor=(1.02, 1), loc="upper left")
plt.tight_layout()
plt.savefig("../reports/figures/02_regional_trajectories_balanced_panel.png", dpi=150)
plt.show()
        """
    )

    add_md("### 6.3 Youth Unemployment by Income Group (2025)")
    add_code(
        """
df_2025 = countries_df[countries_df["year"] == 2025]
income_order = ["Low income", "Lower middle income", "Upper middle income", "High income"]

print(df_2025.groupby("income_group")["youth_unemployment_pct"].agg(["count", "mean", "median", "min", "max"]).reindex(income_order).round(2))

plt.figure(figsize=(10, 5))
sns.boxplot(data=df_2025, x="income_group", y="youth_unemployment_pct", order=income_order, palette="Blues")
plt.title("2025 Youth Unemployment Distribution by Income Group")
plt.xlabel("Income Group")
plt.ylabel("Youth Unemployment Rate (%)")
plt.tight_layout()
plt.savefig("../reports/figures/03_income_group_distribution_2025.png", dpi=150)
plt.show()
        """
    )

    add_md("### 6.4 Top 12 Highest Countries (2025) & Biggest 10-Year Movers")
    add_code(
        """
top_12 = country_summary.sort_values("rate_2025_pct", ascending=False).head(12)
full_countries = country_summary[country_summary["has_full_10yr_panel"] == True]
best_8 = full_countries.sort_values("net_change_2016_2025_pct_pts").head(8)
worst_8 = full_countries.sort_values("net_change_2016_2025_pct_pts", ascending=False).head(8)
movers = pd.concat([best_8, worst_8]).sort_values("net_change_2016_2025_pct_pts")

fig, axes = plt.subplots(1, 2, figsize=(13, 5.5))

# Left chart: Top 12 hotspots in 2025
top_12_sorted = top_12.sort_values("rate_2025_pct")
axes[0].barh(top_12_sorted["country_name"], top_12_sorted["rate_2025_pct"], color="crimson")
axes[0].set_title("Top 12 Highest Youth Unemployment (2025)")
axes[0].set_xlabel("Rate (%)")

# Right chart: Biggest improvers vs deteriorators
bar_colors = ["seagreen" if x < 0 else "darkorange" for x in movers["net_change_2016_2025_pct_pts"]]
axes[1].barh(movers["country_name"], movers["net_change_2016_2025_pct_pts"], color=bar_colors)
axes[1].axvline(0, color="black", linewidth=0.8)
axes[1].set_title("Biggest Changes from 2016 to 2025 (Percentage Points)")
axes[1].set_xlabel("Change (Percentage Points)")

plt.tight_layout()
plt.savefig("../reports/figures/04_top_hotspots_and_decade_movers.png", dpi=150)
plt.show()
        """
    )

    add_md("### 6.5 10-Year Average vs. Volatility (Standard Deviation)")
    add_code(
        """
plt.figure(figsize=(10, 5.5))
sns.scatterplot(data=full_countries, x="avg_10yr_pct", y="std_dev_pct", hue="region", s=70, alpha=0.8)
plt.axvline(20, color="gray", linestyle="--")
plt.axhline(3, color="gray", linestyle="--")
plt.title("10-Year Average Rate vs. Volatility (2016–2025)")
plt.xlabel("10-Year Average Rate (%)")
plt.ylabel("10-Year Standard Deviation (Percentage Points)")
plt.legend(bbox_to_anchor=(1.02, 1), loc="upper left")
plt.tight_layout()
plt.savefig("../reports/figures/05_risk_volatility_quadrant.png", dpi=150)
plt.show()

print(full_countries["risk_quadrant"].value_counts())
        """
    )

    add_md("### 6.6 Region × Year Heatmap (2016–2025)")
    add_code(
        """
heatmap_data = balanced_df.groupby(["region", "year"])["youth_unemployment_pct"].mean().unstack("year").round(1)
heatmap_data = heatmap_data.sort_values(2025, ascending=False)

plt.figure(figsize=(11, 4.5))
sns.heatmap(heatmap_data, annot=True, fmt=".1f", cmap="YlOrRd")
plt.title("Regional Average Youth Unemployment Heatmap (2016–2025)")
plt.xlabel("Year")
plt.ylabel("Region")
plt.tight_layout()
plt.savefig("../reports/figures/06_regional_heatmap_decade.png", dpi=150)
plt.show()
        """
    )

    add_md(
        """
## 7. Summary of EDA Findings
1. **COVID-19 Impact:** Global youth unemployment spiked in 2020 (`17.10%` World benchmark) and steadily declined to `13.41%` by 2025.
2. **Highest-Risk Region:** Middle East & North Africa had the highest regional average every year (`23.11%` in 2025), led by Djibouti (`76.77%`) and Libya (`50.06%`).
3. **Biggest Turnarounds:** Bosnia and Herzegovina (`-28.06 pp`), Greece (`-25.83 pp`), St. Lucia (`-25.63 pp`), and Spain (`-19.70 pp`) improved the most since 2016.
4. **Clean Data Ready:** All columns use `snake_case`, duplicates were checked and removed, missing aggregate labels were handled, and clean tables were exported to `data/processed/`.
        """
    )

    nb["cells"] = cells
    nb["metadata"] = {
        "kernelspec": {
            "display_name": "Python 3 (.venv)",
            "language": "python",
            "name": "python3",
        },
        "language_info": {
            "name": "python",
            "version": "3.12",
        },
    }
    return nb


def main():
    nb = build_notebook()
    NB_PATH.parent.mkdir(parents=True, exist_ok=True)
    with open(NB_PATH, "w", encoding="utf-8") as f:
        nbf.write(nb, f)

    ep = ExecutePreprocessor(timeout=180, kernel_name="python3")
    ep.preprocess(nb, {"metadata": {"path": str(NB_PATH.parent)}})

    with open(NB_PATH, "w", encoding="utf-8") as f:
        nbf.write(nb, f)

    print("Beginner-friendly notebook executed and saved to:", NB_PATH)


if __name__ == "__main__":
    main()
