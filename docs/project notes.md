# Project Notes

Decisions made, problems found and how each was handled.

## The task

Combine sales files from three branches into one validated dataset, load it into MySQL, forecast July to September 2026 demand per branch and product, test the forecast on April to June 2026, build a reorder model in Excel, and report it in Power BI.

## Decisions

| Topic | Decision | Reason |
| :--- | :--- | :--- |
| Dates | Each file is parsed with its own format | Guessing mixes up day and month (01/02/2025 can be January or February) |
| Prices and discounts | `₦` signs and commas removed; `5%` converted to `0.05` | Gives numbers that can be calculated with |
| Product names | Taken from the product master by code | Removes spelling and spacing differences |
| Returns | Negative quantities are kept | They are real events; net sales are net of returns, and Returns Value is shown separately |
| Excluded rows | Duplicates, missing quantity and missing customer ID go to `exceptions.csv` with a reason | Every excluded row is traceable |
| Price check | Stops the run at 20% from the master, not 5% | Prices rose about 8% from October 2025, so a 5% check would stop the run on real data |
| Forecast method | 3-month moving average per branch and product | The method asked for in the brief |
| Safety stock | 7 days, set in one labelled input cell | An assumption the user can change; every reorder point follows it |
| Days in the period | 92 | July 31 + August 31 + September 30 |
| Password | Read from the `DB_PASSWORD` environment variable | Keeps credentials out of the code and the repository |
| Dashboard calendar | Date table ends at 30 June 2026 | Matches the last sales date, so year-on-year compares like with like |
| Growth card | Fixed to Jan-Jun 2026 versus Jan-Jun 2025 | Over the whole period the card compared 18 months against 6 and showed +214% |
| Top 10 products | Ranked by net sales | An early version ranked by pack size and left out the fourth-best product |

## Problems found and fixes

1. **One return has no customer ID.** Abuja has 35 negative quantities, but one of them is also missing its customer ID, so it is in `exceptions.csv` and 34 returns remain in the clean file.
2. **The forecast under-predicted the test months by 44.9%.** Demand is seasonal (a spring peak), and a 3-month average trained on January to March cannot see the April jump. Reported as a limit, not hidden.
3. **The Q3 forecast starts from the spring peak.** August and September are probably over-forecast, because demand fell steadily through that quarter in 2025.
4. **Date and prices differ by branch.** Handled by per-file parsing and cleaning, covered by the three checks.
5. **A blank SQL result.** The ranking query returned no rows because the MySQL tables were empty; rerunning the pipeline with the password set reloaded them (sales 36,339, products 12).

## Checks that passed

- Rows in (36,464) equal clean (36,339) plus excluded (125).
- Each of the three checks stops the run when given bad data (an unknown product code, a date outside the period, a price 20% off).
- Net sales of ₦1,652,835,285 and 36,339 rows agree between Python, SQL and Power BI.
- The Excel reorder model gives 23 of 36 pairs below the reorder point at 7 days of safety stock.

## Open items and ideas

- Use a seasonal forecast (for example, same month last year) before committing August and September orders.
- Set safety stock by product and branch.
- Automate a monthly run and a live reorder list.
