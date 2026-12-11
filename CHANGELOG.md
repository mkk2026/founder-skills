# Changelog

Format: [Keep a Changelog](https://keepachangelog.com/en/1.1.0/). Versions: `docs/VERSIONING.md`.

## [Unreleased]

### Changed (answer quality)
- Every skill's Output section now asks for a risk class, a way to undo, and a measurable stop or success rule on each recommended action, the gaps found in the first Codex scenario grading (14 of 20). Skill-specific additions: specialist disagreements laid out before the call (founders-strategy), rollback per remediation step (ai-native-engineering), automate/delegate/batch/drop/keep for every task (founder-operations), keep and stop numbers per channel (go-to-market), gaps split by whether they close within a month (venture-fundraising). Not yet re-graded.

### Changed (SEC Form D search)
- Run live for the first time on 2026-12-11: the fund search returned 17 real filings. A company search for "analytics software" returned none, because a Form D has no product description. Added `--industry` (the filing's industry group) and a hint when a search finds nothing; examples now use one-word queries.

### Added (case study)
- `docs/case-studies/plausible/`: the tools run live on public data about Plausible Analytics (not affiliated), with inputs, sources, outputs, images and `run.sh` to reproduce. Shown in the README.
- `raise_plan.py` and the dashboard now say "No raise needed" when the model never runs out of cash, and show a monthly surplus instead of a negative burn.
- `community_pain.py` counts a mass-filed post (three or more copies of the same text) once and notes it in the summary. Found when 59 copies of one notice inflated a competitor's complaints.
- Dashboard: a profitable-company headline, and a warning when downside ARR shrinks.

### Added (raise and research toolkit)
- Shared `founder/` workspace (operating contract v1.2, §8): every skill reads and writes the same files.
- `market-intelligence`: `scripts/community_pain.py` (complaints from Hacker News, Stack Overflow, GitHub issues, Reddit via the official API, dev.to, or a CSV; pain signals, phrases, strongest posts with links), `scripts/app_reviews.py` (App Store search, ratings and reviews, or CSV import; recurring complaints) and `scripts/market_size.py` (TAM/SAM/SOM, low/base/high, sensitivity, input checks).
- `venture-fundraising`: `scripts/financial_model.py` (36-month model, three scenarios, runway, LTV/CAC, payback, reconciliation checks), `scripts/pipeline.py` (investor list checks, daily batch limit, follow-up rules, status tracking), `scripts/sec_form_d.py` (SEC EDGAR Form D search; needs your name and email as the SEC user agent), `references/raise-execution.md`, and templates for the deck, pitch Q&A, outreach emails, investor list, term-sheet review, data room and investor updates.
- `founders-strategy`: one-page and full business plan template, and `scripts/founder_report.py`, a printable HTML dashboard of everything in `founder/` (runway, ARR, market size and sensitivity, weakness map, round size, investor pipeline).
- `market-intelligence/scripts/weakness_map.py`: competitor × pain heatmap with soft spots and shared pains.
- `venture-fundraising/scripts/raise_plan.py`: round size by runway and scenario, milestones at the end of the runway, dilution by valuation.
- 40 offline tests for the tools (`tests/test_tools.py`) and ten new activation prompts.

### Changed
- `docs/INSTALL.md` status lines now match the tested results.
- Sharpened six skill descriptions after activation tests missed prompts about pivots, architecture, migrations, product-market-fit signals, market sizing, regulation, review mining, SAFE dilution and automation design.
- Evaluation runners give Codex an isolated home (only a link to the login), save agent errors in scenario transcripts, and validate once per run.

### Added
- Plugin packaging: the repository installs as a Claude Code and Codex plugin marketplace (`founder-skills@founder-skills`) and as a Gemini CLI extension. Install tested on Claude Code 2.1.285 and Codex 0.163; Gemini untested.
- User guide: `docs/Founder-Skills-User-Guide.pdf` (19 pages), built from `docs/guide/guide.html`.
- Eight new source cards (Zero to One, The Startup Playbook, Agentic Design Patterns, The Modern Systems Engineering, The Forward Deployed Engineer, Claude AI Bible, Claude Code Mastery, The Claude Code Developer Playbook), written as original summaries with chapter references only. The books themselves are not in the repository.
- `founders-strategy/references/opportunity-tests.md` (seven questions, sources of advantage, start small, vetting loop, fit means paying, foundations).
- `ai-native-engineering/references/agent-system-patterns.md`, plus failure handling, release and rollback with numeric stop rules, and an architecture decision checklist in `production-readiness.md`.
- New sections in the market, go-to-market, fundraising, discovery and operations references drawn from those cards.
- First real test results for Claude Code and Codex (`evals/results/`), and first-pass scenario grades.

## [0.1.0] - not yet released

### Added
- Seven skills: `founders-strategy` (coordinator), `ai-native-engineering`, `product-discovery`, `market-intelligence`, `venture-fundraising`, `go-to-market`, `founder-operations`.
- Shared operating contract v1.1 (evidence classes, risk classes R0–R3, approval rules, specialist findings, disagreement protocol), glossary, skill map and company-context template, synced into every skill.
- Source framework (`sources/`) with a source-card template and the first card.
- `install.sh` / `uninstall.sh` for Claude Code, Codex, Gemini CLI, Cursor and project scope, with backups and a dry run.
- `validate.py` with nine checks; 54 unit tests.
- 44 activation cases, 10 scenario evaluations with an insecure-project fixture, and runners for Codex and Claude Code.
