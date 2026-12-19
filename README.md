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
