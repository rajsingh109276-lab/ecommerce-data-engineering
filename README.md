# E-Commerce Data Engineering Pipeline

An end-to-end data engineering project built using Python, Pandas, Apache PySpark, Parquet, and DuckDB. This project processes the Brazilian Olist E-Commerce dataset through a multi-layer ETL architecture (Bronze, Silver, and Gold), performs data quality checks, and prepares analytical datasets for business intelligence.

## Project Overview

The goal of this project is to build a structured and maintainable ETL pipeline that transforms raw e-commerce data into clean, analytics-ready datasets.

The pipeline follows a Medallion Architecture:

- **Bronze Layer:** Ingests raw CSV files and stores them in Parquet format.
- **Silver Layer:** Performs data type conversions, data cleaning, and standardization.
- **Gold Layer:** Creates business-oriented analytical datasets by joining and aggregating data.

The project also includes SQL analytics using DuckDB, centralized configuration, structured logging, and automated tests.

## Architecture

```text
              Olist Raw CSV Dataset
                       |
                       v
              +------------------+
              |  Bronze Layer    |
              | Pandas + Parquet |
              +------------------+
                       |
                       v
              +------------------+
              |  Silver Layer    |
              |     PySpark      |
              +------------------+
                       |
                       v
              +------------------+
              |   Gold Layer     |
              |     PySpark      |
              +------------------+
                       |
                       v
             Analytics-Ready Data
                       |
                       v
              +------------------+
              |  DuckDB / SQL    |
              | Business Analysis|
              +------------------+
```

## Technology Stack

| Technology | Purpose |
|---|---|
| Python | Pipeline development |
| Pandas | Bronze ingestion and original ETL transformations |
| Apache PySpark | Distributed data transformations |
| Parquet | Columnar data storage |
| DuckDB | SQL-based analytics |
| Pytest | Automated testing |
| Git & GitHub | Version control |
| Jupyter Notebook | Data exploration and analysis |

## Dataset

This project uses the **Brazilian E-Commerce Public Dataset by Olist**.

The dataset contains information about customers, orders, products, payments, sellers, reviews, and geolocation.

Nine source datasets are processed:

- Customers
- Orders
- Order Items
- Products
- Payments
- Sellers
- Reviews
- Geolocation
- Product Category Translation

The raw datasets contain approximately 1 million geolocation records and over 100,000 order-related records.

## ETL Pipeline

### 1. Bronze Layer — Data Ingestion

- Reads the nine raw CSV datasets.
- Converts CSV files into Parquet format.
- Records ingestion metadata, including source file, target file, timestamp, row count, and ingestion status.
- Handles ingestion failures and records failed files in the ingestion log.

### 2. Silver Layer — Data Transformation

- Converts date columns into appropriate timestamp types.
- Removes exact duplicate geolocation records.
- Preserves meaningful missing values rather than indiscriminately deleting records.
- Applies dataset-specific transformations.
- Stores the cleaned datasets in Parquet format.

### 3. Gold Layer — Business-Level Transformations

Five analytical datasets are created:

| Gold Dataset | Description |
|---|---|
| `gold_orders` | Order details, customer information, delivery metrics, and payment aggregates |
| `gold_sales` | Order-level sales, freight, item counts, and payment reconciliation |
| `gold_products` | Product details, category translations, and sales metrics |
| `gold_customers` | Customer purchasing behavior and spending metrics |
| `gold_sellers` | Seller-level sales and performance metrics |

### 4. SQL Analytics

DuckDB is used to query the Gold Parquet datasets.

Analyses include:

- Monthly revenue and month-over-month growth
- Average order value
- Order and delivery performance
- Top-selling product categories
- Customer purchasing behavior
- Repeat customer analysis
- Seller performance
- Running revenue using SQL window functions

## Data Quality and Testing

Data quality checks are performed throughout the transformation process.

Examples include:

- Primary key uniqueness
- Required column validation
- Duplicate record checks
- Missing value analysis
- Non-negative sales values
- Delivery metric validation
- Expected row count validation between pipeline layers

Automated tests are implemented using Pytest for both the Pandas and PySpark Gold datasets.

**Current test result: 20 tests passed.**

## Project Structure

```text
ecommerce-data-engineering/
│
├── data/
│   ├── raw/
│   ├── bronze/
│   ├── silver/
│   ├── gold/
│   └── processed/
│
├── notebooks/
│   ├── 01_data_exploration.ipynb
│   ├── 02_silver_transformation.ipynb
│   ├── 03_gold_transformation.ipynb
│   └── 04_sql_analytics.ipynb
│
├── src/
│   ├── ingestion/
│   │   └── bronze_ingestion.py
│   ├── transformations/
│   │   ├── silver_transformations.py
│   │   ├── gold_transformations.py
│   │   ├── spark_silver_transformations.py
│   │   └── spark_gold_transformations.py
│   ├── config.py
│   ├── logger.py
│   ├── spark_session.py
│   ├── silver_pipeline.py
│   └── gold_pipeline.py
│
├── tests/
│   ├── test_gold_data.py
│   └── test_spark_gold_data.py
│
├── docs/
│   └── data_quality_assessment.md
│
├── sql/
├── run_pipeline.py
├── requirements.txt
├── .gitignore
└── README.md
```

## Setup and Execution

### Prerequisites

- Python 3.14.5
- Java JDK 17
- Git
- Apache Spark dependencies (installed through PySpark)
- Hadoop native binaries configured for local Spark execution on Windows

### 1. Clone the repository

```bash
git clone <your-github-repository-url>
cd ecommerce-data-engineering
```

### 2. Create a virtual environment

```bash
python -m venv .venv
```

Activate it on Windows PowerShell:

```powershell
.venv\Scripts\Activate.ps1
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Download the dataset

Download the Brazilian E-Commerce Public Dataset by Olist from Kaggle.

Place the extracted CSV files inside:

```text
data/raw/
```

### 5. Run the ETL pipeline

From the project root:

```bash
python run_pipeline.py
```

The pipeline executes Bronze ingestion followed by the PySpark Silver and Gold transformations.

### 6. Run automated tests

```bash
python -m pytest -v
```

## Current Project Results

| Layer / Dataset | Records |
|---|---:|
| Bronze — Source datasets | 9 |
| Silver — Customers | 99,441 |
| Silver — Orders | 99,441 |
| Silver — Order Items | 112,650 |
| Silver — Products | 32,951 |
| Silver — Payments | 103,886 |
| Silver — Sellers | 3,095 |
| Silver — Reviews | 99,224 |
| Silver — Geolocation | 738,332 |
| Silver — Category Translation | 71 |
| Gold — Orders | 99,441 |
| Gold — Sales | 99,441 |
| Gold — Products | 32,951 |
| Gold — Customers | 96,096 |
| Gold — Sellers | 3,095 |

**Automated testing:** 20 tests passed across Pandas and PySpark Gold datasets.

## Future Enhancements

- Implement Delta Lake for ACID transactions and improved data management.
- Integrate Azure Data Lake Storage and Azure Databricks.
- Orchestrate workflows using Azure Data Factory.
- Implement incremental data processing.

---

**Project Status:** Local end-to-end ETL pipeline implemented and tested.