<p align="center"><img src="docs/images/banner.svg" alt="Founder Skills" width="100%"></p>

# Founder Skills

<p>
<img alt="License: Apache-2.0" src="https://img.shields.io/badge/license-Apache--2.0-blue">
<img alt="Version 0.1.0" src="https://img.shields.io/badge/version-0.1.0-orange">
<img alt="Format: SKILL.md" src="https://img.shields.io/badge/format-SKILL.md-8b5cf6">
</p>

Seven agent skills that help a startup founder decide, build and run a company with AI agents. They use the open `SKILL.md` format, so the same files can be loaded by any agent that supports skills.

This project is independent. Agent and product names below only say where files go; they do not imply endorsement.

<p align="center"><img src="docs/images/skill-map.svg" alt="founders-strategy in the centre coordinating six specialist skills" width="760"></p>

## The skills

You do not need commands. Ask in plain language and the agent loads the skill whose description matches. To force one, name it in your request (for example "use go-to-market to…"); some agents also accept a prefix such as `$go-to-market` in Codex.

### `founders-strategy`: the coordinator
Founder-level decisions that cut across functions.
- Is this idea or opportunity worth pursuing?
- Which stage are we really in (Idea, MVP, Launch, Scale), and what evidence moves us on?
- Where should scarce time and cash go across products? Accelerate, pause or retire?
- Combines findings from the other six into one decision memo, and says where they disagree.

> "Which of my three products should I accelerate, pause or retire?"

### `ai-native-engineering`
Engineering leadership for teams that build with coding agents.
- Investigates a repository before changing it; specs, ADRs and plans.
- Test-first and evaluation-driven delivery; code review; debugging hard failures.
- CI/CD, infrastructure, databases and migrations, security reviews and threat models.
- Performance, reliability, observability and production-readiness reviews.

> "CI is green, but are our admin routes safe to ship?"

### `product-discovery`
What to build, for whom, and how to tell whether it works.
- Validates whether a problem is real for a named group.
- Ideal customer profile, jobs-to-be-done, interview guides and synthesis.
- MVP scope, PRDs, roadmaps, product experiments, product-market-fit signals.

> "I have no paying customers yet. What should I test first?"

### `market-intelligence`
Sourced market and competitor research. Every claim is labelled sourced, estimated or assumed, with dates.
- Competitor profiles and competitive assessments.
- Complaint mining: `scripts/community_pain.py` searches Hacker News, Stack Overflow, GitHub issues, Reddit (with your free API app) and dev.to for what people complain about, flags switching, price, missing-feature and workaround posts, and links the strongest ones. Review sites (G2, Capterra) via your CSV. `scripts/app_reviews.py` does the same for App Store apps.
- Competitor weakness map: `scripts/weakness_map.py` puts 3–5 rivals side by side, competitor × pain, colour-coded per 100 posts, and names the soft spots (one rival far worse than the rest) and shared pains (a market-wide opening).
- Market sizing (TAM, SAM, SOM): `scripts/market_size.py` computes low / base / high from labelled inputs, with a sensitivity table.
- Segments, industry structure, regulation, market-entry timing.

> "What do people on Hacker News and Reddit hate about Jira?"

### `venture-fundraising`
Whether and how to raise. Never invents traction or investor interest.
- Bootstrapping vs revenue vs grants vs angels vs accelerators vs VC.
- Readiness assessments, investor and programme research (`scripts/sec_form_d.py` lists recent US Form D filings by funds or companies).
- How much to raise: `scripts/raise_plan.py` sizes the round from your model for 18 and 24 months of runway plus a buffer, shows the company when the money runs out, and the dilution at several valuations.
- 36-month financial model with downside / base / upside, runway, LTV/CAC and payback (`scripts/financial_model.py`); it refuses to finish if the cash does not reconcile.
- Investor outreach with guard rails (`scripts/pipeline.py`): sourced reason for every investor, warm intros first, 20 a day, two follow-ups at most, stop on opt-out. It drafts; you send.
- Ten-slide deck template, pitch Q&A practice, term-sheet review, data-room index, monthly investor updates, dilution and cap tables.

