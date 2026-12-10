"""Shared helpers for the skill-pack scripts. Standard library only.

A skill is any folder `skills/<name>/` that contains a `SKILL.md`.
Every `shared/*.md` file is copied, byte for byte, to
`skills/<name>/references/<same file name>`. Those names are reserved:
a skill must not keep its own reference file under a shared file's name.
"""

from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent


class CannotRun(Exception):
    """The check cannot run, which is not the same as passing."""


def shared_files(root: Path) -> list[Path]:
    folder = root / "shared"
    if not folder.is_dir():
        raise CannotRun(f"no shared/ folder under {root}")
    files = sorted(p for p in folder.glob("*.md") if p.is_file())
    if not files:
        raise CannotRun(f"shared/ under {root} has no .md files")
    return files


def skill_dirs(root: Path) -> list[Path]:
    folder = root / "skills"
    if not folder.is_dir():
        raise CannotRun(f"no skills/ folder under {root}")
    dirs = sorted(p for p in folder.iterdir() if p.is_dir() and (p / "SKILL.md").is_file())
    if not dirs:
        raise CannotRun(f"no skills/<name>/SKILL.md under {root}")
    return dirs


def copy_path(skill: Path, source: Path) -> Path:
    return skill / "references" / source.name
