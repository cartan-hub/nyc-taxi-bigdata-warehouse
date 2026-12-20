-- ============================================================
-- 03_dws.sql — DWS layer (aggregation: date × hour)
-- ============================================================

DROP TABLE IF EXISTS nyc.dws_trip_hourly;

CREATE TABLE nyc.dws_trip_hourly AS
SELECT
    pickup_date,
    pickup_hour,
    COUNT(*)            AS trip_cnt,
    AVG(trip_distance)  AS avg_distance,
    AVG(total_amount)   AS avg_amount,
    SUM(total_amount)   AS total_revenue
FROM nyc.dwd_trip
GROUP BY pickup_date, pickup_hour;

-- Expected: ~8,790 rows (365 days × 24 hours)
SELECT COUNT(*) AS dws_row_cnt FROM nyc.dws_trip_hourly;
