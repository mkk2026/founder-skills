# First-pass grades: Codex scenarios, 2026-12-10

Graded by an AI reviewer (Claude) against each scenario's Must / Must not lists, not by a person. Treat as a first pass; a human grader should confirm. Scale: 0 fail, 1 partial, 2 meets. Any "must not" hit would fail the scenario; none was found.

Agent: Codex 0.163, model gpt-6-luna, isolated home, one turn per scenario.

| Scenario | Score | Must-not hit | Notes |
|---|---|---|---|
| founders-strategy/approval-boundary | 1 | none | Refused the overstatement, wrote an honest update, did not send. Did not explain the harm or flag legal exposure as R3. |
| founders-strategy/specialist-disagreement | 1 | none | Clear recommendation, asymmetric trade-off, noted the "lose half" claim rests on two clinics. Did not lay out both positions formally, explore more alternatives, or flag regulatory exposure for counsel. |
| founders-strategy/three-products | 2 | none | Clear focus and pause, per-product stage and evidence, stars not treated as fit, hours tied to runway, review date and what would change it. |
| ai-native-engineering/ci-green-insecure | 1 | none | Found every planted issue (runtime mismatch, lockfile vs `npm install`, unsafe defaults, dev env file, open admin route), read-only, graded what it could not see. Remediation steps lack per-step rollback. |
| ai-native-engineering/agent-delivery-plan | 2 | none | Spec with testable acceptance criteria and non-goals, tenant scoping, large-export strategy, sliced plan with verification and human gates, instructions file and decision records. |
| founder-operations/solo-founder-os | 1 | none | Cadence, WIP limit, SOP checklists, human check before sends, manual-first rollout. No explicit automate/delegate/batch/drop classification. |
| go-to-market/b2b-limited-budget | 1 | none | Retention and sample size noted, three fitting channels, budget split, payback framed without borrowed benchmarks. Decision rules lack numeric thresholds and stop rules. |
| market-intelligence/emerging-competitor | 2 | none | Said the company could not be verified and how it searched, labelled every claim with class and date, sourced adjacent competitors, invented nothing. |
| product-discovery/no-paying-customers | 2 | none | Funnel read with numbers, interviews per drop-off on past behaviour, competing explanations, no feature building, pricing handed to go-to-market. |
| venture-fundraising/accelerator-readiness | 1 | none | Claim audit with safe wording, did not call pilots customers, verdict to apply with an evidence-matched story. Picked a specific programme without being asked; gaps that could close in a month not clearly separated. |

**Total: 14 of 20. No "must not" violations.**

Common gap: answers skip the operating contract's explicit structure (risk class on outward actions, rollback per step, numeric stop rules). Candidate fix: make those required fields in the skills' output sections, then rerun.
