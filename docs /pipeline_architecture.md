# GeoPulse Analytics Pipeline Architecture (Member 3 - dbt & Snowflake)

**Engineer:** Sneha (Member 3 — Analytics Engineer)  
**Warehouse:** Snowflake (`GEOPULSE_DB`)

---

## 1. End-to-End ELT Data Lineage

```text
[ RAW_STAGE (Snowflake) ]
 ├── raw_gps_pings (Synthesized mobile commuter pings)
 ├── raw_stores (Candidate & existing retail store coordinates)
 └── raw_spatial_intersections (Apache Sedona 500m catchment joins)
        │
        ▼
[ Staging Layer - Views (models/staging/) ]
 ├── stg_stores.sql
 ├── stg_pings.sql (Filters accuracy > 30m & validates lat/lon bounds)
 └── stg_spatial_intersections.sql
        │
        ▼
[ Intermediate Layer - Clustered Tables (models/intermediate/) ]
 ├── int_store_hourly_footfall.sql (Unique hourly visitors + dayparts)
 └── int_commuter_peaks.sql (Morning Rush vs. Evening Rush vs. Off-Peak)
        │
        ▼
[ Marts Layer - Incremental & Map-Ready Tables (models/marts/) ]
 ├── fct_device_store_movements.sql (Incremental device Store A -> B tracking)
 ├── mart_store_cannibalization.sql (Incremental overlap & cannibalization %)
 └── mart_commuter_movement_arcs.sql (Kepler.gl coordinates & ST_DISTANCE)
```

---

## 2. Reusable Macros & Reference Seeds
- **`macros/validate_coordinates.sql`:** Validates global latitude (`-90` to `90`) and longitude (`-180` to `180`) bounds.
- **`macros/classify_daypart.sql`:** Categorizes hourly windows into `Morning Rush`, `Lunch Peak`, `Evening Rush`, and `Off-Peak`.
- **`seeds/store_types.csv`:** Maps store formats (`Drive-Thru`, `Walk-In Kiosk`, `Flagship Cafe`) to commuter segments.

---

## 3. Automated Quality & Boundary Tests
- **Schema Tests:** `unique`, `not_null`, and `accepted_values` across staging, intermediate, and mart models.
- **Singular Tests (`tests/`):**
  - `assert_rush_hour_greater_than_zero.sql`
  - `assert_valid_geospatial_boundaries.sql`
  - `assert_cannibalization_pct_bounds.sql`

---

## 4. Airflow Orchestration Execution Order (Week 4)
1. `dbt deps` — Install `dbt_utils` package dependencies
2. `dbt seed` — Load static store type reference data
3. `dbt run` — Build staging views, clustered intermediate tables, and incremental marts
4. `dbt test` — Run full uniqueness, non-null, and geospatial boundary test suite
