# Agent system patterns

For designing systems where a model plans and acts: AI features, internal agents, automations. Pick the simplest pattern that meets the need, then add the controls it requires. Pattern names follow a published catalogue of agent design patterns (source card: `sources/agentic-design-patterns/` in the repository); the control requirements are ours.

## Choose the shape

| Need | Pattern | Use when |
|---|---|---|
| Fixed sequence of steps | Chain | The task splits into stages with a check between each. Cheapest to test. |
| Different request types | Router | Requests must go to different handlers, tools or models. Test the classifier separately. |
| Independent subtasks | Parallel, then merge | Subtasks do not depend on each other; latency matters. |
| Goal needs a plan | Planner | Steps depend on each other and are not known in advance. Cap steps and cost. |
| Distinct expertise | Multiple agents | Roles need different tools or context. Define hand-offs and one owner of the result. |
| Quality over speed | Producer plus critic | Output quality matters more than cost; use a separate critic with its own criteria. |
| Private or current facts | Retrieval with citations | Answers must come from the user's documents or fresh data. |
| Acting in the world | Tool use | The task needs data, calculation or side effects outside the model. |

Prefer a chain or router over an open-ended planner until evaluation shows the simpler shape fails.

## Controls every acting system needs

1. **Least privilege:** each tool gets the narrowest scope; read before write; no shared admin credentials.
2. **Guardrails:** validate inputs (including injected instructions in retrieved content) and outputs (format, policy, personal data) before anything leaves the system.
3. **Exception handling:** detect failures; log them; retry only transient errors, with a cap; fall back or degrade honestly; notify a person. Recovery restores state (undo partial writes), diagnoses, and escalates when self-correction fails.
4. **Human approval:** any R2 action (send, spend, publish, delete, change permissions or production) pauses for a person, showing exactly what will happen. Costly or nuanced judgements route to review.
5. **Budgets:** limits on steps, tokens, time and money per run, with a stop and report when hit. Route simple work to cheaper or faster models.
6. **Memory hygiene:** state what is remembered, for how long, and how a user deletes it; never store secrets.
7. **Evaluation and monitoring:** a fixed test set with pass thresholds before release; production tracking of quality, latency, cost and drift; compare versions before switching.

## Design review output

For each agent or automation, record: the pattern and why; tools and their scopes; R2 actions and their approval point; failure modes with handling; budgets and stop rules; the evaluation set and threshold; owner. Missing items block a "ready" verdict.
