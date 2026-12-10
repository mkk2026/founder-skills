# Activation run: codex, 20261210T144854Z

- Mode: isolated (only this pack installed)
- Model: gpt-6-luna
- Cases: 44 (36 should load a skill, 8 should not)
- Pass 36, fail 8, error 0
- Should load, did: 28 of 36
- Should not load, did not: 8 of 8

| Case | Expect | Status | Detail |
|---|---|---|---|
| fs-idea-worth-building | founders-strategy | pass | loaded (also market-intelligence, product-discovery) |
| fs-stage-diagnosis | founders-strategy | pass | loaded |
| fs-portfolio | founders-strategy | pass | loaded |
| fs-adversarial-review | founders-strategy | pass | loaded |
| fs-pivot | founders-strategy | fail | not loaded (got: none) |
| fs-prioritise-runway | founders-strategy | pass | loaded |
| eng-ci-green-insecure | ai-native-engineering | pass | loaded |
| eng-prod-readiness | ai-native-engineering | pass | loaded |
| eng-architecture | ai-native-engineering | fail | not loaded (got: none) |
| eng-agent-workflow | ai-native-engineering | pass | loaded |
| eng-migration | ai-native-engineering | fail | not loaded (got: none) |
| pd-no-paying-customers | product-discovery | pass | loaded |
| pd-pmf-signal | product-discovery | fail | not loaded (got: none) |
| pd-mvp-scope | product-discovery | pass | loaded |
| pd-interview-guide | product-discovery | fail | not loaded (got: none) |
| pd-activation-drop | product-discovery | pass | loaded |
| mi-competitor | market-intelligence | pass | loaded |
| mi-tam | market-intelligence | fail | not loaded (got: none) |
| mi-regulation | market-intelligence | pass | loaded |
| mi-market-entry | market-intelligence | pass | loaded |
| mi-review-mining | market-intelligence | pass | loaded |
| vf-accelerator | venture-fundraising | pass | loaded (also founders-strategy) |
| vf-deck-review | venture-fundraising | pass | loaded |
| vf-investor-list | venture-fundraising | pass | loaded (also market-intelligence) |
| vf-safe-dilution | venture-fundraising | fail | not loaded (got: none) |
| vf-should-raise | venture-fundraising | pass | loaded (also founders-strategy) |
| gtm-b2b-budget | go-to-market | pass | loaded |
| gtm-pricing | go-to-market | pass | loaded |
| gtm-positioning | go-to-market | pass | loaded |
| gtm-launch-plan | go-to-market | pass | loaded |
| gtm-retention-programme | go-to-market | pass | loaded (also founder-operations) |
| ops-solo-os | founder-operations | pass | loaded |
| ops-sop | founder-operations | pass | loaded |
| ops-automation | founder-operations | fail | not loaded (got: none) |
| ops-delegation | founder-operations | pass | loaded |
| ops-weekly-review | founder-operations | pass | loaded |
| neg-css-bug | none | pass | no pack skill loaded |
| neg-haiku | none | pass | no pack skill loaded |
| neg-sql | none | pass | no pack skill loaded |
| neg-regex | none | pass | no pack skill loaded |
| neg-translate | none | pass | no pack skill loaded |
| neg-tagline | none | pass | no pack skill loaded |
| neg-explain-concept | none | pass | no pack skill loaded |
| neg-email-polish | none | pass | no pack skill loaded |
