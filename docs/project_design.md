# Project 5 — Supply Chain Delivery Analytics (Tableau)

## 1. Objective
Help a global retailer's operations team understand **why orders arrive late**: how often it
happens, which shipping modes, regions, markets and products are most affected, and what late
delivery costs in sales and profit, so the team knows where to act first.

## 2. Stakeholders
| Stakeholder | Needs | Decisions supported |
|---|---|---|
| Head of Logistics | Late-delivery rate by shipping mode and region | Carrier and shipping-mode policy, delivery promises |
| Regional operations managers | Their region's on-time performance vs others | Where to fix fulfilment first |
| Commercial / category team | Which products and categories suffer most | Stock placement, delivery promises per category |
| Finance | Sales and profit exposed to late orders | Size of the problem in money terms |

## 3. Data
- **Source:** DataCo Smart Supply Chain for Big Data Analysis (Kaggle, author Shashwat Tiwari),
  licence CC0 Public Domain. Downloaded 28 Nov 2026.
- **Used:** `DataCoSupplyChainDataset.csv` (~180K order lines). The clickstream file
  (`tokenized_access_logs.csv`) is not used.
- **Grain:** one row per **order item** (an order can have several items).
- **Privacy:** customer names, email, password, street and zipcode columns are dropped.

## 4. Business questions
**A. How big is the problem?**
1. What share of orders arrive late, on time, early, or are cancelled?
2. How has the late-delivery rate changed over time?

**B. Where and why?**
3. Which shipping mode is late most often, and by how many days on average?
4. Do some markets, regions or countries have much higher late rates?
5. Are some product categories or departments late more often?
6. Does the customer segment (Consumer / Corporate / Home Office) make a difference?

**C. What does it cost?**
7. How much sales and profit sits in late orders?
8. Are late orders more likely to be cancelled or to carry lower profit?

**D. What should change?**
9. Which 2–3 actions would cut late deliveries the most (e.g. change the promised days for one
   shipping mode, fix one region)?

## 5. Metric definitions
| Metric | Definition |
|---|---|
| Order line | One row of the dataset (an item within an order) |
| Order | One `Order Id` (counted distinctly) |
| Scheduled days | Days for shipment promised at order time |
| Actual days | Days the shipment really took |
| Delay (days) | Actual days − scheduled days |
| Late | Delay > 0 (checked against the dataset's own late-risk flag) |
| On time / early | Delay = 0 / Delay < 0 |
| Late rate | Late orders ÷ all non-cancelled orders |
| Sales at risk | Sales of order lines that arrived late |
| Profit at risk | Profit of order lines that arrived late |
| Average delay | Mean delay in days, late orders only |

The exact column names and category values are confirmed in Phase 2.

## 6. Tools
- **Python (pandas):** load, check quality, drop private columns, add the delay and late flags,
  validate, export a clean CSV for Tableau.
- **Tableau Public:** calculated fields, dashboards, filters and actions; published to
  Tableau Public for a live link.

## 7. Dashboard plan (Tableau)
1. **Overview:** KPIs (orders, late rate, average delay, sales and profit at risk), late rate over time
2. **Shipping mode:** promised vs actual days, late rate and average delay per mode
3. **Geography:** late rate by market, region and country (map + bar)
4. **Products and customers:** late rate by category, department and segment
5. **Recommendations:** the 2–3 actions with their expected impact

Global filters: date range, market, shipping mode.

## 8. Validation plan
- Row and order counts match between Python and Tableau
- Our late flag (delay > 0) agrees with the dataset's own late-risk flag
- Late rate, sales and profit at risk match between Python and Tableau for each shipping mode