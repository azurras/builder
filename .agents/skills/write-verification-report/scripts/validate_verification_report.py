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


def main() -> int:
    parser = argparse.ArgumentParser(description="Validate verification report Markdown.")
    parser.add_argument("--spec", type=Path, help="Verified spec with candidate and results")
    parser.add_argument("files", nargs="*", help="Report files. Reads stdin when omitted.")
    args = parser.parse_args()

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
