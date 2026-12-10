#!/usr/bin/env bash
# Remove skills that scripts/install.sh installed.
#
# Takes the same --target, --scope, --project, --dest, --skill, --agents-md
# and --dry-run options as install.sh. A folder is removed only if it holds
# the marker file install.sh writes, so a copy you installed by hand, or a
# different skill with the same name, is left alone unless you pass --force.
# Backups in skills-backups/ are never touched.
#
# Exit codes: 0 done, 1 something was skipped, 2 bad usage.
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
status=0

die() { echo "uninstall: $*" >&2; exit 2; }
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
    -h|--help) sed -n '2,10p' "$0" | sed 's/^# \{0,1\}//'; exit 0 ;;
    *) die "unknown option: $1" ;;
  esac
done

[ "$scope" = "user" ] || [ "$scope" = "project" ] || die "--scope must be user or project"
[ ${#targets[@]} -gt 0 ] || targets=("all")
if [ "$scope" = "project" ]; then base="$(cd "$project" && pwd)"; else base="$HOME"; fi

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

if [ ${#skills[@]} -eq 0 ]; then
  for d in "$REPO_ROOT"/skills/*/; do
    [ -f "$d/SKILL.md" ] && skills+=("$(basename "$d")")
  done
fi

for dir in "${dirs[@]}"; do
  for s in "${skills[@]}"; do
    target="$dir/$s"
    if [ ! -e "$target" ] && [ ! -L "$target" ]; then
      echo "none  $target"
      continue
    fi
    if [ ! -f "$target/$MARKER" ] && [ "$force" -ne 1 ]; then
      echo "skip  $target (not installed by install.sh; pass --force to remove it anyway)"
      status=1
      continue
    fi
    run rm -rf "$target"
    echo "gone  $target"
  done
done

if [ -n "$agents_md" ] && [ -f "$agents_md" ]; then
  if [ "$dry" -eq 1 ]; then
    echo "would: remove pointer block from $agents_md"
  else
    tmp_md="$agents_md.tmp.$$"
    awk -v b="$BLOCK_BEGIN" -v e="$BLOCK_END" '
      $0 == b { skip = 1; next }
      $0 == e { skip = 0; next }
      !skip { print }
    ' "$agents_md" >"$tmp_md"
    mv "$tmp_md" "$agents_md"
    echo "ok    pointer block removed from $agents_md"
  fi
fi

exit "$status"
