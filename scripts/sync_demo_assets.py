"""Copy canonical demo artifacts into the frontend's static demo folder.

``demo/`` is the source of truth. The frontend can only serve files that live
under ``frontend/public``, so traces are copied there deterministically. Run with
``--check`` to verify the published copies have not drifted.
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "demo" / "traces"
TARGET = ROOT / "frontend" / "public" / "demo" / "traces"


def canonical_files() -> list[Path]:
    return sorted(path for path in SOURCE.glob("*.json") if path.is_file())


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--check",
        action="store_true",
        help="verify published copies instead of writing them",
    )
    args = parser.parse_args(argv)

    errors: list[str] = []
    files = canonical_files()
    if not files:
        print(f"no demo traces found in {SOURCE}")
        return 1

    TARGET.mkdir(parents=True, exist_ok=True)
    for source in files:
        published = TARGET / source.name
        expected = source.read_bytes()
        if args.check:
            if not published.is_file():
                errors.append(f"missing published demo trace {published}")
            elif published.read_bytes() != expected:
                errors.append(f"published demo trace drifted: {published}")
            continue
        published.write_bytes(expected)

    if errors:
        print("Demo trace sync failed:")
        for error in errors:
            print(f"  - {error}")
        return 1

    verb = "verified" if args.check else "synced"
    print(f"Demo traces {verb}: {len(files)} files")
    return 0


if __name__ == "__main__":
    sys.exit(main())
