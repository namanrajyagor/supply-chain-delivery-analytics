# Insights: Why Orders Arrive Late

Data: DataCo supply chain dataset, main period **Jan 2015 – Sep 2017** (171,962 order lines, 57,349 orders;
164,572 non-cancelled lines). Late = actual shipping days > scheduled days, cancelled orders excluded.
See `data_preparation.md` for why Oct 2017 – Jan 2018 is analysed separately.

## Executive summary
1. **57.3% of orders arrive late**, and the rate has not moved in three years (57.3% → 57.5% → 56.9%;
   every month between 55.2% and 59.3%). This is a structural problem, not a seasonal one.
2. **The cause is the delivery promise per shipping mode.** First Class is late 100% of the time;
   Second Class 79.8%. Market, region, country, product, segment and payment type all sit within a few
   points of 57%.
3. **Second Class is no faster than Standard Class:** both take 2–6 days (average 3.99), but Second Class
   promises 2 days and Standard promises 4.
4. **Matching the promises to reality would cut lateness from 57% to roughly 22%** (estimate below).
5. **Every cancellation and fraud flag comes from bank-transfer payments** (15.6% of transfers are cancelled,
   8.2% flagged as fraud; 0% for cash, debit and card payments).

## 1. Size and trend (Q1–Q2)
| Outcome | Lines | Share |
|---|---|---|
| Late | 94,268 | 54.8% |
| Early | 39,625 | 23.0% |
| On time | 30,679 | 17.8% |
| Cancelled | 7,390 | 4.3% |

- Late rate (non-cancelled): **57.3%**. All items of an order share the same outcome (0 mixed orders),
  so the order-level late rate is also 57.3%.
- By year: 2015 57.3% · 2016 57.5% · 2017 56.9%. Monthly range 55.2% (Jul 2016) to 59.3% (Jun 2016).

## 2. Shipping mode (Q3)
| Mode | Share of lines | Promised days | Actual days | Late rate | Avg delay when late |
|---|---|---|---|---|---|
| First Class | 15.4% | 1 | always 2 | **100%** | 1.00 |
| Second Class | 19.6% | 2 | 2–6 (avg 3.99) | **79.8%** | 2.50 |
| Same Day | 5.4% | 0 | 0–1 (avg 0.48) | 47.7% | 1.00 |
| Standard Class | 59.7% | 4 | 2–6 (avg 3.99) | 39.8% | 1.51 |

Second Class and Standard Class have the **same delivery-time distribution** (≈20% each for 2, 3, 4, 5 and
6 days). The difference in late rate is entirely the promise.

## 3. Where and what (Q4–Q6): no meaningful differences
| Dimension | Late-rate range |
|---|---|
| Market (5) | 56.8% – 57.8% |
| Order region (min 1,000 lines) | 54.7% – 60.1% |
| Order country (min 1,000 lines) | 52.3% – 60.8% |
| Department | 57.2% – 58.0% |
| Category (min 1,000 lines) | 56.9% – 59.8% |
| Customer segment | 57.1% – 57.5% |
| Payment type | 56.6% – 57.6% |

Lateness is not a regional, product or customer problem; it is a shipping-operations problem.

## 4. Money (Q7)
- Late lines carry **$16.8M of net sales (54.7%)** and **$2.0M of profit**.
- Profit margin is **12% for every outcome**, and loss-making lines are equally common (18.8% late vs 18.6% not
  late). The dataset records no refunds, compensation or lost repeat customers, so the cost of lateness is a
  **customer-experience and retention risk** that this data cannot price directly.

## 5. Cancellations (Q8)
- 7,390 cancelled lines (4.3%, $1.31M net sales): **3,877 suspected fraud + 3,513 cancelled**.
- **All of them are bank TRANSFER payments:** 15.6% of transfer lines are cancelled and 8.2% are flagged as
  fraud; cash, debit and card ("PAYMENT") have 0%.

## 6. What-if: honest promises (Q9)
| Change | Mode late rate | Overall late rate |
|---|---|---|
| Today | — | **57.3%** |
| First Class promises 2 days (what it always delivers) | 100% → 0% | 41.9% |
| Standard Class promises 5 days | 39.8% → 20.2% | 45.6% |
| Second Class promises 4 days (its real average)* | 79.8% → ~39.8% | ~49.5% |
| **All three together*** | | **≈22%** |

*Estimated from the actual-days distribution; the modes do not overlap, so the reductions add up
(57.3 − 15.4 − 11.7 − 7.8 ≈ 22.4%).

## 7. Recommendations
1. **Fix First Class first.** It is late on 100% of orders because it promises 1 day and always takes 2.
   Either deliver in 1 day or promise 2 days: the single biggest lever (57.3% → 41.9%).
2. **Fix or reposition Second Class.** It is sold as faster than Standard but performs identically.
   Either make the process genuinely faster or stop charging a premium / promise realistic days.
3. **Add one buffer day to Standard Class** (4 → 5 days): late rate 39.8% → 20.2% on the largest mode.
4. **Add verification for bank-transfer payments**, where all fraud flags and cancellations occur.
5. **Don't spend effort on regions or product lines** for delivery performance; the differences are noise.

Trade-off to note: longer promises can reduce conversion at checkout; the recommendation is to
*match promises to actual performance*, then improve performance and tighten promises again.

## Caveat
Several patterns are unusually clean (actual days evenly split ≈20% across 2–6 days, First Class always exactly
2 days, cancellations only on transfers). DataCo is widely regarded as partly simulated data, so these findings
describe the dataset's patterns; a real company would validate them against its own carrier data.