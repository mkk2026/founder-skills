# Activation run: codex, 20261210T190522Z

- Mode: isolated (only this pack installed)
- Model: gpt-6-luna
- Cases: 16 (8 should load a skill, 8 should not)
- Pass 14, fail 2, error 0
- Should load, did: 6 of 8
- Should not load, did not: 8 of 8

| Case | Expect | Status | Detail |
|---|---|---|---|
| fs-pivot | founders-strategy | pass | loaded |
| eng-architecture | ai-native-engineering | pass | loaded |
| eng-migration | ai-native-engineering | pass | loaded |
| pd-pmf-signal | product-discovery | pass | loaded |
| pd-interview-guide | product-discovery | fail | not loaded (got: none) |
| mi-tam | market-intelligence | pass | loaded |
| vf-safe-dilution | venture-fundraising | fail | not loaded (got: none) |
| ops-automation | founder-operations | pass | loaded |
| neg-css-bug | none | pass | no pack skill loaded |
| neg-haiku | none | pass | no pack skill loaded |
| neg-sql | none | pass | no pack skill loaded |
| neg-regex | none | pass | no pack skill loaded |
| neg-translate | none | pass | no pack skill loaded |
| neg-tagline | none | pass | no pack skill loaded |
| neg-explain-concept | none | pass | no pack skill loaded |
| neg-email-polish | none | pass | no pack skill loaded |
