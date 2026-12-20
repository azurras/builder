#!/usr/bin/env python3
"""Validate Builder test report quality."""

from __future__ import annotations

import argparse
from pathlib import Path
import sys

LIB = Path(__file__).resolve().parents[3] / "lib"
sys.path.insert(0, str(LIB))

from artifact_quality import validate_report_covers_plan, validate_test_report_text
from change_spec import report_errors, validate_spec
from builder_hub import read_stdin_text


def main() -> int:
    parser = argparse.ArgumentParser(description="Validate test report Markdown.")
    scope = parser.add_mutually_exclusive_group()
    scope.add_argument("--spec", type=Path, help="Verified spec with candidate and results")
    scope.add_argument(
        "--plan",
        type=Path,
        help="Optional implementation plan whose AC-N criteria the report must cover.",
    )
    parser.add_argument("files", nargs="*", help="Report files. Reads stdin when omitted.")
    args = parser.parse_args()

    plan_text: str | None = None
    if args.plan is not None:
        try:
            plan_text = args.plan.read_text(encoding="utf-8")
        except OSError as error:
            print(f"Cannot read plan {args.plan}: {error}", file=sys.stderr)
            return 2

    errors: list[str] = []
    spec = args.spec.read_text(encoding="utf-8") if args.spec else None
    if spec is not None:
        errors.extend(validate_spec(spec))
        if errors:
            print("\n".join(errors))
            return 1
    for name in args.files or [None]:
        path = Path(name) if name else None
        report_text = path.read_text(encoding="utf-8") if path else read_stdin_text()
        if spec is not None:
            errors.extend(report_errors(spec, report_text))
        else:
            errors.extend(validate_test_report_text(report_text, path))
        if plan_text is not None:
            errors.extend(validate_report_covers_plan(report_text, plan_text, path, args.plan))
    if errors:
        print("Test report quality checks failed:")
        for error in errors:
            print(f"- {error}")
        return 1
    print("Test report quality checks passed.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
