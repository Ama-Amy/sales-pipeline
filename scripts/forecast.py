"""
forecast.py - 3-month moving average forecast per branch and product.

Run after pipeline.py, from the repository folder:   python scripts/forecast.py
Backtest: train on Jan 2025 - Mar 2026, predict Apr - Jun 2026 and compare with actuals.
Final:    train on all 18 months, predict Jul - Sep 2026.
"""
import numpy as np
import pandas as pd

clean = pd.read_csv("data/processed/clean_sales.csv", parse_dates=["order_date"])
clean["month"] = clean["order_date"].dt.to_period("M").dt.to_timestamp()

# One row per branch x product (36 rows), one column per month (18 columns)
monthly = (clean.groupby(["branch", "product_code", "month"])["qty_cases"].sum()
                .unstack("month", fill_value=0))


def ma3(history, steps=3):
    """3-month moving average, rolled forward one month at a time."""
    values = list(history)
    for _ in range(steps):
        values.append(np.mean(values[-3:]))
    return values[-steps:]


# ---------- Backtest: train on Jan 2025 to Mar 2026, predict Apr to Jun 2026 ----------
test_months = pd.to_datetime(["2026-04-01", "2026-05-01", "2026-06-01"])
train = monthly.loc[:, monthly.columns < test_months[0]]
actual = monthly[test_months]
pred = pd.DataFrame([ma3(r) for r in train.values],
                    index=monthly.index, columns=test_months)
pred.columns.name = "month"

bt = (pred.stack().rename("forecast").to_frame()
          .join(actual.stack().rename("actual")).reset_index())
bt["abs_error"] = (bt["forecast"] - bt["actual"]).abs()

wape = bt["abs_error"].sum() / bt["actual"].sum()
bias = (bt["forecast"].sum() - bt["actual"].sum()) / bt["actual"].sum()
print(f"Backtest Apr-Jun 2026: WAPE = {wape:.1%}, bias = {bias:+.1%}")
print((bt.groupby("branch")["abs_error"].sum() / bt.groupby("branch")["actual"].sum())
      .map("{:.1%}".format).rename("WAPE by branch"))

# ---------- Final forecast: all 18 months, predict Jul to Sep 2026 ----------
future = pd.date_range("2026-07-01", periods=3, freq="MS")
fc = pd.DataFrame([ma3(r) for r in monthly.values],
                  index=monthly.index, columns=future)
fc.columns.name = "month"
fc_long = fc.stack().rename("forecast_cases").round(1).reset_index()

bt_out = bt.copy()
bt_out[["forecast", "actual", "abs_error"]] = bt_out[["forecast", "actual", "abs_error"]].round(1)
bt_out.to_csv("data/processed/forecast_backtest.csv", index=False)
fc_long.to_csv("data/processed/q3_2026_moving_average_forecast.csv", index=False)
print("Forecast rows:", len(fc_long), "(expect 108 = 36 series x 3 months)")
print(fc_long.head())
