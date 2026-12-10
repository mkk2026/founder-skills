# Codex

As of 2026-12. Check the current Codex documentation before relying on a detail.

- **Instructions file:** reads `AGENTS.md` (repository files and a user-level file in the Codex home folder).
- **Skills:** loaded from `.agents/skills/` in the repository (up to its root) and `~/.agents/skills/`; used automatically when a request matches, or invoked with `$skill-name`.
- **Headless runs:** `codex exec "<task>"`, with `--json` for an event stream, `--sandbox read-only | workspace-write | danger-full-access` to bound what commands can touch, and `-C <dir>` for the working root. Pass `--model` when the default model is not available on the account.
- **Sandboxing:** prefer `read-only` for investigation and `workspace-write` for implementation; reserve full access for externally sandboxed environments.
