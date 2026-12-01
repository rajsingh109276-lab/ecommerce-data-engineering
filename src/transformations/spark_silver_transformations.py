
from pyspark.sql.functions import col, to_timestamp


def transform_orders(orders_df):

    date_columns = [
        "order_purchase_timestamp",
        "order_approved_at",
        "order_delivered_carrier_date",
        "order_delivered_customer_date",
        "order_estimated_delivery_date"
    ]

    for column_name in date_columns:
        orders_df = orders_df.withColumn(
            column_name,
            to_timestamp(col(column_name))
        )

    return orders_df


def transform_customers(customers_df):
    return customers_df


def transform_order_items(order_items_df):

    order_items_df = order_items_df.withColumn(
        "shipping_limit_date",
        to_timestamp(col("shipping_limit_date"))
    )

    return order_items_df


def transform_products(products_df):
    return products_df


def transform_payments(payments_df):
    return payments_df


def transform_sellers(sellers_df):
    return sellers_df


def transform_reviews(reviews_df):

    date_columns = [
        "review_creation_date",
        "review_answer_timestamp"
    ]

    for column_name in date_columns:
        reviews_df = reviews_df.withColumn(
            column_name,
            to_timestamp(col(column_name))
        )

    return reviews_df


def transform_geolocation(geolocation_df):
    return geolocation_df.dropDuplicates()


def transform_category_translation(category_translation_df):
    return category_translation_df

