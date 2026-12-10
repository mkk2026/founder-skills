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

## Observability
- Structured logs without secrets or unnecessary personal data.
- Metrics for traffic, errors, latency and saturation on critical paths.
- Alerts that page a person for user-visible failure, with a runbook link. Alerts that nobody acts on are removed.
- Errors are captured with enough context to debug.

## Operations
- Deployment is automated and reproducible; rollback is documented and has been exercised.
- Runbooks for the likely incidents. An on-call owner exists, even if it is the founder.
- Environment parity: staging matches production in runtime, configuration shape and dependency versions, or the differences are listed.

## Disaster recovery
- Recovery point and recovery time objectives are stated and match what the business can tolerate.
- The restore and failover steps have been run at least once.

## Verdict

- **Ready:** every critical item met with Observed evidence.
- **Ready with accepted risks:** gaps listed, each with an owner, a deadline and the user's explicit acceptance.
- **Not ready:** any critical item not met or unknown.

The verdict is a recommendation. Going live is R2 and is the user's decision.
