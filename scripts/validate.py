#!/usr/bin/env python3
"""Validate the skill pack.

Checks in this version:
  drift        every skill holds an exact, real-file copy of each shared/*.md
  frontmatter  SKILL.md frontmatter has exactly `name` and `description`
               (the fields every agent reads), name matches the folder,
               name is lowercase-hyphenated and <= 64 chars, description
               is one line of 1-1024 chars
  portability  skill files name no single vendor's agent or product and
               use no slash-command names, so the skill reads the same in
               any agent that supports SKILL.md (except references/agent-notes/)
  links        every `references/...` or `templates/...` path a skill file
               mentions exists inside that skill (an installed skill cannot
               reach the repository)
  size         each SKILL.md body is at most 200 lines; detail belongs in
               references/
  stale        no skill keeps a generated copy of a shared file that no
               longer exists in shared/
  secrets      no credential-shaped strings anywhere in the repository
  private      no term from context-packs/private/private-terms.txt (if that
               git-ignored file exists) appears outside context-packs/private/
  coverage     when evals/ exists: every skill has at least one scenario in
               evals/scenarios/<skill>/ and at least two positive activation
               cases in evals/activation/cases.jsonl

Exit codes: 0 all checks passed, 1 problems found, 2 could not run
(missing shared/ or skills/). Exit 2 is never a pass.
"""

import argparse
import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from skillpack import REPO_ROOT, CannotRun, copy_path, shared_files, skill_dirs  # noqa: E402


def check_drift(root: Path) -> list[str]:
    problems = []
    sources = shared_files(root)
    for skill in skill_dirs(root):
        for source in sources:
            copy = copy_path(skill, source)
            rel = copy.relative_to(root)
            fix = f"edit shared/{source.name} if needed, then run scripts/sync-shared.py"
            if copy.is_symlink():
                problems.append(f"{rel}: is a symlink; an installed skill needs a real file ({fix})")
            elif not copy.is_file():
                problems.append(f"{rel}: missing ({fix})")
            elif copy.read_bytes() != source.read_bytes():
                problems.append(f"{rel}: differs from shared/{source.name} ({fix})")
    return problems


ALLOWED_KEYS = ("name", "description")
# references/agent-notes/ may name specific agents and their commands.
AGENT_NOTES = "agent-notes"
NAME_RE = re.compile(r"^[a-z0-9]+(-[a-z0-9]+)*$")
# Case-sensitive on purpose: `CLAUDE.md` / `GEMINI.md` as file names are fine,
# product names in prose are not.
VENDOR_RE = re.compile(r"\b(Claude|Anthropic|OpenAI|ChatGPT|Codex|Cursor|Gemini|Copilot|Windsurf)\b")
# A slash command: "/word" at the start of a line or after whitespace, quote or
# bracket. Paths ("references/x.md"), "and/or" and " / " separators do not match.
SLASH_RE = re.compile(r"(?:^|(?<=[\s(\"'`]))/[a-z][a-z0-9-]*(?=[\s.,;:)\"'`]|$)", re.M)


def parse_frontmatter(text: str) -> tuple[dict[str, str] | None, str]:
    """Return ({key: raw value}, error). Simple `key: value` lines only."""
    if not text.startswith("---\n"):
        return None, "does not start with a --- frontmatter block"
    end = text.find("\n---\n", 4)
    if end == -1:
        return None, "frontmatter block is not closed with ---"
    fields: dict[str, str] = {}
    for line in text[4:end].splitlines():
        if not line.strip():
            continue
        if line[0] in " \t" or ":" not in line:
            return None, f"unsupported frontmatter line (use one-line `key: value`): {line!r}"
        key, value = line.split(":", 1)
        fields[key.strip()] = value.strip()
    return fields, ""


