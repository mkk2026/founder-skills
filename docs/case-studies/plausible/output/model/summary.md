# Financial model: Plausible Analytics (public-data case study)

Built 2026-12-11 from the assumptions file. Every figure is an Estimate; the assumptions table says where each input comes from.

| | downside | base | upside |
|---|---|---|---|
| ARR at month 12 | USD 3.0m | USD 3.6m | USD 4.1m |
| ARR at month 24 | USD 2.8m | USD 3.8m | USD 4.7m |
| ARR at month 36 | USD 2.6m | USD 4.0m | USD 5.3m |
| Lowest cash | USD 615.8k | USD 619.5k | USD 622.3k |
| Month of lowest cash | 1 | 1 | 1 |
| Cash runs out | not within the model | not within the model | not within the model |
| First month cash-flow positive | month 1 | month 1 | month 1 |

## Unit economics (base inputs)

- Lifetime value (price × margin ÷ churn): USD 640
- LTV / CAC: 6.4
- CAC payback: 10.4 months

## Assumptions

| Input | Value | Class | Source |
|---|---|---|---|
| starting_customers | 23000 | Observed | plausible.io homepage, 'Paying subscribers 23k', fetched 2026-12-11 |
| price_per_customer_month | 12 | Estimate | 2022 blog post: $83,637 MRR / 7,000+ subscribers = about $11.95; 2026 plans at 10k pageviews are $9, $14 and $19 a month |
| monthly_churn | 0.015 | Assumption | not disclosed; 2,400 teams have stayed five years or longer (plausible.io/about) suggests low churn |
| organic_new_per_month | 520 | Estimate | 7,000 subscribers (June 2022) to 23,000 (Dec 2026) is about +300 net a month; plus assumed churn gives about 520 gross new a month |
| marketing_per_month | 0 | Assumption | growth modelled as organic only; paid spend not disclosed |
| team_cost_per_month | 88000 | Assumption | team of 11 (plausible.io/about) x assumed USD 8,000 a month fully loaded |
| gross_margin | 0.8 | Assumption | hosting, payments and support not disclosed |
| starting_cash | 500000 | Assumption | not disclosed; company says it is self-funded and profitable |

## Cross-checks

- downside: all passed (cash reconciles, customers never negative, roll-forward holds)
- base: all passed (cash reconciles, customers never negative, roll-forward holds)
- upside: all passed (cash reconciles, customers never negative, roll-forward holds)

## Read this before showing anyone

- Replace every Assumption you can with your own data before an investor sees it.
- Show downside as well as base. A plan that only works in upside is not a plan.
- If cash runs out inside the model, the raise has to cover that month plus a buffer.
