# export_dashboard.py —— 把 ADS/DWS 聚合成 ECharts 大屏用的 JSON
from pyspark.sql import SparkSession
import json

spark = SparkSession.builder.appName("export_dashboard") \
    .enableHiveSupport() \
    .getOrCreate()

# ADS 日维度（365 行）
ads = spark.sql(
    "SELECT pickup_date, daily_trip_cnt, daily_avg_amount, day_change_rate "
    "FROM nyc.ads_trip_trend ORDER BY pickup_date"
)
ads_rows = []
for r in ads.collect():
    ads_rows.append({
        "date": str(r[0]),
        "trip_cnt": int(r[1]),
        "avg_amount": round(float(r[2]), 2),
        "change_rate": None if r[3] is None else round(float(r[3]), 4),
    })

# DWS 按小时聚合（24 行，全年的小时分布）
dws = spark.sql(
    "SELECT pickup_hour, SUM(trip_cnt) AS trip_cnt, AVG(avg_amount) AS avg_amount, "
    "       SUM(total_revenue) AS total_revenue, AVG(avg_distance) AS avg_distance "
    "FROM nyc.dws_trip_hourly GROUP BY pickup_hour ORDER BY pickup_hour"
)
dws_rows = []
for r in dws.collect():
    dws_rows.append({
        "hour": int(r[0]),
        "trip_cnt": int(r[1]),
        "avg_amount": round(float(r[2]), 2),
        "total_revenue": round(float(r[3]), 2),
        "avg_distance": round(float(r[4]), 3),
    })

data = {"ads": ads_rows, "dws": dws_rows}

with open("/tmp/dashboard_data.json", "w") as f:
    json.dump(data, f, ensure_ascii=False)

print("=== EXPORT OK ===")
print("daily rows:", len(ads_rows))
print("hourly rows:", len(dws_rows))
spark.stop()
