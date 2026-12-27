#!/usr/bin/env python3
"""Save a Markdown verification report with a dated slug filename."""

from __future__ import annotations

import argparse
from pathlib import Path
import sys

LIB = Path(__file__).resolve().parents[3] / "lib"
sys.path.insert(0, str(LIB))

from artifact_io import (dated_markdown_file, parse_optional_date, parse_optional_time, project_prefixed_title,
                         save_dated_markdown)
from artifact_quality import project_of, validate_verification_report_text
from builder_hub import read_body_text, read_stdin_text
from spoke_registry import require_active_project


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description=(
            "Save a Markdown verification report to docs/verification-reports/YYYY-MM-DD-HH-MM-project-title.md. "
            "The project comes from the report's Project section."
        )
    )
    parser.add_argument(
        "--root",
        default=".",
        help="Builder repository root where docs/verification-reports should live.",
    )
    parser.add_argument(
        "--report-dir",
        default="docs/verification-reports",
        help="Report directory, relative to --root unless absolute.",
    )
    parser.add_argument(
        "--date",
        help="Report date in YYYY-MM-DD format. Defaults to today's local date.",
    )
    parser.add_argument(
        "--time",
        help="Report time in HH:MM format for the filename. Defaults to the current local time.",
    )
    parser.add_argument(
        "--title",
        required=True,
        help="Report title to use for the filename slug.",
    )
    parser.add_argument(
        "--overwrite",
        action="store_true",
        help="Replace an existing report with the same date and title, whatever its time.",
    )
    input_source = parser.add_mutually_exclusive_group()
    input_source.add_argument(
        "--body-file",
        help="Read the UTF-8 report body from this file.",
    )
    input_source.add_argument(
        "--stdin",
        action="store_true",
        help="Read the UTF-8 report body from standard input.",
    )
    return parser.parse_args()


def main() -> int:
    args = parse_args()

    try:
        report_date = parse_optional_date(args.date)
    except ValueError:
        print("--date must use YYYY-MM-DD format", file=sys.stderr)
        return 2
    try:
        report_time = parse_optional_time(args.time)
    except ValueError:
        print("--time must use HH:MM format", file=sys.stderr)
        return 2

    title = args.title.strip()
    if not title:
        print("--title must not be blank", file=sys.stderr)
        return 2

    if not args.stdin and args.body_file is None:
        print("Specify --body-file <path> or --stdin to provide the report body.", file=sys.stderr)
        return 2
    if args.body_file is not None and not args.body_file.strip():
        print("--body-file must not be blank.", file=sys.stderr)
        return 2

    raw_body = read_stdin_text() if args.stdin else read_body_text(args.body_file)
    body = raw_body.strip()
    if not body:
        print("Report body must not be empty. Provide content in --body-file or with --stdin.", file=sys.stderr)
        return 2

    errors = validate_verification_report_text(body)
    if errors:
        print("Verification report quality checks failed:", file=sys.stderr)
        for error in errors:
            print(f"- {error}", file=sys.stderr)
        return 1

    builder_root = Path(args.root).expanduser().resolve()
    project = project_of(body)
    filename_title = title if project is None else project_prefixed_title(project, title)
    # An existing report may be replaced without a Project section; a new report names its project.
    try:
        report_file = dated_markdown_file(
            root=builder_root,
            directory=args.report_dir,
            title=filename_title,
            fallback_slug="verification-report",
            artifact_date=report_date,
            artifact_time=report_time,
        )
    except ValueError as error:
        print(error, file=sys.stderr)
        return 2
    is_replacing_existing_report = args.overwrite and report_file.exists()
    if project is None and not is_replacing_existing_report:
        print("New verification reports need a Project section naming builder, a registered spoke "
              "or an active project from spokes.json", file=sys.stderr)
        return 1
    if project is not None:
        try:
            require_active_project(builder_root, project)
        except ValueError as error:
            print(error, file=sys.stderr)
            return 1

    try:
        report_file = save_dated_markdown(
            root=builder_root,
            directory=args.report_dir,
            title=filename_title,
            body=body,
            fallback_slug="verification-report",
            artifact_date=report_date,
            artifact_time=report_time,
            overwrite=args.overwrite,
        )
    except FileExistsError as error:
        print(error, file=sys.stderr)
        return 1
    except ValueError as error:
        print(error, file=sys.stderr)
        return 2

    print(report_file)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
