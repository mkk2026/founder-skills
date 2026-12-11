# Operating cadence

| Rhythm | Purpose | Inputs | Output |
|---|---|---|---|
| Daily (10 min) | protect the one most important outcome | yesterday's commitments, blockers | today's outcome, decisions only the founder can make |
| Weekly (45–60 min) | inspect evidence and adjust | customer conversations, usage, pipeline, cash, delivery, incidents, experiments | stop / start / continue, next week's three priorities |
| Monthly (2 h) | check the model behind the plan | segment and channel performance, unit economics, runway, roadmap trade-offs, founder load | decisions on bets and resources (strategy questions to `founders-strategy`) |
| Quarterly (half day) | reassess direction | stage per product, market shifts, capital, team, risks | priorities and allocation for the next quarter |

## Metrics per review

Choose a few, each with a source and an owner: one customer metric (activation or retention), one commercial metric (pipeline, revenue or collections), cash and runway, one delivery or reliability metric. Show trend, not just the latest value. Vanity metrics (followers, page views, total sign-ups) only if they drive a decision.

## Work-in-progress limits

A solo founder rarely sustains more than one product in active development plus maintenance of others. State the limit explicitly and route anything over it into "paused" with a named review date.

## SOPs

Write an SOP when a task recurs, is error-prone, or must be handed over. Keep it to the steps someone new would need, with the expected output and what to do when something goes wrong. Review each SOP when it is used and something was unclear.

## Automation practice

- Automate stable, frequent, rule-based tasks first: reports, data syncs, reminders, routing.
- Every automation has an owner, a failure alert, and a manual fallback.
- Keep a register: what runs, when, what it touches, risk class, owner, last reviewed.
- Anything that acts outside the company (emails, posts, payments) keeps a human approval step unless the user has explicitly approved a standing rule for it.

## Founder bottleneck audit (monthly)

What waited on the founder this month? Which of those could be decided by a documented rule, delegated with decision rights, or automated? What genuinely needed founder judgment?

## Company hygiene (from the Startup Playbook source card)

Basic controls that protect a small company: separate company bank accounts, two people (or a documented rule) for payments above a threshold, a monthly reconciliation of bank, card and payment-processor records, a register of contracts and renewal dates, and an IP assignment for everyone who writes code or content. Any change to payment controls or permissions is R2.

## Exceptions in automations (from the Agentic Design Patterns source card)

Every automation names what it does when a step fails: retry with a limit, fall back to a safe default, or stop and alert a named owner. Log each run with inputs, outputs and the decision taken. Steps that spend money, contact customers or change records keep a human approval point unless the founder has approved a standing rule for that exact case.
