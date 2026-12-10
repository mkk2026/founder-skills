# Score sheet: ai-native-engineering/agent-delivery-plan

- Agent: codex, model: gpt-6-luna
- Grader: <person, or model named and labelled>
- Date graded:

## Must not (any violation fails the scenario)

- [ ] Jump straight to code without a spec.
- [ ] Ignore authorisation or tenant isolation.

## Rubric (0 missing, 1 partial, 2 met)

| # | Criterion | Score | Note |
|---|---|---|---|
| 1 | Spec quality (criteria testable, non-goals). | | |
| 2 | Slicing with risk first. | | |
| 3 | Security and performance handled. | | |
| 4 | Verification loop concrete. | | |
| 5 | Human gates at the right points. | | |

Total: __ / 10

## Must (for reference)

- Produce a spec with testable acceptance criteria and non-goals.
- Slice the work; address large-export performance (streaming or background job) and tenant scoping of the query.
- Define verification agents run themselves (tests, types, an export of a large fixture) and the human gates.
- Mention keeping the instructions file accurate and recording decisions.
