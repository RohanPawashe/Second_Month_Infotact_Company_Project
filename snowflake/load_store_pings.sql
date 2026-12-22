-- =====================================================
-- load_store_pings.sql
-- GeoPulse
-- Sedona spatial join output (pings inside 500m store catchments)
-- Parquet -> STAGING.STORE_PINGS
-- =====================================================

USE ROLE ACCOUNTADMIN;
USE WAREHOUSE COMPUTE_WH;
USE DATABASE GEOPULSE_DB;

-- ---------- 1. Stage + table (run this first, then upload the file) ----------
CREATE STAGE IF NOT EXISTS RAW.SPATIAL_STAGE
  FILE_FORMAT = RAW.FF_PARQUET
  DIRECTORY = (ENABLE = TRUE)
  COMMENT = 'Sedona spatial join output (Parquet)';

CREATE TABLE IF NOT EXISTS STAGING.STORE_PINGS (
  STORE_ID            VARCHAR        NOT NULL,
  STORE_NAME          VARCHAR,
  DEVICE_ID           VARCHAR        NOT NULL,
  PING_TS             TIMESTAMP_NTZ  NOT NULL,
  PING_DATE           DATE,
  PING_HOUR           NUMBER(2,0),
  LATITUDE            FLOAT          NOT NULL,
  LONGITUDE           FLOAT          NOT NULL,
  PING_GEO            GEOGRAPHY      NOT NULL,
  CATCHMENT_RADIUS_M  NUMBER,
  SOURCE_FILE         VARCHAR,
  LOADED_AT           TIMESTAMP_NTZ
);

-- ---------- 2. Stage -> STAGING (after Upload Files) ----------
INSERT OVERWRITE INTO STAGING.STORE_PINGS
SELECT
  $1:"store_id"::VARCHAR,
  $1:"store_name"::VARCHAR,
  $1:"device_id"::VARCHAR,
  TRY_TO_TIMESTAMP_NTZ($1:"ping_ts"::VARCHAR),
  TO_DATE(TRY_TO_TIMESTAMP_NTZ($1:"ping_ts"::VARCHAR)),
  HOUR(TRY_TO_TIMESTAMP_NTZ($1:"ping_ts"::VARCHAR)),
  $1:"latitude"::FLOAT,
  $1:"longitude"::FLOAT,
  ST_MAKEPOINT($1:"longitude"::FLOAT, $1:"latitude"::FLOAT),
  $1:"catchment_radius_m"::NUMBER,
  METADATA$FILENAME,
  CURRENT_TIMESTAMP()
FROM @RAW.SPATIAL_STAGE (FILE_FORMAT => 'RAW.FF_PARQUET', PATTERN => '.*[.]parquet');

-- ---------- 3. Checks ----------
SELECT COUNT(*) AS ROW_CNT FROM STAGING.STORE_PINGS;   -- expect 1076

SELECT STORE_ID, STORE_NAME,
       COUNT(*)                  AS PINGS,
       COUNT(DISTINCT DEVICE_ID) AS UNIQUE_DEVICES
FROM STAGING.STORE_PINGS
GROUP BY STORE_ID, STORE_NAME
ORDER BY STORE_ID;

SELECT COUNT(*) AS BAD_TS FROM STAGING.STORE_PINGS WHERE PING_TS IS NULL;   -- expect 0