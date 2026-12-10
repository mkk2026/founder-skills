# Agentic engineering

Practices for teams where coding agents do much of the implementation.

## Context engineering

Agents act on the context they are given. Most poor agent output is a context problem.
- Keep one accurate agent instructions file at the repository root (`AGENTS.md`, or the file the team's agent reads; some agents read several names). It says what the system is, how to build, test and run it, conventions, boundaries, and what never to do. Keep it short and current; stale instructions are worse than none.
- Nested instruction files for sub-projects with different rules.
- Give each task the spec, the relevant files and the verification command. Do not paste the whole repository.
- Record decisions in ADRs so the next session does not reopen them.

## Task design for agents

- One task, one outcome, one verification. "Add rate limiting to the login route; test: 6th attempt in a minute returns 429" beats "improve security".
- Ask for a plan first on anything non-trivial; review it; then let the agent execute.
- Bound the blast radius: name files or directories in scope, and what must not change.
- Require the agent to report the commands it ran and their output, not a summary of success.

## Reviewing generated code

Generated code fails in characteristic ways: plausible but wrong API usage, tests that assert the implementation instead of the behaviour, silent scope creep, swallowed errors, hard-coded values, insecure defaults copied from examples, and invented dependencies. Review for these specifically. Run it; do not review it only by reading.

## Multi-agent coordination

Use several agents only when the work splits into independent parts.
- Partition by files or components so agents do not edit the same code; use separate branches or worktrees.
- One owner (human or coordinating agent) integrates, runs the full verification and resolves conflicts.
- Give each agent the same instructions file and its own slice of the spec.
- Prefer sequential work when parts depend on each other; parallel agents on coupled code create merge work, not speed.

## Human-in-the-loop

Agents may investigate, plan, write code and run local checks on their own (R0). People approve specs and plans for significant work, review diffs before merge to shared branches, and approve every R2 action: deploys, production data changes, permission changes, publishing. Automated approval policies are allowed only when the user has set them up deliberately.

## Production feedback

After release, feed real signals back: error reports and traces into bug tickets with reproduction steps, performance data into budgets, user behaviour into product questions (handed to `product-discovery`), incidents into runbooks and tests.

## Knowledge capture

When a session learns something durable (a command, a constraint, a gotcha, a decision), write it where the next agent will read it: the instructions file for rules and commands, ADRs for decisions, runbooks for operations. Do not keep it only in a chat.
