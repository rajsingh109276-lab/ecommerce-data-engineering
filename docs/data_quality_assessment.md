# Data Quality Assessment

This document records the observations, data quality issues, and decisions identified during the exploration of the Olist Brazilian E-commerce dataset.

## 1. Customers Dataset

**Total records:** 99,441

| Check | Finding |
|---|---:|
| Missing values | 0 |
| Duplicate customer IDs | 0 |
| Unique customer IDs | 99,441 |
| Unique customer_unique_id | 96,096 |

### Observations
- `customer_id` is unique for every record.
- `customer_unique_id` has fewer unique values, indicating that the same customer can be associated with multiple customer records.
- No missing values were found.

### Decision
No immediate data quality issue identified. Investigate customer relationships during data modelling.

## 2. Orders Dataset

**Total records:** 99,441

### Missing Values

| Column | Missing records |
|---|---:|
| order_approved_at | 160 |
| order_delivered_carrier_date | 1,783 |
| order_delivered_customer_date | 2,965 |

### Other Checks

| Check | Finding |
|---|---:|
| Duplicate order IDs | 0 |
| Unique order IDs | 99,441 |
| Unique customer IDs | 99,441 |

### Order Status Distribution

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

### Observations
- All order IDs are unique.
- Some delivery-related timestamps are missing.
- Missing timestamps may be related to the order status.

### Decision
Do not fill or remove missing timestamps blindly. Investigate them using order status during transformation.

## 3. Order Items Dataset

**Total records:** 112,650

| Check | Finding |
|---|---:|
| Missing values | 0 |
| Unique order IDs | 98,666 |
| Repeated order IDs | Present |

### Observations
- An order can contain multiple items.
- Therefore, repeated `order_id` values are expected.
- The dataset contains 112,650 item records across 98,666 orders.

### Decision
Do not remove repeated order IDs. They represent multiple items belonging to the same order.

## 4. Products Dataset

**Total records:** 32,951

| Column | Missing records |
|---|---:|
| product_category_name | 610 |
| product_name_lenght | 610 |
| product_description_lenght | 610 |
| product_photos_qty | 610 |
| product_weight_g | 2 |
| product_length_cm | 2 |
| product_height_cm | 2 |
| product_width_cm | 2 |

### Other Checks
- `product_id` has no duplicate values.

### Observations
- Some products have missing category and descriptive information.
- Two records have missing weight and dimension information.

### Decision
Investigate missing product attributes before deciding whether to fill, retain, or exclude affected records.

## 5. Payments Dataset

**Total records:** 103,886

| Check | Finding |
|---|---:|
| Missing values | 0 |
| Unique order IDs | 99,440 |

### Payment Type Distribution

| Payment type | Count |
|---|---:|
| credit_card | 76,795 |
| boleto | 19,784 |
| voucher | 5,775 |
| debit_card | 1,529 |
| not_defined | 3 |

### Observations
- An order can have multiple payment records.
- One order ID from the Orders dataset has no corresponding payment record.
- The payment type `not_defined` appears in 3 records.

### Decision
Preserve multiple payment records. Investigate the order without a payment record and the `not_defined` values during transformation.

## 6. Sellers Dataset

**Total records:** 3,095

| Check | Finding |
|---|---:|
| Missing values | 0 |

### Observations
- Contains seller identification and location information.
- `seller_id` connects to the Order Items dataset.

### Decision
No immediate data quality issue identified.

## 7. Reviews Dataset

**Total records:** 99,224

### Data Quality Checks

| Check | Finding |
|---|---:|
| Unique review IDs | 98,410 |
| Repeated review IDs | 789 |
| Exact duplicate rows | 0 |
| Repeated IDs linked to multiple orders | Yes |
| Review details consistent | Yes |
| Missing review comments | Present |

### Review Score Distribution

| Score | Count |
|---|---:|
| 1 | 11,424 |
| 2 | 3,151 |
| 3 | 8,179 |
| 4 | 19,142 |
| 5 | 57,328 |

