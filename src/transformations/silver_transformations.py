import pandas as pd


def transform_customers(customers):

    customers_silver = customers.copy()

    return customers_silver


def transform_orders(orders):

    orders_silver = orders.copy()

    date_columns = [
        "order_purchase_timestamp",
        "order_approved_at",
        "order_delivered_carrier_date",
        "order_delivered_customer_date",
        "order_estimated_delivery_date"
    ]

    for col in date_columns:
        orders_silver[col] = pd.to_datetime(
            orders_silver[col],
            errors="coerce"
            # errors="coerce" ensures invalid date values become NaT rather than crashing the transformation.
        )

    return orders_silver


def transform_order_items(order_items):

    order_items_silver = order_items.copy()

    order_items_silver["shipping_limit_date"] = pd.to_datetime(
        order_items_silver["shipping_limit_date"],
        errors="coerce"
    )

    return order_items_silver

def transform_products(products):

    products_silver = products.copy()

    return products_silver


def transform_payments(payments):

    payments_silver = payments.copy()

    return payments_silver


def transform_sellers(sellers):

    sellers_silver = sellers.copy()

    return sellers_silver


def transform_reviews(reviews):

    reviews_silver = reviews.copy()

    date_columns = [
        "review_creation_date",
        "review_answer_timestamp"
    ]

    for col in date_columns:
        reviews_silver[col] = pd.to_datetime(
            reviews_silver[col],
            errors="coerce"
        )

    return reviews_silver


def transform_geolocation(geolocation):

    geolocation_silver = geolocation.copy()

    geolocation_silver = geolocation_silver.drop_duplicates()

    return geolocation_silver


def transform_category_translation(category_translation):

    category_translation_silver = category_translation.copy()

    return category_translation_silver