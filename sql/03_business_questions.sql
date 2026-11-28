-- ============================================================================
-- 03_business_questions.sql
-- 8 Business Questions Solved in Simple, Beginner-Friendly PostgreSQL
-- ============================================================================

SET search_path TO analytics, public;

-- ----------------------------------------------------------------------------
-- BQ1: What is the global youth unemployment trend from 2016 to 2025?
-- (Compare average country rate vs. the official World benchmark 'WLD')
-- ----------------------------------------------------------------------------
SELECT
    f.year,
    COUNT(f.country_code) AS total_countries,
    ROUND(AVG(f.youth_unemployment_pct), 2) AS avg_country_rate_pct,
    ROUND(MAX(w.youth_unemployment_pct), 2) AS world_benchmark_pct,
    SUM(CASE WHEN f.severity_tier = 'critical_35_plus' THEN 1 ELSE 0 END) AS critical_countries
FROM analytics.fact_youth_unemployment f
JOIN analytics.dim_entity e
    ON f.country_code = e.country_code
LEFT JOIN analytics.fact_youth_unemployment w
    ON w.country_code = 'WLD' AND w.year = f.year
WHERE e.entity_type = 'country'
GROUP BY f.year
ORDER BY f.year;


-- ----------------------------------------------------------------------------
-- BQ2: How did each region get hit by COVID-19 (2020) and recover by 2025?
-- (Using only countries with all 10 years so the comparison is fair)
-- ----------------------------------------------------------------------------
SELECT
    e.region,
    COUNT(DISTINCT e.country_code) AS country_count,
    ROUND(AVG(CASE WHEN f.year = 2016 THEN f.youth_unemployment_pct END), 2) AS avg_2016_pct,
    ROUND(AVG(CASE WHEN f.year = 2019 THEN f.youth_unemployment_pct END), 2) AS avg_2019_pct,
    ROUND(AVG(CASE WHEN f.year = 2020 THEN f.youth_unemployment_pct END), 2) AS avg_2020_pct,
    ROUND(AVG(CASE WHEN f.year = 2025 THEN f.youth_unemployment_pct END), 2) AS avg_2025_pct,
    ROUND(
        AVG(CASE WHEN f.year = 2025 THEN f.youth_unemployment_pct END)
        - AVG(CASE WHEN f.year = 2019 THEN f.youth_unemployment_pct END),
        2
    ) AS change_2025_vs_2019_pts
FROM analytics.fact_youth_unemployment f
JOIN analytics.dim_entity e
    ON f.country_code = e.country_code
WHERE e.entity_type = 'country'
  AND e.has_full_10yr_panel = TRUE
GROUP BY e.region
ORDER BY avg_2025_pct DESC;


-- ----------------------------------------------------------------------------
-- BQ3: How does 2025 youth unemployment differ across Income Groups?
-- ----------------------------------------------------------------------------
SELECT
    e.income_group,
    COUNT(f.country_code) AS country_count,
    ROUND(AVG(f.youth_unemployment_pct), 2) AS avg_rate_pct,
    ROUND(MIN(f.youth_unemployment_pct), 2) AS min_rate_pct,
    ROUND(MAX(f.youth_unemployment_pct), 2) AS max_rate_pct,
    SUM(CASE WHEN f.youth_unemployment_pct >= 20 THEN 1 ELSE 0 END) AS countries_above_20_pct
FROM analytics.fact_youth_unemployment f
JOIN analytics.dim_entity e
    ON f.country_code = e.country_code
WHERE e.entity_type = 'country'
  AND f.year = 2025
GROUP BY e.income_group, e.income_group_rank
ORDER BY e.income_group_rank;


-- ----------------------------------------------------------------------------
-- BQ4A: Which 10 countries have the HIGHEST youth unemployment in 2025?
-- ----------------------------------------------------------------------------
SELECT
    e.country_code,
    e.country_name,
    e.region,
    e.income_group,
    ROUND(f.youth_unemployment_pct, 2) AS rate_2025_pct
FROM analytics.fact_youth_unemployment f
JOIN analytics.dim_entity e
    ON f.country_code = e.country_code
WHERE e.entity_type = 'country'
  AND f.year = 2025
ORDER BY f.youth_unemployment_pct DESC
LIMIT 10;


-- ----------------------------------------------------------------------------
-- BQ4B: Which 10 countries IMPROVED the most from 2016 to 2025?
-- ----------------------------------------------------------------------------
SELECT
    e.country_code,
    e.country_name,
    e.region,
    ROUND(f16.youth_unemployment_pct, 2) AS rate_2016_pct,
    ROUND(f25.youth_unemployment_pct, 2) AS rate_2025_pct,
    ROUND(f25.youth_unemployment_pct - f16.youth_unemployment_pct, 2) AS change_pts
