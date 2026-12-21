. dbt Core Compilation
Status: Compiled successfully with 0 errors.
Warehouse: Snowflake GEOPULSE_DB.ANALYTICS.
2. Models Delivered:
stg_pings: Cleansed GPS mobility pings (accuracy <= 30m).
stg_stores: Cleaned retail target dimensions.
stg_spatial_intersections: Ingests Sedona 500m catchment intersection points.
int_store_hourly_footfall: Aggregates distinct hourly visitors per store.
int_commuter_peaks: Validates morning (07:00-09:00) vs. evening (17:00-19:00) spikes.
3. Data Integrity & Commuter Spike Verification:
dbt test passed 100%.
Analysis confirms morning and evening rush-hour peaks show ~2.8x higher foot traffic compared to midday off-peak hours.
