# Production-readiness review

Readiness is a claim about how a system behaves under real users, real data and real failures. Compiling, a green CI run or passing tests are necessary and never sufficient.

For each item record: status (met / not met / not applicable / unknown), the evidence and its grade (repository fact, command output, unverified external config), and the owner of any gap. "Unknown" is a valid answer and blocks a "ready" verdict for anything rated critical.

## Correctness
- Critical user journeys have automated tests that run in CI against the production runtime version.
- Known defects are listed with severity; none critical are open.

## Security
- Authentication and authorisation are enforced on every route and job, including admin and internal ones. Tenant isolation verified for multi-tenant data.
- Configuration defaults are safe: debug off, permissive CORS off, default credentials removed, secure cookie flags, TLS enforced.
- Secrets are not in the repository or images; they come from a secret store and can be rotated.
- Dependencies are pinned and scanned; known critical vulnerabilities have a decision.
- Input handling covers injection, file upload, SSRF and deserialisation where relevant.
- A threat model exists for the main data flows (`security-review.md`).

## Data
- Schema migrations are reversible or have a tested forward fix; they were run against production-like data volume.
- Backups exist, run automatically, and a restore has been tested, with the time it took recorded.
- Personal data is minimised, retention is defined, and deletion requests can be honoured.

## Reliability
- Timeouts, retries with backoff and idempotency on external calls and job handlers.
- Graceful degradation when a dependency is down.
- Capacity: expected load measured or estimated with stated assumptions; the first bottleneck is known.
- Single points of failure listed with a decision for each.

## Failure handling (detail)
- Every remote call has a deadline shorter than the caller's remaining time budget, and the budget is passed downstream.
- Retries are bounded, jittered, limited to errors likely to be transient, and capped by a retry budget so callers cannot overwhelm a recovering dependency.
- Circuit breakers, separate resource pools and concurrency limits keep one failing dependency from taking down the rest.
- Fallbacks are honest: serving stale read-only data can be fine; reporting an unconfirmed payment, write or send as successful is not.
- Failure behaviour (latency, lost connections, killed instances, queue backlog) is tested against a stated hypothesis before an incident tests it.

## Observability
- Structured logs without secrets or unnecessary personal data.
- Metrics for traffic, errors, latency and saturation on critical paths.
- Alerts that page a person for user-visible failure, with a runbook link. Alerts that nobody acts on are removed.
- Errors are captured with enough context to debug.

## Operations
- Deployment is automated and reproducible; rollback is documented and has been exercised.
- Runbooks for the likely incidents. An on-call owner exists, even if it is the founder.
- Environment parity: staging matches production in runtime, configuration shape and dependency versions, or the differences are listed.

## Release and rollback
Every change that reaches users has a written rollback before it ships:
- **Exposure:** how it reaches users (all at once, canary cohort, feature flag, blue-green) and the guardrail signals that must stay healthy to widen it.
- **Stop rule:** the numeric threshold that halts expansion (for example error rate or p95 latency above the pre-release baseline by a stated margin, or any failed domain check). Halting expansion comes first; rolling back comes second, once data compatibility makes it safe.
- **Compatibility:** old and new versions run side by side during rollout, so schemas, APIs, caches and messages work both ways. Schema changes go expand, migrate, contract, each step separately reversible.
- **Rollback steps:** the exact action, who can take it, how long it takes, and what cannot be undone (sent messages, charged payments, deleted data). Irreversible effects are R2 and need approval before release.
- **Flags:** every feature flag has an owner and a removal date.

## Disaster recovery
- Recovery point and recovery time objectives are stated and match what the business can tolerate.
- The restore and failover steps have been run at least once.

## Readiness questions by area
Workload (reads, writes, bursts, latency, retention) · ownership of each service and dataset · correctness invariants and acceptable staleness · traffic limits and overload behaviour · partitions, replicas, backups and restores · idempotent consumers, dead-letter queues and replay · identities, permissions, tenants, secrets and audit evidence · objectives, traces and deploy markers · compatibility and rollback verification · recovery objectives, runbooks, owners and the date of the last drill.

## Architecture decision checklist
Record in the decision record: the measurable pressure that justifies the change; alternatives and why they lost; new failure modes, costs and operating duties; how it will be tested, rolled out and recovered; which assumptions would reopen it; who owns migration, operation and eventual removal.

Sources: practices cross-checked with `sources/modern-systems-engineering/` and established reliability literature.

## Verdict

- **Ready:** every critical item met with Observed evidence.
- **Ready with accepted risks:** gaps listed, each with an owner, a deadline and the user's explicit acceptance.
- **Not ready:** any critical item not met or unknown.

The verdict is a recommendation. Going live is R2 and is the user's decision.
