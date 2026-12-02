# Supply Chain Delivery Analytics: Why Do Orders Arrive Late?

**▶ [Open the interactive dashboards on Tableau Public](https://public.tableau.com/app/profile/naman.rajyagor/viz/SupplyChainDeliveryPerformance_17962030514680/Overview)**

An end-to-end analytics project on **180K order lines** from the public DataCo supply chain dataset:
data checks and preparation in **Python**, analysis of what drives late deliveries, and
**4 interactive Tableau dashboards** with a what-if on delivery promises.

> Built for a retailer's operations team: Head of Logistics, regional operations, category and finance.

---

## Key results

| Finding | Number |
|---|---|
| Orders delivered late (Jan 2015 – Sep 2017) | **57.3%**, flat for three years (monthly range 55.2–59.3%) |
| First Class: promises 1 day, always takes 2 | **late on 100%** of orders |
| Second Class vs Standard Class | **same delivery time** (2–6 days, avg 3.99), but Second promises 2 days → **79.8% late** vs 39.8% |
| Market, region, department, segment, payment type | all within a few points of **57%**: not a regional or product problem |
| Net sales in late orders | **$16.8M (55%)**; profit margin is the same (12%) for late and on-time orders |
| Cancellations and fraud holds | **all on bank transfers** (15.6% of transfers cancelled, 8.2% flagged as fraud) |
| What-if: First Class and Standard promise one more day | late rate **57.3% → 30.2%** |

**Recommendation:** match delivery promises to actual performance (First Class: 2 days; Standard: 5 days; fix or
reposition Second Class), then improve operations and tighten promises again. Add verification for bank-transfer payments.

---

## Dashboards

### 1. Overview
![Overview](images/01_overview.png)

### 2. Shipping mode: the cause
![Shipping Mode](images/02_shipping_mode.png)

### 3. Where and what: the same everywhere
![Where and What](images/03_where_and_what.png)

### 4. What to fix: interactive what-if
![What to Fix](images/04_what_to_fix.png)

---

## How it works

```mermaid
flowchart LR
    A[DataCo CSV<br/>180,519 lines] --> B[01 Explore<br/>encoding, columns, dates]
    B --> C[02 Clean & validate<br/>late rule, privacy, duplicates]
    C --> D[03 Analysis<br/>drivers, money, what-if]
    C --> E[Tableau<br/>calculated fields, parameters]
    D -->|numbers checked| E
    E --> F[4 dashboards<br/>Tableau Public]
```

### Data checks that shaped the analysis
| Check | Result |
|---|---|
| Our late rule (*delay > 0 and not cancelled*) vs the dataset's own flag | **0 mismatches** on all 180,519 lines |
| "Shipping canceled" | 4,062 suspected fraud + 3,692 cancelled orders |
| Duplicate columns | 3 money columns were exact copies → dropped |
| Privacy | customer names, emails, passwords, street and zip removed before publishing |
| **Oct 2017 – Jan 2018** | only 2 markets and a different catalogue (22 categories vanish, ~19 new) → main analysis uses the consistent period **Jan 2015 – Sep 2017** |

Every dashboard number (late rate, orders, sales at risk, shares, what-if) was checked against the Python results.

---

## Project structure

```
project5-supply-chain-tableau/
├── data/
│   ├── raw/                 # DataCo CSV (downloaded, not committed)
│   ├── clean/               # cleaned CSV for Tableau (rebuilt by scripts, not committed)
│   └── analysis/            # small validation tables used to check Tableau
├── docs/
│   ├── project_design.md    # objective, questions, metric definitions
│   ├── data_preparation.md  # checks, cleaning decisions
│   └── insights.md          # findings and recommendations
├── images/                  # dashboard screenshots
├── scripts/
│   ├── 01_explore_raw.py
│   ├── 02_clean.py
│   └── 03_analysis.py
├── tableau/
│   └── supply_chain_delivery_analytics.twbx   # packaged workbook (data included)
├── requirements.txt
└── README.md
```

| Document | What's in it |
|---|---|
| [Project design](docs/project_design.md) | Stakeholders, 9 business questions, metric definitions, dashboard plan |
| [Data preparation](docs/data_preparation.md) | Every check and cleaning decision, including the Oct 2017 change |
| [Insights](docs/insights.md) | Full findings, what-if, recommendations and caveats |

---

## How to run

**Just view it:** open the [Tableau Public link](https://public.tableau.com/app/profile/naman.rajyagor/viz/SupplyChainDeliveryPerformance_17962030514680/Overview), or open
`tableau/supply_chain_delivery_analytics.twbx` in Tableau (data is packaged inside).

**Rebuild the data:**
1. Download *DataCo Smart Supply Chain for Big Data Analysis* from Kaggle and put `DataCoSupplyChainDataset.csv` in `data/raw/`
2. Run (Python 3.12):
```bash
python -m venv .venv
.venv\Scripts\activate
python -m pip install -r requirements.txt
python scripts/01_explore_raw.py
python scripts/02_clean.py
python scripts/03_analysis.py
```

---

## Tools

**Python** (pandas) · **Tableau** (calculated fields, parameters, map, dashboards, Tableau Public) · **VS Code** · **Git**

## Limitations

- Several patterns are unusually clean (actual days split ~20% across 2–6, First Class always 2 days, cancellations
  only on transfers). DataCo is widely regarded as partly simulated, so findings describe this dataset; a real company
  would validate against its own carrier data.
- The data has no refunds or repeat-purchase information, so the cost of lateness is a customer-experience risk
  that cannot be priced directly here.
- Longer delivery promises can reduce checkout conversion; the what-if shows the effect on lateness only.

## Data source

DataCo Smart Supply Chain for Big Data Analysis (Kaggle), licence **CC0: Public Domain**.

## Author

**Naman Rajyagor** · [LinkedIn](https://www.linkedin.com/in/naman-rajyagor-51828228b) · [Tableau Public](https://public.tableau.com/app/profile/naman.rajyagor)