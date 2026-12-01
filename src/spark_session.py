
from pyspark.sql import SparkSession


def get_spark_session(app_name="Olist-Ecommerce-Data-Engineering"):

    spark = (
        SparkSession.builder
        .appName(app_name)
        .master("local[*]")
        .getOrCreate()
    )

    spark.sparkContext.setLogLevel("ERROR")

    return spark
