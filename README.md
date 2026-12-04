# [Sales Data Pipeline and Demand Forecast]
> *A repeatable pipeline that turns three differently formatted branch sales files into one checked dataset, forecasts July to September 2026 demand, and shows which products to reorder.*

![Dashboard](visuals/dashboard.png)

---

## Table of Contents
1. [Project Overview](#1-project-overview)
2. [Objectives](#2-objectives)
3. [Project Scope & Tools](#3-project-scope--tools)
4. [Repository Structure](#4-repository-structure)
5. [Data Workflow](#5-data-workflow)
6. [Data Model & Schema](#6-data-model--schema)
7. [ERD - Entity Relationship Diagram](#7-erd--entity-relationship-diagram)
8. [Analysis & Metrics](#8-analysis--metrics)
9. [Key Insights](#9-key-insights)
10. [Recommendations](#10-recommendations)
11. [Assumptions & Limitations](#11-assumptions--limitations)
12. [Future Enhancements](#12-future-enhancements)
13. [Deliverables](#13-deliverables)
14. [Author](#14-author)

---

## 1. Project Overview

**Context:** A beverage business sells in cases through three branches (Lagos, Abuja and Ibadan). Each branch exports its sales in a different format, so there was no single trusted dataset, no forecast of coming demand, and no view of which products were about to run short.

**Problem Statement:** Combine and validate 18 months of branch sales, measure sales and margin, forecast July to September 2026 demand for every branch and product, and turn that forecast into a reorder list that planners can adjust.

**Approach:** A Python pipeline cleans, checks and combines the three files (and loads them into MySQL); SQL answers the sales and margin questions; a 3-month moving average forecasts demand and is first tested on April to June 2026, which is held back; an Excel model turns the forecast into reorder points; and a Power BI dashboard and a one-page memo present the results.

**Outcome:** 36,464 raw rows became 36,339 clean rows, with 125 excluded and logged. Net sales are ₦1.65bn. The forecast is 70,909 cases for July to September 2026, but the test shows it runs about 45% low because demand is seasonal. At 7 days of safety stock, 23 of 36 branch-product pairs are below their reorder point.

---

## 2. Objectives

- **Primary Objective:** Build a repeatable pipeline that turns three raw branch files into one validated dataset, stops with a clear message on bad data, and records every row it excludes.
- **Secondary Objective 1:** Load the data into MySQL and answer, in SQL, net sales by branch and month with year-on-year growth, and products ranked by gross margin within each branch.
- **Secondary Objective 2:** Forecast July to September 2026 demand per branch and product with a 3-month moving average, and measure its error on April to June 2026 held back.
- **Secondary Objective 3:** Turn the forecast into a reorder model with an adjustable safety stock, and report it in a one-page Power BI dashboard.

> 💡 *Every analysis decision in this project traces back to one of these objectives.*

---

## 3. Project Scope & Tools

### Scope

| Dimension | Details |
|-----------|---------|
| **In Scope** | Sales lines for Lagos, Abuja and Ibadan from January 2025 to June 2026; product, customer and stock files; net sales, margin, returns, forecast and reorder logic |
| **Out of Scope** | Price or promotion effects on demand; seasonal or machine-learning forecasts (the brief asks for a 3-month moving average); supplier costs beyond the unit cost in the product file |
| **Time Period** | 1 January 2025 to 30 June 2026 (stock snapshot at 30 June 2026) |
| **Granularity** | One row per order line; forecasts per branch, product and month |

### Tools & Technologies

| Category | Tool(s) Used |
|----------|-------------|
| Data Storage | CSV and Excel source files, MySQL |
| Data Processing | Python (pandas, NumPy, openpyxl), SQL |
| Analysis | SQLAlchemy, PyMySQL, 3-month moving average, Excel formulas |
| Visualization | Power BI, Matplotlib |
| Version Control | Git / GitHub |
| Documentation | Markdown |
| Other | Jupyter (VS Code) |

---

## 4. Repository Structure

```
sales-pipeline-demand-forecast/
│
├── data/
│   ├── raw/                  # The six input files (not stored here; see the note inside)
│   └── processed/            # Pipeline and forecast outputs
│
├── notebooks/                # p2_forecast.ipynb and p2_forecast.html
│
├── scripts/                  # pipeline.py, forecast.py, check_outputs.py
│
├── queries/
│   ├── transformations/      # Table definitions with keys
│   └── final/                # Net sales with growth; margin ranking
│
├── reports/                  # p2_reorder_model.xlsx, p2_report.pbix, p2_report.pdf
│
├── visuals/                  # Dashboard and screenshots used in this README
│
├── docs/                     # Memo, data dictionary, project notes, references
│
├── project_metadata.yml      # Machine-readable metadata
├── requirements.txt          # Python packages
└── README.md                 # You are here
```

---

## 5. Data Workflow

```
[Three branch files + product, customer, stock files]
      ↓
[Python pipeline: read, rename, parse, clean, deduplicate, combine]
      ↓
[Checks that stop the run → clean_sales.csv, exceptions.csv, run_log.txt]
      ↓
[MySQL: net sales, growth, margin ranking]   [Forecast: 3-month moving average + test]
      ↓
[Excel reorder model]  →  [Power BI dashboard + one-page memo]
```

1. **Source:** Sales files from Lagos (CSV), Abuja (CSV) and Ibadan (Excel), January 2025 to June 2026, plus product (12), customer (210) and stock (36 branch-product pairs) files.
2. **Ingestion:** Every file is read as text so nothing changes on load, then renamed to one set of column names.
3. **Cleaning:** The problems found and how each was handled are in the table below.
4. **Transformation:** Branch added to each row; product names taken from the product master; the three branches combined into one table; monthly demand built per branch and product; forecast and reorder fields added in the notebook and Excel.
5. **Analysis:** SQL for net sales, growth and margin; a 3-month moving average with an error test; reorder point logic in Excel.
6. **Output:** `clean_sales.csv`, `exceptions.csv`, `run_log.txt`, the forecast files, an Excel model, a Power BI report and a memo.

| Problem found | How it was handled |
|---|---|
| Three column layouts | Renamed to one set of names |
| Three date formats (`dd/mm/yyyy`, `mm-dd-yyyy`, ISO) | Each file parsed with its own format, because guessing mixes up day and month |
| Prices with `₦` signs and commas; discounts as `0.05` or `5%` | Converted to numbers and fractions |
| Inconsistent product names (Ibadan) | Names taken from the product master by code |
| 60 exact duplicate rows (Lagos) | Excluded, with a reason |
| 40 rows with no quantity (Ibadan), 25 with no customer ID (Abuja) | Excluded, with a reason |
| 35 negative quantities (Abuja) | Treated as returns and kept (34 in the clean file; one has no customer ID and is excluded) |
| Price rose about 8% from October 2025 | The price check uses 20%, so it does not stop on real prices |

Three checks **stop the run with a clear message**: an unknown product code, a date outside the period, and a price more than 20% from the product master. Each was tested by feeding it a bad value.

**Validation:** rows in (36,464) equal clean (36,339) plus excluded (125). The log below is the pipeline's own record:

![pipeline run log](visuals/pipeline_run_log.png)

---

## 6. Data Model & Schema

The full list of every file and column is in [`docs/data_dictionary.md`](docs/data_dictionary.md). The main ones are below.

### Dataset / Table: `clean_sales` (and MySQL table `sales`)

| Field Name | Data Type | Description | Example Value |
|------------|-----------|-------------|---------------|
| `order_id` | text | Order number | `ORD100001` |
| `order_date` | date | Date of the order | `2025-01-01` |
| `customer_id` | text | Customer | `C0007` |
| `product_code` | text | Product | `P003` |
| `qty_cases` | number | Cases sold; negative is a return | `3` |
| `unit_price` | number | Price per case in naira | `3600` |
| `discount` | number | Discount as a fraction | `0.05` |
| `branch` | text | Lagos, Abuja or Ibadan | `Lagos` |

- **Row count:** 36,339 rows
- **Date range:** 2025-01-01 to 2026-06-30
- **Key:** `(order_id, product_code)`; foreign keys to `products` and `customers`

### Dataset / Table: `products` and `stock`

| Field Name | Data Type | Description | Example Value |
|------------|-----------|-------------|---------------|
| `product_code` | text | Product key | `P001` |
| `unit_cost_per_case_ngn` | number | Cost per case in naira | (from the product file) |
| `cases_on_hand` | integer | Cases in stock at 30 June 2026 | `147` |
| `supplier_lead_time_days` | integer | Days for supply to arrive | `6` |

- **Row count:** 12 products; 36 stock rows (one per branch and product)

### Dataset / Table: `q3_2026_moving_average_forecast`

| Field Name | Data Type | Description | Example Value |
|------------|-----------|-------------|---------------|
| `branch`, `product_code` | text | The series | `Abuja`, `P001` |
| `month` | date | Forecast month | `2026-07-01` |
| `forecast_cases` | number | Forecast cases | `636.3` |

- **Row count:** 108 rows (36 series × 3 months)

---

## 7. ERD - Entity Relationship Diagram
### *(Primarily for SQL Projects - remove this section if not applicable)*

```mermaid
erDiagram
    PRODUCTS {
        string product_code PK
        string product_name
        string category
        int units_per_case
        decimal list_price_per_case_ngn
        decimal unit_cost_per_case_ngn
    }
    CUSTOMERS {
        string customer_id PK
        string customer_name
        string customer_type
        string branch
        string area
    }
    SALES {
        string order_id PK
        string product_code PK, FK
        string customer_id FK
        string branch
        date order_date
        int qty_cases
        decimal unit_price
        decimal discount
    }
    STOCK {
        string branch PK
        string product_code PK, FK
        int cases_on_hand
        int supplier_lead_time_days
    }
    PRODUCTS ||--o{ SALES : "sold in"
    CUSTOMERS ||--o{ SALES : "buys"
    PRODUCTS ||--o{ STOCK : "held as"
```

**Table Relationships Summary:**

| Relationship | Join Key | Type |
|-------------|----------|------|
| `sales` → `products` | `product_code` | Many-to-One |
| `sales` → `customers` | `customer_id` | Many-to-One |
| `stock` → `products` | `product_code` | Many-to-One |

---

## 8. Analysis & Metrics

### Analytical Approach

The sales questions are answered descriptively in SQL and Power BI. The forecast is a simple, transparent method (a 3-month moving average) with a held-back test, so its accuracy is measured, not assumed. The reorder model turns the forecast into a decision rule, with one adjustable input.

### Key Metrics Defined

| Metric | Plain-Language Definition | Why It Matters |
|--------|--------------------------|----------------|
| Net sales | Quantity × price × (1 − discount), net of returns | The main revenue figure |
| Gross margin % | (Net sales − cost of goods sold) ÷ net sales, where cost is quantity × unit cost | Shows profitability by product and branch |
| Sales growth | Change versus the same month last year | Shows whether sales are rising |
| WAPE | Total absolute forecast error ÷ total actual cases | Measures forecast accuracy on the test months |
| Bias | Total forecast ÷ total actual − 1 | Shows whether the forecast runs high or low |
| Daily demand | Jul-Sep forecast ÷ 92 days | Turns the forecast into a daily rate |
| Reorder point | Daily demand × lead time + safety stock | Stock level at which to reorder |
| Days of cover | Cases on hand ÷ daily demand | Shows how urgent a reorder is |

### Methods Used

- A 3-month moving average per branch and product (36 series), rolled forward one month at a time.
- A test: train on January 2025 to March 2026, predict April to June 2026, compare with actuals.
- SQL with a self-join for year-on-year growth and `RANK() OVER (PARTITION BY branch)` for the margin ranking.
- Excel formulas (`SUMIFS`) for the reorder model, with conditional formatting and a filtered reorder list.
- Power BI measures for net sales, cost, margin %, growth and returns.

---

## 9. Key Insights

**Insight 1: Sales are growing, and part of the growth is price.**
Net sales are ₦1.65bn: Lagos ₦731.8M, Ibadan ₦463.4M and Abuja ₦457.6M. Jan-Jun 2026 is 16.2% above Jan-Jun 2025 (₦611.2M against ₦526.0M). Every month of 2026 grew except Abuja in January (-2.9%), with Ibadan's June up 50.6%. Prices rose about 8% from October 2025, so some of the growth is price, not volume.

![Net sales and growth](visuals/sql_net_sales_yoy.png)

**Insight 2: A few products carry sales, and the margin leaders differ by branch.**
The top three products by net sales are Malt Drink 330ml Can (₦235.3M), Energy Drink 250ml Can (₦212.4M) and Malt Drink 600ml PET (₦209.0M). By gross margin, Malt Drink 330ml Can leads in Abuja and Ibadan, while Malt Drink 600ml PET leads in Lagos. Iced Tea 50cl is the weakest seller (₦52.2M).

![Margin ranking, top 3 per branch](visuals/sql_margin_rank.png)

**Insight 3: Demand is strongly seasonal.**
Demand climbs from March, peaks in April to June, falls through the second half of the year and is lowest in November, with a small rebound in December. All three branches follow the same pattern, and Lagos is the largest.

![Monthly demand by branch](visuals/demand_by_branch.png)

**Insight 4: The moving average forecast runs low in a rising season and is likely to run high later.**
On the test months, the forecast under-predicted by 44.9% (bias -44.9%), with the error between 36.4% (Abuja) and 49.6% (Lagos). A 3-month average of the quiet January to March months cannot see the April jump. The July to September forecast is 70,909 cases (Lagos 31,876, Ibadan 20,254, Abuja 18,779). It starts from the spring peak, and demand fell steadily through that quarter in 2025, so August and September are probably over-forecast.

![Test months: actual vs forecast](visuals/backtest.png)

![Actual demand and the Jul-Sep 2026 forecast](visuals/forecast.png)

**Insight 5: Most products need reordering now, and the result depends on one assumption.**
At 7 days of safety stock, 23 of 36 pairs are below their reorder point (Lagos 9, Ibadan 7, Abuja 7). On hand is 3,712 cases against combined reorder points of 8,433. The most urgent by days of cover are Abuja P006 (2.0 days), Ibadan P004 (2.5) and Abuja P003 (3.1). The count moves with the safety-stock input: 14 pairs at 0 days, 19 at 3, 23 at 7 and 29 at 14. Ibadan P008 is below its reorder point by only 2.5 cases.

![Reorder model](visuals/excel_reorder_model.png)


---

## 10. Recommendations

| Priority | Recommendation | Based On | Suggested Owner |
|----------|---------------|----------|-----------------|
| High | Reorder the 23 pairs below their reorder point, starting with Abuja P006, Ibadan P004 and Abuja P003 (2 to 3 days of cover) | Insight 5 | Inventory / supply planning |
| High | Check August and September quantities against last year's pattern before committing orders, because the moving average is likely over-forecasting them | Insights 3 and 4 | Planning / analytics |
| Medium | Set safety-stock days by product and branch instead of one 7-day value, since the reorder count changes from 14 to 29 across 0 to 14 days | Insight 5 | Inventory manager |
| Low | Fix data capture at the source: Lagos duplicates (60), Abuja missing customer IDs (25) and Ibadan missing quantities (40), and agree one date and price format | Data workflow (Section 5) | Branch data owners / IT |

---

## 11. Assumptions & Limitations

### Assumptions
- Net sales are quantity × price × (1 − discount), with returns reducing them.
- Cost of goods sold uses one unit cost per product from the product file, so margin rises from October 2025 when prices rose.
- Safety stock is 7 days of demand, an assumption set in one input cell.
- Jul-Sep has 92 days, and lead times are taken from the stock file.

### Limitations
- The forecast is a simple 3-month moving average that under-predicted the test months by 44.9% and is flat after the first forecast month.
- Eighteen months of data hold one seasonal cycle, so seasonality can be seen but not tested.
- 125 rows were excluded and cannot be recovered: duplicates, missing quantities and missing customer IDs.
- The stock file is a single snapshot at 30 June 2026, and the reorder list in Power BI is imported from Excel, so it does not update on its own.
- Forecasts are in cases, not in naira.

> *The goal here is pre-emptive Q&A. What would a thoughtful skeptic push back on? Document the answer here, before they ask.*

---

## 12. Future Enhancements

- [ ] Replace the moving average with a seasonal method (for example, same month last year) and compare its test error.
- [ ] Set safety stock by product and branch from demand variability.
- [ ] Automate a monthly run of the pipeline and forecast.
- [ ] Connect the dashboard's reorder list to the database so it updates without importing from Excel.

---

## 13. Deliverables

| Deliverable | Description | Location |
|-------------|-------------|----------|
| Pipeline | Cleans, checks and loads the three branch files; runs with one command | [`scripts/pipeline.py`](scripts/pipeline.py) |
| Forecast script | 3-month moving average and its test | [`scripts/forecast.py`](scripts/forecast.py) |
| Forecast notebook | The forecast, its error and charts | [`notebooks/p2_forecast.ipynb`](notebooks/p2_forecast.ipynb) |
| SQL queries | Table definitions and both queries | [`queries/`](queries/) |
| Reorder model | Input cell, reorder model and reorder list | [`reports/p2_reorder_model.xlsx`](reports/p2_reorder_model.xlsx) |
| Power BI report | One-page dashboard | [`reports/p2_report.pbix`](reports/p2_report.pbix) |
| Memo | One page with five answers and the reorder list summary | [`docs/p2_memo.pdf`](docs/p2_memo.pdf) |
| Data dictionary | Every file and column | [`docs/data_dictionary.md`](docs/data_dictionary.md) |
| Outputs | Forecast files and run results | [`data/processed/`](data/processed/) |

**To rerun:** put the six input files in `data/raw/`, then install `requirements.txt`. From the repository's main folder run `python scripts/pipeline.py`, then `python scripts/forecast.py`, then `python scripts/check_outputs.py`. To load MySQL as well, set the `DB_PASSWORD` environment variable first (PowerShell: `$env:DB_PASSWORD = "your_password"`). Expected: 36,339 clean rows, 125 exceptions, 34 returns kept.

---

## 14. Author

**Chiamaka Ijezie**

Data Analyst

- 🔗 [LinkedIn](https://www.linkedin.com/in/chiamaka-vanessa-ijezie-techieuj/)
- 💼 [GitHub](https://github.com/Ama-Amy)
- 📧 vanessaijezie@gmail.com

---

*Last updated: December 2026*