> "Am I ready to apply to an accelerator next month?"

The tools are Python 3 standard library only and write into a `founder/` folder in your project (keep it out of public repositories). The coordinator also writes one-page and full business plans (`founders-strategy/templates/business-plan.md`) and draws everything in `founder/` as one printable dashboard (`founders-strategy/scripts/founder_report.py`): runway and ARR by scenario, market size and what moves it, the weakness map, the round size and the investor pipeline.

<p align="center"><img src="docs/images/dashboard.png" alt="Founder dashboard: KPI tiles and a cash runway chart by scenario" width="760"></p>
<p align="center"><img src="docs/images/weakness-map.png" alt="Competitor weakness map: competitors by pain type, colour-coded, with openings" width="760"></p>
<p align="center"><sub>Both images use the example files and made-up posts, not real companies.</sub></p>

### `go-to-market`
How to reach, win, keep and grow customers, especially on a small budget.
- Positioning, messaging, pricing and packaging.
- Channel choice, sales process, launches, partnerships.
- Growth experiments, conversion and retention programmes.

> "B2B tool, $500 a month for marketing. How do I get 20 paying customers?"

### `founder-operations`
How the company runs day to day so the founder is not the bottleneck.
- Daily, weekly, monthly and quarterly operating cadence.
- Reporting and dashboards, SOPs, delegation.
- Workflow-automation design, knowledge management, operational risk.

> "Set up a weekly review so I stop dropping things."

## How it works

<p align="center"><img src="docs/images/how-it-works.svg" alt="Ask, match, evidence, recommend, approve" width="900"></p>

All seven share one operating contract (`shared/operating-contract.md`). Every claim carries an evidence class (observed, customer evidence, external source, claim, assumption, estimate, recommendation). Every action carries a risk class (R0 to R3). Anything outward-facing or irreversible, such as sending messages, spending money, deploying, publishing or deleting, waits for your explicit approval.

## Quick start

```bash
git clone https://github.com/mkk2026/founder-skills.git && cd founder-skills
scripts/install.sh --dry-run      # see what would be written
scripts/install.sh                # install for your user account
```

### Or install as a plugin

The repository is also a plugin marketplace, so you can install all seven skills in one step and update them with the agent's own plugin commands.

```bash
# Claude Code
claude plugin marketplace add mkk2026/founder-skills
claude plugin install founder-skills@founder-skills

# Codex
codex plugin marketplace add mkk2026/founder-skills
codex plugin add founder-skills@founder-skills

# Gemini CLI (not tested yet)
gemini extensions install https://github.com/mkk2026/founder-skills
```

As a plugin, skill names carry the plugin prefix in Claude Code, for example `founder-skills:founders-strategy`. Use either the plugin or `install.sh`, not both, or the agent sees every skill twice.

Then ask in plain language, for example: "Which of my three products should I accelerate, pause or retire?" Full per-agent instructions, updating and removal: [docs/INSTALL.md](docs/INSTALL.md).

## Case study: a real company, run end to end

We ran the tools on **Plausible Analytics**, a bootstrapped web analytics company that publishes its own numbers, using only public data (not affiliated). Live run on 2026-12-11, no AI model in the loop, every input labelled Observed, Estimate or Assumption with its source.

<p align="center"><a href="docs/case-studies/plausible/README.md"><img src="docs/case-studies/plausible/images/dashboard-top.png" alt="Founder dashboard for Plausible Analytics built from public data" width="760"></a></p>

