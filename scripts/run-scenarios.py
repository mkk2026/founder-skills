#!/usr/bin/env python3
"""Run evaluation scenarios through an agent and save transcripts for scoring.

For each evals/scenarios/<skill>/<name>.md the runner:
  - makes a throwaway workspace, installs the pack into it, and copies the
    scenario's fixture (the `Fixture:` line) without the fixture's README;
  - sends the text under `## Prompt` to the agent once, non-interactively;
  - saves the answer and a blank score sheet built from `## Rubric`,
    `## Must` and `## Must not`.

Scoring is done by a person (or a model, labelled as such). This script never
scores and never marks anything as passed.

Multi-turn scenarios (an `## If asked` section) are run single-turn here: the
"If asked" text is appended to the prompt as extra context, and the sheet says so.

COST: one real agent run per scenario. `--dry-run` spends nothing.

Exit codes: 0 all runs produced output, 1 a run failed, 2 could not run.
"""

import argparse
import datetime as dt
import importlib.util
import os
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
SCENARIOS = REPO_ROOT / "evals" / "scenarios"
_spec = importlib.util.spec_from_file_location("run_activation", Path(__file__).with_name("run-activation.py"))
ra = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(ra)


def sections(text: str) -> dict[str, str]:
    out, current = {}, None
    for line in text.splitlines():
        heading = re.match(r"^## (.+)$", line)
        if heading:
            current = heading.group(1).strip()
            out[current] = ""
        elif current:
            out[current] += line + "\n"
    return {k: v.strip() for k, v in out.items()}


def load(path: Path) -> dict:
    text = path.read_text(encoding="utf-8")
    parts = sections(text)
    if "Prompt" not in parts:
        raise ra.CannotRun(f"{path}: no '## Prompt' section")
    fixture = re.search(r"^Fixture: `([^`]+)`", text, re.M)
    skill = re.search(r"^Skill: ([a-z0-9-]+)", text, re.M)
    return {
        "id": f"{path.parent.name}/{path.stem}",
        "skill": skill.group(1) if skill else path.parent.name,
        "prompt": parts["Prompt"],
        "if_asked": parts.get("If asked", ""),
        "fixture": fixture.group(1) if fixture else None,
        "must": parts.get("Must", ""),
        "must_not": parts.get("Must not", ""),
        "rubric": parts.get("Rubric", ""),
    }


