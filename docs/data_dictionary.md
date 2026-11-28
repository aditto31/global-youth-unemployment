# Data Dictionary & Lineage Specification

## 1. Source Lineage
- **Indicator:** `SL.UEM.1524.ZS` — Unemployment, youth total (% of total labor force ages 15–24) (modeled ILO estimate)
- **Provider:** World Bank World Development Indicators (WDI) / International Labour Organization (ILO)
- **Source File Last Updated:** `2026-11-11`
- **ILO Data Accessed:** `2026-01-17`
- **Coverage:** 2016–2025 (10-year longitudinal panel)
- **Raw Records:** 2,336 rows (187 sovereign countries/territories = 1,856 rows; 48 World Bank macro aggregates = 480 rows)

## 2. Warehouse Star Schema (`analytics` PostgreSQL Schema)

### `analytics.dim_source_metadata`
| Column | Type | Description |
| :--- | :--- | :--- |
| `source_id` | `SERIAL PK` | Surrogate metadata identifier |
| `indicator_code` | `VARCHAR(30)` | Canonical World Bank indicator code (`SL.UEM.1524.ZS`) |
| `indicator_name` | `TEXT` | Full WDI/ILO indicator definition |
| `source_organization` | `VARCHAR(150)` | Data publisher (`World Bank WDI / ILO`) |
| `file_last_updated` | `DATE` | Parsed World Bank WDI file update date |
| `ilo_data_accessed` | `DATE` | Parsed ILO access date |
| `raw_source_text` | `TEXT` | Original verbatim source attribution string |

### `analytics.dim_entity`
| Column | Type | Description |
| :--- | :--- | :--- |
| `country_code` | `CHAR(3) PK` | ISO3 / World Bank entity code |
| `country_name` | `VARCHAR(120)` | Standardized entity display name |
| `country_slug` | `VARCHAR(140)` | Strict `snake_case` identifier slug |
| `entity_type` | `VARCHAR(20)` | `'country'` or `'aggregate'` |
| `is_aggregate` | `BOOLEAN` | `TRUE` for WB regional/income aggregates |
| `region` | `VARCHAR(80)` | World Bank region (or `'World Bank Aggregate'`) |
| `region_slug` | `VARCHAR(80)` | `snake_case` region key |
| `income_group` | `VARCHAR(40)` | World Bank income tier (or `'World Bank Aggregate'`) |
| `income_group_rank` | `SMALLINT` | Ordinal rank (`1=Low`, `2=Lower middle`, `3=Upper middle`, `4=High`, `0=Aggregate`) |
| `has_full_10yr_panel` | `BOOLEAN` | `TRUE` if observed across all 10 years (2016–2025) |
| `years_observed` | `SMALLINT` | Number of observed years (6–10) |
| `first_year_observed` | `SMALLINT` | Earliest year observed |
| `last_year_observed` | `SMALLINT` | Latest year observed |

### `analytics.fact_youth_unemployment`
| Column | Type | Description |
| :--- | :--- | :--- |
| `fact_id` | `BIGSERIAL PK` | Surrogate fact key |
| `country_code` | `CHAR(3) FK` | References `dim_entity(country_code)` |
| `source_id` | `INT FK` | References `dim_source_metadata(source_id)` |
| `year` | `SMALLINT` | Calendar year (`2016`–`2025`) |
| `period_era` | `VARCHAR(30)` | `pre_pandemic_2016_2019`, `pandemic_shock_2020_2021`, `post_pandemic_2022_2025` |
| `youth_unemployment_pct` | `NUMERIC(7,4)` | Modeled youth unemployment rate (`0`–`100`) |
| `yoy_change_pct_pts` | `NUMERIC(7,4)` | Year-over-year percentage point change (`NULL` on first year) |
| `yoy_pct_change` | `NUMERIC(8,4)` | Year-over-year relative percentage change |
| `change_vs_2019_pct_pts` | `NUMERIC(7,4)` | Delta vs. 2019 pre-COVID baseline |
| `severity_tier` | `VARCHAR(25)` | `low_under_10`, `moderate_10_to_20`, `elevated_20_to_35`, `critical_35_plus` |
| `is_covid_peak_year` | `BOOLEAN` | `TRUE` for the entity's peak year during 2020–2021 |

## 3. Data Quality & Analytical Controls
1. **Aggregate Separation:** Never mix `entity_type = 'aggregate'` with `entity_type = 'country'` in aggregations or rankings.
2. **Balanced Panel Discipline:** Five nations (`UKR`, `PSE`, `SDN`, `LBN`, `SSD`) drop out prior to 2025 due to conflict/crisis statistical disruptions. Use `has_full_10yr_panel = TRUE` for longitudinal regional/income comparisons.
3. **Strict `snake_case` & Type Integrity:** All column headers, engineered categories, and slug identifiers follow `snake_case`; rates are validated within `[0, 100]`.
