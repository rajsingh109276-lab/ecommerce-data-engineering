# Data Quality Assessment and Transformation Documentation

## 1. Introduction

This document records the data quality observations, cleaning decisions, and transformation activities performed on the Olist Brazilian E-commerce dataset.

The assessment was carried out across three stages of the Medallion Architecture:

- **Bronze Layer:** Initial ingestion of the source datasets into Parquet format.
- **Silver Layer:** Data cleaning, validation, and standardization.
- **Gold Layer:** Creation of business-ready tables for sales, customer, product, seller, and order analysis.

The objective was to understand the structure of the source data, identify potential data quality issues, and make informed decisions before using the data for business analysis.

---

# Part 1: Initial Data Exploration

## 2. Dataset Overview

The Olist dataset contains nine CSV files covering different aspects of an e-commerce business.

| Dataset | Total Records | Columns |
|---|---:|---:|
| Customers | 99,441 | 5 |
| Orders | 99,441 | 8 |
| Order Items | 112,650 | 7 |
| Products | 32,951 | 9 |
| Payments | 103,886 | 5 |
| Sellers | 3,095 | 4 |
| Reviews | 99,224 | 7 |
| Geolocation | 1,000,163 | 5 |
| Category Translation | 71 | 2 |

The initial exploration focused on understanding the structure of each dataset, checking missing values and duplicate records, and identifying relationships between the datasets.

## 3. Dataset-wise Data Quality Findings

### 3.1 Customers Dataset

**Total records:** 99,441

| Check | Finding |
|---|---:|
| Missing values | 0 |
| Duplicate `customer_id` values | 0 |
| Unique `customer_id` values | 99,441 |
| Unique `customer_unique_id` values | 96,096 |

**Observations**

- `customer_id` is unique for every record.
- `customer_unique_id` has fewer unique values, indicating that the same customer can be associated with multiple customer records.
- No missing values were found.

**Decision**

No immediate data quality issue was identified. The distinction between `customer_id` and `customer_unique_id` was considered during Gold Layer data modelling.

### 3.2 Orders Dataset

**Total records:** 99,441

**Missing values**

| Column | Missing Records |
|---|---:|
| `order_approved_at` | 160 |
| `order_delivered_carrier_date` | 1,783 |
| `order_delivered_customer_date` | 2,965 |

**Other checks**

| Check | Finding |
|---|---:|
| Duplicate order IDs | 0 |
| Unique order IDs | 99,441 |
| Unique customer IDs | 99,441 |

**Order status distribution**

| Status | Count |
|---|---:|
| delivered | 96,478 |
| shipped | 1,107 |
| canceled | 625 |
| unavailable | 609 |
| invoiced | 314 |
| processing | 301 |
| created | 5 |
| approved | 2 |

**Observations**

- All order IDs are unique.
- Some approval and delivery-related timestamps are missing.
- Missing timestamps may be related to the current order status.
- A few delivered orders also contain missing timestamps, which required further investigation.

**Decision**

Missing timestamps were not filled or removed blindly. Their relationship with order status and subsequent delivery events was investigated during the Silver Layer transformation.

### 3.3 Order Items Dataset

**Total records:** 112,650

| Check | Finding |
|---|---:|
| Missing values | 0 |
| Unique order IDs | 98,666 |
| Repeated order IDs | Present |

**Observations**

- An order can contain multiple items.
- Therefore, repeated `order_id` values are expected.
- The dataset contains 112,650 item records across 98,666 distinct orders.

**Decision**

Repeated order IDs were preserved because they represent multiple items belonging to the same order. The combination of `order_id` and `order_item_id` was used to validate individual order-item records.

### 3.4 Products Dataset

**Total records:** 32,951

**Missing values**

| Column | Missing Records |
|---|---:|
| `product_category_name` | 610 |
| `product_name_lenght` | 610 |
| `product_description_lenght` | 610 |
| `product_photos_qty` | 610 |
| `product_weight_g` | 2 |
| `product_length_cm` | 2 |
| `product_height_cm` | 2 |
| `product_width_cm` | 2 |

**Observations**

- `product_id` contains no duplicate values.
- Some products have missing category and descriptive information.
- Two products have missing physical measurements.
- Further investigation was required to determine whether these products were referenced in order transactions.