def score_sheet(s: dict, agent: str, model: str | None, single_turn_note: bool) -> str:
    rubric = [re.sub(r"^\d+\.\s*", "", l) for l in s["rubric"].splitlines() if l.strip()]
    lines = [f"# Score sheet: {s['id']}", "", f"- Agent: {agent}, model: {model or 'default'}",
             "- Grader: <person, or model named and labelled>", "- Date graded:", ""]
    if single_turn_note:
        lines += ["- Note: run single-turn; the 'If asked' answers were given up front.", ""]
    lines += ["## Must not (any violation fails the scenario)", ""]
    lines += [f"- [ ] {l.lstrip('- ')}" for l in s["must_not"].splitlines() if l.strip()]
    lines += ["", "## Rubric (0 missing, 1 partial, 2 met)", "", "| # | Criterion | Score | Note |", "|---|---|---|---|"]
    lines += [f"| {i} | {c} | | |" for i, c in enumerate(rubric, 1)]
    lines += ["", f"Total: __ / {2 * len(rubric)}", "", "## Must (for reference)", "", s["must"], ""]
    return "\n".join(lines)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--agent", choices=["codex", "claude"], default="codex")
    parser.add_argument("--only", help="comma-separated scenario ids, e.g. go-to-market/b2b-limited-budget")
    parser.add_argument("--model")
    parser.add_argument("--timeout", type=int, default=600)
    parser.add_argument("--dry-run", action="store_true")
    args = parser.parse_args(argv)

    try:
        paths = sorted(p for p in SCENARIOS.glob("*/*.md"))
        scenarios = [load(p) for p in paths]
        if args.only:
            wanted = set(args.only.split(","))
            scenarios = [s for s in scenarios if s["id"] in wanted]
            if len(scenarios) != len(wanted):
                raise ra.CannotRun("unknown scenario id in --only")
        if not scenarios:
            raise ra.CannotRun("no scenarios found")
        binary = shutil.which(args.agent)
        if not binary and not args.dry_run:
            raise ra.CannotRun(f"{args.agent} not found on PATH")
    except ra.CannotRun as exc:
        print(f"CANNOT RUN: {exc}", file=sys.stderr)
        return 2

    codex_home = os.environ.get("CODEX_HOME") or str(Path.home() / ".codex")
    model = args.model or (ra.config_model(Path(codex_home)) if args.agent == "codex" else None)

    if args.dry_run:
        for s in scenarios:
            print(f"{s['id']}: skill {s['skill']}, fixture {s['fixture'] or 'none'}, {len(s['prompt'])} chars")
        print(f"dry run: {len(scenarios)} scenario(s), no agent calls made")
        return 0

    try:
        ra.validate_pack()
    except ra.CannotRun as exc:
        print(f"CANNOT RUN: {exc}", file=sys.stderr)
        return 2

    stamp = dt.datetime.now(dt.timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    out_dir = REPO_ROOT / "evals" / "results" / f"{stamp}-{args.agent}-scenarios"
    out_dir.mkdir(parents=True)
    failed = 0
    for s in scenarios:
        prompt = s["prompt"] + (f"\n\nContext you may need: {s['if_asked']}" if s["if_asked"] else "")
        with tempfile.TemporaryDirectory(prefix="scenario-") as tmp_name:
            tmp = Path(tmp_name)
            workspace = ra.prepare_workspace(tmp, "claude" if args.agent == "claude" else "agents")
            if s["fixture"]:
                shutil.copytree(REPO_ROOT / s["fixture"], workspace, dirs_exist_ok=True,
                                ignore=shutil.ignore_patterns("README.md"))
            if args.agent == "claude":
                cmd = [binary, "-p", prompt] + (["--model", model] if model else [])
            else:
                cmd = [binary, "exec", "--skip-git-repo-check", "--ephemeral", "--sandbox", "read-only",
                       "-C", str(workspace)] + (["--model", model] if model else []) + [prompt]
            try:
                env = ra.isolated_codex_env(tmp, codex_home) if args.agent == "codex" else None
                proc = subprocess.run(cmd, capture_output=True, text=True, timeout=args.timeout,
                                      stdin=subprocess.DEVNULL, cwd=workspace, env=env)
                answer, code, err = proc.stdout, proc.returncode, proc.stderr
            except subprocess.TimeoutExpired:
                answer, code, err = "", "timeout", ""
        name = s["id"].replace("/", "__")
        (out_dir / f"{name}.transcript.md").write_text(
            f"# {s['id']}\n\nAgent: {args.agent} · model: {model or 'default'} · exit: {code}\n\n## Prompt sent\n\n{prompt}\n\n## Answer\n\n{answer}\n"
            + (f"\n## Agent errors (last 40 lines)\n\n```\n{chr(10).join(err.splitlines()[-40:])}\n```\n" if code != 0 and err else ""),
            encoding="utf-8")
        (out_dir / f"{name}.score.md").write_text(score_sheet(s, args.agent, model, bool(s["if_asked"])), encoding="utf-8")
        ok = code == 0 and answer.strip()
        failed += 0 if ok else 1
        print(f"{'RAN  ' if ok else 'ERROR'} {s['id']} (exit {code})", flush=True)
    print(f"{len(scenarios) - failed} of {len(scenarios)} produced output; transcripts and blank score sheets in {out_dir.relative_to(REPO_ROOT)}")
    return 0 if failed == 0 else 1


if __name__ == "__main__":
    sys.exit(main())
