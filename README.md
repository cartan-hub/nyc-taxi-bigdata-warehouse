# NYC Taxi Big Data Analytics Platform

A full-stack big-data project that ingests, warehouses, analyzes, and visualizes the
**NYC Yellow Taxi 2023** dataset (**38.31 million trips**) using
**Hadoop HDFS + Spark SQL + Spark MLlib + ECharts** — built end-to-end on a single-machine
Docker cluster, from raw Parquet files to an interactive dashboard.

## ✨ Highlights

- **4-layer data warehouse** (ODS → DWD → DWS → ADS) built with Spark SQL over 38M rows.
- **Fare prediction** with Spark MLlib Linear Regression — **R² = 0.89**.
- **Interactive ECharts dashboard** — 4 KPI cards + 5 charts, light/dark themes.

## 🏗️ Architecture

```mermaid
flowchart LR
    A["Raw Parquet<br/>12 files · 606 MB"] -->|normalize.py| B["HDFS ODS<br/>38.31M rows"]
    B -->|spark-sql| C["DWD<br/>cleaned · 37.20M"]
    C -->|aggregate| D["DWS<br/>date×hour · 8.8K"]
    D -->|LAG window| E["ADS<br/>daily · 365"]
    C -->|MLlib| F["Fare model<br/>R² = 0.89"]
    D -->|export_dashboard.py| G["JSON"]
    E --> G
    G --> H["ECharts dashboard"]
```

## 🧰 Tech Stack

| Layer | Technology |
|-------|-----------|
| Storage | Hadoop HDFS 3.2.1 |
| Compute | Apache Spark 3.5.1 (Spark SQL + MLlib) |
| Warehouse | 4 layers: ODS → DWD → DWS → ADS |
| ML | Spark MLlib LinearRegression |
| Viz | ECharts 5.5 |
| Orchestration | Docker Compose |

## 📊 Data

### Overview

The dataset is the **NYC Yellow Taxi trip records for 2023**, published by the
**NYC Taxi & Limousine Commission (TLC)** — the agency that regulates New York's
yellow cabs. Each row is one taxi trip, recording pickup/dropoff time & location,
trip distance, the full fare breakdown (fare, tips, tolls, taxes, surcharges), and
payment method. It is the classic "big but manageable" dataset for practicing
distributed data engineering.

### Source

