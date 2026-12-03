# References

## Methods

- WAPE (weighted absolute percentage error): total absolute forecast error divided by total actual demand. Lower is better, and it handles small series better than percentage error per row.
- Bias: total forecast divided by total actual, minus 1. A negative bias means the forecast is too low.
- Reorder point: daily demand × supplier lead time + safety stock.
- pandas `read_csv`, `read_excel` and `groupby`: https://pandas.pydata.org/docs/
- SQLAlchemy engines: https://docs.sqlalchemy.org/en/20/core/engines.html
- MySQL window functions (`RANK()`): https://dev.mysql.com/doc/refman/8.0/en/window-functions.html

## Project materials

- `p2_memo.pdf`: the one-page memo given to the executives.
