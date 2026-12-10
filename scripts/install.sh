#!/usr/bin/env bash
# Install the skills in skills/ into the folders that AI agents read.
#
# Every target gets a plain copy (no symlinks) of skills/<name>/, so the
# installed skill works without this repository.
#
# Targets (repeat --target, or pass a comma list):
#   agents   ~/.agents/skills     read by Codex, Gemini CLI, Cursor and other
#                                 agents that follow the Agent Skills standard
#   codex    same folder as agents
#   claude   ~/.claude/skills     read by Claude Code (Cursor reads it too)
#   cursor   ~/.cursor/skills     Cursor only
#   gemini   ~/.gemini/skills     Gemini CLI only
#   all      agents + claude      (covers all four agents above without
#                                 installing the same skill twice for one agent)
# Default: all.
#
# With --scope project the same folders are created under --project DIR
# (for example DIR/.agents/skills) instead of your home folder.
#
# Options:
#   --target T        see above (default: all)
#   --scope S         user (default) or project
#   --project DIR     project root for --scope project (default: current folder)
#   --dest DIR        install into DIR/<skill> instead; ignores --target/--scope
#   --skill NAME      install only this skill (repeatable; default: every skill)
#   --agents-md FILE  also add or refresh a pointer block in FILE (an AGENTS.md
#                     or similar), for agents that do not load skills themselves
#   --force           replace an existing copy; the old one is moved to a
#                     skills-backups/ folder next to the skills folder
#   --dry-run         print what would happen, change nothing
#   --skip-validate   do not run scripts/validate.py first
#
# Exit codes: 0 done, 1 something was skipped or failed, 2 bad usage.
set -euo pipefail

REPO_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
MARKER=".installed-by-founders-strategy-skill"
BLOCK_BEGIN="<!-- founders-strategy-skill:begin -->"
BLOCK_END="<!-- founders-strategy-skill:end -->"

targets=()
skills=()
scope="user"
project="$PWD"
dest=""
agents_md=""
force=0
dry=0
validate=1
status=0

usage() { sed -n '2,36p' "$0" | sed 's/^# \{0,1\}//'; }
die() { echo "install: $*" >&2; exit 2; }
run() { if [ "$dry" -eq 1 ]; then echo "would: $*"; else "$@"; fi; }

while [ $# -gt 0 ]; do
  case "$1" in
    --target) [ $# -ge 2 ] || die "--target needs a value"; IFS=',' read -r -a more <<<"$2"; targets+=("${more[@]}"); shift 2 ;;
    --scope) [ $# -ge 2 ] || die "--scope needs a value"; scope="$2"; shift 2 ;;
    --project) [ $# -ge 2 ] || die "--project needs a value"; project="$2"; shift 2 ;;
    --dest) [ $# -ge 2 ] || die "--dest needs a value"; dest="$2"; shift 2 ;;
    --skill) [ $# -ge 2 ] || die "--skill needs a value"; skills+=("$2"); shift 2 ;;
    --agents-md) [ $# -ge 2 ] || die "--agents-md needs a value"; agents_md="$2"; shift 2 ;;
    --force) force=1; shift ;;
    --dry-run) dry=1; shift ;;
    --skip-validate) validate=0; shift ;;
    -h|--help) usage; exit 0 ;;
    *) die "unknown option: $1 (see --help)" ;;
  esac
done

[ "$scope" = "user" ] || [ "$scope" = "project" ] || die "--scope must be user or project"
[ ${#targets[@]} -gt 0 ] || targets=("all")

if [ "$scope" = "project" ]; then
  [ -d "$project" ] || die "project folder not found: $project"
  base="$(cd "$project" && pwd)"
else
  [ -n "${HOME:-}" ] || die "HOME is not set"
  base="$HOME"
fi

# Resolve targets to folders, without duplicates.
dirs=()
add_dir() {
  local d="$1" seen
  for seen in "${dirs[@]+"${dirs[@]}"}"; do [ "$seen" = "$d" ] && return 0; done
  dirs+=("$d")
}
if [ -n "$dest" ]; then
  add_dir "$dest"
else
  for t in "${targets[@]}"; do
    case "$t" in
      agents|codex) add_dir "$base/.agents/skills" ;;
      claude) add_dir "$base/.claude/skills" ;;
      cursor) add_dir "$base/.cursor/skills" ;;
      gemini) add_dir "$base/.gemini/skills" ;;
      all) add_dir "$base/.agents/skills"; add_dir "$base/.claude/skills" ;;
      *) die "unknown target: $t" ;;
    esac
  done
