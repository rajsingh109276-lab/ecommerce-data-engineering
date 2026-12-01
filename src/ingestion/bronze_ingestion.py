
import os
import pandas as pd
from datetime import datetime

from src.logger import get_logger


logger = get_logger("bronze_ingestion")


def ingest_to_bronze(file_name, raw_path, bronze_path):

    raw_file_path = os.path.join(raw_path, file_name)

    bronze_file_name = file_name.replace(".csv", ".parquet")
    bronze_file_path = os.path.join(bronze_path, bronze_file_name)

    status = "FAILED"
    row_count = 0

    try:
        df = pd.read_csv(raw_file_path)

        df.to_parquet(bronze_file_path, index=False)

        status = "SUCCESS"
        row_count = df.shape[0]

        logger.info(
            "Successfully ingested %s | Rows: %s",
            file_name,
            row_count
        )

    except Exception:
        logger.exception("Failed to ingest %s", file_name)

    ingestion_record = {
        "source_file": file_name,
        "target_file": bronze_file_name,
        "ingestion_timestamp": datetime.now(),
        "row_count": row_count,
        "status": status
    }

    return ingestion_record


def save_ingestion_log(ingestion_logs, bronze_path):

    ingestion_logs_df = pd.DataFrame(ingestion_logs)

    log_file_path = os.path.join(bronze_path, "ingestion_log.parquet")

    ingestion_logs_df.to_parquet(log_file_path, index=False)

    logger.info("Ingestion log saved successfully!")

    return ingestion_logs_df
