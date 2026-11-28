"""
load_to_postgres.py
------------------
Simple script to load the cleaned CSV files into PostgreSQL 18
and run the SQL queries in sql/03_business_questions.sql.
"""

import os
from pathlib import Path
import pandas as pd
import psycopg2
from dotenv import load_dotenv

# Load PostgreSQL credentials from .env file
project_root = Path(__file__).resolve().parent.parent
load_dotenv(project_root / ".env")

host = os.getenv("PGHOST", "localhost")
port = os.getenv("PGPORT", "5432")
dbname = os.getenv("PGDATABASE", "youth_unemployment_db")
user = os.getenv("PGUSER", "postgres")
password = os.getenv("PGPASSWORD", "")

if not password or password == "your_postgres_password_here":
    print("Please copy .env.example to .env and set your PGPASSWORD first.")
    raise SystemExit(1)


def create_database_if_needed():
    conn = psycopg2.connect(host=host, port=port, dbname="postgres", user=user, password=password)
    conn.autocommit = True
    cur = conn.cursor()
    cur.execute("SELECT 1 FROM pg_database WHERE datname = %s", (dbname,))
    exists = cur.fetchone()
    if not exists:
        cur.execute(f'CREATE DATABASE "{dbname}"')
        print(f"Created database: {dbname}")
    cur.close()
    conn.close()


def load_csv_to_table(conn, table_name, columns, csv_file):
    col_names = ", ".join(columns)
    sql = f"COPY {table_name} ({col_names}) FROM STDIN WITH (FORMAT csv, HEADER true)"
    cur = conn.cursor()
    with open(csv_file, "r", encoding="utf-8") as f:
        cur.copy_expert(sql, f)
    conn.commit()
    cur.close()


def main():
    create_database_if_needed()

    conn = psycopg2.connect(host=host, port=port, dbname=dbname, user=user, password=password)
    cur = conn.cursor()

    # 1. Create schema and tables
    schema_sql = (project_root / "sql" / "01_schema.sql").read_text(encoding="utf-8")
    cur.execute(schema_sql)
    conn.commit()
    print("Created schema and tables.")

    # 2. Load cleaned CSV files
    processed = project_root / "data" / "processed"

    load_csv_to_table(
        conn,
        "analytics.dim_source_metadata",
        ["indicator_code", "indicator_name", "source_organization", "file_last_updated", "ilo_data_accessed", "raw_source_text"],
        processed / "dim_source_metadata.csv",
    )

    load_csv_to_table(
        conn,
        "analytics.dim_entity",
        [
            "country_code", "country_name", "country_slug", "entity_type", "is_aggregate",
            "region", "region_slug", "income_group", "income_group_rank",
            "has_full_10yr_panel", "years_observed", "first_year_observed", "last_year_observed",
        ],
        processed / "dim_entity.csv",
    )

    load_csv_to_table(
        conn,
        "analytics.fact_youth_unemployment",
        [
            "country_code", "source_id", "year", "period_era", "youth_unemployment_pct",
            "yoy_change_pct_pts", "yoy_pct_change", "change_vs_2019_pct_pts",
            "severity_tier", "is_covid_peak_year",
        ],
        processed / "fact_youth_unemployment.csv",
    )
    print("Loaded all CSV files into PostgreSQL.")

    # 3. Run the 8 SQL business questions and save results
    sql_text = (project_root / "sql" / "03_business_questions.sql").read_text(encoding="utf-8")
    queries = sql_text.split(";")

    results_md = ["# PostgreSQL Business Question Results\n"]
    cur.execute("SET search_path TO analytics, public;")

    query_num = 0
    for q in queries:
        q = q.strip()
        if not q or q.startswith("SET search_path"):
            continue
        query_num += 1
        cur.execute(q)
        if cur.description:
            cols = [d[0] for d in cur.description]
            rows = cur.fetchall()
            df = pd.DataFrame(rows, columns=cols)
            results_md.append(f"## Query {query_num}\n")
            results_md.append(df.to_markdown(index=False))
            results_md.append("\n")

    out_file = project_root / "reports" / "sql_query_results.md"
    out_file.write_text("\n".join(results_md), encoding="utf-8")
    print("Saved SQL query results to:", out_file)

    cur.close()
    conn.close()


if __name__ == "__main__":
    main()
