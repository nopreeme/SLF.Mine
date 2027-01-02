#!/usr/bin/env python3
"""Run SLF.Mine data pack generators in deterministic order."""

from __future__ import annotations

import argparse
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
TOOLS_DIR = ROOT / "tools"

# Ordered explicitly so shared tags/files are generated before dependents.
GENERATORS = [
    "gen_combat_skills.py",
    "gen_focus_and_stats.py",
    "gen_skill_vfx.py",
    "gen_canon_lines.py",
    "gen_skill_pruning.py",
    "gen_skill_scrolls.py",
    "gen_skill_vfx.py",
    "gen_menu.py",
    "gen_skill_pruning.py",
    "gen_skill_scrolls.py",
]


def discover_missing(explicit: list[str]) -> list[str]:
    """Flag any other tools/gen_*.py scripts not yet registered."""
    known = set(explicit)
    return sorted(
        p.name for p in TOOLS_DIR.glob("gen_*.py") if p.name not in known
    )


def run_generator(script_name: str, dry_run: bool = False) -> None:
    script_path = TOOLS_DIR / script_name
    if not script_path.is_file():
        raise FileNotFoundError(f"Generator not found: {script_path}")

    print(f"==> {'[DRY RUN] ' if dry_run else ''}Running {script_name}")
    if dry_run:
        return

    subprocess.run(
        [sys.executable, str(script_path)],
        cwd=ROOT,
        check=True,
    )


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Run SLF.Mine Python generators cleanly."
    )
    parser.add_argument(
        "--only",
        nargs="+",
        metavar="SCRIPT",
        help="Run only specific generator filenames (e.g. gen_combat_skills.py).",
    )
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Print the generator run order without modifying files.",
    )
    parser.add_argument(
        "--check-unlisted",
        action="store_true",
        help="Warn if tools/ contains gen_*.py scripts not listed in GENERATORS.",
    )
    args = parser.parse_args()

    unlisted = discover_missing(GENERATORS)
    if args.check_unlisted and unlisted:
        print(f"Warning: unlisted generators in tools/: {', '.join(unlisted)}")

    targets = args.only if args.only else GENERATORS
    for name in targets:
        try:
            run_generator(name, dry_run=args.dry_run)
        except (FileNotFoundError, subprocess.CalledProcessError) as exc:
            print(f"ERROR in {name}: {exc}", file=sys.stderr)
            return 1

    print("All selected generators finished.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