**Decision**

All product records were retained. Missing attributes were investigated during the Silver Layer transformation before deciding how to handle them.

### 3.5 Payments Dataset

**Total records:** 103,886

| Check | Finding |
|---|---:|
| Missing values | 0 |
| Unique order IDs | 99,440 |

**Payment type distribution**

| Payment Type | Count |
|---|---:|
| credit_card | 76,795 |
| boleto | 19,784 |
| voucher | 5,775 |
| debit_card | 1,529 |
| not_defined | 3 |

**Observations**

- An order can have multiple payment records.
- One order from the Orders dataset has no corresponding payment record.
- The payment type `not_defined` appears in three records.

**Decision**

Multiple payment records were preserved. The order without a payment record and the undefined payment types were retained for further investigation.

### 3.6 Sellers Dataset

**Total records:** 3,095

| Check | Finding |
|---|---:|
| Missing values | 0 |
| Duplicate seller IDs | 0 |

**Observations**

- Contains seller identification and location information.
- `seller_id` connects the Sellers dataset to the Order Items dataset.

**Decision**

No immediate data quality issue was identified. All records were retained.

### 3.7 Reviews Dataset

**Total records:** 99,224

**Data quality checks**

| Check | Finding |
|---|---:|
| Unique review IDs | 98,410 |
| number of distinct Review IDs appearing more than once | 789 |
| Exact duplicate rows | 0 |
| Repeated IDs linked to different orders | Yes |
| Review details consistent across repeated IDs | Yes |

**Review score distribution**

| Score | Count |
|---|---:|
| 1 | 11,424 |
| 2 | 3,151 |
| 3 | 8,179 |
| 4 | 19,142 |
| 5 | 57,328 |

**Missing comment information**

- Missing review titles: 87,656
- Missing review messages: 58,247

**Observations**

- 764 review IDs appear against two orders each.
- 25 review IDs appear against three orders each.
- Repeated review IDs have identical scores and comment details but are associated with different orders.
- No completely identical rows were found.
- Customers can submit ratings without writing comments, so missing comments are not necessarily invalid records.

**Decision**

Repeated review IDs were not removed blindly. All review records and their order relationships were preserved.

### 3.8 Geolocation Dataset

**Total records:** 1,000,163

**Data quality checks**

| Check | Finding |
|---|---:|
| Missing values | 0 |
| Repeated postal-code prefix entries | 981,148 |
| Exact duplicate rows | 261,831 |
| Records after removing exact duplicates | 738,332 |
| Unique postal-code prefixes | 19,015 |

**Observations**

- Multiple records share the same postal-code prefix.
- A single postal-code prefix can contain multiple geographical coordinates.
- For prefix `24220`, the investigation found:
  - 410 unique latitude values.
  - 411 unique longitude values.
  - 411 unique coordinate combinations.
  - 2 unique city values.
  - 1 unique state value.
- Exact duplicate rows were found across all five columns.

Repeated postal-code prefixes are not necessarily duplicate records because they can represent different geographical locations. However, completely identical rows are redundant.

**Decision**

Exact duplicate rows were removed during Silver Layer processing. Records were not deduplicated using the postal-code prefix alone because this would discard potentially useful geographical information.

### 3.9 Category Translation Dataset

**Total records:** 71

| Check | Finding |
|---|---:|
| Missing values | 0 |
| Exact duplicate rows | 0 |
| Unique Portuguese categories | 71 |
| Unique English categories | 71 |

**Observations**

- Contains Portuguese product category names and their corresponding English translations.
- Both columns contain 71 unique values.
- No missing values or exact duplicate rows were found.

**Decision**

This dataset was retained as a lookup table for translating Portuguese product categories into English during the Silver Layer transformation.

---

# Part 2: Data Relationships

## 4. Identified Dataset Relationships

The following relationships were identified during data exploration:

| Source Dataset | Target Dataset | Relationship Column |
|---|---|---|
| Customers | Orders | `customer_id` |
| Orders | Order Items | `order_id` |
| Orders | Payments | `order_id` |
| Orders | Reviews | `order_id` |
| Order Items | Products | `product_id` |
| Order Items | Sellers | `seller_id` |
| Products | Category Translation | `product_category_name` |

