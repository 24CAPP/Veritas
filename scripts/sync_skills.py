#!/usr/bin/env python3
"""
Sync canonical `skills/` directory into `.agents/skills/`.
Pure Python 3 standard library. Zero external dependencies.

Usage:
  python scripts/sync_skills.py          # copy skills/ -> .agents/skills/
  python scripts/sync_skills.py --check  # verify both directories match (exit 1 on drift)
"""

import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / "skills"
DST = ROOT / ".agents" / "skills"


def list_files(base: Path) -> dict[str, Path]:
    if not base.exists():
        return {}
    return {
        p.relative_to(base).as_posix(): p
        for p in sorted(base.rglob("*"))
        if p.is_file() and "__pycache__" not in p.parts
    }


def check_sync() -> int:
    src_files = list_files(SRC)
    dst_files = list_files(DST)
    all_keys = sorted(set(src_files) | set(dst_files))
    drift: list[str] = []

    for key in all_keys:
        if key not in src_files:
            drift.append(f"EXTRA in .agents/skills: {key}")
        elif key not in dst_files:
            drift.append(f"MISSING in .agents/skills: {key}")
        elif src_files[key].read_bytes() != dst_files[key].read_bytes():
            drift.append(f"DIFF: {key}")

    if drift:
        for line in drift:
            print(line, file=sys.stderr)
        print(f"Sync check failed: {len(drift)} mismatch(es).", file=sys.stderr)
        return 1

    print(f"OK: {len(src_files)} files in sync between skills/ and .agents/skills/.")
    return 0


def do_sync() -> int:
    if not SRC.exists():
        print(f"Error: source directory missing: {SRC}", file=sys.stderr)
        return 1
    if DST.exists():
        shutil.rmtree(DST)
    shutil.copytree(
        SRC,
        DST,
        ignore=shutil.ignore_patterns("__pycache__", "*.pyc"),
    )
    count = len(list_files(DST))
    print(f"Synced {count} files: skills/ -> .agents/skills/.")
    return 0


def main() -> int:
    if "--check" in sys.argv[1:]:
        return check_sync()
    return do_sync()


if __name__ == "__main__":
    sys.exit(main())
