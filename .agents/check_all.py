#!/usr/bin/env python3
"""Run Builder hub validation, skill eval catalog validation, and unit tests in one command."""
from __future__ import annotations

import argparse
from pathlib import Path
import subprocess
import sys

AGENTS_DIR = Path(__file__).resolve().parent
sys.path.insert(0, str(AGENTS_DIR / "lib"))

from skill_evals import RUNNER_PRESETS  # noqa: E402


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=AGENTS_DIR.parent, help="Builder repository root")
    parser.add_argument("--seed", type=int, help="Optional deterministic seed passed to check_hub.py")
    parser.add_argument("--responses", type=Path, help="Grade an actual case-to-response JSON transcript")
    parser.add_argument("--run-evals", choices=sorted(RUNNER_PRESETS), help="Run live LLM skill evals via a preset runner")
    parser.add_argument("--changed-skills-only", action="store_true", help="With --run-evals, run only changed skills")
    parser.add_argument("--skip-tests", action="store_true", help="Run hub and eval validation without unit tests")
    parser.add_argument("test_filters", nargs="*", help="Optional test name filters forwarded to run_tests.py")
    args = parser.parse_args(argv)
    if args.changed_skills_only and not args.run_evals:
        parser.error("--changed-skills-only requires --run-evals.")

    root = args.root.expanduser().resolve()
    hub_cmd = [
        sys.executable, "-B",
        str(AGENTS_DIR / "skills/publish-builder-changes/scripts/check_hub.py"),
        "check", "--root", str(root),
    ]
    if args.seed is not None:
        hub_cmd.extend(["--seed", str(args.seed)])

    eval_cmd = [sys.executable, "-B", str(AGENTS_DIR / "evals/run_evals.py"), "--root", str(root)]
    steps: list[tuple[str, list[str]]] = [
        ("hub check", hub_cmd),
        ("eval catalog", [*eval_cmd, "validate"]),
        ("grader controls", [*eval_cmd, "controls"]),
    ]
    if args.responses is not None:
        steps.append(("response grading", [*eval_cmd, "grade", "--responses", str(args.responses.resolve())]))
    if args.run_evals is not None:
        live_cmd = [*eval_cmd, "run", "--runner", args.run_evals]
        if args.changed_skills_only:
            live_cmd.append("--changed")
        steps.append(("live skill evals", live_cmd))
    if args.responses is None and args.run_evals is None:
        print("Response grading not run. Supply --responses or --run-evals to evaluate agent outputs.", flush=True)
    if not args.skip_tests:
        steps.append(("unit tests", [sys.executable, "-B", str(AGENTS_DIR / "run_tests.py"), *args.test_filters]))

    failed = False
    for label, command in steps:
        result = subprocess.run(command, cwd=root, check=False)
        status = "pass" if result.returncode == 0 else "FAIL"
        print(f"[{status}] {label} (exit {result.returncode})", flush=True)
        if result.returncode != 0:
            failed = True
    return 1 if failed else 0


if __name__ == "__main__":
    raise SystemExit(main())