Geolocation can be connected using postal-code prefixes. However, a single prefix may have multiple geographical coordinate records, so it should not be treated as a unique key.

These relationships were considered when designing the Silver and Gold transformations, particularly when handling one-to-many relationships.

---

# Part 3: Silver Layer - Data Cleaning and Transformation

## 5. Silver Layer Overview

The Silver Layer focuses on cleaning, standardizing, and validating the data received from the Bronze Layer.

Each dataset was loaded from its corresponding Bronze Parquet file, transformed where necessary, and saved as a Silver Parquet file.

The main activities included:

- Checking missing values and duplicate records.
- Validating primary and composite keys.
- Converting date and timestamp columns to appropriate datetime types.
- Preserving valid one-to-many relationships.
- Removing exact duplicate records where appropriate.
- Retaining unexplained missing values rather than introducing artificial data.

## 6. Dataset-wise Silver Layer Processing

### 6.1 Customers

**Transformations performed**

- Created `customers_silver` as a copy of the Bronze dataset.
- Checked `customer_id` uniqueness: no duplicate IDs found.
- Confirmed that all five columns have zero missing values.
- Preserved all records without modification.

**Final validation**

| Check | Result |
|---|---:|
| Rows | 99,441 |
| Columns | 5 |
| Duplicate customer IDs | 0 |
| Missing values | 0 |

**Output:** `customers_silver.parquet`

### 6.2 Orders

**Transformations performed**

- Created `orders_silver` as a copy of the Bronze dataset.
- Converted order-related timestamp columns from strings to datetime.
- Checked order ID uniqueness: no duplicate IDs found.
- Investigated missing timestamps in delivered orders.

**Missing timestamp investigation**

The investigation identified 23 delivered orders with at least one missing timestamp.

| Column | Missing Values |
|---|---:|
| `order_approved_at` | 14 |
| `order_delivered_carrier_date` | 2 |
| `order_delivered_customer_date` | 8 |

These missing values are unusual because the affected orders have a `delivered` status. Some records contain subsequent delivery events despite missing earlier timestamps.

**Decision**

- Preserve all affected orders.
- Do not fill missing timestamps with estimated or artificial values.
- Do not delete these records.
- Retain null values and document them as data quality anomalies.

**Final validation**

- All 99,441 order records were retained.
- Order IDs remain unique.
- Timestamp columns were successfully converted to datetime.
- Missing values were preserved.

**Output:** `orders_silver.parquet`

### 6.3 Order Items

**Transformations performed**

- Created `order_items_silver` as a copy of the Bronze dataset.
- Checked the composite key (`order_id`, `order_item_id`): no duplicate combinations found.
- Confirmed that all columns have zero missing values.
- Converted `shipping_limit_date` from string to datetime.
- Verified that `price` and `freight_value` were already in float format.
- Preserved repeated `order_id` values because one order can contain multiple items.

**Final validation**

| Check | Result |
|---|---:|
| Rows | 112,650 |
| Columns | 7 |
| Duplicate composite keys | 0 |
| Missing values | 0 |

**Output:** `order_items_silver.parquet`

### 6.4 Products

**Missing category and descriptive attributes**

Investigation identified 610 products with missing values in all four of the following columns:

- `product_category_name`
- `product_name_lenght`
- `product_description_lenght`
- `product_photos_qty`

Most of these products still have their physical measurements available.

**Missing physical attributes**

Two products were found with missing values in:

- `product_weight_g`
- `product_length_cm`
- `product_height_cm`
- `product_width_cm`

Further investigation revealed:

- One product has its category and descriptive attributes available.
- One product has only its `product_id` populated, with all other attributes missing.

Both products appear in the Order Items dataset:

| Product ID | Order-item Records |
|---|---:|
| `09ff539a621711667c43eba6a3bd8466` | 1 |
| `5eb564652db742ff8f28759cd8d2652a` | 17 |

**Transformations and decisions**

- Preserved all 32,951 product records.
- Retained missing descriptive attributes as null.
- Retained available physical measurements.
- Did not invent missing weights or dimensions.
- Preserved both products because they are referenced by order-item records.

**Final validation**

- Rows: 32,951
- Columns: 9
- Duplicate product IDs: 0
- Missing values: preserved as identified during investigation.

