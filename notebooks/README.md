# Notebooks

| File | What it is |
|---|---|
| `p2_forecast.ipynb` | 3-month moving average forecast, tested on April to June 2026, with charts and the figures used in the memo |
| `p2_forecast.html` | The same notebook exported as HTML, readable without running anything |

Run `scripts/pipeline.py` first, because the notebook reads `data/processed/clean_sales.csv` and writes the two forecast files back to `data/processed/`. Open the notebook from this folder so the relative paths work.
