#!/usr/bin/env python3
"""Append a dated implementation note and optionally update the plan status."""

from __future__ import annotations

import argparse
from pathlib import Path
import re
import sys

LIB = Path(__file__).resolve().parents[3] / "lib"
sys.path.insert(0, str(LIB))

from artifact_io import parse_optional_date
from artifact_quality import (
    CURRENT_PLAN_FORMAT, PLAN_STATUSES, V2_HEADINGS, V3_HEADINGS,
    markdown_section_headings, plan_format_of, validate_implementation_plan_text,
)
from builder_hub import BODY_FILE_HELP, read_body_text

def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description=(
            "Append a dated entry under Implementation Notes (Implementation Log in an older plan). "
            "Supply Change, Reason and Impact on stdin or with --body-file."
        )
    )
    parser.add_argument("--plan", required=True, help="Implementation plan Markdown file to update.")
    parser.add_argument("--title", required=True, help="Short title for the log entry.")
    parser.add_argument(
        "--date",
        help="Entry date in YYYY-MM-DD format. Defaults to today's local date.",
    )
    parser.add_argument(
        "--status",
        choices=sorted(PLAN_STATUSES),
        help="Also set the plan status to this value.",
    )
    parser.add_argument("--body-file", help=BODY_FILE_HELP)
    return parser.parse_args()


def with_log_entry(plan_text: str, log_entry: str, newline: str, section_name: str) -> str:
    headings = markdown_section_headings(plan_text)
    log_heading = next((h for h in headings if h["heading"].strip() == section_name), None)
    if not log_heading:
        new_section = f"## {section_name}{newline}{newline}{log_entry}{newline}{newline}"
        outcome_heading = next((h for h in markdown_section_headings(plan_text) if h["heading"].strip() == "Outcome"), None)
        if outcome_heading:
            return plan_text[:outcome_heading.start()] + new_section + plan_text[outcome_heading.start():]
        return plan_text.rstrip() + newline + newline + new_section

    next_section = next(headings, None)
    log_end = next_section.start() if next_section else len(plan_text)
    log_body = plan_text[log_heading.end():log_end]
    placeholder = re.search(r"(?m)^[ \t]*No entries yet\.[ \t]*(?:\r?\n[ \t]*)*\Z", log_body)
    kept_log_body = (log_body[:placeholder.start()] if placeholder else log_body).rstrip("\r\n")
    updated_log = f"{kept_log_body}{newline}{newline}{log_entry}{newline}"
    if next_section:
        updated_log += newline
    return plan_text[:log_heading.end()] + updated_log + plan_text[log_end:]


def with_document_status(plan_text: str, status: str, section_name: str) -> str:
    heading = next((h for h in markdown_section_headings(plan_text) if h["heading"].strip() == section_name), None)
    if not heading:
        raise ValueError(f"plan has no {section_name} section")
    status_line = re.compile(r"\r?\n(?:[ \t]*\r?\n)*(?P<value>[^\r\n]+)").match(plan_text, heading.end())
    if not status_line:
        raise ValueError(f"{section_name} has no status value")
    return plan_text[:status_line.start("value")] + status + plan_text[status_line.end("value"):]


def main() -> int:
    args = parse_args()

    try:
        entry_date = parse_optional_date(args.date)
    except ValueError:
        print("--date must use YYYY-MM-DD format", file=sys.stderr)
        return 2

    title = args.title.strip()
    if not title:
        print("--title must not be blank", file=sys.stderr)
        return 2

    entry_body = read_body_text(args.body_file).strip()
    if not entry_body:
        print("Log entry body is required on stdin or in --body-file", file=sys.stderr)
        return 2

    plan_file = Path(args.plan)
    if not plan_file.is_file():
        print(f"{plan_file} does not exist", file=sys.stderr)
        return 1

    # Read and write without newline translation so untouched bytes stay identical.
    with plan_file.open(encoding="utf-8", newline="") as plan_stream:
        original_plan = plan_stream.read()
    newline = "\r\n" if "\r\n" in original_plan else "\n"
    log_entry = f"### {entry_date.isoformat()} - {title}{newline}{newline}" + newline.join(entry_body.splitlines())

    headings = V3_HEADINGS if plan_format_of(original_plan) == CURRENT_PLAN_FORMAT else V2_HEADINGS
    updated_plan = with_log_entry(original_plan, log_entry, newline, headings.notes)
    if args.status:
        try:
            updated_plan = with_document_status(updated_plan, args.status, headings.status)
        except ValueError as error:
            print(f"{plan_file}: {error}", file=sys.stderr)
            return 1

    errors = validate_implementation_plan_text(updated_plan, plan_file)
    if errors:
        print("Implementation plan quality checks failed; plan left unchanged:", file=sys.stderr)
        for error in errors:
            print(f"- {error}", file=sys.stderr)
        return 1

    with plan_file.open("w", encoding="utf-8", newline="") as plan_stream:
        plan_stream.write(updated_plan)
    print(plan_file)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