### Missing Comment Information

- Missing review titles: 87,656
- Missing review messages: 58,247

### Observations
- 764 review IDs appear against 2 orders each.
- 25 review IDs appear against 3 orders each.
- Review scores, titles and messages are identical across rows sharing the same review ID.
- No completely identical rows were found.
- Customers can submit ratings without writing comments, so missing comments are not necessarily invalid.

### Decision
Preserve the records for now. Do not remove repeated review IDs blindly. Reassess their handling during the Silver-layer transformation stage.

## 8. Geolocation Dataset

**Total records:** 1,000,163

### Data Quality Checks

| Check | Finding |
|---|---:|
| Missing values | 0 |
| Repeated postal-code prefixes | 981,148 |
| Exact duplicate rows | 261,831 |
| Records after removing exact duplicates | 738,332 |
| Unique postal-code prefixes | 19,015 |

### Investigation

- Multiple records share the same postal-code prefix.
- A single postal-code prefix can contain multiple latitude-longitude combinations.
- For prefix `24220`, we found 411 unique coordinate combinations.
- Exact duplicate rows exist across all five columns.

### Observations

Repeated postal-code prefixes are not necessarily duplicate records because they can represent different geographical coordinate points.

However, completely identical rows are redundant.

### Decision

Consider removing exact duplicate rows using `drop_duplicates()` during the Silver-layer transformation.

Do not remove records based only on `geolocation_zip_code_prefix`, as this would discard potentially useful geographical information.

## 9. Category Translation Dataset

**Total records:** 71

### Data Quality Checks

| Check | Finding |
|---|---:|
| Missing values | 0 |
| Exact duplicate rows | 0 |
| Unique Portuguese categories | 71 |
| Unique English categories | 71 |

### Observations

- Contains Portuguese product category names and their corresponding English translations.
- Both columns contain 71 unique values.
- No missing values or exact duplicate rows were found.

### Decision

Use this dataset as a lookup table to translate Portuguese product categories into English during the Silver-layer transformation.

---

## 10. Important Data Relationship Observations

The following relationships were identified during exploration:

- Customers --> Orders: `customer_id`
- Orders --> Order Items: `order_id`
- Orders --> Payments: `order_id`
- Orders --> Reviews: `order_id`
- Order Items --> Products: `product_id`
- Order Items --> Sellers: `seller_id`
- Products --> Category Translation: `product_category_name`

Geolocation can be connected using postal-code prefixes, but multiple coordinate records may exist for one prefix.

## 11. Overall Assessment

The datasets contain several characteristics that need attention during transformation:

1. Missing values in Orders and Products.
2. Multiple item records per order.
3. Multiple payment records per order.
4. Repeated review IDs associated with multiple orders.
5. Multiple geographical coordinates for postal-code prefixes.
6. One delivered order without a corresponding payment record.
7. Orders without corresponding item records.

These findings will guide the cleaning, validation, and transformation processes in the Bronze, Silver, and Gold layers of the project.



### Orders - Silver Layer Data Quality Findings

**Issue: Missing timestamps in delivered orders**

Investigation identified 23 delivered orders with at least one missing timestamp.

| Column | Missing values |
|---|---:|
| order_approved_at | 14 |
| order_delivered_carrier_date | 2 |
| order_delivered_customer_date | 8 |

**Analysis:**
These missing timestamps are unusual because the affected orders have a `delivered` status. Some records contain subsequent delivery events despite missing earlier timestamps.

**Decision for Silver Layer:**
- Preserve all affected orders.
- Do not fill missing timestamps with estimated or artificial values.
- Do not delete these records.
- Retain null values and document them as data-quality anomalies.

**Status:** Investigated - cleaning decision established.



### Products - Silver Layer Data Quality Findings

**1. Missing category and descriptive attributes**

