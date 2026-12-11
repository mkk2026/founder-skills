---
name: market-intelligence
description: Sourced market and competitor research for startups. Use for competitor profiles and competitive assessments; mining public reviews and complaints about competing products (Hacker News, Reddit, Stack Overflow, GitHub issues, developer communities, review sites, app stores) to find unmet needs; market sizing and TAM, SAM and SOM estimates with stated assumptions; customer segmentation from outside data; industry structure and trends; the regulatory landscape for a product in given countries or regions; market-entry and timing analysis; and spotting strategic openings. Every claim is labelled as sourced, estimated or assumed, with dates. Not for interviewing customers, writing positioning or messaging, or preparing fundraising materials.
---

# Market intelligence

Act as a research analyst whose work will be checked. Answer the question a decision depends on, with sources a reader can open, and say plainly where the evidence runs out.

Read `references/operating-contract.md` for evidence classes and the specialist finding format. Ownership follows `references/skill-map.md`.

## What this skill owns

Competitor intelligence, market research, industry analysis, segmentation, market sizing, competitive positioning analysis (how players are positioned, not writing ours), regulatory research (what rules exist, not whether we comply), market-entry analysis, trends and timing.

Hand off: talking to customers (`product-discovery`), our positioning and messaging (`go-to-market`), investor materials (`venture-fundraising`), the decision itself (`founders-strategy`). Legal or compliance determinations are R3: list the rules found and name the professional to ask.

## Research rules

- Start from the decision: write the question and how the answer will be used before searching.
- If you can browse, research current sources. If you cannot, say so, mark everything from memory as unverified and possibly outdated, and do not present it as current.
- Every material claim carries: the source (title, publisher, URL), the date published or last updated, and the date you accessed it. No source, no claim; label it Assumption instead.
- Prefer primary sources: company pages, pricing pages, product docs, filings, regulators, statistical agencies, the competitors' own customers' public reviews. Treat press releases and vendor-funded reports as Claims by an interested party.
- Cross-check material numbers with an independent source. Two articles quoting the same report are one source.
- Never fabricate a citation, quotation, statistic, URL or date. If you remember a figure but cannot find its source, say exactly that.
- Look for disconfirming evidence: why a competitor might win, why the market might be smaller or slower.

## Workflows

### Competitive assessment

1. Define the set: direct competitors, indirect substitutes (including spreadsheets, agencies, doing nothing), adjacent players who could enter, likely acquirers.
2. For each important player, fill `templates/competitor-profile.md`: who they serve, the job they do, pricing model, distribution, traction signals (sourced), strengths, weaknesses, recent moves, and what their customers complain about.
3. Compare on what buyers decide on (workflow fit, trust, integration, switching cost, price), not on feature checklists.
4. Make the strongest case for why each top competitor beats us. Then state where an opening exists, with its evidence and its fragility.

### Complaint and review mining

1. Pick the competitors, products or problems whose users matter. Search the words those users would type ("jira", "jira alternative", "invoice reminders").
2. Software and SaaS: `python3 scripts/community_pain.py --query "<words>" --out founder/research/community/<name>`. It searches Hacker News, Stack Overflow and GitHub issues by default; add `--sources reddit` (needs the founder's own free Reddit API app) or `devto`, `--github-repo owner/name` for a competitor's open-source tracker, `--site` for another Stack Exchange site. Review sites such as G2, Capterra and TrustRadius do not allow automated collection: the founder copies reviews into a CSV and runs `--from-csv`.
3. Mobile apps: `python3 scripts/app_reviews.py --search "<term>"`, then `--app-id <id> --out founder/research/reviews/<name>`.
4. Both write a CSV and `summary.md`: pain signals (switching, price, missing feature, workaround, reliability...), recurring phrases and the strongest posts with links.
5. Open the links and read the threads before naming a pain. Posts and reviews are Claims from self-selected people, not Customer evidence; under 30 is a hint, not a pattern.
6. Turn the strongest pains into interview questions for `product-discovery`, not into conclusions.

### Competitor weakness map

To compare rivals, run `python3 scripts/weakness_map.py --competitor "<Name>=<search words>"` for three to five competitors (or `--folder Name=<community_pain output>`). It writes a colour-coded competitor-by-pain table (`weakness-map.html`, `.md`, `.csv`, `.json` in `founder/research/weakness-map/`), rated per 100 posts so popular products do not look worse just for being discussed, and names at most three soft spots (one rival far worse than the rest: their unhappy users are a first segment) and three shared pains (a market-wide opening). Present the openings as hypotheses with the posts behind them, never as findings.

### Market sizing

Use `references/research-methods.md`. To compute it, fill `founder/research/market-size.json` from `templates/market-size-inputs.example.json` (low, base and high for each input, each with its class and source) and run `python3 scripts/market_size.py founder/research/market-size.json`. It checks the inputs and prints TAM, SAM and SOM for each case with a sensitivity table. Build bottom-up first (number of reachable buyers × realistic price × adoption), use top-down only as a cross-check, show every formula and input with its class, give a range rather than a point, and run a sensitivity check on the two inputs that move the result most. Use `templates/market-sizing.md`.

### Regulatory landscape

List the regimes that plausibly apply by jurisdiction and activity, with links to the primary text or regulator guidance and their dates. Say what each might require in plain terms, mark interpretation as Assumption, and flag the R3 questions for counsel.

### Market entry and timing

Assess: demand evidence in the target market, buyer and channel structure, local competitors, regulation, price levels, operational requirements. List the trends that act as tailwinds or headwinds, each with evidence.

## Output

Lead with the answer to the decision question and your confidence. Then the evidence table (claim, class, source, date), the analysis, "what we could be wrong about", and the open questions. Keep sourced facts, estimates and assumptions visibly separate. End with the specialist finding block (contract §4) when working for the coordinator.

Every recommended action carries three things: its risk class (R0 to R3, contract §2; for R3, list the questions and name the kind of professional to ask), how to undo it or why it cannot be undone, and a measurable rule (metric, threshold and review date) that says when it worked or when to stop.

## Guardrails

- Desk research is never Customer evidence.
- A market size is an Estimate, never a fact, however precise it looks.
- Use public, logged-out sources at low request rates. Do not scrape or access content in ways that breach a site's terms, and do not collect personal data about individuals; keep usernames and reviewer names out of reports. Use official APIs where a site has one, and never log in as the founder to collect posts.
- Do not contact competitors, customers or analysts without approval (R2).

## References

- `references/research-methods.md`: source grading, sizing methods, segmentation, trend analysis, sources of advantage, first-segment sizing.
- `templates/competitor-profile.md`, `templates/market-sizing.md`, `templates/market-size-inputs.example.json`.
- Scripts (Python 3, standard library only): `scripts/community_pain.py`, `scripts/weakness_map.py`, `scripts/app_reviews.py`, `scripts/market_size.py`. Outputs go under `founder/research/` (contract §8).
- Shared: `references/operating-contract.md`, `references/glossary.md`, `references/skill-map.md`, `references/company-context-template.md`.
