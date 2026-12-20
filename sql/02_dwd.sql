-- ============================================================
-- 02_dwd.sql — DWD layer (cleaning + dimension split)
-- - Filters erroneous dates (2001-2008 records inside the 2023 files)
-- - Derives pickup_hour / pickup_date / trip_minutes
-- ============================================================

DROP TABLE IF EXISTS nyc.dwd_trip;

CREATE TABLE nyc.dwd_trip AS
SELECT
    vendorid,
    pulocationid,
    dolocationid,
    passenger_count,
    trip_distance,
    tpep_pickup_datetime  AS pickup_time,
    tpep_dropoff_datetime AS dropoff_time,
    HOUR(tpep_pickup_datetime)                                              AS pickup_hour,
    TO_DATE(tpep_pickup_datetime)                                           AS pickup_date,
    (UNIX_TIMESTAMP(tpep_dropoff_datetime) - UNIX_TIMESTAMP(tpep_pickup_datetime)) / 60.0 AS trip_minutes,
    payment_type,
    fare_amount,
    tip_amount,
    total_amount
FROM nyc.ods_trip
WHERE tpep_pickup_datetime >= '2023-01-01 00:00:00'
  AND tpep_pickup_datetime <  '2024-01-01 00:00:00';

-- Expected: 37,198,689 rows
SELECT COUNT(*) AS dwd_row_cnt FROM nyc.dwd_trip;