Investigation identified 610 products with missing values in all four columns:
- `product_category_name`
- `product_name_lenght`
- `product_description_lenght`
- `product_photos_qty`

Most of these products still have physical measurements available.

**2. Missing physical attributes**

Two products were found with missing values in:
- `product_weight_g`
- `product_length_cm`
- `product_height_cm`
- `product_width_cm`

Further investigation revealed:
- One product has its category and descriptive attributes available.
- One product has only its `product_id` populated, with all other attributes missing.

**3. Relationship investigation**

Both products appear in the Order Items dataset:

| Product | Order-item records |
|---|---:|
| `09ff539a621711667c43eba6a3bd8466` | 1 |
| `5eb564652db742ff8f28759cd8d2652a` | 17 |

**Decision for Silver Layer:**
- Preserve all 32,951 product records.
- Retain missing descriptive attributes as null.
- Retain available physical measurements.
- Do not invent missing weights or dimensions.
- Preserve both products because they are referenced by order-item records.

**Status:** Investigated - cleaning decision established.



### Reviews - Silver Layer Data Quality Findings

**1. Missing review comments**

Investigation identified 56,518 reviews where both `review_comment_title` and `review_comment_message` are missing.

All these records still contain valid review scores.

**Decision:**
- Preserve all review records.
- Retain missing comments as null.
- Do not treat missing comments as invalid reviews.

**2. Repeated review IDs**

Investigation identified:
- 789 review IDs appearing more than once.
- 764 IDs associated with 2 different orders.
- 25 IDs associated with 3 different orders.

Further investigation revealed that repeated IDs have identical review scores and comment details, but are associated with different orders.

Additionally, there are zero completely duplicated rows across all columns.

**Decision:**
- Preserve all 99,224 review records.
- Do not remove repeated review IDs.
- Preserve all order-review relationships.
- Document repeated IDs as a data-quality anomaly.

**Status:** Investigated - cleaning decision established.



### Geolocation - Silver Layer Data Quality Findings

**1. Exact duplicate records**

Investigation identified 261,831 exact duplicate rows across all five columns.

- Original records: 1,000,163
- Records after removing exact duplicates: 738,332

**2. Repeated postal-code prefixes**

The dataset contains 19,015 unique postal-code prefixes.

Repeated prefixes are expected because a postal-code area can contain multiple geographical coordinates.

For example, prefix `24220` has:
- 410 unique latitude values
- 411 unique longitude values
- 2 unique city values
- 1 unique state value

**Decision for Silver Layer:**
- Remove exact duplicate rows.
- Preserve different coordinates associated with the same postal-code prefix.
- Do not deduplicate using postal-code prefix alone.

**Status:** Investigated - cleaning decision established.



### Silver Layer Processing

- Created `order_items_silver` as a copy of the Bronze dataset.
- Checked the composite key (`order_id`, `order_item_id`): no duplicate combinations found.
- Confirmed that all columns have zero missing values.
- Converted `shipping_limit_date` from string to datetime.
- `price` and `freight_value` were already in float format.
- Preserved repeated `order_id` values because one order can contain multiple items.

**Final validation:**
- Rows: 112,650
- Columns: 7
- Duplicate composite keys: 0
- Missing values: 0

**Output:** `order_items_silver.parquet`



### Silver Layer Processing

- Created `payments_silver` as a copy of the Bronze dataset.
- Found 4,446 repeated `order_id` entries. Preserved them because one order can have multiple payment records.
- Confirmed that all five columns have zero missing values.
- Verified the payment type distribution:
  - Credit card: 76,795
  - Boleto: 19,784
  - Voucher: 5,775
  - Debit card: 1,529
  - Not defined: 3
- Confirmed that all data types were appropriate. No conversion was required.
- Preserved the anomaly of one delivered order without a corresponding payment record.

**Final validation:**
- Rows: 103,886
- Columns: 5
- Missing values: 0
- Repeated order IDs: preserved

**Output:** `payments_silver.parquet`



