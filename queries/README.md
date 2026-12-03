# Queries

Run order (MySQL Workbench):

1. `transformations/01_create_tables.sql` creates the database and the four tables with their keys. Running `scripts/pipeline.py` with `DB_PASSWORD` set does the same and also loads the data, so use this file only to see or recreate the table definitions.
2. `final/01_net_sales_by_branch_month_yoy.sql` gives net sales by branch and month, with growth against the same month last year.
3. `final/02_gross_margin_rank_by_branch.sql` ranks products by gross margin inside each branch with `RANK() OVER (PARTITION BY branch ...)`.
