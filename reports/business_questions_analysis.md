# Business Questions — Analytical Summary

Matching SQL queries are in [03_business_questions.sql](file:///d:/NewProject/sql/03_business_questions.sql).

## BQ1: Global Youth Unemployment Trend (2016–2025)

|   year |   total_countries |   avg_country_rate_pct |   critical_countries |   world_benchmark_pct |
|-------:|------------------:|-----------------------:|---------------------:|----------------------:|
|   2016 |               187 |                  17.71 |                   23 |                 16.04 |
|   2017 |               187 |                  17.2  |                   19 |                 16.08 |
|   2018 |               187 |                  16.68 |                   16 |                 15.89 |
|   2019 |               187 |                  16.29 |                   16 |                 15.25 |
|   2020 |               187 |                  18.9  |                   24 |                 17.1  |
|   2021 |               187 |                  17.9  |                   22 |                 15.66 |
|   2022 |               186 |                  16.18 |                   14 |                 14.13 |
|   2023 |               184 |                  15.5  |                   13 |                 13.37 |
|   2024 |               182 |                  15.49 |                   13 |                 13.3  |
|   2025 |               182 |                  15.51 |                   13 |                 13.41 |

## BQ2: COVID-19 Shock & Recovery by Region (Balanced Panel)

| region                     |   country_count |   avg_2016_pct |   avg_2019_pct |   avg_2020_pct |   avg_2025_pct |   change_2025_vs_2019_pts |
|:---------------------------|----------------:|---------------:|---------------:|---------------:|---------------:|--------------------------:|
| Middle East & North Africa |              21 |          23.81 |          23.84 |          26.56 |          23.11 |                     -0.73 |
| South Asia                 |               6 |          17.09 |          16.64 |          20.97 |          16.22 |                     -0.42 |
| Latin America & Caribbean  |              31 |          18.72 |          18.79 |          23.31 |          16.11 |                     -2.68 |
| Europe & Central Asia      |              48 |          20.68 |          16.1  |          18.4  |          15.72 |                     -0.38 |
| Sub-Saharan Africa         |              45 |          14.36 |          14.28 |          15.97 |          14.6  |                      0.32 |
| North America              |               2 |          11.51 |           9.56 |          17.51 |          11.57 |                      2.01 |
| East Asia & Pacific        |              29 |          11.72 |          10.75 |          12.47 |          10.54 |                     -0.21 |

## BQ3: 2025 Youth Unemployment by Income Group

| income_group        |   country_count |   avg_rate_pct |   min_rate_pct |   max_rate_pct |   countries_above_20_pct |
|:--------------------|----------------:|---------------:|---------------:|---------------:|-------------------------:|
| Low income          |              23 |          10.27 |           0.46 |          34.23 |                        3 |
| Lower middle income |              44 |          15.34 |           0.71 |          76.77 |                       11 |
| Upper middle income |              52 |          19    |           3.81 |          59.93 |                       19 |
| High income         |              63 |          14.65 |           0.56 |          36.57 |                       14 |

## BQ4A: Top 10 Highest Youth Unemployment Countries (2025)

| country_code   | country_name                   | region                     | income_group        |   rate_2025_pct |
|:---------------|:-------------------------------|:---------------------------|:--------------------|----------------:|
| DJI            | Djibouti                       | Middle East & North Africa | Lower middle income |           76.77 |
| ZAF            | South Africa                   | Sub-Saharan Africa         | Upper middle income |           59.93 |
| SWZ            | Eswatini                       | Sub-Saharan Africa         | Lower middle income |           54.33 |
| LBY            | Libya                          | Middle East & North Africa | Upper middle income |           50.06 |
| BWA            | Botswana                       | Sub-Saharan Africa         | Upper middle income |           46    |
| VCT            | St. Vincent and the Grenadines | Latin America & Caribbean  | Upper middle income |           41.95 |
| COG            | Congo, Rep.                    | Sub-Saharan Africa         | Lower middle income |           40.5  |
| JOR            | Jordan                         | Middle East & North Africa | Upper middle income |           38.88 |
| TUN            | Tunisia                        | Middle East & North Africa | Lower middle income |           38.08 |
| NAM            | Namibia                        | Sub-Saharan Africa         | Lower middle income |           38.05 |

## BQ4B: Top 10 Most Improved Countries (2016–2025)

| country_code   | country_name           | region                     |   rate_2016_pct |   rate_2025_pct |   net_change_2016_2025_pct_pts |
|:---------------|:-----------------------|:---------------------------|----------------:|----------------:|-------------------------------:|
| BIH            | Bosnia and Herzegovina | Europe & Central Asia      |           56.26 |           28.2  |                         -28.06 |
| GRC            | Greece                 | Europe & Central Asia      |           47.22 |           21.39 |                         -25.83 |
| LCA            | St. Lucia              | Latin America & Caribbean  |           45.88 |           20.25 |                         -25.63 |
| MKD            | North Macedonia        | Europe & Central Asia      |           48.48 |           28.75 |                         -19.73 |
| ESP            | Spain                  | Europe & Central Asia      |           44.44 |           24.74 |                         -19.7  |
| ITA            | Italy                  | Europe & Central Asia      |           37.76 |           20.54 |                         -17.21 |
| CYP            | Cyprus                 | Europe & Central Asia      |           28.9  |           12.71 |                         -16.19 |
| EGY            | Egypt, Arab Rep.       | Middle East & North Africa |           33.66 |           18.29 |                         -15.36 |
| HRV            | Croatia                | Europe & Central Asia      |           30.95 |           16.47 |                         -14.48 |
| SAU            | Saudi Arabia           | Middle East & North Africa |           24.28 |           10.01 |                         -14.26 |

## BQ5: Top 10 Most Worsened Countries (2016–2025)

| country_code   | country_name   | region                     |   rate_2016_pct |   rate_2025_pct |   net_change_2016_2025_pct_pts |
|:---------------|:---------------|:---------------------------|----------------:|----------------:|-------------------------------:|
| BWA            | Botswana       | Sub-Saharan Africa         |           34.85 |           46    |                          11.15 |
| IRQ            | Iraq           | Middle East & North Africa |           22.45 |           32.01 |                           9.57 |
| KEN            | Kenya          | Sub-Saharan Africa         |            7.33 |           15.25 |                           7.91 |
| PAN            | Panama         | Latin America & Caribbean  |           12.3  |           19.77 |                           7.47 |
| SWZ            | Eswatini       | Sub-Saharan Africa         |           46.97 |           54.33 |                           7.36 |
| MMR            | Myanmar        | East Asia & Pacific        |            2.55 |            9.81 |                           7.26 |
| ZWE            | Zimbabwe       | Sub-Saharan Africa         |            8.95 |           15.55 |                           6.6  |
| ZAF            | South Africa   | Sub-Saharan Africa         |           53.45 |           59.93 |                           6.48 |
| CHL            | Chile          | Latin America & Caribbean  |           15.8  |           21.64 |                           5.84 |
| EST            | Estonia        | Europe & Central Asia      |           14.12 |           19.7  |                           5.57 |

## BQ6: Regional Min, Max & Spread (2025)

| region                     |   regional_avg_pct |   lowest_rate_pct |   highest_rate_pct |   spread_pts |
|:---------------------------|-------------------:|------------------:|-------------------:|-------------:|
| Middle East & North Africa |              23.11 |              0.56 |              76.77 |        76.21 |
| Sub-Saharan Africa         |              14.6  |              0.46 |              59.93 |        59.47 |
| Latin America & Caribbean  |              16.11 |              4.28 |              41.95 |        37.67 |
| East Asia & Pacific        |              10.54 |              0.71 |              36.57 |        35.86 |
| Europe & Central Asia      |              15.72 |              3.81 |              30.26 |        26.45 |
| South Asia                 |              16.22 |              9.38 |              20.56 |        11.17 |
| North America              |              11.57 |              9.34 |              13.8  |         4.46 |

## BQ7: Countries Still Above Pre-COVID Average (2022–2025 vs 2016–2019)

| country_code   | country_name   | region                     |   pre_pandemic_2016_2019 |   post_pandemic_2022_2025 |   increase_pts |
|:---------------|:---------------|:---------------------------|-------------------------:|--------------------------:|---------------:|
| BWA            | Botswana       | Sub-Saharan Africa         |                    34.68 |                     44.57 |           9.89 |
| MMR            | Myanmar        | East Asia & Pacific        |                     2.32 |                     10    |           7.67 |
| BTN            | Bhutan         | South Asia                 |                    12.93 |                     19.28 |           6.34 |
| SWZ            | Eswatini       | Sub-Saharan Africa         |                    49.12 |                     55.35 |           6.24 |
| EST            | Estonia        | Europe & Central Asia      |                    12.5  |                     18.64 |           6.14 |
| ZAF            | South Africa   | Sub-Saharan Africa         |                    54.45 |                     60.53 |           6.08 |
| IRQ            | Iraq           | Middle East & North Africa |                    26.2  |                     31.76 |           5.56 |
| ZWE            | Zimbabwe       | Sub-Saharan Africa         |                    10.3  |                     15.82 |           5.53 |
| KEN            | Kenya          | Sub-Saharan Africa         |                     9.95 |                     15.34 |           5.4  |
| CHN            | China          | East Asia & Pacific        |                    10.34 |                     15.27 |           4.93 |
| ROU            | Romania        | Europe & Central Asia      |                    18.38 |                     23.19 |           4.81 |
| SWE            | Sweden         | Europe & Central Asia      |                    18.56 |                     23.05 |           4.48 |
| PAN            | Panama         | Latin America & Caribbean  |                    14.58 |                     18.85 |           4.27 |
| MOZ            | Mozambique     | Sub-Saharan Africa         |                     7.97 |                     11.55 |           3.58 |
| OMN            | Oman           | Middle East & North Africa |                    10.53 |                     13.89 |           3.36 |

## BQ8: Countries Missing Recent Years (Incomplete Panel)

| country_code   | country_name       | region                     |   years_observed |   first_year_observed |   last_year_observed |   last_observed_rate_pct |
|:---------------|:-------------------|:---------------------------|-----------------:|----------------------:|---------------------:|-------------------------:|
| PSE            | West Bank and Gaza | Middle East & North Africa |                7 |                  2016 |                 2022 |                    36.09 |
| LBN            | Lebanon            | Middle East & North Africa |                8 |                  2016 |                 2023 |                    22.74 |
| UKR            | Ukraine            | Europe & Central Asia      |                6 |                  2016 |                 2021 |                    19.14 |
| SSD            | South Sudan        | Sub-Saharan Africa         |                8 |                  2016 |                 2023 |                    18.52 |
| SDN            | Sudan              | Sub-Saharan Africa         |                7 |                  2016 |                 2022 |                    12    |
