"""Step 3.1 - Answer the business questions (main period Jan 2015 - Sep 2017).
Late rate = late lines / non-cancelled lines. Prints the numbers Tableau will be checked against,
and saves the key tables to data/analysis/ for that check."""
from pathlib import Path

import pandas as pd

pd.set_option("display.width", 220)
pd.set_option("display.max_rows", 100)
OUT = Path("data/analysis")
OUT.mkdir(parents=True, exist_ok=True)

df = pd.read_csv("data/clean/supply_chain_clean.csv", parse_dates=["Order Date", "Shipping Date", "Order Month"])
main = df[df["Period"] == "Jan 2015 - Sep 2017"].copy()
nc = main[main["Is Canceled"] == 0]                       # non-cancelled lines: base for late rates
print(f"Main period: {len(main):,} lines, {main['Order Id'].nunique():,} orders "
      f"({len(nc):,} non-cancelled lines)")

def late_table(data, by, min_lines=0):
    t = data.groupby(by).agg(
        lines=("Is Late", "size"),
        late_rate=("Is Late", "mean"),
        avg_delay_when_late=("Delay Days", lambda s: s[s > 0].mean()),
        sales=("Sales", "sum"),
    )
    t["late_rate"] = (t["late_rate"] * 100).round(1)
    t["avg_delay_when_late"] = t["avg_delay_when_late"].round(2)
    t["share_of_lines"] = (t["lines"] / t["lines"].sum() * 100).round(1)
    t["sales"] = t["sales"].round(0)
    return t[t["lines"] >= min_lines].sort_values("late_rate", ascending=False)

def top_bottom(t, n=5):
    """Top and bottom n rows (or all rows if there are 2n or fewer)."""
    return t if len(t) <= 2 * n else pd.concat([t.head(n), t.tail(n)])

# ---------- Q1. size of the problem
print("\n=== Q1. DELIVERY OUTCOME (main period, all lines) ===")
q1 = main["Delivery Outcome"].value_counts()
print(pd.DataFrame({"lines": q1, "share %": (q1 / q1.sum() * 100).round(1)}).to_string())
print(f"Late rate (non-cancelled lines): {nc['Is Late'].mean() * 100:.1f}%")
mixed = nc.groupby("Order Id")["Is Late"].nunique().gt(1).sum()
order_late = nc.groupby("Order Id")["Is Late"].max().mean() * 100
print(f"Orders with mixed late/not-late lines: {mixed:,} | order-level late rate: {order_late:.1f}%")

# ---------- Q2. trend
print("\n=== Q2. LATE RATE BY YEAR (and month range) ===")
nc_year = nc.assign(Year=nc["Order Date"].dt.year)
print(late_table(nc_year, "Year").sort_index()[["lines", "late_rate"]].to_string())
monthly = (nc.groupby("Order Month")["Is Late"].mean() * 100).round(1)
print(f"Monthly late rate: min {monthly.min()}% ({monthly.idxmin():%b %Y}) | "
      f"max {monthly.max()}% ({monthly.idxmax():%b %Y}) | spread {monthly.max() - monthly.min():.1f} pts")

# ---------- Q3. shipping mode
print("\n=== Q3. BY SHIPPING MODE ===")
q3 = late_table(nc, "Shipping Mode")
days = nc.groupby("Shipping Mode").agg(promised_days=("Scheduled Shipping Days", "mean"),
                                       actual_days=("Actual Shipping Days", "mean")).round(2)
q3 = q3.join(days)
print(q3.to_string())
print("\nActual days distribution per mode (share of lines, %):")
dist = pd.crosstab(nc["Shipping Mode"], nc["Actual Shipping Days"], normalize="index") * 100
print(dist.round(1).to_string())

# ---------- Q4. geography
print("\n=== Q4a. BY MARKET ===")
print(late_table(nc, "Market").to_string())
print("\n=== Q4b. BY ORDER REGION (min 1,000 lines) ===")
q4b = late_table(nc, "Order Region", 1000)
print(top_bottom(q4b).to_string())
print(f"Region late-rate spread: {q4b['late_rate'].min()}% to {q4b['late_rate'].max()}%")
print("\n=== Q4c. BY ORDER COUNTRY (min 1,000 lines), top and bottom 5 ===")
q4c = late_table(nc, "Order Country", 1000)
print(top_bottom(q4c).to_string())

