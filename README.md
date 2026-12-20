# GeoPulse: Hyper-Local Retail Mobility Analytics (dbt + Snowflake)

**Role:** Member 3 — Analytics Engineer (Sneha)  
**Tech Stack:** dbt Core, Snowflake (GEOGRAPHY & Clustering), SQL, Jinja Macros, GitHub

---

## Project Overview
**GeoPulse** helps retail real estate teams evaluate new store locations using anonymized mobile GPS pings instead of static census guesses. The analytics pipeline transforms raw GPS pings and 500-meter store catchment spatial joins (from Apache Sedona / PySpark) into hourly footfall metrics, rush-hour commuter patterns, and store-to-store **cannibalization percentages** for **Kepler.gl** 3D map visualization.

---

## Pipeline Layers Built (Weeks 1–4)

### 1. Staging Layer (`models/staging/`)
- `sources.yml` — Raw Snowflake lakehouse table declarations (`raw_gps_pings`, `raw_stores`, `raw_spatial_intersections`)
- `stg_stores.sql` — Cleaned retail candidate coordinates
- `stg_pings.sql` — Filters noisy GPS drift (`accuracy_m <= 30.0`), validates coordinate bounds, and extracts hourly windows
- `stg_spatial_intersections.sql` — Stages PySpark/Sedona 500m catchment intersections

### 2. Intermediate Layer (`models/intermediate/`)
- `int_store_hourly_footfall.sql` — Snowflake-clustered table computing `COUNT(DISTINCT device_id)` per store per hour
- `int_commuter_peaks.sql` — Compares Morning Rush & Evening Rush traffic against Off-Peak hours

### 3. Marts Layer (`models/marts/`)
- `fct_device_store_movements.sql` — Incremental SQL model using `LAG()` window functions to trace cross-store device journeys
- `mart_store_cannibalization.sql` — Incremental model computing visitor overlap, cannibalization %, and risk tiers (`High`, `Moderate`, `Low`)
- `mart_commuter_movement_arcs.sql` — Origin/destination coordinates and Snowflake `ST_DISTANCE` metrics for Kepler.gl movement arcs

### 4. Macros, Seeds & Quality Tests
- **Macros (`macros/`):** `validate_coordinates.sql`, `classify_daypart.sql`
- **Seeds (`seeds/`):** `store_types.csv`
- **Tests (`tests/` & `schema.yml`):** `unique`, `not_null`, `accepted_values`, `assert_rush_hour_greater_than_zero.sql`, `assert_valid_geospatial_boundaries.sql`, `assert_cannibalization_pct_bounds.sql`

---

## How to Run the Pipeline
```bash
# 1. Install dbt dependencies
dbt deps

# 2. Load reference CSV seeds
dbt seed

# 3. Build staging, intermediate, and incremental mart models
dbt run

# 4. Run full data quality & geospatial boundary test suite
dbt test

# 5. Generate lineage documentation
dbt docs generate
```
# GeoPulse: Hyper-Local Retail Mobility Analytics

**GeoPulse** is a distributed PySpark ELT data pipeline designed for hyper-local retail mobility analytics. It ingests high-frequency mobile GPS telemetry, performs distributed spatial joins to map foot traffic into commercial retail corridors, and models sequential commuter trajectories and zone-level footfall KPIs.

## Architecture & Medallion Layers

1. **Bronze (`output/raw_pings.parquet`)**: Synthetic device GPS telemetry (`DeviceID`, `Lat`, `Long`, `Timestamp`) generated via `data/synthetic_pings.py`.
2. **Spatial Enrichment (`output/zoned_pings.parquet`)**: Broadcast bounding-box spatial join (`src/spatial_join.py`) mapping raw coordinates into hyper-local Pune commercial and commuter zones (`Kothrud_KarveNagar`, `Shivajinagar_Deccan`, `Hinjawadi_IT_Park`, `Magarpatta_Hadapsar`).
3. **Silver (`output/silver_trajectories.parquet`)**: Window-based trajectory modeling (`src/elt_modeling.py`) calculating Haversine step distance (`km`), dwell/transit time deltas, and movement speeds (`km/h`).
4. **Gold (`output/gold_zone_summary.parquet`)**: Aggregated retail catchment KPIs including total footfall pings, unique visitors/commuters, total distance traversed, and average transit speed per zone.

## Repository Structure

```text
├── .github/workflows/ci.yml    # Automated Pytest CI pipeline
├── configs/cluster_config.json # Spark & cloud storage configuration
├── data/synthetic_pings.py     # Synthetic mobile GPS ping generator
├── src/
│   ├── __init__.py
│   ├── spark_session.py        # Configurable SparkSession & Parquet reader
│   ├── spatial_join.py         # Broadcast spatial join & retail zone classification
│   └── elt_modeling.py         # Haversine trajectory & Gold catchment aggregations
├── tests/
│   └── test_elt_pipeline.py    # Unit & integration tests for Spark transformations
└── requirements.txt

# Spatial Cannibalization Analytics Pipeline

End-to-end spatial cannibalization pipeline built with **PySpark**, **Parquet**, **Snowflake** (`SPATIAL_ANALYTICS.CORE`), **dbt**, and **Apache Airflow**.

## Architecture Overview

1. **Spatial Processing (`spark/jobs/spatial_cannibalization.py`)**: Processes GPS pings into zoned trajectories and spatial overlap metrics in Parquet format.
2. **Snowflake Warehouse (`snowflake/ddl/`)**: Stores raw fact data (`SPATIAL_CANNIBALIZATION_FACT`) clustered by `(EVENT_DATE, H3_INDEX_RES8)`.
3. **dbt Transformation & Testing (`dbt/models/marts/`)**:
   - `fct_spatial_cannibalization`: Incremental merge mart classifying sister-store and competitor cannibalization severity tiers.
   - `mart_store_cannibalization_summary`: Store-day rollup summarizing peer exposure and cannibalization intensity.
4. **Orchestration & Monitoring (`airflow/dags/`, `snowflake/monitoring/`)**: Daily Airflow DAG and post-pipeline partition pruning/clustering audits.

## Repository Structure

```text
├── airflow/
│   └── dags/
│       └── spatial_cannibalization_dag.py
├── dbt/
│   ├── dbt_project.yml
│   └── models/
│       └── marts/
│           ├── fct_spatial_cannibalization.sql
│           ├── mart_store_cannibalization_summary.sql
│           └── schema.yml
├── snowflake/
│   ├── ddl/
│   │   ├── 01_create_spatial_tables.sql
│   │   └── 02_clustering_and_search_optimization.sql
│   └── monitoring/
│       └── partition_pruning_audit.sql
└── spark/
    └── jobs/
        └── spatial_cannibalization.py
