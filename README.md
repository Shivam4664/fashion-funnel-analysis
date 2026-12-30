# Fashion E-Commerce Funnel & Drop-off Analysis

Where do shoppers drop off, which groups drop off more than the rest, and what is it worth?

> **Data note:** the data is **synthetic** (100,000 sessions), with three problems planted on purpose to test whether the method finds them. The results say nothing about any real business.

![Dashboard](screenshots/dashboard.png)

[View the dashboard as PDF](dashboard/Funnel_Dashboard.pdf)

## Problem
Many visitors browse but few buy. This project finds the step where they leave, the groups that leave more than others, and the value at stake.

**Tools:** Excel, SQL, Python (pandas, NumPy, SciPy), Tableau

## How it works
1. `generate_data.py` creates the session data.
2. `analyze.py` builds the funnel totals and tests each segment.
3. Tableau shows both in one dashboard.

## Data tables

```mermaid
flowchart LR
    G[generate_data.py] --> S[(sessions.csv)]
    S --> A[analyze.py]
    A --> F[(funnel_summary.csv)]
    A --> O[(opportunities.csv)]
    S --> D[Tableau dashboard]
    F --> D
    O --> D
```

### sessions.csv (one row per session, 100,000 rows)
| Column | Meaning |
|---|---|
| session_id | Unique ID of the session |
| date | Session date (Jul to Dec 2026) |
| device | Android, iOS or Web |
| category | Men, Women, Kids or Footwear |
| city_tier | Tier 1, 2 or 3 |
| user_type | New or Returning |
| cart_value | Simulated basket value in Rs (filled for every session; only buyers' values are used) |
| visited, viewed, carted, checkout, purchased | 1 if the session reached that stage, else 0 |

### funnel_summary.csv (one row per stage)
| Column | Meaning |
|---|---|
| stage | Funnel stage |
| sessions | Sessions that reached it |
| from_previous_pct | Percent carried over from the previous stage |
| lost | Sessions lost since the previous stage |

### opportunities.csv (one row per lagging segment and step)
| Column | Meaning |
|---|---|
| step, segment | Funnel step and the group that lags |
| segment_pct, rest_pct | Step conversion of the group and of everyone else |
| sessions | Sessions of the group entering the step |
| extra_orders_if_fixed | Estimated extra orders if the gap closed |
| est_value_rs | Extra orders x average order value |

### How the tables relate
- `sessions.csv` is the source. The other two are **summaries derived from it**.
- There are no key-based joins between the three files; Tableau uses them as separate data sources.
- `funnel_summary.sessions` equals the sum of the matching stage column in `sessions.csv`.
- `opportunities.segment` holds values of `device`, `category`, `city_tier` or `user_type` (or a device and tier pair).

## Funnel

| Stage | Sessions | From previous stage |
|---|---|---|
| Visited | 100,000 | |
| Viewed | 72,110 | 72.1% |
| Carted | 25,457 | 35.3% |
| Checkout | 15,376 | 60.4% |
| Purchased | 9,472 | 61.6% |

The largest drop is View to Cart.

## Segments that lag

| Step | Segment | Segment | All other sessions | Estimated value |
|---|---|---|---|---|
| Cart to Checkout | New users | 51.9% | 66.0% | Rs 15.8 lakh |
| View to Cart | Footwear | 24.4% | 38.0% | Rs 13.2 lakh |
| Checkout to Purchase | Android, Tier 3 | 39.0% | 65.5% | Rs 10.8 lakh |

The script also lists "Android" and "Tier 3" separately. These mostly reflect the combined Android + Tier 3 gap, so the values must not be added.

## What to check next
These are hypotheses, not findings:
- **New users:** is sign-up or address entry causing friction before checkout?
- **Footwear:** are size doubts stopping users from adding to cart?
- **Android, Tier 3:** are payments failing? Check gateway errors by payment method and app version.

## SQL and Excel
- `queries.sql`: funnel totals, drop-off with CTE and `LAG`, segment `RANK`, monthly trend.
- `excel/Funnel_Analysis.xlsx`: funnel and segment conversion with `SUM` and `COUNTIFS` formulas, a chart, a heatmap and a device x city tier pivot table.

## Method
- Each segment's step conversion is compared with all other sessions using a two-proportion z-test, with Bonferroni correction.
- Estimated value = extra orders if the segment matched the rest x average order value. It is an upper bound.

## Run
    pip install -r requirements.txt
    python generate_data.py
    python analyze.py

`queries.sql` has the funnel and segment queries. `dashboard/Funnel_Dashboard_1.twbx` opens in Tableau and includes its data.

## Limitations
- Synthetic data with clear planted effects; real data would be noisier.
- A gap shows where to look, not why it happens. Causes need user research or A/B tests.
