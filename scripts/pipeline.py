"""
pipeline.py - Sales data pipeline for the Lagos, Abuja and Ibadan branches.

Run everything with one command, from the repository folder:   python scripts/pipeline.py

Steps: read -> rename columns -> parse dates -> clean prices and discounts ->
trim names -> deduplicate -> combine -> checks (stop the run on bad data) ->
write clean_sales.csv, exceptions.csv, run_log.txt -> load into MySQL.

The MySQL load runs only when the DB_PASSWORD environment variable is set
(see README.md). Without it, the pipeline finishes after the output files.
"""
import os
import sys
from pathlib import Path
from urllib.parse import quote_plus

import numpy as np
import pandas as pd

# ---------- settings ----------
DATA = Path(os.environ.get("DATA_DIR", "data/raw"))          # raw sales files and master files
OUT = Path(os.environ.get("OUT_DIR", "data/processed"))      # clean_sales.csv, exceptions.csv, run_log.txt

CANON = ["order_id", "order_date", "customer_id", "product_code",
         "product_name", "qty_cases", "unit_price", "discount"]
RENAME = {"Order No": "order_id", "Date": "order_date", "Cust ID": "customer_id",
          "SKU": "product_code", "Item": "product_name", "Cases": "qty_cases",
          "Price (NGN)": "unit_price", "Disc": "discount"}   # Abuja headers
SOURCES = {   # branch: (file, date format)
    "Lagos":  ("raw_sales_lagos.csv",   "%d/%m/%Y"),
    "Abuja":  ("raw_sales_abuja.csv",   "%m-%d-%Y"),
    "Ibadan": ("raw_sales_ibadan.xlsx", "%Y-%m-%d"),
}
PERIOD = (pd.Timestamp("2025-01-01"), pd.Timestamp("2026-06-30"))
LOG = []


# ---------- Task 1: one function per step ----------
def read_raw(branch):
    """Read one branch file with every column as text, so nothing changes on load."""
    file, _ = SOURCES[branch]
    if file.endswith(".xlsx"):
        df = pd.read_excel(DATA / file, dtype=str)
    else:
        df = pd.read_csv(DATA / file, dtype=str)
    LOG.append(f"read       {branch:<7} rows={len(df)}")
    return df


def rename_columns(df):
    """Give every branch the same column names, in the same order."""
    return df.rename(columns=RENAME)[CANON]


def parse_dates(df, fmt):
    """Parse dates using the format of that branch's file."""
    df["order_date"] = pd.to_datetime(df["order_date"].str.strip(), format=fmt, errors="coerce")
    return df


def clean_prices_discounts(df):
    """Prices to float (remove the naira sign and commas); discounts to fractions."""
    df["unit_price"] = pd.to_numeric(
        df["unit_price"].str.replace(r"[^\d.]", "", regex=True), errors="coerce")
    d = df["discount"].str.strip()
    is_pct = d.str.contains("%", na=False)
    d = pd.to_numeric(d.str.replace("%", "", regex=False), errors="coerce")
    df["discount"] = np.where(is_pct, d / 100, d)
    df["qty_cases"] = pd.to_numeric(df["qty_cases"], errors="coerce")   # blanks stay blank
    return df


def trim_names(df, products):
    """Trim spaces; take product_name from the product master so names match exactly."""
    for col in ["order_id", "customer_id", "product_code"]:
        df[col] = df[col].str.strip()
    df["product_code"] = df["product_code"].str.upper()
    df["product_name"] = df["product_code"].map(
        products.set_index("product_code")["product_name"])
    return df


def deduplicate(df, branch):
    """Split exact duplicates off, and note how many went in the log."""
    is_dup = df.duplicated()
    LOG.append(f"dedupe     {branch:<7} {len(df)} -> {len(df) - is_dup.sum()}")
    return df[~is_dup], df[is_dup]


def combine(frames):
    """Stack the three branches into one table."""
    return pd.concat(frames, ignore_index=True)