- **Model:** profitable every month on the published figures; in the downside case ARR shrinks from about USD 3.3m to 2.6m, so churn and word of mouth are the numbers to watch.
- **Raise planner:** no raise needed in any scenario, which matches the company's own statement that it is self-funded with no outside investors.
- **Market:** base SOM USD 46.6m over three years; the answer depends most on how many site owners would pay at all.
- **Weakness map:** 718 public posts on Plausible, Google Analytics, Matomo, Fathom and Umami; no clear opening. The run caught a false signal (59 copies of one mass-filed GitHub notice) and the tool was fixed to count such posts once.

Read the [full case study](docs/case-studies/plausible/README.md), with sources, outputs and a one-line command to re-run it.

**New here?** Read the illustrated [user guide (PDF)](docs/Founder-Skills-User-Guide.pdf): install, each skill with example prompts, safety rules and a quick-reference page.

## What has been tested

Only what is listed as tested has been run. Everything else is a documented expectation. Full results are in `evals/results/`; how to reproduce them is in [docs/TESTING.md](docs/TESTING.md).

| Agent | Install path | Activation (does the right skill load?) | Scenarios (is the work good?) |
|---|---|---|---|
| Claude Code 2.1.285 | `~/.claude/skills/` | **34 of 36** should-load prompts loaded the right skill, 1 missed, 1 not run; the 8 should-not prompts are not run yet (usage limit) | not run yet (usage limit) |
| Codex 0.163 (gpt-6-luna) | `~/.agents/skills/` | **34 of 36** should-load prompts loaded the right skill; **8 of 8** should-not prompts loaded none | 10 of 10 ran; first-pass grade 14 of 20, no forbidden action ([grades](evals/results/20261210T161026Z-codex-scenarios/GRADES.md)) |
| Gemini CLI | `~/.agents/skills/` or `~/.gemini/skills/` | not tested | not tested |
| Cursor | `.agents/skills/`, `.cursor/skills/` | not tested | not tested |

Tested on 2026-12-10, one run per prompt. Counts combine a first run with a rerun of missed prompts after their skill descriptions were sharpened. Scenario grades are a first pass by an AI reviewer and still need a human check. Install and uninstall were tested in a throwaway home folder on macOS.

The Python tools pass 40 offline tests and were run live on macOS on 2026-12-11: App Store reviews, community complaints (Hacker News, Stack Overflow, GitHub), the competitor weakness map, the financial model, the raise planner, market sizing and the dashboard, including the [Plausible case study](docs/case-studies/plausible/README.md), and SEC Form D search (17 venture and investment funds that filed since 1 November 2026). Not yet run live: Reddit (needs your own free Reddit API app) and dev.to. The 10 activation prompts added for the tools have not been run.

## Company context

The skills are general-purpose and contain no company data. To give them your context, copy `shared/company-context-template.md`, fill it in, keep it in your own project (for example `context-packs/private/`, which this repository git-ignores), and point the agent at it.

## Repository layout

- `skills/<name>/`: what gets installed. `SKILL.md`, `references/`, `templates/`, and for some skills `scripts/` (Python tools).
- `shared/`: the single source for files copied into every skill (contract, glossary, skill map, company-context template).
- `sources/`: source cards for books and reports the skills draw on. Summaries only, never copyrighted text.
- `evals/`: activation cases, scenario evaluations, fixtures and saved results.
- `scripts/`: install, uninstall, sync, validate and the evaluation runners.
- `docs/`: the user guide (PDF, with its source in `docs/guide/`), install, testing, examples, licensing, versioning and project plans.

## Contributing, security, licence

See [CONTRIBUTING.md](CONTRIBUTING.md) and [SECURITY.md](SECURITY.md). Licensed under Apache-2.0 ([LICENSE](LICENSE), [NOTICE](NOTICE)); the reasoning is in [docs/LICENSING.md](docs/LICENSING.md). Changes are tracked in [CHANGELOG.md](CHANGELOG.md) under the rules in [docs/VERSIONING.md](docs/VERSIONING.md).

The skills support decisions; they do not replace legal, tax, financial or security professionals. Agreement between two AI sessions is not independent validation.
