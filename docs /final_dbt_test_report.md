# GeoPulse Final dbt Test Suite Report (Week 4)

**Engineer:** Sneha (Member 3 — Analytics Engineer)  
**Target Warehouse:** Snowflake (`GEOPULSE_DB.ANALYTICS`)

---

## 1. Schema Test Coverage (`unique`, `not_null`, `accepted_values`)

| Layer | Model | Validated Columns & Assertions |
|---|---|---|
| **Staging** | `stg_stores` | `store_id` (`unique`, `not_null`) |
| **Staging** | `stg_pings` | `device_id` (`not_null`), `ping_timestamp` (`not_null`) |
| **Intermediate** | `int_store_hourly_footfall` | `store_id` (`not_null`), `unique_visitors` (`not_null`), `daypart_category` (`accepted_values`) |
| **Intermediate** | `int_commuter_peaks` | `rush_to_offpeak_ratio` (`not_null`) |
| **Marts** | `fct_device_store_movements` | `movement_id` (`unique`, `not_null`), `device_id`, `previous_store_id`, `current_store_id` (`not_null`) |
| **Marts** | `mart_store_cannibalization` | `cannibalization_pair_id` (`unique`, `not_null`), `source_store_id`, `target_store_id`, `cannibalization_pct` (`not_null`), `cannibalization_risk_level` (`accepted_values`) |
| **Marts** | `mart_commuter_movement_arcs` | `cannibalization_pair_id` (`unique`, `not_null`), `origin_latitude`, `origin_longitude`, `destination_latitude`, `destination_longitude` (`not_null`) |

---

## 2. Custom Singular & Geospatial Boundary Tests (`tests/`)
1. **`assert_rush_hour_greater_than_zero.sql`** — Verifies active store days reflect non-zero Morning Rush and Evening Rush footfall.
2. **`assert_valid_geospatial_boundaries.sql`** — Enforces valid global coordinates (`lat` in `[-90, 90]`, `lon` in `[-180, 180]`) and non-negative `store_distance_meters` on all movement arcs.
3. **`assert_cannibalization_pct_bounds.sql`** — Ensures `overlap_pct` and `cannibalization_pct` stay strictly within `0%` to `100%`.

---

## 3. Execution Commands for Final Verification
```bash
dbt deps
dbt seed
dbt run
dbt test
```
