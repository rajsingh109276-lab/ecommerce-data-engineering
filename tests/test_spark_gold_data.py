
from pathlib import Path

import pytest

from src.spark_session import get_spark_session


PROJECT_ROOT = Path(__file__).resolve().parent.parent
GOLD_PATH = PROJECT_ROOT / "data" / "gold"


@pytest.fixture(scope="session")
def spark():
    session = get_spark_session("Olist-Gold-Data-Tests")
    yield session
    session.stop()


@pytest.fixture(scope="session")
def gold_data(spark):

    datasets = {
        "orders": "gold_orders",
        "sales": "gold_sales",
        "products": "gold_products",
        "customers": "gold_customers",
        "sellers": "gold_sellers"
    }

    return {
        name: spark.read.parquet(str(GOLD_PATH / folder))
        for name, folder in datasets.items()
    }


def test_gold_orders_primary_key(gold_data):
    df = gold_data["orders"]

    assert df.filter(df.order_id.isNull()).count() == 0
    assert df.select("order_id").distinct().count() == df.count()


def test_gold_sales_primary_key(gold_data):
    df = gold_data["sales"]

    assert df.filter(df.order_id.isNull()).count() == 0
    assert df.select("order_id").distinct().count() == df.count()


def test_gold_products_primary_key(gold_data):
    df = gold_data["products"]

    assert df.filter(df.product_id.isNull()).count() == 0
    assert df.select("product_id").distinct().count() == df.count()


def test_gold_customers_primary_key(gold_data):
    df = gold_data["customers"]

    assert df.filter(df.customer_unique_id.isNull()).count() == 0
    assert df.select("customer_unique_id").distinct().count() == df.count()


def test_gold_sellers_primary_key(gold_data):
    df = gold_data["sellers"]

    assert df.filter(df.seller_id.isNull()).count() == 0
    assert df.select("seller_id").distinct().count() == df.count()


def test_gold_sales_values_are_non_negative(gold_data):
    df = gold_data["sales"]

    assert df.filter(df.total_sales < 0).count() == 0
    assert df.filter(df.total_freight < 0).count() == 0


def test_delivery_metrics_are_valid(gold_data):
    df = gold_data["orders"]

    assert df.filter(df.delivery_time_days < 0).count() == 0

    assert (
        df.filter(df.delivery_delay_days.isNotNull()).count() > 0
    )


def test_gold_orders_required_columns(gold_data):

    required_columns = {
        "order_id",
        "customer_id",
        "order_status",
        "order_purchase_timestamp",
        "delivery_time_days",
        "delivery_delay_days",
        "delivery_performance"
    }

    assert required_columns.issubset(
        set(gold_data["orders"].columns)
    )


def test_gold_sales_required_columns(gold_data):

    required_columns = {
        "order_id",
        "total_sales",
        "total_freight",
        "total_items",
        "order_total",
        "payment_difference"
    }

    assert required_columns.issubset(
        set(gold_data["sales"].columns)
    )


def test_gold_products_required_columns(gold_data):

    required_columns = {
        "product_id",
        "product_category_name",
        "product_category_name_english"
    }

    assert required_columns.issubset(
        set(gold_data["products"].columns)
    )
