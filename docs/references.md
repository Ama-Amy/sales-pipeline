# References

## Methods

- Moving average forecasting: the forecast for a month is the average of the previous three months; for later months, each forecast is added to the history and reused.
- WAPE (weighted absolute percentage error): total absolute error divided by total actual cases. Lower is better.
- Bias: total forecast divided by total actual, minus 1. A negative value means the forecast is too low.
- Reorder point: daily demand × supplier lead time + safety stock.
- pandas documentation: https://pandas.pydata.org/docs/
- SQLAlchemy documentation: https://docs.sqlalchemy.org/
- MySQL window functions (`RANK()`): https://dev.mysql.com/doc/refman/8.0/en/window-functions.html

## Project materials

- `p2_memo.pdf`: the one-page memo given to the client.
- Project brief: the assignment brief listing the tasks and deliverables. Add it to this folder only if you are allowed to share it.
