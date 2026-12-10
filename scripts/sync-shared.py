#!/usr/bin/env python3
"""Copy every shared/*.md into each skill's references/ folder.

Only files whose bytes differ are rewritten, so a second run changes nothing.
A symlinked copy is replaced by a real file, because an installed skill
cannot follow a link back into this repository.

Exit codes: 0 done (with or without changes), 2 could not run.
"""

import argparse
import os
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from skillpack import REPO_ROOT, CannotRun, copy_path, shared_files, skill_dirs  # noqa: E402


def sync(root: Path) -> list[Path]:
    written = []
    sources = shared_files(root)
    for skill in skill_dirs(root):
        for source in sources:
            data = source.read_bytes()
            copy = copy_path(skill, source)
            if copy.is_symlink():
                copy.unlink()
            elif copy.is_file() and copy.read_bytes() == data:
                continue
            copy.parent.mkdir(parents=True, exist_ok=True)
            fd, tmp = tempfile.mkstemp(dir=copy.parent, prefix=f".{copy.name}.")
            try:
                with os.fdopen(fd, "wb") as handle:
                    handle.write(data)
                os.chmod(tmp, 0o644)
                os.replace(tmp, copy)
            except BaseException:
                Path(tmp).unlink(missing_ok=True)
                raise
            written.append(copy)
    return written


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--root", type=Path, default=REPO_ROOT, help="repository root (default: this repo)")
    args = parser.parse_args(argv)
    root = args.root.resolve()

    try:
        written = sync(root)
    except CannotRun as exc:
        print(f"CANNOT RUN: {exc}", file=sys.stderr)
        return 2

    for path in written:
        print(f"wrote {path.relative_to(root)}")
    print(f"{len(written)} file(s) written" if written else "no changes")
    return 0


if __name__ == "__main__":
    sys.exit(main())
