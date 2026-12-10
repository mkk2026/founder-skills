# Delivery loops

How work moves from intent to production. The loop is the same at every size; what changes is how much is written down and where the human gates sit.

## The loop

Orient → Specify → Plan → Implement small → Verify → Review → Record → (release) → Learn from production.

Skipping a step is a decision. Say which step you skipped and why.

## Specification-driven development

A spec is the contract between the person who wants the change and whoever (human or agent) implements it. It is short and testable.

- Write acceptance criteria as observable behaviour: "Given a user without the admin role, POST /invoices/:id/void returns 403 and the invoice is unchanged."
- Include non-goals. Agents expand scope to fill ambiguity.
- Name constraints: performance budgets, data that must not leave a region, compatibility with an existing API.
- List open questions explicitly; do not let an agent answer them silently in code.
- Acceptance criteria become tests. If a criterion cannot be tested, rewrite it.

## Slicing

Good slices:
- leave the system deployable after each one;
- can be verified alone;
- test the riskiest assumption first (the unknown API, the migration, the performance limit);
- separate refactors from behaviour changes, so each diff has one purpose.

Useful patterns: walking skeleton first (thin end-to-end path), expand–migrate–contract for schema and API changes, feature flags for incomplete user-facing work, strangler pattern to replace a component gradually instead of rewriting it.

## Test strategy

- Start from risk: what failure would hurt users, data or money most? Test that first and most.
- Unit tests for logic, integration tests for boundaries (database, queues, external APIs), a few end-to-end tests for the critical journeys.
- A test must fail when the behaviour is wrong. After writing it, break the code on purpose once, or write the test before the code.
- Do not mock what you are trying to verify. A test that mocks the database cannot prove a query works.
- Flaky tests are defects. Quarantining one is a decision to record, with an owner.
- Coverage numbers describe lines executed, not behaviour verified.

## Evaluation-driven development (AI features)

When the product itself uses a model:
- Build an evaluation set before tuning prompts or models: representative inputs, expected properties of outputs, and known hard cases.
- Measure with the same set before and after every change; keep results with the version that produced them.
- Grade with code where possible (format, facts, safety rules); use a model grader only with a written rubric and spot-check it by hand. A model grading its own family's output is not independent evidence.
- Track cost and latency alongside quality.
- Treat model and prompt changes as releases: versioned, reviewed, reversible.

## CI/CD

- CI runs on every change: build, lint, type check, tests, dependency and secret scanning. Keep it fast enough that people do not bypass it.
- The artefact that was tested is the artefact that is deployed. Pin dependencies with lockfiles; build images from pinned bases.
- CI must use the same runtime versions as production. A green build on a different runtime is a Claim about production, not evidence.
- Deployments are repeatable from version control, with a rollback path tested before it is needed.
- Production deployment is R2: it needs a named human approval unless the user has set up and approved an automated policy for it.

## Small change vs project, side by side

| | Small change | Project |
|---|---|---|
| Written intent | One sentence plus the check | `templates/spec.md` |
| Decisions | In the change report | `templates/adr.md` for each significant one |
| Plan | Implicit | Ordered slices with verification and rollback |
| Human gates | Review of the diff | Spec, plan, each R2 step, readiness review |
| Record | Change report | Spec, ADRs, instructions-file updates, runbooks |
