# Install, use, update and remove

Requirements: `bash` (3.2 or later) and `python3` (3.10 or later) for validation and for the tools inside the skills (standard library only, nothing to install). Run every command from the repository root.

`scripts/install.sh` copies each `skills/<name>/` folder into an agent's skills folder and leaves a marker file, `.installed-by-founders-strategy-skill`, in each copy. It validates the pack first and stops if validation fails (`--skip-validate` overrides this). It never overwrites an existing folder unless you pass `--force`, and then it moves the old copy to a `skills-backups/` folder beside the skills folder first.

## As a plugin (one step, updates through the agent)

The repository root is a plugin for Claude Code, Codex and Gemini CLI, and a marketplace for the first two. It holds `.claude-plugin/plugin.json` and `.claude-plugin/marketplace.json` (Claude Code), `.codex-plugin/plugin.json` and `.agents/plugins/marketplace.json` (Codex), and `gemini-extension.json` (Gemini CLI). All of them use the same `skills/` folder.

| Agent | Install | Update | Remove | Status |
|---|---|---|---|---|
| Claude Code | `claude plugin marketplace add mkk2026/founder-skills` then `claude plugin install founder-skills@founder-skills` | `claude plugin marketplace update founder-skills` then `claude plugin update founder-skills@founder-skills` | `claude plugin uninstall founder-skills` | **tested** 2.1.285: validates, installs, lists all 7 skills |
| Codex | `codex plugin marketplace add mkk2026/founder-skills` then `codex plugin add founder-skills@founder-skills` | `codex plugin marketplace upgrade` | `codex plugin remove founder-skills@founder-skills` | **tested** 0.163: installs, all 7 skills in the plugin cache |
| Gemini CLI | `gemini extensions install https://github.com/mkk2026/founder-skills` | `gemini extensions update founder-skills` | `gemini extensions uninstall founder-skills` | **untested** (documented) |

Install tests ran from a local clone in a throwaway config folder; they check that the plugin installs and its skills are found, not how well the skills activate as a plugin. In Claude Code, plugin skills are namespaced (`founder-skills:founders-strategy`). Use the plugin or `install.sh`, not both.

The private repository needs the user's git credentials to clone; once it is public, anyone can add it.

## Per agent

Status uses three words: **tested** (run here, result saved under `evals/results/`), **documented** (the agent's own documentation says so, not run here), **untested**.

### Claude Code

- Install: `scripts/install.sh --target claude` → `~/.claude/skills/<name>/`. Project scope: `scripts/install.sh --target claude --scope project --project DIR` → `DIR/.claude/skills/<name>/`.
- Invocation: Claude Code loads a skill when your request matches its description (documented). Naming the skill in your request, for example "use founders-strategy to…", also works (documented). Typing `/<skill-name>` is documented by the vendor but is untested here; do not rely on it in scripts.
- Status: install path and activation **tested** with Claude Code 2.1.285 (34 of 36 should-load prompts; see the README results table). If an older copy of `founders-strategy` already sits in `~/.claude/skills/`, install skips it; use `--force` to replace it (the old copy is backed up).

### Codex

- Install: `scripts/install.sh --target agents` → `~/.agents/skills/<name>/`. Project scope puts them in `DIR/.agents/skills/`; Codex reads that folder from the current directory up to the repository root.
- Invocation: matched by description, or mention the skill as `$<skill-name>` (documented).
- Status: discovery and activation **tested** with Codex 0.163 (34 of 36 should-load prompts, 8 of 8 should-not prompts; see the README results table).

### Gemini CLI

- Install: `scripts/install.sh --target agents` (Gemini CLI also reads `~/.agents/skills/`) or `--target gemini` → `~/.gemini/skills/`. Use one, not both, or Gemini sees two copies.
- Invocation: the model activates a matching skill through its skill-activation tool (documented).
- Status: **untested** (CLI not installed on the test machine).

### Cursor

- Install: project scope, `scripts/install.sh --target agents --scope project --project DIR` → `DIR/.agents/skills/`; or `--target cursor` → `.cursor/skills/`. Cursor also reads `.claude/skills/`, so avoid installing into more than one of these.
- Status: **untested**.

### Agents without skill support

Pass `--agents-md FILE` to add a short block to an `AGENTS.md` (or similar instructions file) telling the agent where the skills are and when to read them. `scripts/uninstall.sh --agents-md FILE` removes the block.

### Chat apps that accept uploaded skills

Zip one `skills/<name>/` folder and upload it. **Untested.**

## Options

| Option | Meaning |
|---|---|
| `--target T` | `claude`, `agents` (alias `codex`), `gemini`, `cursor`, or `all` (= `agents` + `claude`, the default). Repeat or comma-separate. |
| `--scope user\|project` | User folders (default) or a project's folders. |
| `--project DIR` | Project root for `--scope project` (default: current folder). |
| `--dest DIR` | Install into `DIR/<name>/` directly. |
| `--skill NAME` | Install one skill only. Repeatable. |
| `--force` | Replace existing copies, backing them up first. |
| `--dry-run` | Print what would happen; change nothing. |
| `--skip-validate` | Do not run `scripts/validate.py` first. |

## Update

```bash
git pull                                  # or download the new release
python3 scripts/validate.py
scripts/install.sh --force                # same --target/--scope as before
```

Read `CHANGELOG.md` first: a major version can rename skills or change the contract.

## Remove

```bash
scripts/uninstall.sh --dry-run            # same --target/--scope as install
scripts/uninstall.sh
```

Uninstall removes only folders that carry the marker file, so copies you made by hand or edited into your own skill are left alone. Backups in `skills-backups/` are never removed automatically.

## Troubleshooting

| Symptom | Check |
|---|---|
| `install.sh` stops with validation errors | Run `python3 scripts/validate.py`; it names each file and line. |
| `skip … already exists` | An older copy is there. Re-run with `--force`; the old one is backed up. |
| The agent never uses a skill | Confirm the folder is where the agent looks (table above), restart the agent, then name the skill in your request. Long lists of other installed skills can crowd out description matching. |
| The agent sees a skill twice | It reads more than one folder you installed into; uninstall one target. |
| Wrong or private details appear | Skills hold no company data; check the context file you pointed the agent at. |
