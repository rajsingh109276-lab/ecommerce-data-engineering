
from pathlib import Path

from src.ingestion.bronze_ingestion import (
    ingest_to_bronze,
    save_ingestion_log
)

from src.spark_session import get_spark_session
from src.silver_pipeline import run_silver_pipeline
from src.gold_pipeline import run_gold_pipeline


PROJECT_ROOT = Path(__file__).resolve().parent

RAW_PATH = PROJECT_ROOT / "data" / "raw"
BRONZE_PATH = PROJECT_ROOT / "data" / "bronze"


def run_bronze():

    print("\n========== BRONZE PIPELINE ==========")

    BRONZE_PATH.mkdir(parents=True, exist_ok=True)

    raw_files = sorted(
        file.name for file in RAW_PATH.glob("*.csv")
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
        f"\nBronze completed: {len(ingestion_logs)} files processed."
    )


def main():

    print("\n====================================")
    print(" OLIST E-COMMERCE DATA ENGINEERING ")
    print("====================================")

    spark = None

    try:

        # 1. Bronze ingestion
        run_bronze()

        # 2. Create one shared Spark session
        spark = get_spark_session()

        # 3. Silver transformations
        run_silver_pipeline(spark)

        # 4. Gold transformations
        run_gold_pipeline(spark)

        print("\n====================================")
        print(" COMPLETE PIPELINE SUCCESSFUL ")
        print("====================================")

    except Exception as error:

        print(f"\nPIPELINE FAILED: {error}")
        raise

    finally:

        if spark is not None:
            spark.stop()
            print("\nSpark session stopped.")


if __name__ == "__main__":
    main()
