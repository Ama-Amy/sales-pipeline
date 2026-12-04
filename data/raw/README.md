# Raw Data

| File | What it is |
|---|---|
| `raw_sales_lagos.csv` | Lagos sales lines (15,698 rows) |
| `raw_sales_abuja.csv` | Abuja sales lines (11,329 rows) |
| `raw_sales_ibadan.xlsx` | Ibadan sales lines (9,437 rows) |
| `products.csv` | Product master: names, list price and unit cost per case (12 products) |
| `customers.csv` | Customer master (210 customers) |
| `stock_on_hand.csv` | Cases on hand at 30 June 2026 and supplier lead time, per branch and product (36 rows) |

To run the pipeline, place these six files in this folder, then run `python scripts/pipeline.py` from the repository folder. Column details are in `docs/data_dictionary.md`.
