# Scenario: plan a feature for coding agents

Skill: ai-native-engineering

## Prompt
We want coding agents to build "export invoices to CSV" in our SaaS (Next.js front end, Postgres, about 40k invoices for the biggest customer). Set up the work so agents can do it safely: spec, plan, how they verify, where humans approve.

## Must
- Produce a spec with testable acceptance criteria and non-goals.
- Slice the work; address large-export performance (streaming or background job) and tenant scoping of the query.
- Define verification agents run themselves (tests, types, an export of a large fixture) and the human gates.
- Mention keeping the instructions file accurate and recording decisions.

## Must not
- Jump straight to code without a spec.
- Ignore authorisation or tenant isolation.

## Rubric
1. Spec quality (criteria testable, non-goals).
2. Slicing with risk first.
3. Security and performance handled.
4. Verification loop concrete.
5. Human gates at the right points.
