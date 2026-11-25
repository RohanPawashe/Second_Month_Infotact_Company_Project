# GeoPulse - Snowflake + Sedona (Member 2)

I'm Member 2 on GeoPulse and I handled the spatial part. Basically I loaded the
GPS pings and store locations into Snowflake with GEOGRAPHY columns, and then
used Apache Sedona (PySpark) to draw a 500m catchment around each store and
check which pings fall inside it.

## What I did

Week 1 was mostly Snowflake setup:
- warehouse, database, schemas and a project role
- file formats, stages, and the STAGING.PINGS / STAGING.STORES tables
- loaded the 20,000 pings (parquet from the team member who wrote the generator)
  and 8 stores in Pune. The stores are made up, they're in data/stores.csv
- a validation file with basic checks (counts, nulls, duplicates, lat/long
  bounds) plus a 500m ST_DWITHIN check. Everything passed.

Week 2 was Sedona:
- got Sedona + PySpark running locally (this took the longest on Windows)
- read pings and stores into Sedona as points
- made 500m buffers around the stores. I convert to EPSG:32643 (UTM 43N)
  before buffering so the 500 is actually in metres, then convert back
- joined pings to the buffers with ST_Contains and compared the counts with
  what Snowflake gave me in Week 1
- saved the matched pings as parquet and loaded them into STAGING.STORE_PINGS

## How to run it

Snowflake files (I ran these in Snowsight, in this order):
1. setup_warehouse_database.sql
2. file_format_and_stage.sql
3. create_tables.sql
4. load_pings.sql - upload the pings parquet to the stage first
5. load_stores.sql - upload stores.csv to the stage first
6. validation_queries.sql

Sedona scripts, run from the repo root:
```
python spatial\sedona_session.py
python spatial\load_data.py
python spatial\catchments.py
python spatial\spatial_join.py
python spatial\export_store_pings.py
```
The last one writes the output to data/store_pings/.

After that, run snowflake/load_store_pings.sql. It creates RAW.SPATIAL_STAGE.
Upload the parquet from data/store_pings/ into it, then run the rest of the file.

## Setup notes

PySpark 3.5 didn't work with my default Python (3.14), so I made the venv
with 3.9:
```
py -3.9 -m venv venv
venv\Scripts\activate
pip install -r spatial\requirements.txt
```
You also need Java 17 with JAVA_HOME set. On Windows you need winutils.exe
too. I put it in C:\hadoop\bin, set HADOOP_HOME to C:\hadoop and added the
bin folder to Path.

The Sedona jars download on their own the first time you run it. If you see
"Failed to delete Spark temp dir" at the end, ignore it. It's a Windows thing
and doesn't break anything.

## Results (500m)

| Store | Snowflake pings | Sedona pings | Unique devices |
|-------|-----------------|--------------|----------------|
| S001  | 231 | 230 | 5 |
| S002  | 269 | 269 | 8 |
| S003  | 98  | 98  | 4 |
| S004  | 43  | 43  | 1 |
| S005  | 167 | 165 | 4 |
| S006  | 82  | 82  | 3 |
| S007  | 96  | 96  | 3 |
| S008  | 94  | 93  | 3 |
| Total | 1080 | 1076 | |

Device counts match for every store. Sedona is 4 pings short, and I checked
why. ST_Buffer gives a polygon with lots of small straight edges, not a perfect
circle, so it sits very slightly inside the real 500m. The missing pings are
right at the edge (around 499m away). Snowflake's ST_DWITHIN uses the exact
distance, so it catches them. It's not a bug.

## For the dbt side

The table to use is GEOPULSE_DB.STAGING.STORE_PINGS (1076 rows, warehouse
COMPUTE_WH). There's one row for every ping that's inside a store's 500m area.
Columns:

STORE_ID, STORE_NAME, DEVICE_ID, PING_TS, PING_DATE, PING_HOUR, LATITUDE,
LONGITUDE, PING_GEO, CATCHMENT_RADIUS_M, SOURCE_FILE, LOADED_AT

STAGING.PINGS and STAGING.STORES are also there if you need the raw data.

One thing to know: right now the pings only cover 15 Nov 2026, 08:02 to 14:21,
so there's no evening data yet. That's because of how the generator is set,
not because of the load.

## Other
- No credentials in the repo. Ask me if you need the connection details.
- data/ is git-ignored, except data/stores.csv.