FROM analytics.dim_entity e
JOIN analytics.fact_youth_unemployment f16
    ON e.country_code = f16.country_code AND f16.year = 2016
JOIN analytics.fact_youth_unemployment f25
    ON e.country_code = f25.country_code AND f25.year = 2025
WHERE e.entity_type = 'country'
  AND e.has_full_10yr_panel = TRUE
ORDER BY change_pts ASC
LIMIT 10;


-- ----------------------------------------------------------------------------
-- BQ5: Which 10 countries WORSENED the most from 2016 to 2025?
-- ----------------------------------------------------------------------------
SELECT
    e.country_code,
    e.country_name,
    e.region,
    ROUND(f16.youth_unemployment_pct, 2) AS rate_2016_pct,
    ROUND(f25.youth_unemployment_pct, 2) AS rate_2025_pct,
    ROUND(f25.youth_unemployment_pct - f16.youth_unemployment_pct, 2) AS change_pts
FROM analytics.dim_entity e
JOIN analytics.fact_youth_unemployment f16
    ON e.country_code = f16.country_code AND f16.year = 2016
JOIN analytics.fact_youth_unemployment f25
    ON e.country_code = f25.country_code AND f25.year = 2025
WHERE e.entity_type = 'country'
  AND e.has_full_10yr_panel = TRUE
ORDER BY change_pts DESC
LIMIT 10;


-- ----------------------------------------------------------------------------
-- BQ6: What is the lowest and highest country rate in each region in 2025?
-- ----------------------------------------------------------------------------
SELECT
    e.region,
    ROUND(AVG(f.youth_unemployment_pct), 2) AS regional_avg_pct,
    ROUND(MIN(f.youth_unemployment_pct), 2) AS lowest_rate_pct,
    ROUND(MAX(f.youth_unemployment_pct), 2) AS highest_rate_pct,
    ROUND(MAX(f.youth_unemployment_pct) - MIN(f.youth_unemployment_pct), 2) AS spread_pts
FROM analytics.fact_youth_unemployment f
JOIN analytics.dim_entity e
    ON f.country_code = e.country_code
WHERE e.entity_type = 'country'
  AND f.year = 2025
GROUP BY e.region
ORDER BY spread_pts DESC;


-- ----------------------------------------------------------------------------
-- BQ7: Which countries are STILL higher in 2022-2025 than pre-COVID (2016-2019)?
-- ----------------------------------------------------------------------------
SELECT
    e.country_code,
    e.country_name,
    e.region,
    ROUND(AVG(CASE WHEN f.period_era = 'pre_pandemic_2016_2019' THEN f.youth_unemployment_pct END), 2) AS pre_covid_avg_pct,
    ROUND(AVG(CASE WHEN f.period_era = 'post_pandemic_2022_2025' THEN f.youth_unemployment_pct END), 2) AS post_covid_avg_pct,
    ROUND(
        AVG(CASE WHEN f.period_era = 'post_pandemic_2022_2025' THEN f.youth_unemployment_pct END)
        - AVG(CASE WHEN f.period_era = 'pre_pandemic_2016_2019' THEN f.youth_unemployment_pct END),
        2
    ) AS increase_pts
FROM analytics.fact_youth_unemployment f
JOIN analytics.dim_entity e
    ON f.country_code = e.country_code
WHERE e.entity_type = 'country'
  AND e.has_full_10yr_panel = TRUE
GROUP BY e.country_code, e.country_name, e.region
HAVING AVG(CASE WHEN f.period_era = 'post_pandemic_2022_2025' THEN f.youth_unemployment_pct END)
     > AVG(CASE WHEN f.period_era = 'pre_pandemic_2016_2019' THEN f.youth_unemployment_pct END)
ORDER BY increase_pts DESC
LIMIT 15;


-- ----------------------------------------------------------------------------
-- BQ8: Which countries are missing recent years of data (incomplete panel)?
-- ----------------------------------------------------------------------------
SELECT
    e.country_code,
    e.country_name,
    e.region,
    e.years_observed,
    e.first_year_observed,
    e.last_year_observed,
    ROUND(f.youth_unemployment_pct, 2) AS last_observed_rate_pct
FROM analytics.dim_entity e
JOIN analytics.fact_youth_unemployment f
    ON e.country_code = f.country_code
   AND e.last_year_observed = f.year
WHERE e.entity_type = 'country'
  AND e.has_full_10yr_panel = FALSE
ORDER BY last_observed_rate_pct DESC;
