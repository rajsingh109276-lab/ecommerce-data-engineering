
import os

from pyspark.sql import SparkSession

from transformations.spark_silver_transformations import (
    transform_customers,
    transform_orders,
    transform_order_items,
    transform_products,
    transform_payments,
    transform_sellers,
    transform_reviews,
    transform_geolocation,
    transform_category_translation
)


# Project paths
project_root = os.path.dirname(
    os.path.dirname(os.path.abspath(__file__))
)

bronze_path = os.path.join(project_root, "data", "bronze")
silver_path = os.path.join(project_root, "data", "silver")

os.makedirs(silver_path, exist_ok=True)


# Create Spark session
spark = (
    SparkSession.builder
    .appName("Olist-Silver-Pipeline")
    .master("local[*]")
    .getOrCreate()
)

spark.sparkContext.setLogLevel("ERROR")


# Dataset name and transformation function
datasets = {
    "customers": (
        "olist_customers_dataset.parquet",
        transform_customers
    ),
    "orders": (
        "olist_orders_dataset.parquet",
        transform_orders
    ),
    "order_items": (
        "olist_order_items_dataset.parquet",
        transform_order_items
    ),
    "products": (
        "olist_products_dataset.parquet",
        transform_products
    ),
    "payments": (
        "olist_order_payments_dataset.parquet",
        transform_payments
    ),
    "sellers": (
        "olist_sellers_dataset.parquet",
        transform_sellers
    ),
    "reviews": (
        "olist_order_reviews_dataset.parquet",
        transform_reviews
    ),
    "geolocation": (
        "olist_geolocation_dataset.parquet",
        transform_geolocation
    ),
    "category_translation": (
        "product_category_name_translation.parquet",
        transform_category_translation
    )
}


# Execute Silver pipeline
for dataset_name, (source_file, transformation) in datasets.items():

    print(f"\nProcessing: {dataset_name}")

    input_file = os.path.join(bronze_path, source_file)

    output_path = os.path.join(
        silver_path,
        f"{dataset_name}_silver"
    )

    # Read Bronze data
    df = spark.read.parquet(input_file)

    bronze_count = df.count()

    # Apply transformation
    silver_df = transformation(df)

    # Write Silver data
    silver_df.write \
        .mode("overwrite") \
        .parquet(output_path)

    # Verify output
    saved_df = spark.read.parquet(output_path)

    silver_count = saved_df.count()

    print(f"Bronze rows: {bronze_count}")
    print(f"Silver rows: {silver_count}")
    print(f"Output: {output_path}")

    if silver_count != bronze_count and dataset_name != "geolocation":
        raise ValueError(
            f"Row count mismatch for {dataset_name}"
        )

    print(f"{dataset_name} completed successfully!")


# Final Silver layer validation

print("\n========== SILVER VALIDATION ==========")

for dataset_name in datasets:

    output_path = os.path.join(
        silver_path,
        f"{dataset_name}_silver"
    )

    df = spark.read.parquet(output_path)

    print(f"{dataset_name}: {df.count()} rows")

    if dataset_name in ["orders", "order_items", "reviews"]:
        df.printSchema()

print("\nSilver validation completed!")


spark.stop()

print("\nSilver pipeline completed!")