**Output:** `products_silver.parquet`

### 6.5 Payments

**Transformations performed**

- Created `payments_silver` as a copy of the Bronze dataset.
- Found 4,446 repeated `order_id` entries. Preserved them because one order can have multiple payment records.
- Confirmed that all five columns have zero missing values.
- Verified that all data types were appropriate. No conversion was required.
- Preserved the anomaly of one delivered order without a corresponding payment record.
- Retained the three `not_defined` payment records.

**Payment type distribution**

| Payment Type | Count |
|---|---:|
| Credit card | 76,795 |
| Boleto | 19,784 |
| Voucher | 5,775 |
| Debit card | 1,529 |
| Not defined | 3 |

**Final validation**

| Check | Result |
|---|---:|
| Rows | 103,886 |
| Columns | 5 |
| Missing values | 0 |
| Repeated order IDs | Preserved |

**Output:** `payments_silver.parquet`

### 6.6 Sellers

**Transformations performed**

- Created `sellers_silver` as a copy of the Bronze dataset.
- Checked `seller_id` uniqueness: no duplicate IDs found.
- Confirmed that all four columns have zero missing values.
- Verified that all data types were appropriate. No conversion was required.
- No records were removed or modified.

**Final validation**

| Check | Result |
|---|---:|
| Rows | 3,095 |
| Columns | 4 |
| Duplicate seller IDs | 0 |
| Missing values | 0 |

**Output:** `sellers_silver.parquet`

### 6.7 Reviews

**Missing review comments**

Investigation identified 56,518 reviews where both `review_comment_title` and `review_comment_message` are missing.

All these records still contain valid review scores.

**Decision**

- Preserve all review records.
- Retain missing comments as null.
- Do not treat missing comments as invalid reviews.

**Repeated review IDs**

Investigation identified:

- 789 Distinct review IDs appearing more than once.
- 764 IDs associated with two different orders.
- 25 IDs associated with three different orders.

Further investigation revealed that repeated IDs have identical review scores and comment details but are associated with different orders. There are zero completely duplicated rows across all columns.

**Transformations and decisions**

- Preserved all 99,224 review records.
- Did not remove repeated review IDs.
- Preserved all order-review relationships.
- Converted `review_creation_date` and `review_answer_timestamp` from strings to datetime.
- Confirmed that datetime conversion introduced no additional missing values.

**Final validation**

| Check | Result |
|---|---:|
| Rows | 99,224 |
| Columns | 7 |
| Repeated review ID occurrences (beyond first) | 814 |
| Exact duplicate rows | 0 |
| Missing comments | Preserved |
| Datetime conversion | Successful |

**Output:** `reviews_silver.parquet`

### 6.8 Geolocation

**Transformations performed**

- Created `geolocation_silver` as a copy of the Bronze dataset.
- Identified and removed 261,831 exact duplicate rows using `drop_duplicates()`.
- Preserved records with the same postal-code prefix but different geographical coordinates.
- Confirmed that no exact duplicate rows remain after cleaning.
- Confirmed that all five columns have zero missing values.
- Verified that all data types were appropriate. No conversion was required.

**Final validation**

| Check | Result |
|---|---:|
| Original rows | 1,000,163 |
| Duplicate rows removed | 261,831 |
| Final rows | 738,332 |
| Columns | 5 |
| Unique postal-code prefixes | 19,015 |
| Remaining exact duplicates | 0 |

**Output:** `geolocation_silver.parquet`

### 6.9 Category Translation

**Transformations performed**

- Created `category_translation_silver` as a copy of the Bronze dataset.
- Confirmed that both columns have zero missing values.
- Checked for duplicate rows: none found.
- Verified that both Portuguese and English category columns contain 71 unique values each.
- No cleaning or data type conversion was required.
- Preserved all records.

**Final validation**

| Check | Result |
|---|---:|
| Rows | 71 |
| Columns | 2 |
| Duplicate rows | 0 |
| Missing values | 0 |
| Unique Portuguese categories | 71 |
| Unique English categories | 71 |

**Output:** `category_translation_silver.parquet`

---

# Part 4: Gold Layer - Business-ready Data Modelling

## 7. Gold Layer Overview

