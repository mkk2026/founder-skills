# Case study: Plausible Analytics, from public data

We ran the Founder Skills tools on a real company, using only numbers the company and public sources publish. Plausible Analytics is a bootstrapped, open-source web analytics company. We picked it because it publishes its own figures.

**This is not affiliated with or endorsed by Plausible.** Nothing here is private data. Where Plausible does not publish a number, the input is marked **Assumption**, and the result should be read that way.

- Run on: 2026-12-11, macOS, Python 3, live internet.
- What ran: the seven Python tools below, for real, with no AI model in the loop. The inputs were chosen by following the skills' own workflows (market-intelligence sizing, venture-fundraising model). Agent activation was not part of this run.
- Re-run it yourself: `sh docs/case-studies/plausible/run.sh` from the repo root (about 75 seconds).

![Dashboard built from the run](images/dashboard-top.png)

[Full dashboard image](images/dashboard-full.png) · [dashboard HTML](output/dashboard.html) · [all outputs](output/)

## Inputs and where they come from

| Input | Value | Class | Source |
|---|---|---|---|
| Paying subscribers | 23,000 | Observed | plausible.io homepage, "Paying subscribers 23k", 2026-12-11 |
| Revenue per subscriber | USD 12 a month | Estimate | Plausible blog (June 2022): USD 83,637 MRR from 7,000+ subscribers, about USD 11.95 |
| Plans | USD 9 / 14 / 19 a month at 10k pageviews | Observed | plausible.io pricing, 2026-12-11 |
| Team | 11 people | Observed | plausible.io/about |
| Cost per person | USD 8,000 a month | Assumption | not disclosed |
| New subscribers | about 520 a month | Estimate | 7,000 (2022) to 23,000 (2026) is about +300 net a month, plus assumed churn |
| Monthly churn | 1.5% | Assumption | not disclosed; 2,400 teams have stayed five years or more (plausible.io/about) |
| Cash in the bank | USD 500,000 | Assumption | not disclosed |
| Domains on the web | 305,348,459 | External source | Netcraft Web Server Survey, July 2026 |
| Sites using Google Analytics | 45.4% | External source | W3Techs, December 2026 |
| Share that would pay / could be won | 2% / 10% | Assumption | our guess, shown as low–high ranges |

Full input files: [assumptions.json](inputs/assumptions.json), [market-size.json](inputs/market-size.json).

## What the tools found

**1. Financial model** ([summary](output/model/summary.md)). On these inputs Plausible makes more than it spends every month, and cash grows to about USD 5.6m in three years. ARR starts at about USD 3.3m (an Estimate) and reaches USD 4.0m by month 36 in the base case, USD 5.3m in the upside.
The useful warning: **in the downside case ARR shrinks to USD 2.6m**, because new sign-ups no longer replace the customers who leave. For a company with no paid marketing, churn and word of mouth are the two numbers to watch.

**2. Raise planner** ([plan](output/raise/raise-plan.md)). **No raise needed** in any scenario. This matches what the company says about itself: "self-funded and profitable, with no outside investors" (plausible.io/about). The run also showed the planner had no good way to say this, so we added a "No raise needed" result.

**3. Market sizing** ([sizing](output/research/market-size.md)). Base case: TAM USD 23.3bn, SAM USD 466m, SOM USD 46.6m over three years (range USD 5.4m to 209m). Plausible's estimated ARR is under 1% of that SAM. The tornado chart shows the answer depends most on one Assumption: how many site owners would pay for analytics at all. That is the number to research first.

**4. Competitor weakness map** ([map](output/research/weakness-map.md)). 718 public posts from the last year (Hacker News, GitHub, Stack Overflow) about Plausible, Google Analytics, Matomo, Fathom and Umami.

![Where rivals fail their users](images/rivals.png)

- No competitor stands out as clearly worse on one pain, so the map reports **no clear opening**. That is a real result, not a failure.
- "Missing feature" is the biggest complaint for everyone, highest for Plausible (15 per 100 posts) and Umami (14).
- Leads worth an interview, from the linked posts (Claims, not proof): people pay but forget to look, and have built desktop widgets and phone apps to fix that ([Wizible](https://news.ycombinator.com/item?id=46537317), [Arbory](https://news.ycombinator.com/item?id=47653221)); some founders want analytics that tie visits to revenue ([example](https://news.ycombinator.com/item?id=49957425)); a small docs site stopped paying because the data was not worth the plan ([kairos](https://github.com/kairos-io/kairos/issues/4331)).

**The run caught a false signal.** The first run said Matomo was far worse on missing features (36 vs about 12). Reading the posts showed 59 copies of one notice ("Matomo 6 compatibility") that Matomo filed on plugin repositories. We changed the complaint miner to count a mass-filed post once and say so in its summary. Matomo dropped to 10, in line with the others.

## Limits

- Model and market figures are Estimates built on the inputs above; several are Assumptions because Plausible does not publish them. CAC is not disclosed, so the LTV/CAC and payback figures on the dashboard use an assumed USD 100 and should be ignored.
- Public posts come from people who chose to post. They show where to look, not how common a problem is.
- Fathom had only 45 posts, which is a thin sample.