# ---------- Q5. products
print("\n=== Q5a. BY DEPARTMENT ===")
print(late_table(nc, "Department Name").to_string())
print("\n=== Q5b. BY CATEGORY (min 1,000 lines), top and bottom 5 ===")
q5b = late_table(nc, "Category Name", 1000)
print(top_bottom(q5b).to_string())

# ---------- Q6. customers and payment
print("\n=== Q6a. BY CUSTOMER SEGMENT ===")
print(late_table(nc, "Customer Segment").to_string())
print("\n=== Q6b. BY PAYMENT TYPE ===")
print(late_table(nc, "Payment Type").to_string())

# ---------- Q7. money at risk
print("\n=== Q7. SALES AND PROFIT BY OUTCOME (main period, all lines) ===")
q7 = main.groupby("Delivery Outcome").agg(lines=("Sales", "size"), gross_sales=("Sales", "sum"),
                                           net_sales=("Order Item Total", "sum"),
                                           profit=("Order Profit Per Order", "sum"))
q7["share_of_net_sales %"] = (q7["net_sales"] / q7["net_sales"].sum() * 100).round(1)
q7["profit_margin %"] = (q7["profit"] / q7["net_sales"] * 100).round(1)
q7["avg_profit_per_line"] = (q7["profit"] / q7["lines"]).round(2)
print(q7.round(0).to_string())
late = main[main["Is Late"] == 1]
print(f"\nNet sales in late lines: ${late['Order Item Total'].sum():,.0f} "
      f"({late['Order Item Total'].sum() / main['Order Item Total'].sum() * 100:.1f}% of all net sales)")
print(f"Profit in late lines: ${late['Order Profit Per Order'].sum():,.0f}")
print(f"Loss-making lines: late {(late['Order Profit Per Order'] < 0).mean() * 100:.1f}% vs "
      f"not late {(nc[nc['Is Late'] == 0]['Order Profit Per Order'] < 0).mean() * 100:.1f}%")

# ---------- Q8. cancellations
print("\n=== Q8. CANCELLATIONS ===")
canc = main[main["Is Canceled"] == 1]
print(f"Cancelled lines: {len(canc):,} ({len(canc) / len(main) * 100:.1f}% of all lines), "
      f"net sales ${canc['Order Item Total'].sum():,.0f}")
print(canc["Order Status"].value_counts().to_string())
print("\nCancellation rate by payment type (%):")
print((main.groupby("Payment Type")["Is Canceled"].mean() * 100).round(1).sort_values(ascending=False).to_string())
print("\nSuspected-fraud rate by payment type (%):")
fraud = main["Order Status"].eq("SUSPECTED_FRAUD")
print((fraud.groupby(main["Payment Type"]).mean() * 100).round(1).sort_values(ascending=False).to_string())

# ---------- Q9. what-if: promise one more day per mode
print("\n=== Q9. WHAT-IF: PROMISE ONE MORE DAY ===")
rows = []
for mode, g in nc.groupby("Shipping Mode"):
    now = g["Is Late"].mean() * 100
    plus1 = (g["Delay Days"] > 1).mean() * 100          # late only if delay exceeds the extra day
    rows.append({"mode": mode, "lines": len(g), "late_now %": round(now, 1),
                 "late_with_+1_day %": round(plus1, 1)})
whatif = pd.DataFrame(rows).set_index("mode")
print(whatif.to_string())
overall_now = nc["Is Late"].mean() * 100
for mode in whatif.index:
    adj = nc["Is Late"].where(nc["Shipping Mode"] != mode, (nc["Delay Days"] > 1).astype(int))
    print(f"Overall late rate if only {mode} promised +1 day: {adj.mean() * 100:.1f}% (now {overall_now:.1f}%)")

# ---------- save the checklist for Tableau validation
q3.to_csv(OUT / "late_by_shipping_mode.csv")
late_table(nc, "Market").to_csv(OUT / "late_by_market.csv")
q7.to_csv(OUT / "money_by_outcome.csv")
monthly.to_csv(OUT / "late_rate_by_month.csv")
print(f"\nSaved validation tables to {OUT}/")