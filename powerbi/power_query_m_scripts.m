// ============================================================================
// power_query_m_scripts.m
// Power BI Power Query (M) Data Ingestion Scripts
// Option A: Connect directly to PostgreSQL 18 (`youth_unemployment_db`)
// Option B: Load processed star-schema CSVs from `data/processed/`
// ============================================================================

// ----------------------------------------------------------------------------
// OPTION A: PostgreSQL 18 Direct Import (Recommended Production Path)
// ----------------------------------------------------------------------------
// Query: dim_entity (from PostgreSQL)
let
    Source = PostgreSQL.Database("localhost:5432", "youth_unemployment_db"),
    analytics_dim_entity = Source{[Schema="analytics",Item="dim_entity"]}[Data]
in
    analytics_dim_entity

// Query: fact_youth_unemployment (from PostgreSQL)
let
    Source = PostgreSQL.Database("localhost:5432", "youth_unemployment_db"),
    analytics_fact_youth_unemployment = Source{[Schema="analytics",Item="fact_youth_unemployment"]}[Data]
in
    analytics_fact_youth_unemployment


// ----------------------------------------------------------------------------
// OPTION B: Local Processed CSV Import (Zero-Config Portable Path)
// Replace `D:\NewProject` with your local path if moved.
// ----------------------------------------------------------------------------
// Query: dim_entity (CSV)
let
    Source = Csv.Document(File.Contents("D:\NewProject\data\processed\dim_entity.csv"), [Delimiter=",", Columns=13, Encoding=65001, QuoteStyle=QuoteStyle.None]),
    PromotedHeaders = Table.PromoteHeaders(Source, [PromoteAllScalars=true]),
    Typed = Table.TransformColumnTypes(PromotedHeaders, {
        {"country_code", type text},
        {"country_name", type text},
        {"country_slug", type text},
        {"entity_type", type text},
        {"is_aggregate", type logical},
        {"region", type text},
        {"region_slug", type text},
        {"income_group", type text},
        {"income_group_rank", Int64.Type},
        {"has_full_10yr_panel", type logical},
        {"years_observed", Int64.Type},
        {"first_year_observed", Int64.Type},
        {"last_year_observed", Int64.Type}
    })
in
    Typed

// Query: fact_youth_unemployment (CSV)
let
    Source = Csv.Document(File.Contents("D:\NewProject\data\processed\fact_youth_unemployment.csv"), [Delimiter=",", Columns=10, Encoding=65001, QuoteStyle=QuoteStyle.None]),
    PromotedHeaders = Table.PromoteHeaders(Source, [PromoteAllScalars=true]),
    Typed = Table.TransformColumnTypes(PromotedHeaders, {
        {"country_code", type text},
        {"source_id", Int64.Type},
        {"year", Int64.Type},
        {"period_era", type text},
        {"youth_unemployment_pct", type number},
        {"yoy_change_pct_pts", type number},
        {"yoy_pct_change", type number},
        {"change_vs_2019_pct_pts", type number},
        {"severity_tier", type text},
        {"is_covid_peak_year", type logical}
    })
in
    Typed
