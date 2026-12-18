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