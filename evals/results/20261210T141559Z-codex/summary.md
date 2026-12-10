# Activation run: codex, 20261210T141559Z

- Mode: isolated (only this pack installed)
- Model: gpt-6-luna
- Cases: 2 (1 should load a skill, 1 should not)
- Pass 1, fail 1, error 0
- Should load, did: 0 of 1
- Should not load, did not: 1 of 1

| Case | Expect | Status | Detail |
|---|---|---|---|
| pos-idea-worth-building | founders-strategy | fail | not loaded (got: none) |
| neg-haiku | none | pass | no pack skill loaded |
