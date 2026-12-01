from src.config import BRONZE_PATH, SILVER_PATH

from src.logger import get_logger

from src.transformations.spark_silver_transformations import (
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

logger = get_logger("silver_pipeline")


def run_silver_pipeline(spark):

    logger.info("========== SILVER PIPELINE ==========")

    SILVER_PATH.mkdir(parents=True, exist_ok=True)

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

    for dataset_name, (source_file, transformation) in datasets.items():

        logger.info("Processing: %s", dataset_name)

        input_path = BRONZE_PATH / source_file
        output_path = SILVER_PATH / f"{dataset_name}_silver"

        bronze_df = spark.read.parquet(str(input_path))
        bronze_count = bronze_df.count()

        silver_df = transformation(bronze_df)

        silver_df.write \
            .mode("overwrite") \
            .parquet(str(output_path))

        saved_df = spark.read.parquet(str(output_path))
        silver_count = saved_df.count()

        logger.info("Bronze rows: %s", bronze_count)
        logger.info("Silver rows: %s", silver_count)

        if silver_count != bronze_count and dataset_name != "geolocation":
            logger.error(
                "Row count mismatch for %s. Bronze: %s, Silver: %s",
                dataset_name,
                bronze_count,
                silver_count
            )

            raise ValueError(
                f"Row count mismatch for {dataset_name}"
            )

        logger.info("%s: SUCCESS", dataset_name)

    logger.info("Silver pipeline completed successfully!")
