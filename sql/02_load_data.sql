-- ============================================================================
-- 02_load_data.sql
-- Loads cleaned CSV outputs into PostgreSQL analytics schema via \copy.
-- Run from project root in psql:
--   psql -h localhost -U postgres -d youth_unemployment_db -f sql/01_schema.sql
--   psql -h localhost -U postgres -d youth_unemployment_db -f sql/02_load_data.sql
-- Alternatively, run: python scripts/load_to_postgres.py
-- ============================================================================

SET search_path TO analytics, public;

TRUNCATE TABLE analytics.fact_youth_unemployment,
               analytics.dim_entity,
               analytics.dim_source_metadata
RESTART IDENTITY CASCADE;

\copy analytics.dim_source_metadata (indicator_code, indicator_name, source_organization, file_last_updated, ilo_data_accessed, raw_source_text) FROM 'data/processed/dim_source_metadata.csv' WITH (FORMAT csv, HEADER true, ENCODING 'UTF8');

\copy analytics.dim_entity (country_code, country_name, country_slug, entity_type, is_aggregate, region, region_slug, income_group, income_group_rank, has_full_10yr_panel, years_observed, first_year_observed, last_year_observed) FROM 'data/processed/dim_entity.csv' WITH (FORMAT csv, HEADER true, ENCODING 'UTF8');

\copy analytics.fact_youth_unemployment (country_code, source_id, year, period_era, youth_unemployment_pct, yoy_change_pct_pts, yoy_pct_change, change_vs_2019_pct_pts, severity_tier, is_covid_peak_year) FROM 'data/processed/fact_youth_unemployment.csv' WITH (FORMAT csv, HEADER true, ENCODING 'UTF8');

-- Post-load row count & integrity verification
SELECT 'dim_source_metadata' AS table_name, COUNT(*) AS row_count FROM analytics.dim_source_metadata
UNION ALL
SELECT 'dim_entity', COUNT(*) FROM analytics.dim_entity
UNION ALL
SELECT 'fact_youth_unemployment', COUNT(*) FROM analytics.fact_youth_unemployment;
