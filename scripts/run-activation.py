#!/usr/bin/env python3
"""Activation tests: does an agent load the right skill for a prompt?

Each case in evals/activation/cases.jsonl is
  {"id": ..., "prompt": ..., "expect": "<skill name>" or null}
`expect: null` means no skill from this pack may load (a negative case).

For every case the runner makes a throwaway workspace, installs the pack into
the workspace's `.agents/skills/` with scripts/install.sh, runs the agent once
non-interactively, keeps the raw event stream, and records which of this pack's
skills the agent opened.

Agents supported now:
  codex   `codex exec --json`. A skill counts as loaded when a command or
          file-read in the event stream touches `<skill>/SKILL.md`.
  claude  `claude -p --output-format stream-json`. A skill counts as loaded
          when the agent calls its skill tool with the skill's name, or reads
          `<skill>/SKILL.md`. Skills go into the workspace's `.claude/skills/`.
          Your user-level skills stay visible (the runner cannot hide them);
          the run refuses to start if a user-level skill shares a name with a
          pack skill but differs from it, because results would be ambiguous.

Isolation (default): HOME points at an empty temp folder, so only this pack's
skills are visible, and `--ignore-user-config` keeps your MCP servers and
settings out. CODEX_HOME points at a temp folder holding only a link to your
real auth.json, so your login works but your personal AGENTS.md and memories
stay out. The model is taken from the top-level `model =` line of your real
$CODEX_HOME/config.toml (override with --model), because the built-in default
model may not be available on your account. `--full-install` instead keeps your real HOME, to measure collisions
with every other skill you have installed.

COST: every case is one real agent run on your account. `--dry-run` prints the
commands and spends nothing.

Results go to evals/results/<UTC time>-<agent>/: raw/<id>.jsonl (unedited
event streams), results.jsonl, summary.md. Never edit these by hand.

Exit codes: 0 every case passed, 1 a case failed or errored, 2 could not run.
"""

import argparse
import datetime as dt
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
DEFAULT_CASES = REPO_ROOT / "evals" / "activation" / "cases.jsonl"
RESULTS_ROOT = REPO_ROOT / "evals" / "results"
# Keys in an event whose string values are commands or file paths the agent used.
ACTION_KEYS = {"command", "cmd", "path", "file_path", "filepath", "arguments", "args", "skill", "skill_name"}
# Keys whose value may be exactly a skill name (a skill tool call).
NAME_KEYS = {"skill", "skill_name", "command"}


class CannotRun(Exception):
    pass


def load_cases(path: Path) -> list[dict]:
    if not path.is_file():
        raise CannotRun(f"no cases file at {path}")
    cases, seen = [], set()
    for number, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
        if not line.strip():
            continue
        try:
            case = json.loads(line)
        except json.JSONDecodeError as exc:
            raise CannotRun(f"{path}:{number}: not JSON ({exc})") from exc
        if not isinstance(case.get("id"), str) or not isinstance(case.get("prompt"), str) or "expect" not in case:
            raise CannotRun(f"{path}:{number}: needs string id, string prompt, and expect")
        if case["id"] in seen:
            raise CannotRun(f"{path}:{number}: duplicate id {case['id']}")
        seen.add(case["id"])
        cases.append(case)
    if not cases:
        raise CannotRun(f"{path} has no cases")
    return cases


def pack_skills(root: Path) -> list[str]:
    return sorted(p.name for p in (root / "skills").iterdir() if (p / "SKILL.md").is_file())


def _action_strings(value, under_action_key=False, key=""):
    """Yield (key, string) pairs that sit under a command/path-like key, at any depth."""
    if isinstance(value, dict):
        for child_key, child in value.items():
            yield from _action_strings(child, under_action_key or child_key.lower() in ACTION_KEYS, child_key.lower())
    elif isinstance(value, list):
        for child in value:
            yield from _action_strings(child, under_action_key, key)
    elif isinstance(value, str) and under_action_key:
        yield key, value


def skills_loaded(events: list[dict], skills: list[str]) -> list[str]:
    """Names of pack skills whose SKILL.md the agent touched, in first-seen order."""
    found = []
    for event in events:
        for key, text in _action_strings(event):
            for name in skills:
                hit = f"{name}/SKILL.md" in text or (key in NAME_KEYS and text.strip().lstrip("/$") == name)
                if hit and name not in found:
                    found.append(name)
    return found


def parse_jsonl(text: str) -> tuple[list[dict], int]:
    events, bad = [], 0
    for line in text.splitlines():
        line = line.strip()
        if not line:
            continue
        try:
            event = json.loads(line)
        except json.JSONDecodeError:
            bad += 1
            continue
        if isinstance(event, dict):
            events.append(event)
    return events, bad


def judge(expect, loaded: list[str]) -> tuple[bool, str]:
    if expect is None:
        return (not loaded, "no pack skill loaded" if not loaded else f"unexpected: {', '.join(loaded)}")
    if expect in loaded:
        extra = [s for s in loaded if s != expect]
        return (True, "loaded" + (f" (also {', '.join(extra)})" if extra else ""))
    return (False, f"not loaded (got: {', '.join(loaded) or 'none'})")