# ---------- Task 2: checks that stop the run ----------
class PipelineError(Exception):
    """Raised when the data fails a check. The run stops with a clear message."""


def check_products(df, products):
    bad = set(df["product_code"].dropna()) - set(products["product_code"])
    if df["product_code"].isna().any():
        bad.add("<blank>")
    if bad:
        raise PipelineError(f"CHECK FAILED: unknown product code(s): {sorted(bad)}")


def check_dates(df):
    missing = df["order_date"].isna().sum()
    if missing:
        ex = df.loc[df["order_date"].isna(), "order_id"].head(3).tolist()
        raise PipelineError(f"CHECK FAILED: {missing} unreadable date(s), e.g. orders {ex}")
    out = df[(df["order_date"] < PERIOD[0]) | (df["order_date"] > PERIOD[1])]
    if len(out):
        raise PipelineError(
            f"CHECK FAILED: {len(out)} row(s) dated outside "
            f"{PERIOD[0].date()} to {PERIOD[1].date()}, e.g. orders {out['order_id'].head(3).tolist()}")


def check_prices(df, products):
    list_price = df["product_code"].map(products.set_index("product_code")["list_price_per_case_ngn"])
    off = df[(df["unit_price"] / list_price - 1).abs() > 0.20]
    if len(off):
        raise PipelineError(
            f"CHECK FAILED: {len(off)} row(s) more than 20% away from the product master price, "
            f"e.g. orders {off['order_id'].head(3).tolist()}")


# ---------- Task 3: exceptions, clean file, run log ----------
def split_exceptions(df, dupes):
    """Rows that cannot be used go to exceptions, each with a reason."""
    no_qty = df["qty_cases"].isna()
    no_cust = df["customer_id"].isna()
    exceptions = pd.concat([
        dupes.assign(reason="exact duplicate row"),
        df[no_qty].assign(reason="missing quantity"),
        df[no_cust & ~no_qty].assign(reason="missing customer ID"),
    ], ignore_index=True)
    clean = df[~no_qty & ~no_cust].copy()
    return clean, exceptions


# ---------- Task 4: load into MySQL with SQLAlchemy ----------
DDL = [
    "DROP TABLE IF EXISTS sales",
    "DROP TABLE IF EXISTS stock",
    "DROP TABLE IF EXISTS customers",
    "DROP TABLE IF EXISTS products",
    """CREATE TABLE products (
        product_code VARCHAR(10) PRIMARY KEY,
        product_name VARCHAR(60) NOT NULL,
        category VARCHAR(30),
        units_per_case INT,
        list_price_per_case_ngn DECIMAL(12,2),
        unit_cost_per_case_ngn DECIMAL(12,2))""",
    """CREATE TABLE customers (
        customer_id VARCHAR(10) PRIMARY KEY,
        customer_name VARCHAR(60),
        customer_type VARCHAR(30),
        branch VARCHAR(20),
        area VARCHAR(30))""",
    """CREATE TABLE sales (
        order_id VARCHAR(15),
        product_code VARCHAR(10),
        customer_id VARCHAR(10) NOT NULL,
        branch VARCHAR(20) NOT NULL,
        order_date DATE NOT NULL,
        qty_cases INT NOT NULL,
        unit_price DECIMAL(12,2) NOT NULL,
        discount DECIMAL(5,4) NOT NULL,
        PRIMARY KEY (order_id, product_code),
        FOREIGN KEY (product_code) REFERENCES products(product_code),
        FOREIGN KEY (customer_id) REFERENCES customers(customer_id))""",
    """CREATE TABLE stock (
        branch VARCHAR(20),
        product_code VARCHAR(10),
        cases_on_hand INT,
        supplier_lead_time_days INT,
        PRIMARY KEY (branch, product_code),
        FOREIGN KEY (product_code) REFERENCES products(product_code))""",
]


