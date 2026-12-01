"""Materialize the golden Git repository used by the Stage 3.6 tests and demo.

The repository is stored as a spec (`demo/repos/golden_repo.json`) so the project
never commits a nested `.git` directory. Run this script to inspect the repo by
hand:

    python scripts/build_golden_repo.py
    git -C demo/repos/golden-repo log --oneline

Tests materialize the same spec into a temporary directory.
"""

from __future__ import annotations

import argparse
import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from backend.connectors.git_repository import (  # noqa: E402
    DEFAULT_SPEC,
    RepositorySpecError,
    materialize_golden_repository,
)

DEFAULT_TARGET = ROOT / "demo" / "repos" / "golden-repo"


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--target", default=str(DEFAULT_TARGET))
    parser.add_argument(
        "--force",
        action="store_true",
        help="replace the target directory if it already exists",
    )
    args = parser.parse_args(argv)

    target = Path(args.target)
    if target.exists():
        if not args.force:
            print(f"target already exists: {target} (use --force to replace)")
            return 1
        shutil.rmtree(target)

    try:
        built = materialize_golden_repository(target, DEFAULT_SPEC)
    except RepositorySpecError as exc:
        print(f"could not build golden repository: {exc}")
        return 1

    print(f"golden repository built at {built}")
    print(f"inspect it with: git -C {built} log --oneline")
    return 0


if __name__ == "__main__":
    sys.exit(main())
