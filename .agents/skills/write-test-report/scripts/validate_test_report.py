#!/usr/bin/env python3
"""Validate Builder test report quality."""

from __future__ import annotations

import argparse
from pathlib import Path
import sys

LIB = Path(__file__).resolve().parents[3] / "lib"
sys.path.insert(0, str(LIB))

from artifact_quality import validate_report_covers_plan, validate_test_report_text
from builder_hub import read_stdin_text


def main() -> int:
    parser = argparse.ArgumentParser(description="Validate test report Markdown.")
    parser.add_argument(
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
    if args.files:
        for name in args.files:
            path = Path(name)
            report_text = path.read_text(encoding="utf-8")
            errors.extend(validate_test_report_text(report_text, path))
            if plan_text is not None:
                errors.extend(validate_report_covers_plan(report_text, plan_text, path, args.plan))
    else:
        report_text = read_stdin_text()
        errors.extend(validate_test_report_text(report_text))
        if plan_text is not None:
            errors.extend(validate_report_covers_plan(report_text, plan_text, None, args.plan))

    if errors:
        print("Test report quality checks failed:")
        for error in errors:
            print(f"- {error}")
        return 1
    print("Test report quality checks passed.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