def check_frontmatter(root: Path) -> list[str]:
    problems = []
    for skill in skill_dirs(root):
        rel = (skill / "SKILL.md").relative_to(root)
        fields, error = parse_frontmatter((skill / "SKILL.md").read_text(encoding="utf-8"))
        if fields is None:
            problems.append(f"{rel}: {error}")
            continue
        extra = sorted(set(fields) - set(ALLOWED_KEYS))
        if extra:
            problems.append(f"{rel}: only name and description are portable; remove {', '.join(extra)}")
        name = fields.get("name", "")
        if not name:
            problems.append(f"{rel}: missing name")
        elif name != skill.name:
            problems.append(f"{rel}: name '{name}' must match folder '{skill.name}'")
        elif len(name) > 64 or not NAME_RE.match(name):
            problems.append(f"{rel}: name must be lowercase letters, digits and single hyphens, max 64")
        description = fields.get("description", "")
        if not description:
            problems.append(f"{rel}: missing description")
        elif len(description) > 1024:
            problems.append(f"{rel}: description is {len(description)} chars; max 1024")
        elif "<" in description or ">" in description:
            problems.append(f"{rel}: description must not contain angle brackets")
    return problems


def check_portability(root: Path) -> list[str]:
    problems = []
    for skill in skill_dirs(root):
        for path in sorted(skill.rglob("*.md")):
            rel = path.relative_to(root)
            if AGENT_NOTES in path.relative_to(skill).parts[:2]:
                continue  # the one place allowed to name a specific agent
            for number, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
                for match in VENDOR_RE.finditer(line):
                    problems.append(f"{rel}:{number}: names a vendor product '{match.group(0)}'; describe the tool generically")
                for match in SLASH_RE.finditer(line):
                    problems.append(f"{rel}:{number}: slash command '{match.group(0)}' only works in some agents; name the action instead")
    return problems


LINK_RE = re.compile(r"`((?:references|templates)/[A-Za-z0-9_./-]+)`")
BODY_LIMIT = 200
SHARED_MARKER = re.compile(r"Source: `shared/([A-Za-z0-9_.-]+\.md)`")
SECRET_PATTERNS = [
    ("AWS access key", re.compile(r"AKIA[0-9A-Z]{16}")),
    ("private key block", re.compile(r"-----BEGIN [A-Z ]*PRIVATE KEY-----")),
    ("GitHub token", re.compile(r"\bgh[pousr]_[A-Za-z0-9]{30,}")),
    ("Slack token", re.compile(r"\bxox[abposr]-[A-Za-z0-9-]{10,}")),
    ("API secret key", re.compile(r"\bsk-[A-Za-z0-9_-]{20,}")),
    ("Google API key", re.compile(r"\bAIza[0-9A-Za-z_-]{35}")),
    ("assigned password", re.compile(r"(?i)\b(password|passwd|secret|api_key|apikey|token)\s*[:=]\s*['\"][^'\"\s]{8,}['\"]")),
]
SKIP_DIRS = {".git", "__pycache__", "node_modules"}
PRIVATE_DIR = Path("context-packs") / "private"


def repo_text_files(root: Path):
    for path in sorted(root.rglob("*")):
        rel = path.relative_to(root)
        if any(part in SKIP_DIRS for part in rel.parts) or not path.is_file():
            continue
        if rel.parts[: len(PRIVATE_DIR.parts)] == PRIVATE_DIR.parts:
            continue
        if rel.parts[:2] == ("evals", "results") and "raw" in rel.parts:
            continue  # raw agent output: git-ignored, holds local paths
        try:
            yield rel, path.read_text(encoding="utf-8")
        except (UnicodeDecodeError, OSError):
            continue


def check_links(root: Path) -> list[str]:
    problems = []
    for skill in skill_dirs(root):
        for path in sorted(skill.rglob("*.md")):
            text = path.read_text(encoding="utf-8")
            for number, line in enumerate(text.splitlines(), 1):
                for match in LINK_RE.finditer(line):
                    target = match.group(1).rstrip(".")
                    if not (skill / target).exists():
                        problems.append(f"{path.relative_to(root)}:{number}: '{target}' does not exist in skills/{skill.name}/")
    return problems


def check_size(root: Path) -> list[str]:
    problems = []
    for skill in skill_dirs(root):
        text = (skill / "SKILL.md").read_text(encoding="utf-8")
        end = text.find("\n---\n", 4)
        body = text[end + 5 :] if text.startswith("---\n") and end != -1 else text
        lines = len(body.splitlines())
        if lines > BODY_LIMIT:
            problems.append(f"skills/{skill.name}/SKILL.md: body is {lines} lines; limit {BODY_LIMIT}, move detail to references/")
    return problems


