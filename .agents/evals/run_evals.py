#!/usr/bin/env python3
"""Validate, list, deterministically grade, and prepare blind A/B runs for Builder skill evals."""
from __future__ import annotations

import argparse
import json
import math
from pathlib import Path
import sys

LIB = Path(__file__).resolve().parents[1] / "lib"
sys.path.insert(0, str(LIB))

from skill_evals import (
    RUNNER_PRESETS,
    changed_skills_of,
    check_action_controls,
    load_eval_suite,
    prepare_blind_ab,
    run_eval_suite,
    score_transcript,
    split_runner_command,
)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=Path("."), help="Builder repository root")
    subparsers = parser.add_subparsers(dest="command", required=True)

    subparsers.add_parser("validate", help="Validate .agents/evals/cases.json against registered skills")

    list_parser = subparsers.add_parser("list", help="List behavioral skill eval cases")
    subparsers.add_parser("controls", help="Run valid and invalid action sequences through the grader")
    list_parser.add_argument("--prompts", action="store_true", help="Include task prompts and response formats")
    list_parser.add_argument("--skill", help="Filter cases by skill name")

    grade_parser = subparsers.add_parser("grade", help="Deterministically grade a JSON map of {case_id: response}")
    grade_parser.add_argument("--responses", type=Path, required=True, help="UTF-8 JSON file mapping case IDs to responses")

    ab_parser = subparsers.add_parser("blind-ab", help="Prepare a seeded blind A/B comparison prompt and key")
    ab_parser.add_argument("--case", required=True, help="Eval case ID (e.g. EVAL-01)")
    ab_parser.add_argument("--a", type=Path, required=True, help="Path to candidate A response file")
    ab_parser.add_argument("--b", type=Path, required=True, help="Path to candidate B response file")
    ab_parser.add_argument("--seed", type=int, default=42, help="Deterministic shuffle seed")
    ab_parser.add_argument("--key-out", type=Path, help="Optional file path to write the hidden option-to-candidate JSON key")

    run_parser = subparsers.add_parser("run", help="Run selected eval cases against a live CLI runner and grade responses")
    runner_group = run_parser.add_mutually_exclusive_group(required=True)
    runner_group.add_argument("--runner", choices=sorted(RUNNER_PRESETS), help="Built-in agent CLI preset")
    runner_group.add_argument("--runner-cmd", help="Command string reading prompt on stdin (parsed into argv without shell)")
    run_parser.add_argument("--skill", action="append", help="Filter to one or more skill names")
    run_parser.add_argument("--case", action="append", help="Filter to one or more eval case IDs")
    run_parser.add_argument("--changed", action="store_true", help="Evaluate only skills modified in the working tree")
    run_parser.add_argument("--changed-since", help="Evaluate only skills modified in the working tree or since this Git ref")
    run_parser.add_argument("--out", type=Path, help="Optional path to write collected {case_id: response} JSON")
    run_parser.add_argument("--timeout-seconds", type=float, default=120.0, help="Per-case runner timeout in seconds")

    args = parser.parse_args(argv)
    root = args.root.expanduser().resolve()

    try:
        suite = load_eval_suite(root)
    except ValueError as error:
        print(error, file=sys.stderr)
        return 1

    if args.command == "validate":
        print(f"Eval catalog valid: {len(suite)} cases across {len({c.skill for c in suite})} skills.")
        return 0

    if args.command == "controls":
        count, errors = check_action_controls(suite)
        if not count:
            errors.append("No action controls found.")
        print(f"Grader controls: {count} checks, {len(errors)} failures.")
        for error in errors:
            print(error, file=sys.stderr)
        return int(bool(errors))

    if args.command == "list":
        selected = [case for case in suite if not args.skill or case.skill == args.skill]
        for case in selected:
            print(f"{case.case_id}\t{case.skill}\t{case.title}")
            if args.prompts:
                print(case.prompt)
        return 0

    if args.command == "grade":
        try:
            responses = json.loads(args.responses.read_text(encoding="utf-8"))
        except (OSError, ValueError) as error:
            print(f"Cannot read responses JSON: {error}", file=sys.stderr)
            return 2
        if not isinstance(responses, dict) or not all(
            isinstance(key, str) and isinstance(val, str) for key, val in responses.items()
        ):
            print("Responses JSON must map string case IDs to string responses.", file=sys.stderr)
            return 2
        unknown = set(responses) - {case.case_id for case in suite}
        if unknown:
            print(f"Unknown cases: {sorted(unknown)}", file=sys.stderr)
            return 2
        summary = score_transcript(suite, responses)
        print(json.dumps(summary, indent=2, sort_keys=True))
        return 0 if summary["passed"] == summary["total"] else 1

    if args.command == "blind-ab":
        matches = [case for case in suite if case.case_id == args.case]
        if not matches:
            print(f"Unknown eval case {args.case!r}.", file=sys.stderr)
            return 2
        try:
            text_a = args.a.read_text(encoding="utf-8")
            text_b = args.b.read_text(encoding="utf-8")
        except OSError as error:
            print(f"Cannot read candidate file: {error}", file=sys.stderr)
            return 2
        bundle = prepare_blind_ab(matches[0], text_a, text_b, args.seed)
        if args.key_out:
            args.key_out.write_text(json.dumps(bundle.key, indent=2, sort_keys=True) + "\n", encoding="utf-8")
        else:
            print(f"blind-ab-key: {json.dumps(bundle.key, sort_keys=True)}", file=sys.stderr)
        print(bundle.prompt)
        return 0

    if args.command == "run":
        if not math.isfinite(args.timeout_seconds) or args.timeout_seconds <= 0:
            print("--timeout-seconds must be a finite positive number.", file=sys.stderr)
            return 2
        known_skills = {case.skill for case in suite}
        known_cases = {case.case_id for case in suite}
        selected_skills = set(args.skill or [])
        selected_cases = set(args.case or [])
        unknown_skills = selected_skills - known_skills
        if unknown_skills:
            print(f"Unknown skills: {sorted(unknown_skills)}", file=sys.stderr)
            return 2
        unknown_cases = selected_cases - known_cases
        if unknown_cases:
            print(f"Unknown cases: {sorted(unknown_cases)}", file=sys.stderr)
            return 2
        if args.changed or args.changed_since is not None:
            try:
                modified = changed_skills_of(root, base_ref=args.changed_since)
            except ValueError as error:
                print(error, file=sys.stderr)
                return 2
            selected_skills = (selected_skills & modified) if selected_skills else modified
            if not selected_skills:
                print("No changed skills to evaluate.")
                return 0
        selected = [
            case for case in suite
            if (not selected_skills or case.skill in selected_skills)
            and (not selected_cases or case.case_id in selected_cases)
        ]
        if not selected:
            print("No eval cases match the selected filters.")
            return 0
        if args.runner:
            command = list(RUNNER_PRESETS[args.runner])
        else:
            try:
                command = split_runner_command(args.runner_cmd)
            except ValueError as error:
                print(f"Invalid --runner-cmd: {error}", file=sys.stderr)
                return 2
            if not command or not command[0].strip():
                print("--runner-cmd must not be blank.", file=sys.stderr)
                return 2
        responses, runner_errors = run_eval_suite(root, selected, command, timeout_seconds=args.timeout_seconds)
        if args.out is not None:
            try:
                args.out.parent.mkdir(parents=True, exist_ok=True)
                args.out.write_text(json.dumps(responses, indent=2, sort_keys=True) + "\n", encoding="utf-8")
            except OSError as error:
                print(f"Cannot write responses JSON to {args.out}: {error}", file=sys.stderr)
                return 2
        summary = score_transcript(selected, responses)
        summary["runner_errors"] = runner_errors
        print(json.dumps(summary, indent=2, sort_keys=True))
        return 0 if not runner_errors and summary["passed"] == summary["total"] else 1

    return 2


if __name__ == "__main__":
    raise SystemExit(main())
