# Security review

Application security for a startup is about the few things that would hurt most, checked properly. This is engineering assistance, not a penetration test, audit or compliance opinion.

## Threat model (lightweight)

1. Draw the data flows: actors, entry points, services, data stores, third parties, trust boundaries.
2. List the assets: credentials, personal data, payment data, business secrets, availability.
3. For each boundary crossing, ask: who could spoof an identity, tamper with data, deny an action, read data they should not, exhaust the service, or gain privileges?
4. Rate each threat by impact and likelihood; note existing controls and gaps.
5. Turn the top gaps into tickets with tests that prove the fix.

## Configuration defaults

Many breaches are defaults left on. Check, per environment:
- debug and verbose error pages; admin consoles exposed; sample or default accounts;
- CORS, CSRF, cookie flags (Secure, HttpOnly, SameSite), security headers;
- storage buckets and databases reachable from the internet; default ports open;
- framework settings that differ between development and production files, and which file production actually loads (unverified external config until seen).

## Dependencies and supply chain

- Lockfiles committed and used in CI and builds. Compare declared, locked and deployed versions; a mismatch between them is a finding even when tests pass.
- Known vulnerabilities triaged by reachability, not just score.
- New dependencies justified; abandoned or single-maintainer packages on critical paths noted.
- Build pipeline permissions: what can a compromised CI job or dependency reach?

## Secrets

- Search the repository and its history for keys, tokens and passwords; a secret that was ever committed is compromised and must be rotated (rotation is R2).
- Secrets come from a store at runtime, scoped to the service that needs them.
- Never print secret values in reports; refer to them by name and location.

## Authentication and authorisation

- Every endpoint, job and admin path checks the caller; deny by default.
- Object-level checks: can user A read or change user B's records by changing an ID?
- Session lifetime, revocation, password reset and multi-factor flows.

## Data protection

- Personal and sensitive data inventoried; minimised; encrypted in transit and at rest.
- Logs and analytics do not collect what they do not need.
- Regulatory obligations (privacy, payments, health) are flagged for a qualified professional (R3); engineering records the technical controls only.

## Reporting a finding

Title, severity, evidence grade, location, how it could be exploited (in prose, no working exploit against systems you are not authorised to test), impact, fix, how to verify the fix.
