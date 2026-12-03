# Data Dictionary

Every dataset in the project, with its source, grain (what one row means) and columns.

## Inputs

### Branch sales files (three formats)

| File | Branch | Format | Date format |
| :--- | :--- | :--- | :--- |
| `raw_sales_lagos.csv` | Lagos | CSV, 15,698 rows | `dd/mm/yyyy` |
| `raw_sales_abuja.csv` | Abuja | CSV, 11,329 rows | `mm-dd-yyyy` |
| `raw_sales_ibadan.xlsx` | Ibadan | Excel, 9,437 rows | ISO `yyyy-mm-dd` |

**Grain:** one row per order line. Lagos and Ibadan use the column names in the table below. Abuja uses `Order No`, `Date`, `Cust ID`, `SKU`, `Item`, `Cases`, `Price (NGN)` and `Disc`, which the pipeline renames.

### `products.csv` (12 rows, one per product)

| Column | Description |
| :--- | :--- |
| `product_code` | Product key, `P001` to `P012` |
| `product_name` | Product name |
| `category` | Product category |
| `units_per_case` | Units in one case |
| `list_price_per_case_ngn` | List price per case, in naira |
| `unit_cost_per_case_ngn` | Cost per case, in naira |

### `customers.csv` (210 rows, one per customer)

| Column | Description |
| :--- | :--- |
| `customer_id` | Customer key, such as `C0007` |
| `customer_name` | Customer name |
| `customer_type` | Type of customer |
| `branch` | Branch the customer belongs to |
| `area` | Area |

### `stock_on_hand.csv` (36 rows, one per branch and product)

| Column | Description | Notes |
| :--- | :--- | :--- |
| `branch` | Branch | Lagos, Abuja or Ibadan |
| `product_code` | Product | |
| `cases_on_hand_2026_06_30` | Cases in stock on 30 June 2026 | Loaded as `cases_on_hand` |
| `supplier_lead_time_days` | Days from order to delivery | |

## Outputs

### `clean_sales.csv` and the MySQL table `sales` (36,339 rows)

**Grain:** one row per order line, after cleaning. The key is `order_id` plus `product_code`.

| Column | Type | Description | Notes |
| :--- | :--- | :--- | :--- |
| `order_id` | VARCHAR(15) | Order number | Example `ORD100001` |
| `order_date` | DATE | Order date | 2025-01-01 to 2026-06-30 |
| `customer_id` | VARCHAR(10) | Customer | No blanks after cleaning |
| `product_code` | VARCHAR(10) | Product | Checked against the product master |
| `product_name` | text | Product name | Taken from the product master by code |
| `qty_cases` | number | Cases sold | Negative for returns (34 rows kept) |
| `unit_price` | DECIMAL(12,2) | Price per case in naira | Text such as `₦3,600` converted to a number |
| `discount` | DECIMAL(5,4) | Discount as a fraction | `5%` becomes `0.05` |
| `branch` | VARCHAR(20) | Branch the file came from | Lagos, Abuja or Ibadan |

### `exceptions.csv` (125 rows)

Same columns as `clean_sales.csv`, plus:

| Column | Description |
| :--- | :--- |
| `reason` | Why the row was excluded: `exact duplicate row` (60), `missing quantity` (40) or `missing customer ID` (25) |

### `run_log.txt`

Rows in and out at each step for each branch, the result of the three checks, the split into clean and excluded rows, and a final reconciliation line (`in = clean + excluded`).

### `forecast_backtest.csv` (108 rows)

| Column | Description |
| :--- | :--- |
| `branch`, `product_code` | The series being forecast |
| `month` | Test month: April, May or June 2026 |
| `forecast` | Cases predicted by the 3-month moving average |
| `actual` | Cases that actually sold, net of returns |
| `abs_error` | Absolute difference between forecast and actual |

### `q3_2026_moving_average_forecast.csv` (108 rows)

| Column | Description |
| :--- | :--- |
| `branch`, `product_code` | The series being forecast (36 series) |
| `month` | July, August or September 2026 |
| `forecast_cases` | Forecast cases for that month |

### Reorder model (`reports/p2_reorder_model.xlsx`, sheet `Model`)

**Grain:** one row per branch and product (36 rows).

| Column | Description | Formula |
| :--- | :--- | :--- |
| Forecast Jul-Sep (cases) | Total forecast for the quarter | `SUMIFS` over the forecast sheet |
| On hand | Cases in stock on 30 June 2026 | From the stock sheet |
| Lead time (days) | Supplier lead time | From the stock sheet |
| Daily demand | Cases per day | Forecast divided by 92 days |
| Safety stock | Buffer stock | Daily demand × safety days (input cell, 7) |
| Reorder point | Stock level that triggers an order | Daily demand × lead time + safety stock |
| Days of cover | Days the current stock will last | On hand divided by daily demand |

Rows where on hand is below the reorder point are marked red, and the sheet `Reorder List` lists them (23 rows at 7 safety days).
