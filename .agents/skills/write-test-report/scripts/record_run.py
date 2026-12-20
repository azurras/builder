#!/usr/bin/env python3
"""Record runtime evidence as it happens, then render it as a test report.

  run    Runs a local command and records its arguments, exit code, stdout and stderr.
  http   Sends one HTTP request and records the request, status, headers and body.
  render Turns the recorded cases into a complete report body for save_test_report.py.

Each recorded case is appended as one JSON line to --evidence, a scratch file outside the
repositories. Secrets in headers and common token shapes are masked before anything is written.
`run` and `http` exit 0 when the case passed, 1 when it was recorded but failed, 2 on bad input.
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "lib"))
from change_spec import contract_id, criteria_of, spec_metadata, validate_spec
from artifact_quality import markdown_sections, compact_criteria, plan_acceptance_criteria_of, project_of, validate_case_coverage
from runtime_evidence import (EvidenceState, RecordedCase, append_case, fenced, parse_criteria,
                              read_cases, record_command, record_http)


def _criteria_suffix(criteria: tuple[str, ...]) -> str:
    return f" [{', '.join(criteria)}]" if criteria else ""


def render_report(cases: list[RecordedCase], *, title: str, story: str, branch: str, project: str,
                  environment: list[str], cleanup: str, fingerprint: str | None = None) -> str:
    if not cases:
        raise ValueError("the evidence file has no recorded cases")
    spec_line = f"Spec {fingerprint}\n" if fingerprint else ""
    state = EvidenceState()
    for case in cases:
        state = state.observe(case.candidate_commit, case.passed)
    candidate = state.revision
    complete = state.complete
    passed_count = sum(case.passed is True for case in cases)
    callout = "TIP" if complete else "WARNING"
    rows = "\n".join(
        f"| {number} | {recorded_case.case}{_criteria_suffix(recorded_case.criteria)} | "
        f"{'✅ PASS' if recorded_case.passed is True else '❌ FAIL'} | "
        f"Expected {recorded_case.expectation} |"
        for number, recorded_case in enumerate(cases, 1)
    )
    test_cases = "\n".join(
        f"{number}. **{recorded_case.case}**{_criteria_suffix(recorded_case.criteria)}: "
        f"{recorded_case.kind} `{recorded_case.sent.splitlines()[0]}`"
        for number, recorded_case in enumerate(cases, 1)
    )
    environment_rows = "\n".join(f"| {name.strip()} | {value.strip()} |"
                                 for name, value in (setting.split("=", 1) for setting in environment))
    local_commands = "\n".join(f"- **Local command:** `{recorded_case.sent.splitlines()[0]}` "
                               f"in `{recorded_case.working_directory}`" for recorded_case in cases)
    data_sent = "\n\n".join(f"### {number}. {recorded_case.case}\n\n"
                            f"{fenced(recorded_case.sent, 'http' if recorded_case.kind == 'http' else 'text')}"
                            for number, recorded_case in enumerate(cases, 1))
    responses = "\n\n".join(f"### {number}. {recorded_case.case}\n\n{fenced(recorded_case.received, 'text')}"
                            for number, recorded_case in enumerate(cases, 1))
    evidence = "\n".join(f"- Case {number} started {recorded_case.started_at}, took {recorded_case.elapsed_ms} ms, "
                         f"candidate `{recorded_case.candidate_commit if state.revision != 'unknown' else 'unverified'}`"
                         for number, recorded_case in enumerate(cases, 1))
    failures = [f"- Case {number} ({recorded_case.case}) failed: expected {recorded_case.expectation}."
                for number, recorded_case in enumerate(cases, 1) if recorded_case.passed is not True]
    if not state.single_candidate:
        failures.append("Candidate identity is missing, invalid or mixed. Rerun each case on one committed checkout.")
    return f"""# {title}: Test Report

## Story/Issue
{story}

## Branch
`{branch}` at candidate `{candidate}`

## Pass / Fail

> [!{callout}]
> {passed_count} of {len(cases)} cases passed on candidate `{candidate}`.

| # | Test case | Result | Why |
|---|---|---|---|
{rows}

## Test Cases
{test_cases}

## App / Environment

| Setting | Value |
|---|---|
{environment_rows or '| Environment | Local machine |'}

## Local Run Details
{local_commands}
- **Candidate identity:** `{candidate}`
- **Cleanup:** {cleanup}

## Data Sent

{data_sent}

## Response Received

{responses}

## Evidence
{spec_line}- {len(cases)} cases, {len(cases) - passed_count} failures, {sum(case.elapsed_ms for case in cases)} ms of recorded execution.
{evidence}

## Bugs / Follow-ups
{chr(10).join(failures) or 'None'}

## Document Status
{'complete' if complete else 'draft'}

