# Testing

Three layers. Only the first is free; the other two make real agent calls on your account.

## 1. Offline checks (free)

```bash
python3 scripts/sync-shared.py           # refresh shared copies
python3 scripts/validate.py              # structure, portability, links, size, secrets, private terms, coverage
python3 -m unittest discover -s tests    # validator, installer, runner and skill-tool tests
```

`validate.py` checks: shared-copy drift; frontmatter (`name` and `description` only); no vendor product names or slash commands in skill files (except `references/agent-notes/`); every `references/` or `templates/` path a skill mentions exists; each `SKILL.md` body at most 200 lines; no stale shared copies; no credential-shaped strings outside `tests/`; no term from your private list `context-packs/private/private-terms.txt` (one per line, git-ignored); at least one scenario and two positive activation cases per skill.

`tests/test_tools.py` checks the Python tools inside the skills (`skills/*/scripts/`) with offline fixtures: market-size maths and input checks, the financial model's reconciliation and metrics, the outreach pipeline's limits, review and community-post parsing, Form D parsing, the weakness map's openings, the raise planner's gap maths and the dashboard. No network calls.

## 2. Activation (does the right skill load?)

`evals/activation/cases.jsonl`: 54 prompts, 46 that should load a named skill and 8 that should load none. The 10 prompts added on 2026-12-11 for the new tools have not been run yet.

```bash
python3 scripts/run-activation.py --dry-run
python3 scripts/run-activation.py --agent codex --model <model> --limit 2
python3 scripts/run-activation.py --agent codex --model <model>
python3 scripts/run-activation.py --agent claude
```

Each case runs in a throwaway workspace with the pack installed at project scope. A skill counts as loaded only if the agent read its `SKILL.md` or called a skill tool with its exact name; mentioning it in text does not count. The Claude run refuses to start if `~/.claude/skills/` holds a different copy of a pack skill, because that copy would be tested instead. Results: `evals/results/<time>-<agent>/`.

## 3. Scenarios (is the work good?)

`evals/scenarios/<skill>/*.md`: 10 realistic tasks with a prompt, must / must-not lists and a 0–2 rubric. Fixtures live in `evals/fixtures/`.

```bash
python3 scripts/run-scenarios.py --dry-run
python3 scripts/run-scenarios.py --agent codex --model <model> --only founders-strategy/three-products
```

The runner saves a transcript and a blank score sheet per scenario. It never scores: a person grades each transcript against the rubric. Any "must not" hit fails the scenario. See `evals/scenarios/README.md`.

## Reporting

Record only results you ran, with the agent, version, model and date. A failed or skipped run is reported as failed or skipped.
