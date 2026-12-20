from pyspark.sql import SparkSession
from pyspark.sql import functions as F
from pyspark.sql.types import *

spark = SparkSession.builder.appName("normalize").getOrCreate()

files = ["hdfs://namenode:8020/user/root/nyc/ods/yellow_2023-%02d.parquet" % m for m in range(1, 13)]

int_cols = ['vendorid','pulocationid','dolocationid','payment_type','ratecodeid','passenger_count']
double_cols = ['trip_distance','fare_amount','extra','mta_tax','tip_amount','tolls_amount',
               'improvement_surcharge','total_amount','congestion_surcharge','airport_fee']

def normalize(df):
    for c in df.columns:
        df = df.withColumnRenamed(c, c.lower())
    for c in int_cols:
        if c in df.columns:
            df = df.withColumn(c, F.col(c).cast(LongType()))
    for c in double_cols:
        if c in df.columns:
            df = df.withColumn(c, F.col(c).cast(DoubleType()))
    return df

dfs = [normalize(spark.read.parquet(f)) for f in files]
result = dfs[0]
for d in dfs[1:]:
    result = result.unionByName(d, allowMissingColumns=True)

# Merge into a few partitions to avoid OOM at write time
result = result.coalesce(4)
result.write.mode("overwrite").parquet("hdfs://namenode:8020/user/root/nyc/clean/")
print("=== normalized schema ===")
result.printSchema()
print("total rows:", result.count())
spark.stop()
