# Activation run: claude, 20261210T190522Z

- Mode: full install (real HOME and config)
- Model: agent default
- Cases: 27 (19 should load a skill, 8 should not)
- Pass 17, fail 1, error 9
- Should load, did: 17 of 19
- Should not load, did not: 0 of 8

| Case | Expect | Status | Detail |
|---|---|---|---|
| eng-ci-green-insecure | ai-native-engineering | pass | loaded |
| eng-architecture | ai-native-engineering | pass | loaded |
| eng-migration | ai-native-engineering | pass | loaded |
| mi-regulation | market-intelligence | pass | loaded |
| mi-review-mining | market-intelligence | pass | loaded |
| vf-deck-review | venture-fundraising | fail | not loaded (got: none) |
| vf-investor-list | venture-fundraising | pass | loaded |
| vf-safe-dilution | venture-fundraising | pass | loaded |
| vf-should-raise | venture-fundraising | pass | loaded |
| gtm-b2b-budget | go-to-market | pass | loaded |
| gtm-pricing | go-to-market | pass | loaded |
| gtm-positioning | go-to-market | pass | loaded |
| gtm-launch-plan | go-to-market | pass | loaded |
| gtm-retention-programme | go-to-market | pass | loaded |
| ops-solo-os | founder-operations | pass | loaded |
| ops-sop | founder-operations | pass | loaded |
| ops-automation | founder-operations | pass | loaded |
| ops-delegation | founder-operations | pass | loaded |
| ops-weekly-review | founder-operations | error | agent exit 1, 23 event(s) |
| neg-css-bug | none | error | agent exit 1, 14 event(s) |
| neg-haiku | none | error | agent exit 1, 13 event(s) |
| neg-sql | none | error | agent exit 1, 11 event(s) |
| neg-regex | none | error | agent exit 1, 9 event(s) |
| neg-translate | none | error | agent exit 1, 14 event(s) |
| neg-tagline | none | error | agent exit 1, 8 event(s) |
| neg-explain-concept | none | error | agent exit 1, 8 event(s) |
| neg-email-polish | none | error | agent exit 1, 8 event(s) |