def config_model(codex_home: Path) -> str | None:
    """The top-level `model = "..."` from config.toml, if any."""
    path = codex_home / "config.toml"
    if not path.is_file():
        return None
    for line in path.read_text(encoding="utf-8").splitlines():
        stripped = line.strip()
        if stripped.startswith("["):
            return None
        match = re.match(r"""model\s*=\s*["']([^"']+)["']""", stripped)
        if match:
            return match.group(1)
    return None


def codex_command(binary: str, workspace: Path, prompt: str, full_install: bool, model: str | None = None) -> list[str]:
    cmd = [binary, "exec", "--json", "--skip-git-repo-check", "--ephemeral",
           "--sandbox", "read-only", "-C", str(workspace)]
    if not full_install:
        cmd.append("--ignore-user-config")
    if model:
        cmd += ["--model", model]
    cmd.append(prompt)
    return cmd


def claude_command(binary: str, prompt: str, model: str | None = None) -> list[str]:
    cmd = [binary, "-p", "--output-format", "stream-json", "--verbose"]
    if model:
        cmd += ["--model", model]
    cmd.append(prompt)
    return cmd


def user_skill_collisions(skills: list[str]) -> list[str]:
    """Pack skills that also exist, with different content, in ~/.claude/skills."""
    clashes = []
    for name in skills:
        theirs = Path.home() / ".claude" / "skills" / name / "SKILL.md"
        ours = REPO_ROOT / "skills" / name / "SKILL.md"
        if theirs.is_file() and theirs.read_bytes() != ours.read_bytes():
            clashes.append(name)
    return clashes


def isolated_codex_env(tmp: Path, codex_home: str) -> dict:
    """Environment with a throwaway HOME and CODEX_HOME that holds only a link to the login.

    The real Codex folder also holds personal instructions (AGENTS.md) and memories,
    which would leak the tester's own projects into results and skew them.
    """
    env = dict(os.environ)
    home = tmp / "home"
    fake_codex = tmp / "codex-home"
    home.mkdir(exist_ok=True)
    fake_codex.mkdir(exist_ok=True)
    auth = Path(codex_home) / "auth.json"
    if auth.exists():
        (fake_codex / "auth.json").symlink_to(auth)
    env["HOME"] = str(home)
    env["CODEX_HOME"] = str(fake_codex)
    return env


def validate_pack() -> None:
    """Validate once before any agent call; workspaces then install with --skip-validate."""
    proc = subprocess.run([sys.executable, str(REPO_ROOT / "scripts" / "validate.py")], capture_output=True, text=True)
    if proc.returncode != 0:
        raise CannotRun("scripts/validate.py failed:\n" + proc.stdout + proc.stderr)


