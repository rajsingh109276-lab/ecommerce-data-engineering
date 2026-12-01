
from pathlib import Path

# Project root directory
PROJECT_ROOT = Path(__file__).resolve().parent.parent

# Data layer directories
DATA_PATH = PROJECT_ROOT / "data"

RAW_PATH = DATA_PATH / "raw"
BRONZE_PATH = DATA_PATH / "bronze"
SILVER_PATH = DATA_PATH / "silver"
GOLD_PATH = DATA_PATH / "gold"


# Expected Gold row counts for the Olist dataset
EXPECTED_GOLD_ROW_COUNTS = {
    "gold_orders": 99441,
    "gold_sales": 99441,
    "gold_products": 32951,
    "gold_customers": 96096,
    "gold_sellers": 3095
}
