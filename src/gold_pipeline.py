
import os

from pyspark.sql import SparkSession

from src.transformations.spark_gold_transformations import (
    transform_gold_orders,
    transform_gold_sales,
    transform_gold_products,
    transform_gold_customers,
    transform_gold_sellers
)


def run_gold_pipeline():

    project_root = os.getcwd()

    silver_path = os.path.join(project_root, "data", "silver")
    gold_path = os.path.join(project_root, "data", "gold")

    spark = (
        SparkSession.builder
        .appName("Olist-Gold-Pipeline")
        .master("local[*]")
        .getOrCreate()
    )

    spark.sparkContext.setLogLevel("ERROR")

    try:
        # ------------------------------------------------
        # 1. Read Silver datasets
        # ------------------------------------------------

        print("\nReading Silver datasets...")

        orders = spark.read.parquet(
            os.path.join(silver_path, "orders_silver")
        )
        customers = spark.read.parquet(
            os.path.join(silver_path, "customers_silver")
        )
        order_items = spark.read.parquet(
            os.path.join(silver_path, "order_items_silver")
        )
        products = spark.read.parquet(
            os.path.join(silver_path, "products_silver")
        )
        payments = spark.read.parquet(
            os.path.join(silver_path, "payments_silver")
        )
        sellers = spark.read.parquet(
            os.path.join(silver_path, "sellers_silver")
        )
        category_translation = spark.read.parquet(
            os.path.join(silver_path, "category_translation_silver")
        )

        # ------------------------------------------------
        # 2. Transform Gold datasets
        # ------------------------------------------------

        print("\nBuilding Gold Orders...")
        gold_orders = transform_gold_orders(
            orders, customers, payments
        )

        print("Building Gold Sales...")
        gold_sales = transform_gold_sales(
            gold_orders, order_items
        )

        print("Building Gold Products...")
        gold_products = transform_gold_products(
            products, category_translation, order_items
        )

        print("Building Gold Customers...")
        gold_customers = transform_gold_customers(
            orders, customers, order_items
        )

        print("Building Gold Sellers...")
        gold_sellers = transform_gold_sellers(
            sellers, order_items
        )

        # ------------------------------------------------
        # 3. Save Gold datasets
        # ------------------------------------------------

        print("\nWriting Gold datasets...")

        os.makedirs(gold_path, exist_ok=True)

        gold_datasets = {
            "gold_orders": gold_orders,
            "gold_sales": gold_sales,
            "gold_products": gold_products,
            "gold_customers": gold_customers,
            "gold_sellers": gold_sellers
        }

        expected_counts = {
            "gold_orders": 99441,
            "gold_sales": 99441,
            "gold_products": 32951,
            "gold_customers": 96096,
            "gold_sellers": 3095
        }

        # ------------------------------------------------
        # 4. Write and validate outputs
        # ------------------------------------------------

        print("\nValidating Gold datasets...")

        for dataset_name, dataframe in gold_datasets.items():

            output_path = os.path.join(gold_path, dataset_name)

            dataframe.write.mode("overwrite").parquet(output_path)

            output_df = spark.read.parquet(output_path)
            actual_count = output_df.count()

            print(f"\n{dataset_name}")
            print(f"Expected rows: {expected_counts[dataset_name]}")
            print(f"Actual rows:   {actual_count}")

            if actual_count != expected_counts[dataset_name]:
                raise ValueError(
                    f"Row count validation failed for {dataset_name}"
                )

            print("Status: SUCCESS")

        print("\nGold pipeline completed successfully!")

    finally:
        spark.stop()


if __name__ == "__main__":
    run_gold_pipeline()
