# Processed Data

Written by `scripts/pipeline.py` and `scripts/forecast.py`.

| File | What it is |
|---|---|
| `clean_sales.csv` | 36,339 clean order lines from the three branches |
| `exceptions.csv` | 125 excluded rows, each with a reason |
| `run_log.txt` | Rows in and out per step, with a reconciliation line |
| `q3_2026_moving_average_forecast.csv` | Jul-Sep 2026 forecast: 36 branch-product series × 3 months |
| `forecast_backtest.csv` | Forecast against actual for Apr-Jun 2026 |
