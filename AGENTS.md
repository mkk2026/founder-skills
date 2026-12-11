# Working on this repository

Instructions for any coding agent (and person) editing this skill pack.

## Layout

- `skills/<name>/` is what gets installed. Each holds `SKILL.md`, `references/` and `templates/`; some hold `scripts/` (Python 3, standard library only, no network at import, tested in `tests/test_tools.py`). Tools write to the founder's `founder/` workspace (operating contract §8), never into the skill folder.
- `shared/*.md` is the single source for the operating contract and glossary. Copies in `skills/*/references/` are generated: edit `shared/`, then run `python3 scripts/sync-shared.py`. Never edit the copies.
- `sources/` holds source cards (original summaries, page references, licence status). Never copyrighted text.
- `evals/` holds activation cases, scenarios, fixtures and saved results. `evals/fixtures/` contains deliberately insecure sample code for graders; do not "fix" it.
- `docs/` holds install, testing, examples, licensing, versioning, release and plan documents. They are not installed.
- Ownership of topics between skills: `shared/skill-map.md`.

## Rules for skill files

Skills must read the same in every agent that supports `SKILL.md`:
- Frontmatter has exactly two one-line fields: `name` (matches the folder, lowercase and hyphens) and `description` (what the skill is for, when to use it, and what it is not for; max 1024 characters).
- Do not name a specific agent, model vendor or product in skill files. Say "coding agent", "chat assistant", "the agent instructions file (`AGENTS.md` or the project's equivalent)".
- Do not tell the agent to run slash commands or vendor-specific tools. Describe the action instead.
- Keep paths relative to the skill folder (`references/x.md`). An installed skill cannot reach this repository.

- Agent-specific notes may name vendors, but only under `references/agent-notes/`.
- Keep each `SKILL.md` body within 200 lines.

`python3 scripts/validate.py` enforces these rules plus links, stale copies, secrets, private terms and eval coverage (see `docs/TESTING.md`).

## Before you finish

```bash
python3 scripts/sync-shared.py
python3 scripts/validate.py
python3 -m unittest discover -s tests
```

Report the actual output. `scripts/run-activation.py` and `scripts/run-scenarios.py` without `--dry-run` spend agent usage on the owner's account: run it only when the owner asks.

## Private material

`context-packs/private/` and `VALIDATION-REPORT.md` are git-ignored and name the owner's companies. Never copy their contents, or any company, product or customer names from them, into tracked files.

## Safety

Do not install into the owner's real skill folders, commit, push or publish without the owner's explicit go-ahead in the current conversation.