- **Official page**: [TLC Trip Record Data](https://www.nyc.gov/site/tlc/about/tlc-trip-record-data.page)
- **Data dictionary (PDF)**: [Yellow Taxi Trip Records dictionary](https://www.nyc.gov/assets/tlc/downloads/pdf/data_dictionary_trip_records_yellow.pdf)

### Download

12 monthly Parquet files (Jan–Dec 2023), **~606 MB** in total, **38,310,226 rows**:

```bash
# pattern (replace MM with 01–12)
https://d37ci6vzurychx.cloudfront.net/trip-data/yellow_tripdata_2023-MM.parquet

# download all 12 months (CloudFront rate-limits, so add a small delay)
for m in $(seq -w 1 12); do
  curl -L -o "yellow_tripdata_2023-$m.parquet" \
    "https://d37ci6vzurychx.cloudfront.net/trip-data/yellow_tripdata_2023-$m.parquet"
  sleep 2
done
```

### Schema (19 columns)

| Column | Description |
|--------|-------------|
| VendorID | TPEP provider (1=CMT, 2=VeriFone) |
| tpep_pickup_datetime | Pickup timestamp |
| tpep_dropoff_datetime | Dropoff timestamp |
| passenger_count | Number of passengers |
| trip_distance | Trip distance (miles) |
| RatecodeID | Rate code (1=standard, 2=JFK, 3=Newark, 4=Nassau/Westchester, 5=negotiated, 6=group) |
| store_and_fwd_flag | Whether data was stored before transmission |
| PULocationID | Pickup taxi-zone ID |
| DOLocationID | Dropoff taxi-zone ID |
| payment_type | 1=credit card, 2=cash, 3=no charge, 4=dispute, 5=unknown, 6=voided |
| fare_amount | Time-and-distance fare |
| extra | Extras (rush-hour / overnight) |
| mta_tax | MTA tax |
| tip_amount | Tip |
| tolls_amount | Tolls |
| improvement_surcharge | Improvement surcharge |
| total_amount | Total charged |
| congestion_surcharge | Congestion surcharge |
| airport_fee | Airport fee |

> Column names are lower-cased by `scripts/normalize.py` when loading into the warehouse.

## 🗄️ Data Warehouse (4 layers)

| Layer | Table | Description | Rows |
|-------|-------|-------------|------|
| **ODS** | `ods_trip` | Raw data, normalized schema (lowercase cols, unified types) | 38,310,226 |
| **DWD** | `dwd_trip` | Cleaned: drop erroneous 2001–2008 dates, derive `pickup_hour` / `pickup_date` / `trip_minutes` | 37,198,689 |
| **DWS** | `dws_trip_hourly` | Aggregated by date × hour: trip count, avg distance/fare, revenue | 8,790 |
| **ADS** | `ads_trip_trend` | Daily metrics + day-over-day change rate (`LAG` window) | 365 |

## 🤖 Machine Learning — Fare Prediction

- **Features**: `trip_distance`, `passenger_count`, `payment_type`, `pickup_hour`
- **Label**: `total_amount`
- **Model**: Spark MLlib LinearRegression (6% sample, 80/20 train-test split)
- **Result**: RMSE 7.29 · **R² = 0.89**

**Outlier insight** — the first model scored **R² = 0.02**: a handful of impossible
long-distance records (hundreds of miles) pulled the slope toward zero. Filtering
`trip_distance ≤ 50` and other outliers raised R² to **0.89** — a textbook example of
why linear regression needs outlier treatment.

## 📈 Dashboard

![NYC Taxi analytics dashboard](dashboard/screenshot.png)

Open [`dashboard/dashboard.html`](dashboard/dashboard.html) in any browser (self-contained,
loads ECharts from CDN):

- **KPI cards** — total trips, total revenue, avg daily trips, avg fare
- **Daily trip volume** (area) and **daily avg fare** (line)
- **Hourly trip distribution** and **hourly avg fare** (bar)
- **Monthly trip volume** (bar)
- Light / dark theme toggle

## 📁 Project Structure

```
.
├── docker-compose.yml          # HDFS + Hive metastore + Spark cluster
├── scripts/
│   ├── normalize.py            # schema normalization → HDFS ODS
│   ├── fare_prediction.py      # MLlib LinearRegression
│   └── export_dashboard.py     # export ADS/DWS → JSON
├── sql/
│   ├── 01_ods.sql
│   ├── 02_dwd.sql
│   ├── 03_dws.sql
│   └── 04_ads.sql
├── dashboard/
│   ├── dashboard.html          # ECharts dashboard (self-contained)
│   └── dashboard_data.json
└── nyc_taxi/                   # raw data (git-ignored, 606 MB)
```

## 🚀 Quick Start

```bash
# 1. Start the cluster
docker-compose up -d

# 2. Download the 12 Parquet files into nyc_taxi/, then upload to HDFS
docker cp nyc_taxi/. namenode:/tmp/nyc/
docker exec namenode hdfs dfs -mkdir -p /user/root/nyc/ods
docker exec namenode hdfs dfs -put /tmp/nyc/*.parquet /user/root/nyc/ods/

# 3. Normalize schema → /user/root/nyc/clean
docker cp scripts/normalize.py spark_master:/tmp/
docker exec spark_master /opt/spark/bin/spark-submit \
  --master spark://spark-master:7077 --driver-memory 2g --executor-memory 2g /tmp/normalize.py

# 4. Build the warehouse layers
for f in 01_ods 02_dwd 03_dws 04_ads; do
  docker cp sql/$f.sql spark_master:/tmp/
  docker exec spark_master /opt/spark/bin/spark-sql -f /tmp/$f.sql
done

# 5. Train the fare-prediction model
docker cp scripts/fare_prediction.py spark_master:/tmp/
docker exec spark_master /opt/spark/bin/spark-submit \
  --master spark://spark-master:7077 --driver-memory 2g --executor-memory 2g /tmp/fare_prediction.py

# 6. Export dashboard data
docker cp scripts/export_dashboard.py spark_master:/tmp/
docker exec spark_master /opt/spark/bin/spark-submit --master local[2] /tmp/export_dashboard.py
docker cp spark_master:/tmp/dashboard_data.json dashboard/

# 7. Open dashboard/dashboard.html in a browser
```

## 🔍 Key Findings

1. **Weekday/weekend rhythm** — trip volume dips on weekends and holidays.
2. **4 AM airport runs** — highest avg fare ($37.6) and longest trips (16 mi) at 4–5 AM.
3. **Data-outage anomaly** — a sharp drop around Sep 22–24, 2023 (a known TLC data gap),
   a real-world case for anomaly detection.
4. **December peak** — the winter holiday season is the busiest month.

## 📄 License

MIT — data © NYC TLC, used for educational purposes.