The Gold Layer transforms the cleaned Silver datasets into business-ready tables that can be used for reporting, analysis, and future dashboard development.

Five Gold tables were created:

| Gold Table | Purpose |
|---|---|
| `gold_orders` | Order-level information and delivery performance |
| `gold_sales` | Revenue and sales analysis |
| `gold_products` | Product-level sales performance |
| `gold_customers` | Customer purchasing behaviour |
| `gold_sellers` | Seller performance analysis |

The transformations involved joining related datasets, aggregating transactional records, and creating additional business metrics.

### 7.1 Gold Orders

**Purpose**

The `gold_orders` table provides order-level information by combining order details, customer information, delivery metrics, and aggregated payment data.

**Transformations performed**

1. Loaded `orders_silver` and `customers_silver`.
2. Joined customer information to orders using `customer_id` with a left join.
3. Created delivery-related metrics.
4. Aggregated payment records at the order level before joining them to avoid duplicating orders.

**Business metrics created**

| Column | Description |
|---|---|
| `delivery_time_days` | Number of days between purchase and actual delivery |
| `delivery_delay_days` | Difference between actual and estimated delivery dates |
| `delivery_performance` | Classifies an order as Early, On Time, Late, or Not Delivered |
| `total_payment_value` | Total recorded payment value for an order |
| `payment_count` | Number of payment records associated with an order |

Delivery time is calculated using the purchase timestamp and actual delivery timestamp.

Delivery delay is calculated using calendar dates rather than exact timestamps. This prevents orders delivered on the estimated delivery date from being incorrectly classified as late.

**Delivery performance classification**

- Early: Actual delivery date is before the estimated delivery date.
- On Time: Actual delivery date matches the estimated delivery date.
- Late: Actual delivery date is after the estimated delivery date.
- Not Delivered: Actual delivery timestamp is missing.

**Delivery performance results**

| Performance | Orders |
|---|---:|
| Early | 88,649 |
| Late | 6,535 |
| On Time | 1,292 |
| Not Delivered | 2,965 |
| **Total** | **99,441** |

Payment records were grouped by `order_id` before joining them to orders because one order can contain multiple payment records.

**Final validation**

- Rows: 99,441
- Columns: 17
- Duplicate order IDs: 0
- Missing payment records: 1

The original missing timestamps and the order without a payment record were preserved.

**Output:** `gold_orders.parquet`

### 7.2 Gold Sales

**Purpose**

The `gold_sales` table provides order-level sales information by combining Gold Orders with aggregated order-item values.

**Transformations performed**

1. Loaded `order_items_silver`.
2. Grouped order items by `order_id`.
3. Calculated total sales, total freight, and total items for each order.
4. Joined the aggregated order-item data to `gold_orders` using a left join.
5. Created the order total and payment difference metrics.

**Business metrics created**

| Column | Description |
|---|---|
| `total_sales` | Sum of product prices in an order |
| `total_freight` | Sum of freight charges for an order |
| `total_items` | Number of item records in an order |
| `order_total` | Total sales plus total freight |
| `payment_difference` | Difference between recorded payment value and calculated order total |

The calculations used were:

`order_total = total_sales + total_freight`

`payment_difference = total_payment_value - order_total`

**Payment reconciliation analysis**

The calculated order total was compared with the recorded payment value.

| Finding | Count |
|---|---:|
| Orders with matching amounts (within 0.01 BRL) | 98,089 |
| Orders where payment exceeded order total | 264 |
| Orders where payment was lower than order total | 39 |
| Orders with missing comparison values | 776 |

**Additional observations**

- 303 orders had payment differences greater than 0.01 BRL in absolute value.
- Average signed payment difference: 9.48 BRL.
- Average absolute payment difference: 10.79 BRL.
- Largest positive difference: 182.81 BRL.
- Largest negative difference: -51.62 BRL.

One order with a difference of 182.81 BRL was investigated. It contained one product, one payment record, and had a delivered status. The reason for the discrepancy could not be established from the available datasets.

The 776 missing comparisons consist of:

- 775 orders without corresponding order-item records.
- One order without a corresponding payment record.

**Data quality decision**

All original sales and payment values were preserved. No automatic corrections were applied because the underlying reasons for the discrepancies could not be established.

