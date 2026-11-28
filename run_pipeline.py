import pandas as pd

from pathlib import Path

from src.ingestion.bronze_ingestion import (
    ingest_to_bronze,
    save_ingestion_log
)

from src.transformations import silver_transformations as silver
from src.transformations import gold_transformations as gold


# Project directories
PROJECT_ROOT = Path(__file__).resolve().parent

RAW_PATH = PROJECT_ROOT / "data" / "raw"
BRONZE_PATH = PROJECT_ROOT / "data" / "bronze"
SILVER_PATH = PROJECT_ROOT / "data" / "silver"
GOLD_PATH = PROJECT_ROOT / "data" / "gold"


def run_bronze():

    print("\nStarting Bronze ingestion...")

    BRONZE_PATH.mkdir(parents=True, exist_ok=True)

    raw_files = sorted(
        file.name
        for file in RAW_PATH.glob("*.csv")
    )

    if not raw_files:
        raise FileNotFoundError(
            f"No CSV files found in {RAW_PATH}"
        )

    ingestion_logs = []

    for file_name in raw_files:

        record = ingest_to_bronze(
            file_name,
            RAW_PATH,
            BRONZE_PATH
        )

        ingestion_logs.append(record)

    save_ingestion_log(
        ingestion_logs,
        BRONZE_PATH
    )

    failed_files = [
        record["source_file"]
        for record in ingestion_logs
        if record["status"] != "SUCCESS"
    ]

    if failed_files:
        raise RuntimeError(
            f"Bronze ingestion failed for: {', '.join(failed_files)}"
        )

    print(
        f"Bronze ingestion completed: "
        f"{len(ingestion_logs)} files processed."
    )


def run_silver():

    print("\nStarting Silver transformations...")

    SILVER_PATH.mkdir(parents=True, exist_ok=True)

    bronze_files = {
        "customers": "olist_customers_dataset.parquet",
        "orders": "olist_orders_dataset.parquet",
        "order_items": "olist_order_items_dataset.parquet",
        "products": "olist_products_dataset.parquet",
        "payments": "olist_order_payments_dataset.parquet",
        "sellers": "olist_sellers_dataset.parquet",
        "reviews": "olist_order_reviews_dataset.parquet",
        "geolocation": "olist_geolocation_dataset.parquet",
        "category_translation": "product_category_name_translation.parquet"
    }

    silver_transformations = {
        "customers": silver.transform_customers,
        "orders": silver.transform_orders,
        "order_items": silver.transform_order_items,
        "products": silver.transform_products,
        "payments": silver.transform_payments,
        "sellers": silver.transform_sellers,
        "reviews": silver.transform_reviews,
        "geolocation": silver.transform_geolocation,
        "category_translation": silver.transform_category_translation
    }

    for name, file_name in bronze_files.items():

        bronze_df = pd.read_parquet(BRONZE_PATH / file_name)

        transform = silver_transformations[name]

        silver_df = transform(bronze_df)

        output_file = f"{name}_silver.parquet"

        silver_df.to_parquet(
            SILVER_PATH / output_file,
            index=False
        )

        print(f"Transformed and saved: {output_file}")

    print("\nSilver transformations completed.")


def run_gold():

    print("\nStarting Gold transformations...")

    GOLD_PATH.mkdir(parents=True, exist_ok=True)

    # Load Silver datasets
    orders = pd.read_parquet(SILVER_PATH / "orders_silver.parquet")
    customers = pd.read_parquet(SILVER_PATH / "customers_silver.parquet")
    order_items = pd.read_parquet(SILVER_PATH / "order_items_silver.parquet")
    products = pd.read_parquet(SILVER_PATH / "products_silver.parquet")
    payments = pd.read_parquet(SILVER_PATH / "payments_silver.parquet")
    sellers = pd.read_parquet(SILVER_PATH / "sellers_silver.parquet")
    category_translation = pd.read_parquet(
        SILVER_PATH / "category_translation_silver.parquet"
    )

    # Gold Orders
    gold_orders = gold.transform_gold_orders(
        orders, customers, payments
    )

    # Gold Sales
    gold_sales = gold.transform_gold_sales(
        gold_orders, order_items
    )

    # Gold Products
    gold_products = gold.transform_gold_products(
        products, category_translation, order_items
    )

    # Gold Customers
    gold_customers = gold.transform_gold_customers(
        orders, customers, order_items
    )

    # Gold Sellers
    gold_sellers = gold.transform_gold_sellers(
        sellers, order_items
    )

    # Save Gold datasets
    gold_datasets = {
        "gold_orders": gold_orders,
        "gold_sales": gold_sales,
        "gold_products": gold_products,
        "gold_customers": gold_customers,
        "gold_sellers": gold_sellers
    }

    for name, df in gold_datasets.items():

        output_file = f"{name}.parquet"

        df.to_parquet(
            GOLD_PATH / output_file,
            index=False
        )

        print(f"Saved: {output_file} | Shape: {df.shape}")

    print("\nGold transformations completed.")


def main():

    run_bronze()
    run_silver()
    run_gold()


if __name__ == "__main__":
    main()