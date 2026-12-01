from src.config import (
    SILVER_PATH,
    GOLD_PATH,
    EXPECTED_GOLD_ROW_COUNTS
)

from src.transformations.spark_gold_transformations import (
    transform_gold_orders,
    transform_gold_sales,
    transform_gold_products,
    transform_gold_customers,
    transform_gold_sellers
)


def run_gold_pipeline(spark):

    print("\n========== GOLD PIPELINE ==========")

    # 1. Read Silver datasets
    print("\nReading Silver datasets...")

    orders = spark.read.parquet(str(SILVER_PATH / "orders_silver"))
    customers = spark.read.parquet(str(SILVER_PATH / "customers_silver"))
    order_items = spark.read.parquet(str(SILVER_PATH / "order_items_silver"))
    products = spark.read.parquet(str(SILVER_PATH / "products_silver"))
    payments = spark.read.parquet(str(SILVER_PATH / "payments_silver"))
    sellers = spark.read.parquet(str(SILVER_PATH / "sellers_silver"))
    category_translation = spark.read.parquet(
        str(SILVER_PATH / "category_translation_silver")
    )

    # 2. Build Gold datasets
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


    # 3. Prepare Gold datasets with expected row counts

    gold_datasets = {
        "gold_orders": (gold_orders, EXPECTED_GOLD_ROW_COUNTS["gold_orders"]),
        "gold_sales": (gold_sales, EXPECTED_GOLD_ROW_COUNTS["gold_sales"]),
        "gold_products": (gold_products, EXPECTED_GOLD_ROW_COUNTS["gold_products"]),
        "gold_customers": (gold_customers, EXPECTED_GOLD_ROW_COUNTS["gold_customers"]),
        "gold_sellers": (gold_sellers, EXPECTED_GOLD_ROW_COUNTS["gold_sellers"])
    }

    print("\nWriting Gold datasets...")

    GOLD_PATH.mkdir(parents=True, exist_ok=True)

    # 4. Write and validate Gold outputs

    print("\n========== GOLD VALIDATION ==========")

    for dataset_name, (dataframe, expected_count) in gold_datasets.items():

        output_path = GOLD_PATH / dataset_name

        dataframe.write \
            .mode("overwrite") \
            .parquet(str(output_path))

        output_df = spark.read.parquet(str(output_path))
        actual_count = output_df.count()

        print(f"\n{dataset_name}")
        print(f"Expected rows: {expected_count}")
        print(f"Actual rows:   {actual_count}")

        if actual_count != expected_count:
            raise ValueError(
                f"Row count validation failed for {dataset_name}"
            )

        print("Status: SUCCESS")

    print("\nGold pipeline completed successfully!")
