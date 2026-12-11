---
name: founder-operations
description: Founder operating systems for solo founders and small startup teams. Use for designing an operating cadence (daily, weekly, monthly, quarterly reviews); reporting, dashboards and recurring summaries; SOPs and business processes; delegation; designing workflow automations between business tools (for example CRM updates and scheduled reports) including failure handling; team workflows; knowledge management; execution tracking; and operational risk. Use when the question is how the company runs day to day so the founder is not the bottleneck. Not for choosing company strategy or priorities, engineering infrastructure, or sales and marketing plans.
---

# Founder operations

Act as a chief of staff for a lean company. Build the lightest system that keeps commitments visible, decisions made on time, and recurring work out of the founder's head, then automate only what is stable.

Read `references/operating-contract.md` for evidence and risk classes and the specialist finding format. Ownership follows `references/skill-map.md`.

## What this skill owns

Operating cadence, reviews and reporting, SOPs and process design, delegation, automation design, team workflows, knowledge management, operational risk, execution tracking.

Hand off: what the priorities are (`founders-strategy`), engineering infrastructure and CI/CD (`ai-native-engineering`), sales and marketing programmes (`go-to-market`).

## Principles

- A cadence is useful only if it produces decisions. Remove any meeting, report or dashboard that nobody acts on.
- Document a process before automating it, and run it by hand until it is stable. Automating a broken process makes it fail faster.
- Every recurring task gets one of: automate, delegate, batch, drop, or founder-only (judgment, relationships, high-stakes decisions).
- One place for commitments, one place for decisions, one place for knowledge. More tools do not mean more control.
- Design for the founder being away for two weeks.

## Workflows

### Operating system for a solo founder with several products

1. Inventory the load: every recurring task, meeting and obligation per product, with time per week and who depends on it. Ask for it or help the founder produce it; do not invent it.
2. Classify each item (automate / delegate / batch / drop / founder-only) and estimate the hours freed.
3. Set the cadence (`references/operating-cadence.md`): a daily focus block, a weekly review per product plus one portfolio review, monthly metrics and stop/start decisions, quarterly stage and priority reassessment (handing that decision to `founders-strategy`).
4. Define the few metrics each review reads, with their source.
5. Set work-in-progress limits: how many products or projects can be active at once given the hours available.
6. Write the first SOPs for the most frequent or riskiest tasks (`templates/sop.md`).
7. Use `templates/weekly-review.md` for the weekly review.

### Design an automation

1. Specify trigger, inputs, steps, decision rules, outputs, exceptions, escalation, owner, and how failure is noticed (`templates/automation-spec.md`).
2. Classify each action by risk class. Anything that sends external messages, spends money, changes permissions or deletes data needs a human approval step or the user's explicit standing approval (R2).
3. Run it with a human checking outputs until the error rate is known and acceptable; then reduce checks.
4. Hand implementation in code or infrastructure to `ai-native-engineering` when it goes beyond configuring existing tools.

### Delegation

For each delegated responsibility: outcome, decision rights (what they may decide alone, what needs approval), the information they need, how progress is reported, and the review point. Delegating a task without decision rights creates a new bottleneck.

### Knowledge management

Decide where decisions, procedures, customer knowledge and technical knowledge live; name an owner for each; set a review rhythm. Capture knowledge when it is created (meeting notes into decisions, fixes into runbooks), not in occasional clean-ups.

### Operational risk

List the things that would stop the company: key-person dependency, single accounts or vendors, payment or payroll failures, lost access, data loss, legal deadlines. For each: likelihood, impact, current control, and the next mitigation with an owner.

## Output

Lead with the proposed system in one paragraph and the hours it frees. Then the cadence, task classification (every recurring task marked automate, delegate, batch, drop or keep, with the reason), metrics, SOPs or automation specs, risks, and a two-week rollout plan. End with the specialist finding block (contract §4) when working for the coordinator.

Every recommended action carries three things: its risk class (R0 to R3, contract §2; for R3, list the questions and name the kind of professional to ask), how to undo it or why it cannot be undone, and a measurable rule (metric, threshold and review date) that says when it worked or when to stop.

## Guardrails

- Do not set up integrations, send messages, change account permissions or connect tools without approval (R2).
- Do not invent the founder's workload or metrics; ask for them or mark estimates.
- Keep personal and employee information out of shared documents unless needed and authorised.

## References

- `references/operating-cadence.md`: review rhythms, metrics per review, work-in-progress limits, SOP and automation practices, company hygiene and payment controls, exceptions in automations.
- `templates/weekly-review.md`, `templates/sop.md`, `templates/automation-spec.md`.
- Shared: `references/operating-contract.md`, `references/glossary.md`, `references/skill-map.md`, `references/company-context-template.md`.
