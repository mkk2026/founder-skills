# Changelog

Format: [Keep a Changelog](https://keepachangelog.com/en/1.1.0/). Versions: `docs/VERSIONING.md`.

## [Unreleased]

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