def make_engine():
    """Build the MySQL engine from environment variables, or return None if not configured."""
    password = os.environ.get("DB_PASSWORD")
    if not password:
        return None
    from sqlalchemy import create_engine, text
    user = os.environ.get("DB_USER", "root")
    host = os.environ.get("DB_HOST", "localhost")
    name = os.environ.get("DB_NAME", "Sales_pipeline")
    pw = quote_plus(password)
    server = create_engine(f"mysql+pymysql://{user}:{pw}@{host}:3306/")
    with server.begin() as conn:
        conn.execute(text(f"CREATE DATABASE IF NOT EXISTS {name}"))
    return create_engine(f"mysql+pymysql://{user}:{pw}@{host}:3306/{name}")


def load_to_database(engine, clean):
    """Create the four tables with keys, load them parents first, and return row counts."""
    from sqlalchemy import text
    with engine.begin() as conn:
        for stmt in DDL:
            conn.execute(text(stmt))
    products = pd.read_csv(DATA / "products.csv")
    customers = pd.read_csv(DATA / "customers.csv")
    stock = pd.read_csv(DATA / "stock_on_hand.csv").rename(
        columns={"cases_on_hand_2026_06_30": "cases_on_hand"})
    sales = clean[["order_id", "product_code", "customer_id", "branch",
                   "order_date", "qty_cases", "unit_price", "discount"]].copy()
    sales["qty_cases"] = sales["qty_cases"].astype(int)
    for name, df in [("products", products), ("customers", customers),
                     ("stock", stock), ("sales", sales)]:
        df.to_sql(name, engine, if_exists="append", index=False,
                  chunksize=5000, method="multi")
    counts = {}
    with engine.connect() as conn:
        for t in ["products", "customers", "stock", "sales"]:
            counts[t] = conn.execute(text(f"SELECT COUNT(*) FROM {t}")).scalar()
    return counts


# ---------- run ----------
def main():
    products = pd.read_csv(DATA / "products.csv")
    frames, dupe_frames, total_in = [], [], 0
    for branch, (_, fmt) in SOURCES.items():
        df = read_raw(branch)
        total_in += len(df)
        df = rename_columns(df)
        df = parse_dates(df, fmt)
        df = clean_prices_discounts(df)
        df = trim_names(df, products)
        df, dupes = deduplicate(df, branch)
        df["branch"] = branch
        dupes["branch"] = branch
        frames.append(df)
        dupe_frames.append(dupes)

    sales = combine(frames)

    check_products(sales, products)
    check_dates(sales)
    check_prices(sales, products)
    LOG.append("checks     passed: products, dates, prices")

    clean, exceptions = split_exceptions(sales, pd.concat(dupe_frames))
    assert total_in == len(clean) + len(exceptions), "row counts do not reconcile"

    LOG.append(f"split      clean={len(clean)}  exceptions={len(exceptions)}")
    for reason, n in exceptions["reason"].value_counts().items():
        LOG.append(f"           {reason}: {n}")
    LOG.append(f"returns kept in clean (qty < 0): {(clean['qty_cases'] < 0).sum()}")
    LOG.append(f"TOTAL      in={total_in}  clean={len(clean)}  excluded={len(exceptions)}")

    OUT.mkdir(exist_ok=True)
    clean.to_csv(OUT / "clean_sales.csv", index=False)
    exceptions.to_csv(OUT / "exceptions.csv", index=False)

    engine = make_engine()
    if engine is None:
        LOG.append("mysql      skipped (DB_PASSWORD is not set)")
    else:
        counts = load_to_database(engine, clean)
        for table, n in counts.items():
            LOG.append(f"mysql      {table}: {n} rows")

    (OUT / "run_log.txt").write_text("\n".join(LOG), encoding="utf-8")
    print("\n".join(LOG))


if __name__ == "__main__":
    try:
        main()
    except PipelineError as err:
        print(err)
        sys.exit(1)
