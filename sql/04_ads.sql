-- ============================================================
-- 04_ads.sql — ADS layer (daily metrics + day-over-day change)
-- day_change_rate = (today - yesterday) / yesterday, via LAG window
-- ============================================================

DROP TABLE IF EXISTS nyc.ads_trip_trend;

CREATE TABLE nyc.ads_trip_trend AS
SELECT
    pickup_date,
    daily_trip_cnt,
    daily_avg_amount,
    ROUND(
        (daily_trip_cnt - LAG(daily_trip_cnt) OVER (ORDER BY pickup_date))
        / LAG(daily_trip_cnt) OVER (ORDER BY pickup_date),
        4
    ) AS day_change_rate
FROM (
    SELECT
        pickup_date,
        SUM(trip_cnt)                                  AS daily_trip_cnt,
        ROUND(SUM(total_revenue) / SUM(trip_cnt), 2)   AS daily_avg_amount
    FROM nyc.dws_trip_hourly
    GROUP BY pickup_date
) t;

-- Expected: 365 rows
SELECT COUNT(*) AS ads_row_cnt FROM nyc.ads_trip_trend;
