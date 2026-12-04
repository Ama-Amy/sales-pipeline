USE Sales_pipeline;

-- SQL 3: rank products by gross margin within each branch
SELECT branch, product_code, product_name, net_sales, gross_margin,
       RANK() OVER (PARTITION BY branch ORDER BY gross_margin DESC) AS margin_rank
FROM (
  SELECT s.branch, s.product_code, p.product_name,
         ROUND(SUM(s.qty_cases * s.unit_price * (1 - s.discount))) AS net_sales,
         ROUND(SUM(s.qty_cases * s.unit_price * (1 - s.discount))
             - SUM(s.qty_cases * p.unit_cost_per_case_ngn)) AS gross_margin
  FROM sales s
  JOIN products p ON p.product_code = s.product_code
  GROUP BY s.branch, s.product_code, p.product_name
) t
ORDER BY branch, margin_rank;
