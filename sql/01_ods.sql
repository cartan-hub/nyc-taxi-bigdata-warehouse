-- ============================================================
-- 01_ods.sql — ODS layer (raw data ingestion)
-- Points to the normalized Parquet written by scripts/normalize.py
-- ============================================================

CREATE DATABASE IF NOT EXISTS nyc;

DROP TABLE IF EXISTS nyc.ods_trip;

CREATE EXTERNAL TABLE nyc.ods_trip (
    vendorid               BIGINT,
    tpep_pickup_datetime   TIMESTAMP,
    tpep_dropoff_datetime  TIMESTAMP,
    passenger_count        BIGINT,
    trip_distance          DOUBLE,
    ratecodeid             BIGINT,
    store_and_fwd_flag     STRING,
    pulocationid           BIGINT,
    dolocationid           BIGINT,
    payment_type           BIGINT,
    fare_amount            DOUBLE,
    extra                  DOUBLE,
    mta_tax                DOUBLE,
    tip_amount             DOUBLE,
    tolls_amount           DOUBLE,
    improvement_surcharge  DOUBLE,
    total_amount           DOUBLE,
    congestion_surcharge   DOUBLE,
    airport_fee            DOUBLE
)
STORED AS PARQUET
LOCATION 'hdfs://namenode:8020/user/root/nyc/clean';

-- Expected: 38,310,226 rows
SELECT COUNT(*) AS ods_row_cnt FROM nyc.ods_trip;
