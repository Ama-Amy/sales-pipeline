# Project Notes

Decisions made, problems found and how each was handled.

## The task

Combine three differently formatted branch sales files into one trusted dataset, load it into MySQL, answer sales and margin questions in SQL, forecast July to September 2026 demand per branch and product with a 3-month moving average (tested on April to June 2026), turn the forecast into a reorder list in Excel, and report it all in Power BI and a one-page memo.

## Decisions

| Topic | Decision | Reason |
| :--- | :--- | :--- |
| Dates | Each file parsed with its own date format | Letting the software guess confuses day and month, for example `01/02/2025` |
| Prices and discounts | Text converted to numbers; `5%` becomes `0.05` | The three files used different formats |
| Product names | Taken from the product master by code | Ibadan names had spacing and case variants |
| Returns | 34 negative quantities kept in the clean data | They are real sales events; net sales are net of returns |
| Excluded rows | 125 rows go to `exceptions.csv` with a reason | Nothing is dropped silently, and the log reconciles |
| Price check | Stops the run if a price is more than 20% from the product master | Prices rose about 8% from October 2025, so a tighter limit would stop the run for a genuine change |
| Forecast | 3-month moving average, rolled forward one month at a time | Required by the task; simple and easy to explain |
| Test | Train on Jan 2025 to Mar 2026, predict Apr to Jun 2026 | Matches the task, and tests the method on months it has not seen |
| Daily demand | Quarter forecast divided by 92 days | July 31 + August 31 + September 30 |
| Safety stock | 7 days, in one input cell | An assumption that planners can change |
| Calendar in Power BI | Date table ends at 30 June 2026 | A longer calendar made last-year comparisons wrong |
| Database password | Read from an environment variable, never stored in code | Keeps credentials out of the repository |
| File paths | The scripts read from `data/raw` and write to `data/processed`, and can be pointed elsewhere with `DATA_DIR` and `OUT_DIR` | The submitted version ran from one flat folder; this layout suits a repository |

## Problems found and fixes

1. **Three formats.** Different column names, date formats and price formats across the three files. Fixed with one cleaning step per problem, in `scripts/pipeline.py`.
2. **Return with no customer ID.** Of the 35 negative-quantity rows, one also has no customer ID and is in the exceptions. That is why 34 returns are kept, not 35.
3. **Forecast under-predicted by about 45%.** Demand is seasonal (a peak in April to June), and a 3-month average of January to March cannot see the April jump. Reported as a limit, not hidden.
4. **Unfiltered growth looked like +214%.** Comparing 18 months of sales with 6 months of last-year data gave a misleading figure. The growth measures were fixed to compare January to June 2026 with January to June 2025 (+16.2%).
5. **Top 10 products chart used the wrong ranking.** The filter ranked by units per case, not by net sales, so Fruit Juice 1L (4th by sales) was missing. Changing the filter to net sales fixed it.
6. **Forecast looks high for August and September.** The forecast starts from the spring peak, while demand fell through that quarter in 2025. Treated as an upper estimate for the second half of the quarter.

## Checks that passed

- Row counts reconcile: 36,464 in = 36,339 clean + 125 excluded.
- No duplicate `order_id` plus `product_code` pairs in the clean data.
- 36,339 rows loaded into MySQL.
- SQL results match an independent calculation from the raw files.
- Each of the three checks was tested by injecting a bad value, and each stopped the run with a clear message.

## Open items and ideas

- Replace the moving average with a method that uses the same month last year.
- Automate the monthly run.
- Add supplier cost changes and promotions as inputs.
- Connect Power BI to the database and the reorder model directly.
