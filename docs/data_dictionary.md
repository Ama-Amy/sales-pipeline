# Data Dictionary

Every dataset in the project, with its source, grain (what one row means) and columns.

## Raw sales files (one per branch)

| File | Branch | Rows | Date format | Notes |
| :--- | :--- | :--- | :--- | :--- |
| `raw_sales_lagos.csv` | Lagos | 15,698 | `dd/mm/yyyy` | Prices written like `₦3,600`; 60 exact duplicate rows |
| `raw_sales_abuja.csv` | Abuja | 11,329 | `mm-dd-yyyy` | Different column names; discounts written like `5%`; 25 rows with no customer ID; negative quantities are returns |
| `raw_sales_ibadan.xlsx` | Ibadan | 9,437 | `yyyy-mm-dd` | Product names with inconsistent case and spacing; 40 rows with no quantity |

Abuja's columns map to the standard names as: `Order No` → `order_id`, `Date` → `order_date`, `Cust ID` → `customer_id`, `SKU` → `product_code`, `Item` → `product_name`, `Cases` → `qty_cases`, `Price (NGN)` → `unit_price`, `Disc` → `discount`.

## `clean_sales.csv` (pipeline output)

**Grain:** one row per order line (36,339 rows). **Built by:** `scripts/pipeline.py`.

| Column | Type | Description | Notes |
| :--- | :--- | :--- | :--- |
| `order_id` | text | Order number | Unique with `product_code` |
| `order_date` | date | Date of the order | 2025-01-01 to 2026-06-30 |
| `customer_id` | text | Customer | No blanks in the clean file |
| `product_code` | text | Product | 12 products (P001 to P012) |
| `product_name` | text | Product name, taken from the product master | |
| `qty_cases` | number | Cases sold | Negative means a return (34 rows) |
| `unit_price` | number | Price per case in naira, as a number | Rose about 8% from October 2025 |
| `discount` | number | Discount as a fraction | `0.05` means 5% |
| `branch` | text | Lagos, Abuja or Ibadan | Added from the source file |

## `exceptions.csv` (pipeline output)

**Grain:** one row per excluded line (125 rows). The same columns as `clean_sales.csv`, plus:

| Column | Description |
| :--- | :--- |
| `reason` | `exact duplicate row` (60), `missing quantity` (40) or `missing customer ID` (25) |

## Master files

**`products.csv`** (12 rows): `product_code`, `product_name`, `category`, `units_per_case`, `list_price_per_case_ngn`, `unit_cost_per_case_ngn`.

**`customers.csv`** (210 rows): `customer_id`, `customer_name`, `customer_type`, `branch`, `area`.

**`stock_on_hand.csv`** (36 rows, one per branch and product): `branch`, `product_code`, `cases_on_hand_2026_06_30` (stock at 30 June 2026), `supplier_lead_time_days`.

## MySQL tables (database `Sales_pipeline`)

| Table | Key | Rows | Notes |
| :--- | :--- | :--- | :--- |
| `products` | `product_code` | 12 | Parent table |
| `customers` | `customer_id` | 210 | Parent table |
| `sales` | `(order_id, product_code)` | 36,339 | Foreign keys to `products` and `customers`; `branch` added as a column |
| `stock` | `(branch, product_code)` | 36 | Foreign key to `products`; the stock column is named `cases_on_hand` |

## Forecast files

**`q3_2026_moving_average_forecast.csv`** (108 rows: 36 series × 3 months)

| Column | Description |
| :--- | :--- |
| `branch`, `product_code` | The series |
| `month` | First day of the forecast month (July, August or September 2026) |
| `forecast_cases` | Forecast cases, rounded to one decimal |

**`forecast_backtest.csv`** (108 rows): the test on April to June 2026, with `branch`, `product_code`, `month`, `forecast`, `actual` and `abs_error`.

## Excel reorder model (`Model` sheet)

**Grain:** one row per branch and product (36 rows). Two input cells: `SafetyDays` (7) and `ForecastDays` (92).

| Column | Formula or source |
| :--- | :--- |
| Forecast Jul-Sep (cases) | Sum of the forecast for the pair |
| On hand, Lead time (days) | From `stock_on_hand.csv` |
| Daily demand | Forecast ÷ `ForecastDays` |
| Safety stock | Daily demand × `SafetyDays` |
| Reorder point | Daily demand × lead time + safety stock |
| Days of cover | On hand ÷ daily demand |

## `run_log.txt`

The pipeline's log: rows read and kept per branch, the checks passed, the clean and exception counts with the reason for each, returns kept, and the MySQL row counts. It ends with a line that reconciles rows in with rows kept and excluded.
