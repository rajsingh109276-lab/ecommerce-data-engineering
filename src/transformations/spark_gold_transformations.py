
from pyspark.sql import DataFrame
from pyspark.sql.functions import (
    col,
    sum,
    count,
    countDistinct,
    datediff,
    to_date,
    when,
    round
)


def transform_gold_orders(orders, customers, payments):

    # 1. Join orders with customer details
    gold_orders = orders.join(
        customers,
        on="customer_id",
        how="left"
    )

    # 2. Calculate delivery time in days
    gold_orders = gold_orders.withColumn(
        "delivery_time_days",
        (
            col("order_delivered_customer_date").cast("long")
            - col("order_purchase_timestamp").cast("long")
        ) / 86400.0
    )

    # 3. Calculate delivery delay in days
    gold_orders = gold_orders.withColumn(
        "delivery_delay_days",
        datediff(
            to_date(col("order_delivered_customer_date")),
            to_date(col("order_estimated_delivery_date"))
        )
    )

    # 4. Classify delivery performance
    gold_orders = gold_orders.withColumn(
        "delivery_performance",
        when(col("delivery_delay_days") < 0, "Early")
        .when(col("delivery_delay_days") == 0, "On Time")
        .when(col("delivery_delay_days") > 0, "Late")
        .otherwise("Not Delivered")
    )

    # 5. Aggregate payment information by order
    order_payments = payments.groupBy("order_id").agg(
        sum("payment_value").alias("total_payment_value"),
        count("payment_sequential").alias("payment_count")
    )

    # 6. Join payment metrics with Gold Orders
    gold_orders = gold_orders.join(
        order_payments,
        on="order_id",
        how="left"
    )

    return gold_orders


def transform_gold_sales(gold_orders, order_items):

    # Aggregate order items at order level
    order_sales = order_items.groupBy("order_id").agg(
        sum("price").alias("total_sales"),
        sum("freight_value").alias("total_freight"),
        count("order_item_id").alias("total_items")
    )

    # Join aggregated sales with Gold Orders
    gold_sales = gold_orders.join(
        order_sales,
        on="order_id",
        how="left"
    )

    # Calculate total order value
    gold_sales = gold_sales.withColumn(
        "order_total",
        col("total_sales") + col("total_freight")
    )

    # Reconcile payment and order totals
    gold_sales = gold_sales.withColumn(
        "payment_difference",
        round(
            col("total_payment_value") - col("order_total"),
            2
        )
    )

    return gold_sales


def transform_gold_products(products, category_translation, order_items):

    # Join products with English category translations
    gold_products = products.join(
        category_translation,
        on="product_category_name",
        how="left"
    )

    # Aggregate sales metrics at product level
    product_sales = order_items.groupBy("product_id").agg(
        sum("price").alias("total_sales"),
        sum("freight_value").alias("total_freight"),
        countDistinct("order_id").alias("total_orders"),
        count("order_item_id").alias("total_items")
    )

    # Join product sales metrics
    gold_products = gold_products.join(
        product_sales,
        on="product_id",
        how="left"
    )

    return gold_products


def transform_gold_customers(orders, customers, order_items):

    # Join orders with customer details
    customer_orders = orders.join(
        customers,
        on="customer_id",
        how="left"
    )

    # Calculate total orders per unique customer
    customer_order_metrics = customer_orders.groupBy(
        "customer_unique_id"
    ).agg(
        countDistinct("order_id").alias("total_orders")
    )

    # Attach customer IDs to order items
    customer_items = order_items.join(
        customer_orders.select("order_id", "customer_unique_id"),
        on="order_id",
        how="left"
    )

    # Calculate spending and purchase metrics
    customer_spending = customer_items.groupBy(
        "customer_unique_id"
    ).agg(
        sum("price").alias("total_spending"),
        sum("freight_value").alias("total_freight"),
        count("order_item_id").alias("total_items_purchased")
    )

    # Combine order and spending metrics
    customer_metrics = customer_order_metrics.join(
        customer_spending,
        on="customer_unique_id",
        how="left"
    )

    # Replace missing purchase metrics with zero
    metric_columns = [
        "total_spending",
        "total_freight",
        "total_items_purchased"
    ]

    for column_name in metric_columns:
        customer_metrics = customer_metrics.fillna(
            0,
            subset=[column_name]
        )

    # Get one location record per unique customer
    customer_locations = customers.select(
        "customer_unique_id",
        "customer_zip_code_prefix",
        "customer_city",
        "customer_state"
    ).dropDuplicates(["customer_unique_id"])

    # Add customer location details
    gold_customers = customer_metrics.join(
        customer_locations,
        on="customer_unique_id",
        how="left"
    )

    return gold_customers


def transform_gold_sellers(sellers, order_items):

    # Aggregate sales performance by seller
    seller_performance = order_items.groupBy("seller_id").agg(
        sum("price").alias("total_sales"),
        sum("freight_value").alias("total_freight"),
        countDistinct("order_id").alias("total_orders"),
        count("order_item_id").alias("total_items_sold")
    )

    # Join seller details with performance metrics
    gold_sellers = sellers.join(
        seller_performance,
        on="seller_id",
        how="left"
    )

    return gold_sellers