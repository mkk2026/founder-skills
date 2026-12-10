# Contributing

Thank you for helping. Issues and pull requests are welcome.

## Ground rules

- Skills must work in any agent that reads `SKILL.md`. Follow the rules in `AGENTS.md`: two-field frontmatter, no vendor product names or slash commands in skill files (agent-specific notes go in `references/agent-notes/`), paths relative to the skill folder.
- Keep `SKILL.md` bodies under 200 lines. Put detail in `references/` and fill-in documents in `templates/`.
- Edit shared files only in `shared/`, then run `python3 scripts/sync-shared.py`.
- No company, customer or personal data, no credentials, and no copyrighted text. Summarise ideas in your own words and add or update a source card in `sources/` (see `sources/README.md`). Quotes, if any, must be short, attributed and necessary.
- Do not invent statistics, citations, page numbers or test results.

## Changing a skill

1. Say which skill owns the change (`shared/skill-map.md`). Cross-functional synthesis belongs to `founders-strategy`; everything else to one specialist.
2. If you change a description, add or update activation cases in `evals/activation/cases.jsonl`, including one that should *not* trigger.
3. If you change behaviour, add or update a scenario in `evals/scenarios/<skill>/`.
4. Run:
   ```bash
   python3 scripts/sync-shared.py
   python3 scripts/validate.py
   python3 -m unittest discover -s tests
   ```
5. Add a line under `Unreleased` in `CHANGELOG.md`.

In the pull request, paste the output of those commands and any activation or scenario results you ran, with agent, version and model. Say plainly what you did not test.

## Licence

Contributions are accepted under Apache-2.0, the licence of this repository.
