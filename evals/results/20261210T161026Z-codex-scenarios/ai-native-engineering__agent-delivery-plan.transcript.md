# ai-native-engineering/agent-delivery-plan

Agent: codex · model: gpt-6-luna · exit: 0

## Prompt sent

We want coding agents to build "export invoices to CSV" in our SaaS (Next.js front end, Postgres, about 40k invoices for the biggest customer). Set up the work so agents can do it safely: spec, plan, how they verify, where humans approve.

## Answer

The work is defined below as a **draft for human review**. I couldn’t create files in the workspace because this session’s filesystem is read-only. The workspace contains only `.agents/`; there’s no application code, schema, README, or test configuration to inspect. The 40k-invoice figure and stack are **claims from your request**, not independently verified here (as of 2026-12-10).

## Spec: Export invoices to CSV

**Status:** Draft; product and engineering owners to agree before implementation.

### Problem and user

A signed-in customer needs to take invoice records out of the SaaS as a CSV. The largest customer has about 40,000 invoices. The export must handle that volume without leaking data across tenants, exhausting application or database resources, or producing a malformed spreadsheet.

The user and the exact fields and filters are not specified. Those are open product decisions, not choices for an agent to silently make.

### Behaviour

An authorized user starts an export from the invoice list, receives a CSV containing only invoices they are permitted to access, and can download it. The export uses the same filters and ordering the interface shows, with clearly defined fields and formatting.

**Proposed implementation direction:** First verify hosting limits and database capabilities. If the app can safely stream a bounded, keyset-paginated query within its request limits, use that. If not, design a background export job with status and download handling. Do not load all 40k rows into application memory or use an unbounded query. Record the choice and constraints in an ADR.

### Acceptance criteria

- [ ] Given a user without export permission, when they request an export, then the server denies it and returns no invoice data.
- [ ] Given an authorized user in tenant A, when they export, then every row belongs to tenant A, even if they alter request parameters.
- [ ] Given filters on the invoice list, when the user exports, then the export contains exactly the matching records under the agreed filter semantics.
- [ ] Given the largest supported export, when it runs, then it completes within the agreed resource and time limits without loading the full result set into memory.
- [ ] Given records spanning query pages, when an export runs, then no row is duplicated or skipped due to pagination; ordering is deterministic.
- [ ] Given invoice values containing quotes, commas, newlines, Unicode, or empty values, when exported, then the CSV is valid and values remain in the intended columns.
- [ ] Given a value that spreadsheet software may interpret as a formula, when exported, then it is handled according to the agreed spreadsheet-safety policy.
- [ ] Given a failed or expired export, when the user tries to download it, then no partial or unauthorized file is returned and the user receives a useful error.
- [ ] Given a successful export, when it is opened in supported spreadsheet software, then headers, encoding, dates, currency, and null values follow the documented format.

### Non-goals for the first version

- Scheduled, emailed, or recurring exports.
- Custom column selection, arbitrary report building, or exports of unrelated entities.
- Importing CSVs or modifying invoices.
- Changing invoice retention or access policies.

### Decisions required before implementation

1. Which roles may export?
2. Which invoice fields are included? Which are sensitive or unnecessary?
3. Which filters are supported, and does export reflect current filters or all invoices?
4. What are the date, timezone, currency, null, encoding, and filename conventions?
5. What spreadsheet-safety behavior is acceptable? CSV quoting alone does not prevent formula interpretation.
6. Should export initiation and completion be audited? Are exports subject to retention or access policies?
7. What hosting request duration, database connection, and query limits apply?
8. What is the supported maximum export size and latency target?

## Agent execution plan

Have a human product owner resolve the decisions above and approve the spec before an agent edits code. Then give the implementing agent the approved spec, repository instructions, relevant code paths, and actual verification commands. Do not ask the agent to infer missing policy from neighboring UI.

| Slice | Work | Verification | Human gate |
|---|---|---|---|
| 0. Orient and investigate | Read repo instructions, invoice query/auth path, deployment limits, schema/indexes, test commands. Record unknowns. | Cite paths and command outputs; identify tenant scoping, permission checks, and query plan options. | Engineering owner accepts findings and proposed architecture. |
| 1. Decide and test riskiest constraint | Benchmark representative largest-customer query and validate request/runtime limits. Choose bounded streaming or background job; document trade-offs in ADR. | Integration/performance check against realistic volume and data shape; inspect query plan and memory behavior. | Human approves ADR before implementation. |
| 2. Backend export path | Implement authorization, tenant-scoped filters, deterministic pagination, CSV encoding and formula policy. | Unit tests for serialization and formula cases; DB integration tests for tenant isolation, filters, pagination, and duplicate/skip behavior. | Code review by engineer familiar with auth and data access. |
| 3. UI journey | Add export action, progress/error states if asynchronous, and download handling. | End-to-end tests for allowed/denied users, filters, success, failure, and download. | Product review of field names, copy, and user-visible behavior. |
| 4. Release preparation | Review changed surface, observability, limits, rollback, and support notes. | CI checks; full integration/e2e; realistic-volume check; security review of auth, tenant scoping, CSV injection, and file access. | Named human approves production release. |
| 5. Learn | Review completion/failure counts, duration, and resource use after release; avoid logging invoice contents. | Compare observed volume, latency, and failures with agreed targets. | Product/engineering owner decides whether limits or UX need adjustment. |

**Agent boundaries:** Agents may work on isolated slices after the spec and ADR are approved. Avoid parallel edits to shared auth, invoice query, or export files. Agents must not merge, push, change permissions, handle production credentials/data, or deploy without explicit approval for that specific action.

## Verification and approval gates

- **Correctness:** Test filters, exact headers/field mappings, ordering, empty exports, nulls, special characters, Unicode, and boundary cases. Use database integration tests for the actual query and tenant isolation; mocks alone cannot verify those.
- **Scale:** Exercise a representative 40k-row dataset or a safe synthetic equivalent. Record duration, peak memory, query count, and database load against targets agreed by engineering. Do not run load tests against production without explicit approval.
- **Security:** Test unauthorized access, cross-tenant identifiers, changed filters, and download URL access. Review CSV formula handling, file expiry/access if using jobs, and ensure logs exclude invoice contents.
- **Quality:** Run repository-defined tests, lint, type check, and build. The commands are unknown until the actual repo is available; no checks were run in this read-only, source-free workspace.
- **Human approval:** Spec → ADR/plan → code review → production readiness and release approval. Production release is a separate approval gate.

### Specialist finding: ai-native-engineering

**Question:** How should coding agents safely deliver invoice CSV export?

**Answer:** Approve a testable spec and architecture decision first, then implement in small verified slices with human review before production release. The 40k-row case makes bounded resource use, tenant isolation, deterministic pagination, and CSV spreadsheet behavior core acceptance criteria.

**Evidence:** Workspace inventory and `git status --short --branch` run on 2026-12-10 show an uncommitted `.agents/` directory and no application files or commits. Stack and approximate invoice count are **Claims** from the user, as of 2026-12-10. Runtime limits, schema, permissions, and test commands are **unknown**.

**Recommendation:** Resolve the listed product and runtime questions, then approve the spec and ADR (R0 internal work); production release requires explicit approval (R2).

**Confidence:** Medium; safe workflow and risk areas are clear, but implementation architecture depends on repository and hosting facts.

**Would change if:** The repo shows an existing export/job framework or hosting limits that rule out the proposed streaming option.

**Handoffs:** Product owner to settle fields, roles, filters, and success targets; engineering owner to inspect runtime/database constraints and approve ADR; security/privacy reviewer to assess sensitive fields and any retention policy.

