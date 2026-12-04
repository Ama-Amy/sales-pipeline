# Queries

Run in MySQL Workbench against the `Sales_pipeline` database.

1. `transformations/01_create_tables.sql` creates the four tables with primary and foreign keys. Running `scripts/pipeline.py` with a MySQL password set also creates and loads them, so you only need this file if you load the data another way.
2. `final/01_net_sales_by_month_yoy.sql` returns net sales by branch and month, with growth versus the same month last year.
3. `final/02_margin_rank_by_branch.sql` ranks products by gross margin within each branch with `RANK() OVER (PARTITION BY branch)`.

Warning: the table-definition file contains `DROP TABLE` lines (commented out). Running them deletes the loaded data, which `scripts/pipeline.py` can reload.

