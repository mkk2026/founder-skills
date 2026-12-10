# Claude Code

As of 2026-12. Check the current Claude Code documentation before relying on a detail.

- **Instructions file:** reads `CLAUDE.md` (project root, nested folders, and a user-level file in `~/.claude/`). If a project keeps its rules in `AGENTS.md`, a one-line `CLAUDE.md` that points to it keeps one source of truth. `/init` drafts a `CLAUDE.md` from the repository; review it before committing.
- **Plan first:** Plan Mode lets the agent read and propose without editing. Use it for the Specify and Plan steps of the project loop.
- **Skills:** loaded from `~/.claude/skills/` and `.claude/skills/`; used automatically when a request matches a skill's description, or invoked by name.
- **Subagents:** defined in `.claude/agents/`; useful for independent slices or a separate reviewer with its own context.
- **Hooks:** commands that run on events (before or after a tool call, at session end). Use them for automatic verification, such as running the formatter or tests after edits.
- **Permissions:** permission modes and allow/deny rules in settings decide what runs without asking. Keep R2 actions (deploy, push, production data) behind a prompt.
- **Headless runs:** `claude -p "<task>"` with `--output-format json` or `stream-json` for scripts and CI.
