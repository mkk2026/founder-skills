# Source card: Agentic Design Patterns

| Field | Value |
|---|---|
| Title | Agentic Design Patterns: A Hands-On Guide to Building Intelligent Systems |
| Author or publisher | Antonio Gulli; Springer (named in the acknowledgements) |
| Publication information | 2025 (code samples dated 2025) |
| Format and length | Book, 21 pattern chapters plus appendices, with code samples |
| Licence / reuse terms | Book text: all rights reserved. Code samples state an MIT licence, but none are reproduced here. |
| Card written | 2026-12-11, from the owner's local copy |
| Page references checked against the source | No. References are to chapter numbers |

## Key concepts (original summaries)

The book catalogues recurring designs for systems in which language models plan and act. Each chapter gives a "when to use" rule. In our words:

- **Composition:** prompt chaining (fixed steps with checks between them), routing (classify the request, then send it to the right handler), parallelization (independent subtasks at once, then merge), planning (break a goal into ordered steps), and multi-agent collaboration (specialists with defined roles and hand-offs). Ch. 1–3, 6–7.
- **Quality:** reflection (a producer and a separate critic, used when quality matters more than speed or cost), reasoning techniques (step-by-step, branching, act-observe loops), and evaluation and monitoring (measure quality, latency, cost and drift in production; compare versions). Ch. 4, 17, 19.
- **Reaching the world:** tool use, knowledge retrieval over the user's own documents with citations, a standard tool protocol, and agent-to-agent communication across frameworks. Ch. 5, 10, 14, 15.
- **State:** short- and long-term memory, learning from outcomes, goal setting with measurable success criteria and progress checks. Ch. 8, 9, 11.
- **Reliability and safety:** exception handling and recovery (detect; log, retry transient errors, fall back, degrade gracefully, notify; then roll back state, diagnose, self-correct or escalate), human-in-the-loop (people review where errors are costly or judgement is nuanced), guardrails (validate inputs and outputs, restrict tools, least privilege, policy checks), resource-aware optimization (route to cheaper or faster models within a budget), and prioritization. Ch. 12, 13, 16, 18, 20.
- **Exploration:** agents that search for new information or hypotheses, used where the problem space is open. Ch. 21.

## Practical applications

- A design review for any agent or automation: which pattern, why, and which reliability and safety patterns must accompany it.
- A minimum control set for automations that take actions: error handling, an approval point for costly actions, guardrails, evaluation.

## Skill mapping

| Idea | Skill | Reference file |
|---|---|---|
| Pattern catalogue and required controls | ai-native-engineering | `references/agent-system-patterns.md` |
| Exception handling, human approval in automations | founder-operations | `references/operating-cadence.md` |

## Limitations and critical evaluation

- The author works at a large AI vendor and examples favour its frameworks; the patterns themselves are framework-neutral.
- Framework APIs in the code samples change quickly; we take the patterns, not the code.
- Several patterns overlap (planning, reasoning, goal setting); we group them by purpose.

## Attribution

Pattern names and structure adapted from Antonio Gulli, *Agentic Design Patterns* (Springer, 2025). Summaries are our own.
