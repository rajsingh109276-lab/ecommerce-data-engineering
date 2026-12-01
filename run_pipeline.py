
from src.config import RAW_PATH, BRONZE_PATH
from src.logger import get_logger

from src.ingestion.bronze_ingestion import (
    ingest_to_bronze,
    save_ingestion_log
)

from src.spark_session import get_spark_session
from src.silver_pipeline import run_silver_pipeline
from src.gold_pipeline import run_gold_pipeline


logger = get_logger("main_pipeline")


def run_bronze():

    logger.info("========== BRONZE PIPELINE ==========")

    BRONZE_PATH.mkdir(parents=True, exist_ok=True)

    raw_files = sorted(
        file.name for file in RAW_PATH.glob("*.csv")
    )

    if not raw_files:
        logger.error("No CSV files found in %s", RAW_PATH)
        raise FileNotFoundError(
            f"No CSV files found in {RAW_PATH}"
        )

    logger.info("Found %s CSV files for ingestion", len(raw_files))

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
        logger.error(
            "Bronze ingestion failed for: %s",
            ", ".join(failed_files)
        )
        raise RuntimeError(
            f"Bronze ingestion failed for: {', '.join(failed_files)}"
        )

    logger.info(
        "Bronze completed: %s files processed successfully",
        len(ingestion_logs)
    )


def main():

    logger.info("====================================")
    logger.info(" OLIST E-COMMERCE DATA ENGINEERING ")
    logger.info("====================================")

    spark = None

    try:

        # 1. Bronze ingestion
        run_bronze()

        # 2. Create one shared Spark session
        logger.info("Creating Spark session...")
        spark = get_spark_session()

        # 3. Silver transformations
        run_silver_pipeline(spark)

        # 4. Gold transformations
        run_gold_pipeline(spark)

        logger.info("====================================")
        logger.info(" COMPLETE PIPELINE SUCCESSFUL ")
        logger.info("====================================")

    except Exception:
        logger.exception("Pipeline failed")
        raise

    finally:

        if spark is not None:
            spark.stop()
            logger.info("Spark session stopped.")


if __name__ == "__main__":
    main()
