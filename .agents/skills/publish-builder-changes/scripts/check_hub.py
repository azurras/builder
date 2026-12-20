#!/usr/bin/env python3
"""Check hub artifacts by default; refresh only on explicit request."""
from __future__ import annotations

import argparse
import json
import secrets
from pathlib import Path
import subprocess
import sys

SCRIPTS = Path(__file__).resolve().parent
sys.path.insert(0, str(SCRIPTS.parents[2] / "lib"))
from quality_checks import check_quality


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("mode", nargs="?", choices=("check", "refresh"), default="check")
    parser.add_argument("--root", default=".")
    parser.add_argument("--seed", type=int, help="Replay the local evidence generator with this seed")
    parser.add_argument("--full", action="store_true", help="Refresh without reusing prior schema checks")
    args = parser.parse_args(argv)
    seed = secrets.randbits(32) if args.seed is None else args.seed
    try:
        print("Local quality checks:", json.dumps(check_quality(seed), sort_keys=True), flush=True)
    except ValueError as error:
        print(f"Local quality check failed: {error}", file=sys.stderr)
        return 1
    commands = [
        [sys.executable, "-B", str(SCRIPTS / "update_hub_indexes.py"), "--root", args.root],
        [sys.executable, "-B", str(SCRIPTS / "validate_hub_state.py"), "--root", args.root],
    ]
    if args.mode == "check":
        commands[0].append("--check")
    elif not args.full:
        commands[1].append("--reuse-schemas")
    failed = False
    for command in commands:
        result = subprocess.run(command, check=False)
        failed = failed or result.returncode != 0
    return 1 if failed else 0


if __name__ == "__main__":
    raise SystemExit(main())
