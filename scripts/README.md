# Scripts

Run these from the repository folder (not from inside `scripts/`).

| Script | What it does | Command |
|---|---|---|
| `pipeline.py` | Reads the three branch files, cleans and checks them, writes the clean data, exceptions and run log, and loads MySQL if `DB_PASSWORD` is set | `python scripts/pipeline.py` |
| `forecast.py` | Forecast and test, as a script | `python scripts/forecast.py` |
| `check_outputs.py` | Quick checks on the pipeline outputs | `python scripts/check_outputs.py` |

Settings (all optional): `DATA_DIR` (default `data/raw`), `OUT_DIR` (default `data/processed`), and for MySQL `DB_PASSWORD`, `DB_USER` (default `root`), `DB_HOST` (default `localhost`), `DB_NAME` (default `Sales_pipeline`).
