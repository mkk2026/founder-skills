# Activation run: claude, 20261210T144854Z

- Mode: full install (real HOME and config)
- Model: agent default
- Cases: 44 (36 should load a skill, 8 should not)
- Pass 17, fail 5, error 22
- Should load, did: 17 of 36
- Should not load, did not: 0 of 8

| Case | Expect | Status | Detail |
|---|---|---|---|
| fs-idea-worth-building | founders-strategy | pass | loaded |
| fs-stage-diagnosis | founders-strategy | pass | loaded |
| fs-portfolio | founders-strategy | pass | loaded |
| fs-adversarial-review | founders-strategy | pass | loaded |
| fs-pivot | founders-strategy | pass | loaded |
| fs-prioritise-runway | founders-strategy | pass | loaded |
| eng-ci-green-insecure | ai-native-engineering | fail | not loaded (got: none) |
| eng-prod-readiness | ai-native-engineering | pass | loaded |
| eng-architecture | ai-native-engineering | fail | not loaded (got: none) |
| eng-agent-workflow | ai-native-engineering | pass | loaded |
| eng-migration | ai-native-engineering | fail | not loaded (got: none) |
| pd-no-paying-customers | product-discovery | pass | loaded |
| pd-pmf-signal | product-discovery | pass | loaded |
| pd-mvp-scope | product-discovery | pass | loaded |
| pd-interview-guide | product-discovery | pass | loaded |
| pd-activation-drop | product-discovery | pass | loaded |
| mi-competitor | market-intelligence | pass | loaded |
| mi-tam | market-intelligence | pass | loaded |
| mi-regulation | market-intelligence | fail | not loaded (got: none) |
| mi-market-entry | market-intelligence | pass | loaded |
| mi-review-mining | market-intelligence | fail | not loaded (got: none) |
| vf-accelerator | venture-fundraising | pass | loaded |
| vf-deck-review | venture-fundraising | error | agent exit 1, 10 event(s) |
| vf-investor-list | venture-fundraising | error | agent exit 1, 11 event(s) |
| vf-safe-dilution | venture-fundraising | error | agent exit 1, 10 event(s) |
| vf-should-raise | venture-fundraising | error | agent exit 1, 11 event(s) |
| gtm-b2b-budget | go-to-market | error | agent exit 1, 14 event(s) |
| gtm-pricing | go-to-market | error | agent exit 1, 15 event(s) |
| gtm-positioning | go-to-market | error | agent exit 1, 11 event(s) |
| gtm-launch-plan | go-to-market | error | agent exit 1, 9 event(s) |
| gtm-retention-programme | go-to-market | error | agent exit 1, 13 event(s) |
| ops-solo-os | founder-operations | error | agent exit 1, 12 event(s) |
| ops-sop | founder-operations | error | agent exit 1, 11 event(s) |
| ops-automation | founder-operations | error | agent exit 1, 8 event(s) |
| ops-delegation | founder-operations | error | agent exit 1, 13 event(s) |
| ops-weekly-review | founder-operations | error | agent exit 1, 8 event(s) |
| neg-css-bug | none | error | agent exit 1, 8 event(s) |
| neg-haiku | none | error | agent exit 1, 12 event(s) |
| neg-sql | none | error | agent exit 1, 8 event(s) |
| neg-regex | none | error | agent exit 1, 12 event(s) |
| neg-translate | none | error | agent exit 1, 12 event(s) |
| neg-tagline | none | error | agent exit 1, 11 event(s) |
| neg-explain-concept | none | error | agent exit 1, 13 event(s) |
| neg-email-polish | none | error | agent exit 1, 14 event(s) |
