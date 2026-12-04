"""check_outputs.py - quick checks on the files written by pipeline.py."""
import pandas as pd

clean = pd.read_csv("data/processed/clean_sales.csv")
exc = pd.read_csv("data/processed/exceptions.csv")

print("clean rows:", len(clean), "(expect 36339)")
print("exception rows:", len(exc), "(expect 125)")
print("\nBlanks in clean:\n", clean[["customer_id", "qty_cases"]].isna().sum(), "(expect 0, 0)")
print("\nDuplicate order_id + product_code in clean:",
      clean.duplicated(["order_id", "product_code"]).sum(), "(expect 0)")
print("Returns kept (qty < 0):", (clean["qty_cases"] < 0).sum(), "(expect 34)")
print("\nExceptions by reason:\n", exc["reason"].value_counts())
print("\n--- run_log.txt ---")
print(open("data/processed/run_log.txt", encoding="utf-8").read())
