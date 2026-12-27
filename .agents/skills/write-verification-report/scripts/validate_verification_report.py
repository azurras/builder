#!/usr/bin/env python3
"""Validate Builder verification report quality."""

from __future__ import annotations

import argparse
from pathlib import Path
import sys

LIB = Path(__file__).resolve().parents[3] / "lib"
sys.path.insert(0, str(LIB))

from artifact_quality import validate_verification_report_text
from change_spec import report_errors, validate_spec
from builder_hub import read_stdin_text


def report_source_error(raw_sources: list[str]) -> str | None:
    if not raw_sources:
        return "Provide at least one report file path, or '-' to read UTF-8 Markdown from stdin."
    if any(not raw_source.strip() for raw_source in raw_sources):
        return "Report file path must not be blank. Provide a file path or '-' for stdin."
    if raw_sources.count("-") > 1:
        return "Specify '-' at most once because stdin can be read only once."
    return None


def main() -> int:
    parser = argparse.ArgumentParser(description="Validate verification report Markdown.")
    parser.add_argument("--spec", type=Path, help="Verified spec with candidate and results")
    parser.add_argument("files", nargs="*", help="Report files, or '-' to read UTF-8 Markdown from stdin.")
    args = parser.parse_args()

    source_error = report_source_error(args.files)
    if source_error is not None:
        print(source_error, file=sys.stderr)
        return 2

    errors: list[str] = []
    spec = args.spec.read_text(encoding="utf-8") if args.spec else None
    if spec is not None:
        errors.extend(validate_spec(spec))
        if errors:
            print("\n".join(errors))
            return 1
    for raw_source in args.files:
        if raw_source == "-":
            path = None
            report_text = read_stdin_text()
        else:
            path = Path(raw_source)
            report_text = path.read_text(encoding="utf-8")
        if spec is not None:
            errors.extend(report_errors(spec, report_text))
        else:
            errors.extend(validate_verification_report_text(report_text, path))
    if errors:
        print("Verification report quality checks failed:")
        for error in errors:
            print(f"- {error}")
        return 1
    print("Verification report quality checks passed.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