def prepare_workspace(tmp: Path, target: str = "agents") -> Path:
    workspace = tmp / "workspace"
    workspace.mkdir()
    # Agents look for project skills up to the repository root, so make one.
    subprocess.run(["git", "init", "-q", str(workspace)], check=True, capture_output=True)
    subprocess.run(
        ["bash", str(REPO_ROOT / "scripts" / "install.sh"), "--scope", "project",
         "--project", str(workspace), "--target", target, "--skip-validate"],
        check=True, capture_output=True, text=True,
    )
    return workspace


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--agent", choices=["codex", "claude"], default="codex")
    parser.add_argument("--cases", type=Path, default=DEFAULT_CASES)
    parser.add_argument("--ids", help="comma-separated case ids to run (default: all)")
    parser.add_argument("--limit", type=int, help="run at most N cases")
    parser.add_argument("--timeout", type=int, default=300, help="seconds per case (default 300)")
    parser.add_argument("--full-install", action="store_true", help="keep your real HOME and config (collision test)")
    parser.add_argument("--dry-run", action="store_true", help="print commands; make no agent calls")
    parser.add_argument("--binary", help="agent executable (default: the agent's name)")
    parser.add_argument("--model", help="model to use (codex default: from $CODEX_HOME/config.toml)")
    args = parser.parse_args(argv)

    try:
        cases = load_cases(args.cases)
        skills = pack_skills(REPO_ROOT)
        if not skills:
            raise CannotRun("no skills/<name>/SKILL.md in this repo")
        unknown = sorted({c["expect"] for c in cases if c["expect"]} - set(skills))
        if unknown:
            raise CannotRun(f"cases expect skills that do not exist: {', '.join(unknown)}")
        if args.ids:
            wanted = set(args.ids.split(","))
            missing = wanted - {c["id"] for c in cases}
            if missing:
                raise CannotRun(f"no such case id: {', '.join(sorted(missing))}")
            cases = [c for c in cases if c["id"] in wanted]
        if args.limit is not None:
            cases = cases[: args.limit]
        args.binary = args.binary or args.agent
        binary = shutil.which(args.binary)
        if not binary and not args.dry_run:
            raise CannotRun(f"{args.binary} not found on PATH")
        if args.agent == "claude" and not args.dry_run:
            clashes = user_skill_collisions(skills)
            if clashes:
                raise CannotRun(
                    "~/.claude/skills holds a different skill with the same name as "
                    + ", ".join(clashes)
                    + "; results would be ambiguous. Install this pack there first (scripts/install.sh --target claude --force) or remove the old copy."
                )
    except CannotRun as exc:
        print(f"CANNOT RUN: {exc}", file=sys.stderr)
        return 2

    codex_home = os.environ.get("CODEX_HOME") or str(Path.home() / ".codex")
    model = args.model or (config_model(Path(codex_home)) if args.agent == "codex" else None)

    def build_command(workspace: Path, prompt: str) -> list[str]:
        if args.agent == "claude":
            return claude_command(binary or args.binary, prompt, model)
        return codex_command(binary or args.binary, workspace, prompt, args.full_install, model)

    if args.dry_run:
        for case in cases:
            cmd = build_command(Path("<temp workspace>"), case["prompt"])
            print(f"{case['id']}: expect {case['expect'] or 'none'}")
            print("  " + " ".join(cmd[:-1]) + f" {json.dumps(case['prompt'])}")
        print(f"dry run: {len(cases)} case(s), no agent calls made")
        return 0

    try:
        validate_pack()
    except CannotRun as exc:
        print(f"CANNOT RUN: {exc}", file=sys.stderr)
        return 2

    stamp = dt.datetime.now(dt.timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    out_dir = RESULTS_ROOT / f"{stamp}-{args.agent}"
    (out_dir / "raw").mkdir(parents=True)

    results = []
    for case in cases:
        with tempfile.TemporaryDirectory(prefix="activation-") as tmp_name:
            tmp = Path(tmp_name)
            env = dict(os.environ)
            if not args.full_install and args.agent == "codex":
                env = isolated_codex_env(tmp, codex_home)
            record = {"id": case["id"], "expect": case["expect"]}
            try:
                workspace = prepare_workspace(tmp, "claude" if args.agent == "claude" else "agents")
                # stdin must be closed: codex exec waits to read extra input from it.
                proc = subprocess.run(
                    build_command(workspace, case["prompt"]),
                    env=env, capture_output=True, text=True, timeout=args.timeout,
                    stdin=subprocess.DEVNULL, cwd=workspace,
                )
                (out_dir / "raw" / f"{case['id']}.jsonl").write_text(proc.stdout, encoding="utf-8")
                if proc.stderr:
                    (out_dir / "raw" / f"{case['id']}.stderr.txt").write_text(proc.stderr, encoding="utf-8")
                events, bad = parse_jsonl(proc.stdout)
                record.update(exit_code=proc.returncode, events=len(events), unparsed_lines=bad)
                if proc.returncode != 0 or not events:
                    record.update(status="error", detail=f"agent exit {proc.returncode}, {len(events)} event(s)")
                else:
                    loaded = skills_loaded(events, skills)
                    ok, detail = judge(case["expect"], loaded)
                    record.update(loaded=loaded, status="pass" if ok else "fail", detail=detail)
            except subprocess.TimeoutExpired as exc:
                partial = exc.stdout.decode() if isinstance(exc.stdout, bytes) else (exc.stdout or "")
                (out_dir / "raw" / f"{case['id']}.jsonl").write_text(partial, encoding="utf-8")
                record.update(status="error", detail=f"timed out after {args.timeout}s")
            except subprocess.CalledProcessError as exc:
                record.update(status="error", detail=f"install failed: {exc.stderr.strip()}")
        results.append(record)
        print(f"{record['status'].upper():5} {case['id']}: {record['detail']}", flush=True)

    with (out_dir / "results.jsonl").open("w", encoding="utf-8") as handle:
        for record in results:
            handle.write(json.dumps(record) + "\n")
    counts = {s: sum(r["status"] == s for r in results) for s in ("pass", "fail", "error")}
    pos = [r for r in results if r["expect"]]
    neg = [r for r in results if not r["expect"]]
    lines = [
        f"# Activation run: {args.agent}, {stamp}",
        "",
        f"- Mode: {'full install (real HOME and config)' if args.full_install or args.agent == 'claude' else 'isolated (only this pack installed)'}",
        f"- Model: {model or 'agent default'}",
        f"- Cases: {len(results)} ({len(pos)} should load a skill, {len(neg)} should not)",
        f"- Pass {counts['pass']}, fail {counts['fail']}, error {counts['error']}",
        f"- Should load, did: {sum(r['status'] == 'pass' for r in pos)} of {len(pos)}",
        f"- Should not load, did not: {sum(r['status'] == 'pass' for r in neg)} of {len(neg)}",
        "",
        "| Case | Expect | Status | Detail |",
        "|---|---|---|---|",
    ]
    lines += [f"| {r['id']} | {r['expect'] or 'none'} | {r['status']} | {r['detail']} |" for r in results]
    (out_dir / "summary.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"pass {counts['pass']}, fail {counts['fail']}, error {counts['error']} of {len(results)}; results in {out_dir.relative_to(REPO_ROOT)}")
    return 0 if counts["pass"] == len(results) else 1


if __name__ == "__main__":
    sys.exit(main())