def check_stale(root: Path) -> list[str]:
    problems = []
    current = {p.name for p in shared_files(root)}
    for skill in skill_dirs(root):
        refs = skill / "references"
        if not refs.is_dir():
            continue
        for path in sorted(refs.glob("*.md")):
            match = SHARED_MARKER.search(path.read_text(encoding="utf-8")[:400])
            if match and match.group(1) not in current:
                problems.append(f"{path.relative_to(root)}: copy of shared/{match.group(1)}, which no longer exists; delete it")
    return problems


def check_secrets(root: Path) -> list[str]:
    problems = []
    for rel, text in repo_text_files(root):
        if rel.parts[:1] == ("tests",):
            continue  # tests hold deliberately fake secrets
        for number, line in enumerate(text.splitlines(), 1):
            for label, pattern in SECRET_PATTERNS:
                if pattern.search(line):
                    problems.append(f"{rel}:{number}: looks like a {label}; remove it and rotate the real one if it was ever valid")
    return problems


def check_private(root: Path) -> list[str]:
    terms_file = root / PRIVATE_DIR / "private-terms.txt"
    if not terms_file.is_file():
        return []
    terms = [t.strip() for t in terms_file.read_text(encoding="utf-8").splitlines() if t.strip() and not t.startswith("#")]
    if not terms:
        return []
    pattern = re.compile("|".join(re.escape(t) for t in terms), re.IGNORECASE)
    problems = []
    for rel, text in repo_text_files(root):
        for number, line in enumerate(text.splitlines(), 1):
            if pattern.search(line):
                problems.append(f"{rel}:{number}: contains a private term")
    return problems


def check_coverage(root: Path) -> list[str]:
    evals = root / "evals"
    if not evals.is_dir():
        return []
    problems = []
    cases_file = evals / "activation" / "cases.jsonl"
    positives: dict[str, int] = {}
    if cases_file.is_file():
        for line in cases_file.read_text(encoding="utf-8").splitlines():
            if line.strip():
                try:
                    expect = json.loads(line).get("expect")
                except json.JSONDecodeError:
                    problems.append(f"{cases_file.relative_to(root)}: a line is not JSON")
                    continue
                if expect:
                    positives[expect] = positives.get(expect, 0) + 1
    else:
        problems.append("evals/activation/cases.jsonl: missing")
    for skill in skill_dirs(root):
        scenarios = evals / "scenarios" / skill.name
        if not scenarios.is_dir() or not any(scenarios.glob("*.md")):
            problems.append(f"evals/scenarios/{skill.name}/: no scenario")
        if positives.get(skill.name, 0) < 2:
            problems.append(f"evals/activation/cases.jsonl: fewer than 2 positive cases for {skill.name}")
    return problems


CHECKS = (
    ("drift", check_drift, "shared copies in sync"),
    ("frontmatter", check_frontmatter, "portable name/description frontmatter"),
    ("portability", check_portability, "no vendor product names or slash commands in skill files"),
    ("links", check_links, "every referenced file exists inside its skill"),
    ("size", check_size, f"every SKILL.md body within {BODY_LIMIT} lines"),
    ("stale", check_stale, "no stale shared copies"),
    ("secrets", check_secrets, "no credential-shaped strings"),
    ("private", check_private, "no private terms (skipped if no private term list)"),
    ("coverage", check_coverage, "scenarios and activation cases for every skill (skipped without evals/)"),
)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--root", type=Path, default=REPO_ROOT, help="repository root (default: this repo)")
    args = parser.parse_args(argv)
    root = args.root.resolve()

    try:
        results = [(name, fn(root), ok) for name, fn, ok in CHECKS]
        counts = (len(shared_files(root)), len(skill_dirs(root)))
    except CannotRun as exc:
        print(f"CANNOT RUN: {exc}", file=sys.stderr)
        return 2

    for check, problems, _ in results:
        for problem in problems:
            print(f"FAIL {check}: {problem}")
    total = sum(len(problems) for _, problems, _ in results)
    if total:
        print(f"{total} problem(s) found")
        return 1
    print(f"OK: {counts[1]} skill(s), {counts[0]} shared file(s)")
    for check, _, ok in results:
        print(f"OK {check}: {ok}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