## Project
{project}
"""


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    modes = parser.add_subparsers(dest="mode", required=True)
    run_parser = modes.add_parser("run", help="Run and record a local command; put it after --")
    run_parser.add_argument("--cwd", type=Path, default=Path("."), help="Working directory, usually the candidate checkout")
    run_parser.add_argument("--expect-exit", type=int, default=0)
    run_parser.add_argument("command", nargs=argparse.REMAINDER)
    http_parser = modes.add_parser("http", help="Send and record one HTTP request")
    http_parser.add_argument("--url", required=True)
    http_parser.add_argument("--method", default="GET")
    http_parser.add_argument("--header", action="append", default=[], help="Name: value; repeatable")
    http_parser.add_argument("--body", help="Request body text")
    http_parser.add_argument("--expect-status", type=int)
    http_parser.add_argument("--expect-text")
    http_parser.add_argument("--checkout", type=Path, default=Path("."), help="Candidate checkout, for its commit")
    for recording_parser in (run_parser, http_parser):
        recording_parser.add_argument("--evidence", type=Path, required=True, help="JSON-lines evidence file")
        recording_parser.add_argument("--case", required=True, help="Test case name")
        recording_parser.add_argument(
            "--ac",
            action="append",
            default=[],
            help="Plan acceptance criterion ID covered by this case, e.g. AC-1; repeatable",
        )
        recording_parser.add_argument("--timeout-seconds", type=float, default=300.0)
    render_parser = modes.add_parser("render", help="Print a report body from recorded cases")
    render_parser.add_argument("--evidence", type=Path, required=True)
    render_parser.add_argument("--title", required=True)
    render_parser.add_argument("--story", required=True)
    render_parser.add_argument("--branch", required=True)
    render_parser.add_argument("--project", required=True)
    render_parser.add_argument("--env", action="append", default=[], help="Setting=value row; repeatable")
    render_parser.add_argument("--cleanup", default="Cleanup not recorded.")
    scope = render_parser.add_mutually_exclusive_group()
    scope.add_argument("--spec", type=Path, help="Check the reviewed change spec")
    scope.add_argument("--plan", type=Path, help="Check coverage before emitting a planned report")
    scope.add_argument("--criteria-count", type=int, help="Check compact AC-1 through AC-N coverage")
    args = parser.parse_args()

    if args.mode == "render":
        try:
            if any("=" not in setting for setting in args.env):
                raise ValueError("--env takes Setting=value")
            # Reports contain non-ASCII marks; a Windows console code page cannot encode them, and
            # redirected output would otherwise gain CRLF line endings.
            sys.stdout.reconfigure(encoding="utf-8", newline="\n")
            cases = read_cases(args.evidence)
            fingerprint = None
            required = None
            if args.spec:
                spec = args.spec.read_text(encoding="utf-8")
                problems = validate_spec(spec, args.spec)
                meta = spec_metadata(spec, args.spec)
                if problems or meta["Project"] != args.project or meta["Status"] not in {
                    "reviewed", "verified", "complete"
                }:
                    raise ValueError("; ".join(problems) or "Use a reviewed spec for this project.")
                required = criteria_of(spec, args.spec)
                fingerprint = contract_id(spec, args.spec)
            elif args.plan:
                plan = args.plan.read_text(encoding="utf-8")
                if project_of(plan) not in (None, args.project):
                    raise ValueError("Plan project differs from the report project.")
                required = plan_acceptance_criteria_of(plan)
            elif args.criteria_count is not None:
                required = compact_criteria(args.criteria_count)
            report = render_report(cases, title=args.title, story=args.story, branch=args.branch,
                                   project=args.project, environment=args.env, cleanup=args.cleanup,
                                   fingerprint=fingerprint)
            if required is not None:
                recorded = {tag for case in cases if case.passed is True for tag in case.criteria}
                errors = validate_case_coverage(report, required)
                if recorded != set(required):
                    errors.append("Record the exact required criteria with --ac on passing cases.")
                if errors:
                    raise ValueError("; ".join(errors))
            print(report, end="")
        except (OSError, ValueError, TypeError, json.JSONDecodeError) as error:
            print(f"cannot render {args.evidence}: {error}", file=sys.stderr)
            return 2
        return 0
    try:
        criteria = parse_criteria(args.ac)
    except ValueError as error:
        print(str(error), file=sys.stderr)
        return 2
    if args.mode == "run":
        command = args.command[1:] if args.command[:1] == ["--"] else args.command
        if not command:
            print("run needs a command after --", file=sys.stderr)
            return 2
        recorded_case = record_command(args.case, command, args.cwd.resolve(), args.expect_exit, args.timeout_seconds,
                                       criteria)
    else:
        if not args.url.startswith(("http://", "https://")):
            print("--url must be an http(s) URL", file=sys.stderr)
            return 2
        if any(":" not in header for header in args.header):
            print("--header takes 'Name: value'", file=sys.stderr)
            return 2
        headers = dict((name.strip(), value.strip()) for name, value in (header.split(":", 1) for header in args.header))
        recorded_case = record_http(args.case, args.method.upper(), args.url, headers, args.body, args.expect_status,
                                    args.expect_text, args.checkout.resolve(), args.timeout_seconds, criteria)
    append_case(args.evidence, recorded_case)
    print(f"[{'pass' if recorded_case.passed is True else 'FAIL'}] {recorded_case.case}: expected {recorded_case.expectation}")
    return 0 if recorded_case.passed is True else 1


if __name__ == "__main__":
    raise SystemExit(main())
