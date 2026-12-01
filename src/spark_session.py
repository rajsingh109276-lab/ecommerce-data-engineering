
import os
from pyspark.sql import SparkSession
from transformations.spark_silver_transformations import transform_orders

# 1. Define project paths
project_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
bronze_path = os.path.join(project_root, "data", "bronze")

# 2. Create Spark session
spark = (
    SparkSession.builder
    .appName("Olist-Ecommerce-Data-Engineering")
    .master("local[*]")
    .getOrCreate()
)

hadoop_version = (
    spark.sparkContext._jvm
    .org.apache.hadoop.util.VersionInfo.getVersion()
)

print("Hadoop Version:", hadoop_version)

# 3. Read Orders from Bronze
orders_df = spark.read.parquet(
    os.path.join(bronze_path, "olist_orders_dataset.parquet")
)

# 4. Transformation
orders_df = transform_orders(orders_df)

# 5. Verify transformation
orders_df.printSchema()
orders_df.show(5, truncate=False)

print("Total rows:", orders_df.count())

# Define Silver directory
silver_path = os.path.join(project_root, "data", "silver")

# Create directory if it doesn't exist
os.makedirs(silver_path, exist_ok=True)

# Save transformed Orders as Parquet
orders_df.write \
    .mode("overwrite") \
    .parquet(os.path.join(silver_path, "orders_silver"))

print("Orders successfully saved to Silver layer!")

# Verify Silver output

saved_orders_df = spark.read.parquet(
    os.path.join(silver_path, "orders_silver")
)

print("Silver Orders Schema:")
saved_orders_df.printSchema()

print("Silver Orders Count:", saved_orders_df.count())

saved_orders_df.show(5, truncate=False)

# 6. Stop Spark session
spark.stop()
