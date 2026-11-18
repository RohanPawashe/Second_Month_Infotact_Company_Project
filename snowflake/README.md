# GeoPulse – Snowflake Geospatial Lakehouse (Member 2: Spatial Engineer)

This module provisions the Snowflake environment for GeoPulse and loads
synthesized GPS ping data into tables using native `GEOGRAPHY` types.

## Week 1 Scope
- Provision warehouse, database, schemas and project role
- Create file format and internal stage for raw CSV pings
- Create landing + typed tables with `GEOGRAPHY` columns
- Load raw ping data and validate it

## Run Order
| File | Purpose |
|------|---------|
| 01_setup_warehouse_database.sql | Warehouse, database, schemas, role |
| 02_file_format_and_stage.sql    | CSV file format + internal stages |
| 03_create_tables.sql            | Landing, PINGS and STORES tables |
| 04_load_pings.sql               | COPY INTO + GEOGRAPHY transform |
| 05_seed_stores_and_test_data.sql| Sample stores + test pings |
| 06_validation_queries.sql       | Data quality + spatial checks |

> Credentials are never committed. Share connection details privately.
