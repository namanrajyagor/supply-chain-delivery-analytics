# Data Preparation

## Source
DataCo Smart Supply Chain for Big Data Analysis (Kaggle, Shashwat Tiwari, licence CC0), downloaded 28 Nov 2026.
File used: `DataCoSupplyChainDataset.csv`. Encoding **latin-1** (the file is not valid UTF-8).

## Pipeline
| Script | What it does | Output |
|---|---|---|
| `01_explore_raw.py` | First look: encoding, columns, counts, dates, category values, delay vs late flag | printed summary |
| `02_clean.py` | Checks, new fields, drops private/empty/duplicate columns | `data/clean/supply_chain_clean.csv` (180,519 rows, 47 columns) |

## What the raw data looks like
- **180,519 order lines**, **65,752 orders**, 53 columns, 0 duplicate rows. Grain: one order item per row.
- Orders from **1 Jan 2015 to 31 Jan 2018**; shipping dates to 6 Feb 2018.
- Promised days are fixed per shipping mode: **Same Day 0 · First Class 1 · Second Class 2 · Standard Class 4**.
- Delay (actual − scheduled days) ranges from −2 to +4.

## Checks
| Check | Result |
|---|---|
| Late rule: *late = delay > 0 and not cancelled* vs the dataset's `Late_delivery_risk` | **0 mismatches on all 180,519 lines** (the 4,423 gap from a plain delay > 0 rule were cancelled orders) |
| What "Shipping canceled" contains | 7,754 lines = **4,062 SUSPECTED_FRAUD + 3,692 CANCELED** |
| Delivery Status vs our Delivery Outcome | Exact one-to-one match |
| Duplicate money columns | `Benefit per order` = `Order Profit Per Order`, `Sales per customer` = `Order Item Total`, `Product Price` = `Order Item Product Price` (all 100%) → duplicates dropped |
| Money relationships | `Sales` = price × quantity (gross, 100%); `Order Item Total` = Sales − discount (net, 99.3%, rest rounding) |
| Rows and orders after cleaning | 180,519 and 65,752 (unchanged) |

## Finding: the data changes from October 2017
| | Jan 2015 – Sep 2017 | Oct 2017 – Jan 2018 |
|---|---|---|
| Markets | All 5 | Only Europe and Pacific Asia (LATAM, USCA, Africa drop to zero) |
| Departments | Fan Shop, Apparel, Golf, Footwear, Outdoors, Fitness | Golf −99%, Footwear −98%, Fan Shop −92%; 5 new departments appear |
| Categories / products | 32 / 100 | 31 (22 vanish, ~19 new) / 31 |
| Order lines per month | ~5,000–5,300 | ~2,100–2,250 |
| Late rate (non-cancelled) | **57.3%** | **57.5%** |

The fall in volume is a change of catalogue and markets, not a fall in demand.
**Decision:** the main analysis uses the consistent period **Jan 2015 – Sep 2017**. The later months stay in the
file with a `Period` flag and are reported separately. The late rate is the same in both periods, so the core
finding does not depend on this choice.

## Cleaning
- **Dropped (private):** customer first/last name, email, password, street, customer zipcode, order zipcode.
- **Dropped (empty or not useful):** Product Description (100% empty), Product Image (URLs).
- **Dropped (duplicates):** Benefit per order, Sales per customer, Product Price.
- **Renamed for Tableau:** Type → Payment Type; Days for shipping (real) → Actual Shipping Days;
  Days for shipment (scheduled) → Scheduled Shipping Days; Late_delivery_risk → Late Delivery Risk (source);
  order/shipping date → Order Date / Shipping Date (parsed as dates).
- **Added:** Delay Days, Is Canceled, Is Late, Delivery Outcome (Late / On time / Early / Canceled),
  Order Month, Period.

## Definitions used from here on
- **Late rate** = late lines ÷ non-cancelled lines. Overall: **57.3%**.
- **Sales** (gross) and **Order Item Total** (net of discount); **Order Profit Per Order** is profit per line.