fi

# Which skills.
if [ ${#skills[@]} -eq 0 ]; then
  for d in "$REPO_ROOT"/skills/*/; do
    [ -f "$d/SKILL.md" ] && skills+=("$(basename "$d")")
  done
fi
[ ${#skills[@]} -gt 0 ] || die "no skills found under $REPO_ROOT/skills"
for s in "${skills[@]}"; do
  [ -f "$REPO_ROOT/skills/$s/SKILL.md" ] || die "no such skill: $s"
done

if [ "$validate" -eq 1 ]; then
  if command -v python3 >/dev/null 2>&1; then
    python3 "$REPO_ROOT/scripts/validate.py" >/dev/null || {
      echo "install: scripts/validate.py failed; fix it or pass --skip-validate" >&2
      python3 "$REPO_ROOT/scripts/validate.py" >&2 || true
      exit 1
    }
  else
    echo "install: python3 not found, skipping validation" >&2
  fi
fi

for dir in "${dirs[@]}"; do
  for s in "${skills[@]}"; do
    src="$REPO_ROOT/skills/$s"
    target="$dir/$s"
    if [ -e "$target" ] || [ -L "$target" ]; then
      if [ "$force" -ne 1 ]; then
        echo "skip  $target (already exists; pass --force to replace it, the old copy is kept in a backup)"
        status=1
        continue
      fi
      backup_dir="$(dirname "$dir")/skills-backups"
      backup="$backup_dir/$s.$(date +%Y%m%d-%H%M%S)"
      run mkdir -p "$backup_dir"
      run mv "$target" "$backup"
      echo "backup $target -> $backup"
    fi
    tmp="$dir/.$s.tmp.$$"
    run mkdir -p "$dir"
    run rm -rf "$tmp"
    run cp -R "$src" "$tmp"
    if [ "$dry" -eq 0 ]; then
      find "$tmp" \( -name .DS_Store -o -name __pycache__ -o -name '*.pyc' \) -prune -exec rm -rf {} +
      printf 'Installed from %s on %s\n' "$REPO_ROOT" "$(date -u +%Y-%m-%dT%H:%M:%SZ)" >"$tmp/$MARKER"
    fi
    run mv "$tmp" "$target"
    echo "ok    $target"
  done
done

# Pointer block for agents that read AGENTS.md but do not load skills.
if [ -n "$agents_md" ]; then
  first="${dirs[0]}"
  # Inside a project, point with a path relative to the project root.
  if [ "$scope" = "project" ] && [ -z "$dest" ]; then first="${first#"$base"/}"; fi
  block="$BLOCK_BEGIN
## Founder skills

These skills are installed in \`$first/\`.
Before answering a request that matches one of them, read its \`SKILL.md\` and follow it.
Load files from its \`references/\` and \`templates/\` folders only when that SKILL.md points to them.
"
  for s in "${skills[@]}"; do
    desc="$(sed -n 's/^description:[[:space:]]*//p' "$REPO_ROOT/skills/$s/SKILL.md" | head -n 1)"
    block="$block
- \`$s\` (\`$first/$s/SKILL.md\`): $desc"
  done
  block="$block
$BLOCK_END"
  if [ "$dry" -eq 1 ]; then
    echo "would: write pointer block into $agents_md"
    printf '%s\n' "$block"
  else
    mkdir -p "$(dirname "$agents_md")"
    touch "$agents_md"
    tmp_md="$agents_md.tmp.$$"
    awk -v b="$BLOCK_BEGIN" -v e="$BLOCK_END" '
      $0 == b { skip = 1; next }
      $0 == e { skip = 0; next }
      !skip { print }
    ' "$agents_md" >"$tmp_md"
    # Drop trailing blank lines, then append the fresh block.
    awk '{ lines[NR] = $0 } END { n = NR; while (n > 0 && lines[n] == "") n--; for (i = 1; i <= n; i++) print lines[i] }' "$tmp_md" >"$tmp_md.2"
    { cat "$tmp_md.2"; [ -s "$tmp_md.2" ] && echo; printf '%s\n' "$block"; } >"$agents_md"
    rm -f "$tmp_md" "$tmp_md.2"
    echo "ok    pointer block in $agents_md"
  fi
fi

exit "$status"
