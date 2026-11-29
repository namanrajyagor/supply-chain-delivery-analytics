"""Step 2.2 - Clean and validate the DataCo file for Tableau.
Checks the late-delivery rule, explains cancellations, investigates the volume drop from Oct 2017,
drops private/empty columns, adds delay and late fields, and saves data/clean/supply_chain_clean.csv."""
from pathlib import Path

import pandas as pd

pd.set_option("display.width", 220)
pd.set_option("display.max_rows", 200)
RAW = Path("data/raw/DataCoSupplyChainDataset.csv")
OUT = Path("data/clean/supply_chain_clean.csv")
OUT.parent.mkdir(parents=True, exist_ok=True)

df = pd.read_csv(RAW, encoding="latin-1")
n_rows, n_orders = len(df), df["Order Id"].nunique()

# ---------- 1. readable names for Tableau
df = df.rename(columns={
    "Type": "Payment Type",
    "Days for shipping (real)": "Actual Shipping Days",
    "Days for shipment (scheduled)": "Scheduled Shipping Days",
    "Late_delivery_risk": "Late Delivery Risk (source)",
    "order date (DateOrders)": "Order Date",
    "shipping date (DateOrders)": "Shipping Date",
})
df["Order Date"] = pd.to_datetime(df["Order Date"], format="%m/%d/%Y %H:%M")
df["Shipping Date"] = pd.to_datetime(df["Shipping Date"], format="%m/%d/%Y %H:%M")

# ---------- 2. delay, cancellation and late flags
df["Delay Days"] = df["Actual Shipping Days"] - df["Scheduled Shipping Days"]
df["Is Canceled"] = (df["Delivery Status"] == "Shipping canceled").astype(int)
df["Is Late"] = ((df["Delay Days"] > 0) & (df["Is Canceled"] == 0)).astype(int)
df["Delivery Outcome"] = "On time"
df.loc[df["Delay Days"] < 0, "Delivery Outcome"] = "Early"
df.loc[df["Is Late"] == 1, "Delivery Outcome"] = "Late"
df.loc[df["Is Canceled"] == 1, "Delivery Outcome"] = "Canceled"
df["Order Month"] = df["Order Date"].dt.to_period("M").dt.to_timestamp()

print("=== CHECK 1: our late rule (delay > 0 and not canceled) vs the dataset's flag ===")
print(pd.crosstab(df["Is Late"], df["Late Delivery Risk (source)"]).to_string())
mismatch = (df["Is Late"] != df["Late Delivery Risk (source)"]).sum()
print(f"Mismatching lines: {mismatch:,}")

print("\n=== CHECK 2: what 'Shipping canceled' is made of (by Order Status) ===")
print(df.loc[df["Is Canceled"] == 1, "Order Status"].value_counts().to_string())

print("\n=== CHECK 3: Delivery Status vs our outcome ===")
print(pd.crosstab(df["Delivery Status"], df["Delivery Outcome"]).to_string())

print("\n=== CHECK 4: are some money columns duplicates? (share of lines exactly equal) ===")
pairs = [("Benefit per order", "Order Profit Per Order"),
         ("Sales per customer", "Order Item Total"),
         ("Product Price", "Order Item Product Price")]
for a, b in pairs:
    print(f"{a} = {b}: {((df[a] - df[b]).abs() < 0.01).mean() * 100:.1f}%")
calc = df["Order Item Product Price"] * df["Order Item Quantity"]
print(f"Sales = price x quantity: {((df['Sales'] - calc).abs() < 0.01).mean() * 100:.1f}%")
calc2 = df["Sales"] - df["Order Item Discount"]
print(f"Order Item Total = Sales - discount: {((df['Order Item Total'] - calc2).abs() < 0.01).mean() * 100:.1f}%")

# ---------- 3. the volume drop from October 2017
print("\n=== CHECK 5: what changed from October 2017? ===")
df["Period"] = (df["Order Date"] >= "2017-10-01").map({False: "Jan 2015 - Sep 2017", True: "Oct 2017 - Jan 2018"})
months = df.groupby("Period")["Order Month"].nunique()
for dim in ["Market", "Department Name", "Shipping Mode", "Customer Segment"]:
    per_month = df.groupby([dim, "Period"]).size().unstack(fill_value=0) / months
    per_month = per_month.round(0)
    per_month["change %"] = ((per_month.iloc[:, 1] / per_month.iloc[:, 0] - 1) * 100).round(0)
    print(f"\nAverage lines per month by {dim}:")
    print(per_month.sort_values(per_month.columns[0], ascending=False).to_string())
cats_before = set(df.loc[df["Period"] == "Jan 2015 - Sep 2017", "Category Name"])
cats_after = set(df.loc[df["Period"] == "Oct 2017 - Jan 2018", "Category Name"])
prods_before = df.loc[df["Period"] == "Jan 2015 - Sep 2017", "Product Name"].nunique()
prods_after = df.loc[df["Period"] == "Oct 2017 - Jan 2018", "Product Name"].nunique()
print(f"\nCategories before: {len(cats_before)} | after: {len(cats_after)} | "
      f"disappear: {sorted(cats_before - cats_after)} | new: {sorted(cats_after - cats_before)}")
print(f"Distinct products before: {prods_before} | after: {prods_after}")
print("\nLate rate (non-canceled) by period:")
nc = df[df["Is Canceled"] == 0]
print((nc.groupby("Period")["Is Late"].mean() * 100).round(1).to_string())

# ---------- 4. drop private and empty columns, save
drop = ["Customer Email", "Customer Fname", "Customer Lname", "Customer Password",
        "Customer Street", "Customer Zipcode", "Order Zipcode", "Product Description", "Product Image",
        # exact duplicates (Check 4): keep Order Profit Per Order, Order Item Total, Order Item Product Price
        "Benefit per order", "Sales per customer", "Product Price"]
df = df.drop(columns=drop)
df.to_csv(OUT, index=False, encoding="utf-8")

print("\n=== FINAL CHECKS ===")
print(f"Rows: {len(df):,} (raw {n_rows:,}) | orders: {df['Order Id'].nunique():,} (raw {n_orders:,})")
print(f"Private columns left: {[c for c in drop if c in df.columns]}")
print(f"Columns saved: {df.shape[1]}")
print(f"Late rate, non-canceled lines: {nc['Is Late'].mean() * 100:.1f}%")
print(f"Saved: {OUT} ({OUT.stat().st_size / 1e6:.1f} MB)")