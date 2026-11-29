"""Step 2.1 - First look at the raw DataCo supply chain file: encoding, columns, counts, dates,
category values and missing data. Nothing is changed or saved."""
from pathlib import Path

import pandas as pd

pd.set_option("display.width", 200)
pd.set_option("display.max_rows", 100)
RAW = Path("data/raw/DataCoSupplyChainDataset.csv")

# ---------- 1. load (the file is often not UTF-8, so fall back to latin-1)
try:
    df = pd.read_csv(RAW, encoding="utf-8")
    enc = "utf-8"
except UnicodeDecodeError:
    df = pd.read_csv(RAW, encoding="latin-1")
    enc = "latin-1"
print(f"Encoding that worked: {enc}")
print(f"Rows: {len(df):,} | Columns: {df.shape[1]}")

# ---------- 2. columns, types and missing values
print("\n=== COLUMNS (type, missing count) ===")
info = pd.DataFrame({"dtype": df.dtypes.astype(str), "missing": df.isna().sum()})
print(info.to_string())

def col(*words):
    """First column whose name contains all the given words (case-insensitive)."""
    for c in df.columns:
        if all(w.lower() in c.lower() for w in words):
            return c
    return None

# ---------- 3. counts
order_id, item_id = col("order id"), col("order item id")
print("\n=== COUNTS ===")
if order_id:
    print(f"Distinct orders ({order_id}): {df[order_id].nunique():,}")
if item_id:
    print(f"Distinct order items ({item_id}): {df[item_id].nunique():,} (rows: {len(df):,})")
print(f"Fully duplicated rows: {df.duplicated().sum():,}")

# ---------- 4. dates
print("\n=== DATES ===")
for name in [col("order date"), col("shipping date")]:
    if name:
        d = pd.to_datetime(df[name], errors="coerce")
        print(f"{name}: {d.min()} to {d.max()} | unparsed: {d.isna().sum():,} | example raw value: {df[name].iloc[0]}")
od = col("order date")
if od:
    month = pd.to_datetime(df[od], errors="coerce").dt.to_period("M")
    per_month = month.value_counts().sort_index()
    print("\nOrder lines per month (first 3 and last 8):")
    print(pd.concat([per_month.head(3), per_month.tail(8)]).to_string())

# ---------- 5. category values
print("\n=== CATEGORY VALUES ===")
for words in [("delivery status",), ("late_delivery",), ("shipping mode",), ("order status",),
              ("market",), ("customer segment",), ("type",), ("department name",)]:
    name = col(*words)
    if name:
        print(f"\n{name}:")
        print(df[name].value_counts(dropna=False).to_string())

# ---------- 6. scheduled vs actual days, and the dataset's own late flag
real, sched, risk = col("days for shipping"), col("days for shipment"), col("late_delivery")
if real and sched:
    delay = df[real] - df[sched]
    print("\n=== DELAY (actual - scheduled days) ===")
    print(delay.value_counts().sort_index().to_string())
    if risk:
        print("\nOur rule (delay > 0) vs dataset's late flag:")
        print(pd.crosstab(delay > 0, df[risk], rownames=["delay > 0"], colnames=[risk]).to_string())
    smode = col("shipping mode")
    if smode:
        print("\nScheduled days per shipping mode:")
        print(df.groupby(smode)[sched].agg(["min", "max", "mean"]).round(2).to_string())

# ---------- 7. private columns to drop later
private = [c for c in df.columns if any(w in c.lower() for w in
           ["fname", "lname", "email", "password", "street", "zipcode"])]
print(f"\nPrivate columns to drop in step 2.2: {private}")