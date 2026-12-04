USE Sales_pipeline;

-- SQL 2: net sales by branch and month, with growth versus the same month last year
WITH monthly AS (
  SELECT branch,
         DATE_FORMAT(order_date, '%Y-%m-01') AS month_start,
         SUM(qty_cases * unit_price * (1 - discount)) AS net_sales
  FROM sales
  GROUP BY branch, month_start
)
SELECT c.branch,
       c.month_start,
       ROUND(c.net_sales)  AS net_sales,
       ROUND(p.net_sales)  AS net_sales_same_month_ly,
       ROUND(100 * (c.net_sales - p.net_sales) / NULLIF(p.net_sales, 0), 1) AS yoy_growth_pct
FROM monthly c
LEFT JOIN monthly p
       ON p.branch = c.branch
      AND p.month_start = DATE_SUB(c.month_start, INTERVAL 1 YEAR)
ORDER BY c.branch, c.month_start;