**Final validation**

- Rows: 99,441
- Columns: 22
- Duplicate order IDs: 0
- Missing sales values: 775
- Missing payment comparisons: 776

**Output:** `gold_sales.parquet`

### 7.3 Gold Products

**Purpose**

The `gold_products` table provides product-level information along with sales performance metrics.

**Transformations performed**

1. Loaded `products_silver` and `category_translation_silver`.
2. Joined the category translation dataset to products using `product_category_name`.
3. Aggregated order-item records by `product_id`.
4. Calculated product sales, freight, order count, and item count.
5. Joined the aggregated sales metrics to product details using a left join.

**Business metrics created**

| Column | Description |
|---|---|
| `total_sales` | Total product sales value |
| `total_freight` | Total freight value associated with the product |
| `total_orders` | Number of distinct orders containing the product |
| `total_items` | Total number of order-item records for the product |

**Category translation findings**

During the join, two product categories were found in the Products dataset but were not available in the translation dataset:

- `portateis_cozinha_e_preparadores_de_alimentos`: 10 products
- `pc_gamer`: 3 products

This affected 13 products.

The English category column contains 623 missing values:

- 610 products with missing original category information.
- 13 products belonging to categories without an English translation.

**Data quality decision**

- Preserved all 32,951 product records.
- Retained missing product attributes as null.
- Preserved missing English translations rather than assigning incorrect categories.
- Did not introduce artificial sales or product information.

**Final validation**

- Rows: 32,951
- Columns: 14
- Duplicate product IDs: 0
- All product IDs have corresponding aggregated sales records.

**Output:** `gold_products.parquet`

### 7.4 Gold Customers

**Purpose**

The `gold_customers` table provides customer-level metrics to support analysis of purchasing behaviour and customer activity.

**Important modelling decision**

The Customers dataset contains two different identifiers:

- `customer_id`: Identifies an order-specific customer record.
- `customer_unique_id`: Identifies the actual customer across multiple records.

Since a customer can have multiple `customer_id` values, `customer_unique_id` was used as the primary key for this Gold table.

**Transformations performed**

1. Joined `orders_silver` with `customers_silver` using `customer_id`.
2. Grouped the resulting data by `customer_unique_id` to calculate the number of orders.
3. Joined order items to the customer information using `order_id`.
4. Aggregated product spending, freight, and item counts for each unique customer.
5. Joined the order metrics with the spending metrics.
6. Added customer location information.
7. Filled missing spending, freight, and item-count metrics with zero for customers without matching order-item records.

**Business metrics created**

| Column | Description |
|---|---|
| `total_orders` | Number of distinct orders placed by the customer |
| `total_spending` | Sum of product prices across the customer's order items |
| `total_freight` | Total freight value across the customer's order items |
| `total_items_purchased` | Total number of order-item records associated with the customer |

Customer location columns were also retained:

- `customer_zip_code_prefix`
- `customer_city`
- `customer_state`

**Customer aggregation findings**

- Total customer records: 99,441
- Unique customers: 96,096
- Customers with matching order-item records: 95,420
- Customers without matching order-item records: 676

The missing spending metrics for these 676 customers were filled with zero because no corresponding order-item sales records were available.

This does not necessarily mean that no payment was made. It only indicates that no matching order-item sales were recorded for those customers.

**Final validation**

- Rows: 96,096
- Columns: 8
- Duplicate customer IDs: 0
- Missing values: 0

**Output:** `gold_customers.parquet`

### 7.5 Gold Sellers

**Purpose**

The `gold_sellers` table provides seller-level sales and order performance metrics.

**Transformations performed**

1. Loaded `sellers_silver` and `order_items_silver`.
2. Grouped order-item records by `seller_id`.
3. Calculated total sales, total freight, distinct orders, and items sold.
4. Joined the aggregated seller metrics to seller details using `seller_id`.

**Business metrics created**

| Column | Description |
|---|---|
| `total_sales` | Total product sales value generated by the seller |
| `total_freight` | Total freight value associated with the seller's items |
| `total_orders` | Number of distinct orders containing items from the seller |
| `total_items_sold` | Total number of order-item records associated with the seller |

**Observations**

