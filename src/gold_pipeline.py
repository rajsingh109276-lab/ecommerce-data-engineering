
from src.logger import get_logger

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

logger = get_logger("gold_pipeline")


def run_gold_pipeline(spark):

    logger.info("========== GOLD PIPELINE ==========")

    # 1. Read Silver datasets
    logger.info("Reading Silver datasets...")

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
    logger.info("Building Gold Orders...")
    gold_orders = transform_gold_orders(
        orders, customers, payments
    )

    logger.info("Building Gold Sales...")
    gold_sales = transform_gold_sales(
        gold_orders, order_items
    )

    logger.info("Building Gold Products...")
    gold_products = transform_gold_products(
        products, category_translation, order_items
    )

    logger.info("Building Gold Customers...")
    gold_customers = transform_gold_customers(
        orders, customers, order_items
    )

    logger.info("Building Gold Sellers...")
    gold_sellers = transform_gold_sellers(
        sellers, order_items
    )

    # 3. Prepare Gold datasets with expected row counts
    gold_datasets = {
        "gold_orders": (
            gold_orders,
            EXPECTED_GOLD_ROW_COUNTS["gold_orders"]
        ),
        "gold_sales": (
            gold_sales,
            EXPECTED_GOLD_ROW_COUNTS["gold_sales"]
        ),
        "gold_products": (
            gold_products,
            EXPECTED_GOLD_ROW_COUNTS["gold_products"]
        ),
        "gold_customers": (
            gold_customers,
            EXPECTED_GOLD_ROW_COUNTS["gold_customers"]
        ),
        "gold_sellers": (
            gold_sellers,
            EXPECTED_GOLD_ROW_COUNTS["gold_sellers"]
        )
    }

    logger.info("Writing Gold datasets...")

    GOLD_PATH.mkdir(parents=True, exist_ok=True)

    # 4. Write and validate Gold outputs
    logger.info("========== GOLD VALIDATION ==========")

    for dataset_name, (dataframe, expected_count) in gold_datasets.items():

        output_path = GOLD_PATH / dataset_name

        dataframe.write \
            .mode("overwrite") \
            .parquet(str(output_path))

        output_df = spark.read.parquet(str(output_path))
        actual_count = output_df.count()

        logger.info("Dataset: %s", dataset_name)
        logger.info("Expected rows: %s", expected_count)
        logger.info("Actual rows: %s", actual_count)

        if actual_count != expected_count:

            logger.error(
                "Row count mismatch for %s. Expected: %s, Actual: %s",
                dataset_name,
                expected_count,
                actual_count
            )

            raise ValueError(
                f"Row count validation failed for {dataset_name}"
            )

        logger.info("%s: SUCCESS", dataset_name)

    logger.info("Gold pipeline completed successfully!")
