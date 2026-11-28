import numpy as np


def transform_gold_orders(orders, customers, payments):

    gold_orders = orders.merge(
        customers,
        on="customer_id",
        how="left"
    )

    # Delivery time
    gold_orders["delivery_time_days"] = (
        gold_orders["order_delivered_customer_date"]
        - gold_orders["order_purchase_timestamp"]
    ).dt.total_seconds() / 86400

    # Delivery delay
    gold_orders["delivery_delay_days"] = (
        gold_orders["order_delivered_customer_date"].dt.normalize()
        - gold_orders["order_estimated_delivery_date"].dt.normalize()
    ).dt.days

    # Delevery performance
    conditions = [
        gold_orders["delivery_delay_days"] < 0,
        gold_orders["delivery_delay_days"] == 0,
        gold_orders["delivery_delay_days"] > 0
    ]

    choices = ["Early", "On Time", "Late"]

    gold_orders["delivery_performance"] = np.select(
        conditions,
        choices,
        default="Not Delivered"
    )

    # Payment aggregation
    order_payments = (
        payments.groupby("order_id", as_index=False)
        .agg(
            total_payment_value=("payment_value", "sum"),
            payment_count=("payment_sequential", "count")
        )
    )

    gold_orders = gold_orders.merge(
        order_payments,
        on="order_id",
        how="left"
    )

    return gold_orders


def transform_gold_sales(gold_orders, order_items):

    # Aggregate order item metrics
    order_sales = (
        order_items.groupby("order_id", as_index=False)
        .agg(
            total_sales=("price", "sum"),
            total_freight=("freight_value", "sum"),
            total_items=("order_item_id", "count")
        )
    )

    # Join with Gold Orders
    gold_sales = gold_orders.merge(
        order_sales,
        on="order_id",
        how="left"
    )

    # Calculate order total
    gold_sales["order_total"] = (
        gold_sales["total_sales"] +
        gold_sales["total_freight"]
    )

    # Calculate payment difference
    gold_sales["payment_difference"] = (
        gold_sales["total_payment_value"] -
        gold_sales["order_total"]
    ).round(2)

    return gold_sales


def transform_gold_products(products, category_translation, order_items):

    # Join category translations
    gold_products = products.merge(
        category_translation,
        on="product_category_name",
        how="left"
    )

    # Aggregate product sales
    product_sales = (
        order_items.groupby("product_id", as_index=False)
        .agg(
            total_sales=("price", "sum"),
            total_freight=("freight_value", "sum"),
            total_orders=("order_id", "nunique"),
            total_items=("order_item_id", "count")
        )
    )

    # Join product sales metrics
    gold_products = gold_products.merge(
        product_sales,
        on="product_id",
        how="left"
    )

    return gold_products


def transform_gold_customers(orders, customers, order_items):

    # Join orders with customer details
    customer_orders = orders.merge(
        customers,
        on="customer_id",
        how="left"
    )

    # Calculate total orders per customer
    customer_order_metrics = (
        customer_orders.groupby("customer_unique_id", as_index=False)
        .agg(
            total_orders=("order_id", "nunique")
        )
    )

    # Attach customer IDs to order items
    customer_items = order_items.merge(
        customer_orders[["order_id", "customer_unique_id"]],
        on="order_id",
        how="left"
    )

    # Calculate customer spending metrics
    customer_spending = (
        customer_items.groupby("customer_unique_id", as_index=False)
        .agg(
            total_spending=("price", "sum"),
            total_freight=("freight_value", "sum"),
            total_items_purchased=("order_item_id", "count")
        )
    )

    # Combine order and spending metrics
    customer_metrics = customer_order_metrics.merge(
        customer_spending,
        on="customer_unique_id",
        how="left"
    )

    # Fill missing purchase metrics
    metric_columns = [
        "total_spending",
        "total_freight",
        "total_items_purchased"
    ]

    customer_metrics[metric_columns] = (
        customer_metrics[metric_columns].fillna(0)
    )

    # Get unique customer locations
    customer_locations = (
        customers[
            [
                "customer_unique_id",
                "customer_zip_code_prefix",
                "customer_city",
                "customer_state"
            ]
        ]
        .drop_duplicates(subset=["customer_unique_id"])
    )

    # Combine customer metrics with locations
    gold_customers = customer_metrics.merge(
        customer_locations,
        on="customer_unique_id",
        how="left"
    )

    # Correct data type
    gold_customers["total_items_purchased"] = (
        gold_customers["total_items_purchased"].astype(int)
    )

    return gold_customers


def transform_gold_sellers(sellers, order_items):

    # Aggregate seller performance
    seller_performance = (
        order_items.groupby("seller_id", as_index=False)
        .agg(
            total_sales=("price", "sum"),
            total_freight=("freight_value", "sum"),
            total_orders=("order_id", "nunique"),
            total_items_sold=("order_item_id", "count")
        )
    )

    # Join seller details with performance metrics
    gold_sellers = sellers.merge(
        seller_performance,
        on="seller_id",
        how="left"
    )

    return gold_sellers