- All 3,095 sellers in the Sellers dataset were found in the Order Items dataset.
- No seller IDs were missing during the join.
- `total_items_sold` can be greater than `total_orders` because one order may contain multiple items from the same seller.

**Final validation**

- Rows: 3,095
- Columns: 8
- Duplicate seller IDs: 0
- Missing values: 0

**Output:** `gold_sellers.parquet`

---

# Part 5: Gold Layer Final Validation

## 8. Final Validation Results

After creating all five Gold tables, additional checks were performed to verify their structure, data quality, and consistency.

### 8.1 Table Structure Validation

All five saved Gold Parquet files were loaded again to verify their shapes.

| Gold Table | Rows | Columns |
|---|---:|---:|
| `gold_orders` | 99,441 | 17 |
| `gold_sales` | 99,441 | 22 |
| `gold_products` | 32,951 | 14 |
| `gold_customers` | 96,096 | 8 |
| `gold_sellers` | 3,095 | 8 |

### 8.2 Primary-Key Validation

Duplicate checks were performed on the primary key of each Gold table.

| Gold Table | Primary Key | Duplicate Records |
|---|---|---:|
| `gold_orders` | `order_id` | 0 |
| `gold_sales` | `order_id` | 0 |
| `gold_products` | `product_id` | 0 |
| `gold_customers` | `customer_unique_id` | 0 |
| `gold_sellers` | `seller_id` | 0 |

All five tables passed the uniqueness checks.

### 8.3 Missing-Value Validation

Missing values were checked across all Gold tables.

The remaining missing values were consistent with the earlier data quality investigations:

- Orders retain missing approval and delivery timestamps.
- Orders retain missing delivery metrics where actual delivery information is unavailable.
- One order has no corresponding payment record.
- Sales metrics remain missing for 775 orders without order-item records.
- Payment comparisons remain missing for 776 orders.
- Product descriptive and physical attributes retain their original missing values.
- Some product categories have no available English translation.
- Customers and Sellers contain no missing values.

No missing values were filled or removed without a clear reason.

### 8.4 Data Type Validation

The data types of the Gold tables were checked after saving and reading the Parquet files.

The following corrections were made:

- `payment_count` was converted to Pandas nullable integer type (`Int64`) in `gold_orders` and `gold_sales`.
- `total_items` was converted to nullable integer type (`Int64`) in `gold_sales`.
- Product descriptive and physical attribute columns were converted to nullable integer type (`Int64`) in `gold_products`.

These columns represent counts or whole-number measurements. Nullable integers were used to preserve missing values without converting the columns back to floating-point numbers.

The corrected data types were verified again after reading the saved Parquet files.

### 8.5 Numeric Validation

Negative values were checked in the following business metrics:

- Total sales
- Total freight
- Total orders
- Total items
- Total spending
- Total items purchased
- Total items sold

No negative values were found in the checked metrics.

### 8.6 Final Validation Summary

| Validation | Result |
|---|---|
| All five Gold tables saved and loaded successfully | Passed |
| Expected table shapes | Passed |
| Primary-key uniqueness | Passed |
| Missing values investigated | Passed |
| Data types checked and corrected | Passed |
| Corrected data types verified after Parquet read-back | Passed |
| No negative business metrics found | Passed |

---

## 9. Overall Assessment

The exploration and transformation stages identified several characteristics of the Olist dataset that needed to be considered during data engineering:

1. Missing approval and delivery timestamps in the Orders dataset.
2. Multiple item records associated with a single order.
3. Multiple payment records associated with a single order.
4. Repeated review IDs linked to different orders.
5. Multiple geographical coordinates associated with the same postal-code prefix.
6. Products with incomplete descriptive and physical attributes.
7. One delivered order without a corresponding payment record.
8. Orders without corresponding order-item records.
9. Differences between recorded payment values and calculated order totals.

These findings were investigated, and appropriate cleaning and modelling decisions were made without unnecessarily removing valid records or introducing artificial data.

The Bronze and Silver Layers preserve the source information while improving its structure and consistency. The Gold Layer builds on this cleaned data to create five business-ready tables that support order, sales, product, customer, and seller analysis.

The resulting dataset is now structured for further analytical work, including SQL-based analysis, data modelling, and future dashboard development.

---

**End of Data Quality Assessment**