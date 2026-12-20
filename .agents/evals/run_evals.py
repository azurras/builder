#!/usr/bin/env python3
"""Validate, list, deterministically grade, and prepare blind A/B runs for Builder skill evals."""
from __future__ import annotations

import argparse
import json
from pathlib import Path
import sys

LIB = Path(__file__).resolve().parents[1] / "lib"
sys.path.insert(0, str(LIB))

from skill_evals import check_action_controls, load_eval_suite, prepare_blind_ab, score_transcript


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

    return 2


if __name__ == "__main__":
    raise SystemExit(main())
