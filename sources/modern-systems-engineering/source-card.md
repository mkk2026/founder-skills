# Source card: The Modern Systems Engineering, Volume 2

| Field | Value |
|---|---|
| Title | The Modern Systems Engineering: From Code to Intelligent Systems at Scale |
| Author or publisher | "e3" (no individual author named); self-published |
| Publication information | First edition, 1 July 2026 |
| Format and length | Book in seven parts: foundations, system design, AI engineering, cloud, security, data, scaling |
| Licence / reuse terms | Copyright 2026 e3; all rights reserved assumed. Nothing reproduced. |
| Card written | 2026-12-11, from the owner's local copy |
| Page references checked against the source | No. References are to part names |

## Key concepts (original summaries)

- **Fault tolerance (System design part).** Every remote call needs a deadline shorter than the caller's remaining time budget. Retries must be bounded, jittered, limited to likely-transient errors and capped by a retry budget. Circuit breakers, bulkheads and concurrency limits turn cascading failure into bounded degradation. Fallbacks must be honest: stale catalogue data can be acceptable; claiming a payment succeeded without confirmation is not.
- **Progressive delivery (Delivery part).** Blue-green gives a clear rollback path but is hard for stateful changes; canaries expand only while guardrail signals stay healthy and need checks for rare critical flows. Old and new versions coexist during rollout, so APIs, schemas and messages must be compatible both ways. Feature flags separate deploying from exposing and need owners and removal dates. Automated response should stop expansion first and roll back only when data compatibility makes it safe.
- **Readiness review (appendix).** Questions across workload, ownership boundaries, correctness invariants, traffic limits, data operations, messaging idempotency, security, observability, delivery and recovery (RTO, RPO, runbooks, last drill).
- **Architecture decisions (appendix).** Record the measurable pressure behind a decision, alternatives rejected, new failure modes and costs, how it will be tested, rolled out and recovered, what would trigger a revisit, and who owns it long term.

## Practical applications

- A sharper production-readiness review and a rollback rule for releases.
- An architecture decision checklist for agents writing ADRs.

## Skill mapping

| Idea | Skill | Reference file |
|---|---|---|
| Timeouts, retries, isolation, honest fallbacks | ai-native-engineering | `references/production-readiness.md` |
| Progressive rollout and rollback | ai-native-engineering | `references/production-readiness.md` |
| Decision checklist | ai-native-engineering | `references/production-readiness.md` |

## Limitations and critical evaluation

- Self-published under a collective name with a very broad catalogue; authority is low. We use only practices that match well-established engineering references (it cites site-reliability and data-intensive-systems literature) and add nothing that rests on this book alone.
- Broad survey; depth varies by part.

## Attribution

Practices cross-checked with *The Modern Systems Engineering, Volume 2* (e3, 2026). Summaries are our own.
