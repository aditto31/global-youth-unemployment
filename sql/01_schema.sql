-- ============================================================================
-- 01_schema.sql
-- Simple PostgreSQL database schema for Youth Unemployment Analysis (2016-2025)
-- ============================================================================

CREATE SCHEMA IF NOT EXISTS analytics;
SET search_path TO analytics, public;

-- Drop old views and tables if re-running
DROP VIEW IF EXISTS analytics.vw_powerbi_country_yearly;
DROP VIEW IF EXISTS analytics.vw_powerbi_aggregate_yearly;
DROP VIEW IF EXISTS analytics.vw_powerbi_country_summary;
DROP TABLE IF EXISTS analytics.fact_youth_unemployment;
DROP TABLE IF EXISTS analytics.dim_entity;
DROP TABLE IF EXISTS analytics.dim_source_metadata;

-- 1. Metadata table (where the data came from)
CREATE TABLE analytics.dim_source_metadata (
    source_id           SERIAL PRIMARY KEY,
    indicator_code      VARCHAR(30),
    indicator_name      TEXT,
    source_organization VARCHAR(150),
    file_last_updated   DATE,
    ilo_data_accessed   DATE,
    raw_source_text     TEXT
);

-- 2. Entity table (countries and World Bank aggregates)
CREATE TABLE analytics.dim_entity (
    country_code        VARCHAR(10) PRIMARY KEY,
    country_name        VARCHAR(120),
    country_slug        VARCHAR(140),
    entity_type         VARCHAR(20),
    is_aggregate        BOOLEAN,
    region              VARCHAR(80),
    region_slug         VARCHAR(80),
    income_group        VARCHAR(40),
    income_group_rank   INT,
    has_full_10yr_panel BOOLEAN,
    years_observed      INT,
    first_year_observed INT,
    last_year_observed  INT
);

-- 3. Fact table (yearly youth unemployment numbers)
CREATE TABLE analytics.fact_youth_unemployment (
    fact_id                SERIAL PRIMARY KEY,
    country_code           VARCHAR(10) REFERENCES analytics.dim_entity(country_code),
    source_id              INT REFERENCES analytics.dim_source_metadata(source_id),
    year                   INT,
    period_era             VARCHAR(30),
    youth_unemployment_pct NUMERIC(7,4),
    yoy_change_pct_pts     NUMERIC(7,4),
    yoy_pct_change         NUMERIC(8,4),
    change_vs_2019_pct_pts NUMERIC(7,4),
    severity_tier          VARCHAR(25),
    is_covid_peak_year     BOOLEAN
);

-- 4. Helpful views for Power BI
CREATE VIEW analytics.vw_powerbi_country_yearly AS
SELECT
    f.fact_id,
    e.country_code,
    e.country_name,
    e.region,
    e.income_group,
    e.income_group_rank,
    e.has_full_10yr_panel,
    f.year,
    f.period_era,
    f.youth_unemployment_pct,
    f.yoy_change_pct_pts,
    f.change_vs_2019_pct_pts,
    f.severity_tier,
    f.is_covid_peak_year
FROM analytics.fact_youth_unemployment f
JOIN analytics.dim_entity e
    ON f.country_code = e.country_code
WHERE e.entity_type = 'country';

CREATE VIEW analytics.vw_powerbi_aggregate_yearly AS
SELECT
    e.country_code AS aggregate_code,
    e.country_name AS aggregate_name,
    f.year,
    f.period_era,
    f.youth_unemployment_pct,
    f.yoy_change_pct_pts
FROM analytics.fact_youth_unemployment f
JOIN analytics.dim_entity e
    ON f.country_code = e.country_code
WHERE e.entity_type = 'aggregate';
