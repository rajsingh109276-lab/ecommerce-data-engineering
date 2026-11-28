import pandas as pd
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent
GOLD_PATH = PROJECT_ROOT / "data" / "gold"


def test_gold_orders_primary_key():

    df = pd.read_parquet(GOLD_PATH / "gold_orders.parquet")

    assert df["order_id"].is_unique
    assert df["order_id"].notna().all()


def test_gold_sales_primary_key():

    df = pd.read_parquet(GOLD_PATH / "gold_sales.parquet")

    assert df["order_id"].is_unique
    assert df["order_id"].notna().all()


def test_gold_products_primary_key():

    df = pd.read_parquet(GOLD_PATH / "gold_products.parquet")

    assert df["product_id"].is_unique
    assert df["product_id"].notna().all()


def test_gold_customers_primary_key():

    df = pd.read_parquet(GOLD_PATH / "gold_customers.parquet")

    assert df["customer_unique_id"].is_unique
    assert df["customer_unique_id"].notna().all()


def test_gold_sellers_primary_key():

    df = pd.read_parquet(GOLD_PATH / "gold_sellers.parquet")

    assert df["seller_id"].is_unique
    assert df["seller_id"].notna().all()


def test_gold_sales_values_are_non_negative():

    df = pd.read_parquet(GOLD_PATH / "gold_sales.parquet")

    assert (df["total_sales"].dropna() >= 0).all()
    assert (df["total_freight"].dropna() >= 0).all()


def test_delivery_metrics_are_valid():

    df = pd.read_parquet(GOLD_PATH / "gold_orders.parquet")

    assert (df["delivery_time_days"].dropna() >= 0).all()

    assert df["delivery_delay_days"].notna().sum() > 0


def test_gold_orders_required_columns():

    df = pd.read_parquet(GOLD_PATH / "gold_orders.parquet")

    required_columns = [
        "order_id",
        "customer_id",
        "order_status",
        "order_purchase_timestamp",
        "delivery_time_days",
        "delivery_delay_days",
        "delivery_performance"
    ]

    for column in required_columns:
        assert column in df.columns


def test_gold_sales_required_columns():

    df = pd.read_parquet(GOLD_PATH / "gold_sales.parquet")

    required_columns = [
        "order_id",
        "total_sales",
        "total_freight",
        "total_items",
        "order_total",
        "payment_difference"
    ]

    for column in required_columns:
        assert column in df.columns


def test_gold_products_required_columns():

    df = pd.read_parquet(GOLD_PATH / "gold_products.parquet")

    required_columns = [
        "product_id",
        "product_category_name",
        "product_category_name_english"
    ]

    for column in required_columns:
        assert column in df.columns