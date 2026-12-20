# fare_prediction.py
from pyspark.sql import SparkSession
from pyspark.sql import functions as F
from pyspark.ml.feature import VectorAssembler
from pyspark.ml.regression import LinearRegression
from pyspark.ml.evaluation import RegressionEvaluator

spark = SparkSession.builder.appName("fare_pred").getOrCreate()

# 直接读干净数据（避免 spark-sql 的元数据不互通问题）
df = spark.read.parquet("hdfs://namenode:8020/user/root/nyc/clean/") \
    .select("tpep_pickup_datetime", "trip_distance", "passenger_count", "payment_type", "fare_amount", "total_amount")

# 过滤异常值（关键！线性回归对离群点极敏感，不滤的话 R² 会被拽到 0）
df = df.filter(
    (F.col("trip_distance") > 0) & (F.col("trip_distance") <= 50) &   # 0~50 英里，剔除异常长距离
    (F.col("total_amount") > 2.5) & (F.col("total_amount") < 300) &   # 合理总价区间（起步价 2.5 美元）
    (F.col("fare_amount") > 0) & (F.col("fare_amount") < 200) &       # 合理车费区间
    (F.col("payment_type").isin(1, 2))                                # 只留信用卡(1)和现金(2)
).na.drop(subset=["trip_distance", "passenger_count", "payment_type", "total_amount"])

# 特征工程：提取上车小时（早晚高峰/夜间附加费会影响费用）
df = df.withColumn("pickup_hour", F.hour("tpep_pickup_datetime"))

# 抽样 6%（全量 3800 万行训练太慢/易 OOM，6% 也有 200 多万行，足够；seed 固定保证可复现）
df = df.sample(fraction=0.06, seed=42)

# 特征向量：距离 + 乘客数 + 支付方式 + 上车小时
assembler = VectorAssembler(
    inputCols=["trip_distance", "passenger_count", "payment_type", "pickup_hour"],
    outputCol="features")
data = assembler.transform(df).select("features", F.col("total_amount").alias("label"))

# 训练/测试 8:2
train, test = data.randomSplit([0.8, 0.2], seed=42)

# 线性回归
lr = LinearRegression(featuresCol="features", labelCol="label")
model = lr.fit(train)

# 评估
pred = model.transform(test)
rmse = RegressionEvaluator(labelCol="label", predictionCol="prediction", metricName="rmse").evaluate(pred)
r2 = RegressionEvaluator(labelCol="label", predictionCol="prediction", metricName="r2").evaluate(pred)

print("=== 费用预测模型结果 ===")
print("RMSE:", round(rmse, 4))
print("R²:", round(r2, 4))
print("模型系数(距离,乘客数,支付方式,小时):", [round(c, 4) for c in model.coefficients])
print("截距:", round(model.intercept, 4))
spark.stop()
