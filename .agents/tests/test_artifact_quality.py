from __future__ import annotations

import re
import sys
import subprocess
import tempfile
from pathlib import Path
import unittest


ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / ".agents" / "lib"))

from artifact_quality import project_of, validate_case_coverage, validate_verification_report_text
from builder_hub import markdown_links
from project_registry_fixture import write_project_registry


class ArtifactQualityTests(unittest.TestCase):
    def test_markdown_links_ignore_code_spans_and_fences(self) -> None:
        markdown = (
            "See the [spec](spec.md) and `[this](std::stop_token token)`.\n"
            "```cpp\nauto worker = [this](std::stop_token token) {};\n```\n"
            "Then the [report](report.md).\n"
        )
        self.assertEqual(markdown_links(markdown), ["spec.md", "report.md"])

    def local_execution_report(self, run_details: str, inputs: str, results: str) -> str:
        return f"""# Local Application Report

## Document Status
complete

## Story/Issue
Generic application verification

## Branch
Candidate commit abc1234

## App / Environment
Candidate checkout with isolated fixture directory.

## Local Run Details
{run_details}

## Test Cases
Representative changed application behavior.

## Data Sent
{inputs}

## Response Received
{results}

## Pass / Fail
PASS: expected fixture result observed.

## Evidence
Captured command, candidate identity, result and owned fixture cleanup.

## Bugs / Follow-ups
None.
"""

    def test_complete_reports_accept_non_http_application_execution(self) -> None:
        scenarios = (
            ("Local command: `python -m export_tool source.csv result.json`.",
             "Command arguments: source.csv and result.json; input file contains two rows.",
             "Exit code: 0; output file result.json contains the two expected records."),
            ("Local worker launch: `./queue-worker --queue fixture-jobs --once`.",
             "Queue message: job-42 with isolated destination fixture-output.",
             "Worker result: job-42 completed; output artifact has the expected contents."),
            ("Local desktop launch: `./editor fixture.txt`.",
             "UI input: changed text, clicked Save.",
             "UI result: saved; output file fixture.txt contains the changed text."),
            ("Local consumer run: `./examples/library-consumer fixture.json`.",
             "Consumer input: fixture.json with two representative records.",
             "Exit status: 0; stdout contains the expected transformed records."),
        )
        for run_details, inputs, results in scenarios:
            with self.subTest(run=run_details):
                self.assertEqual(validate_verification_report_text(
                    self.local_execution_report(run_details, inputs, results)), [])

    def test_non_http_report_still_requires_execution_input_and_result(self) -> None:
        complete_fields = (
            "Local command: `./exporter source.csv result.json`.",
            "Command arguments: source.csv and result.json.",
            "Exit code: 0; output file result.json contains expected records.",
        )
        for index, replacement in enumerate(("No application was run.", "No input recorded.", "No result recorded.")):
            with self.subTest(missing=index):
                incomplete_fields = list(complete_fields)
                incomplete_fields[index] = replacement
                self.assertTrue(validate_verification_report_text(self.local_execution_report(*incomplete_fields)))

    def test_local_command_labels_do_not_turn_unit_tests_into_application_execution(self) -> None:
        for command in ("pytest -q", "python -m unittest discover", "python -B -m unittest discover",
                        "python3 -m unittest discover", "cargo test --lib", "dotnet test"):
            with self.subTest(command=command):
                report = self.local_execution_report(
                    f"Local command: `{command}`.",
                    "Command arguments: native test options; ran unit tests only.",
                    "Exit code: 0; stdout: all unit tests passed.",
                )
                self.assertTrue(validate_verification_report_text(report))

    def test_report_accepts_application_execution_alongside_unit_tests(self) -> None:
        report = self.local_execution_report(
            "Local command: `pytest -q`.\nLocal command: `./exporter source.csv result.json`.",
            "Command arguments: source.csv and result.json.",
            "Exit code: 0; output file result.json contains expected records.",
        )
        self.assertEqual(validate_verification_report_text(report), [])

    def test_fenced_input_and_output_blocks_prove_runtime_data_without_keywords(self) -> None:
        report = self.local_execution_report(
            "Local command: `./exporter source.csv result.json`.",
            "### 1. Export\n\n```text\nsource.csv with 3 rows\n```",
            "### 1. Export\n\n```json\n{\"exported\": 3}\n```",
        )

        self.assertEqual(validate_verification_report_text(report), [])

    def test_markdown_input_headings_remain_part_of_report_evidence(self) -> None:
        report = self.local_execution_report(
            "Local command: `./render-markdown source.md`.",
            "```markdown\n## Example heading\nThe source text.\n```",
            "```html\n<h2>Example heading</h2>\n```",
        )
        self.assertEqual(validate_verification_report_text(report), [])

    def test_empty_fenced_blocks_do_not_prove_runtime_data(self) -> None:
        report = self.local_execution_report(
            "Local command: `./exporter source.csv result.json`.",
            "### 1. Export\n\n```text\n\n```",
            "### 1. Export\n\n```\n   \n```",
        )

        errors = validate_verification_report_text(report)

        self.assertTrue(any("Data Sent" in error for error in errors), errors)
        self.assertTrue(any("Response Received" in error for error in errors), errors)

    def test_application_arguments_can_contain_test_runner_names(self) -> None:
        report = self.local_execution_report(
            "Local command: `./exporter pytest-results.csv result.json`.",
            "Command arguments: pytest-results.csv and result.json.",
            "Exit code: 0; output file result.json contains expected records.",
        )
        self.assertEqual(validate_verification_report_text(report), [])

    def test_verification_report_requires_request_response_evidence(self) -> None:
        report = """# Report

## Document Status
complete

## Story/Issue
Issue 42

## Branch
`codex/issue-42`

## App / Environment
localhost:8080

## Local Run Details
`./gradlew bootRun`

## Test Cases
- Login works.

## Data Sent

## Response Received

## Pass / Fail
- PASS

## Evidence

## Bugs / Follow-ups
None.
"""

        errors = validate_verification_report_text(report)

        self.assertTrue(any("Data Sent" in error for error in errors), errors)
        self.assertTrue(any("Response Received" in error for error in errors), errors)
        self.assertTrue(any("Evidence" in error for error in errors), errors)

    def test_verification_report_rejects_unit_test_only_evidence(self) -> None:
        report = """# Report

## Document Status
complete

## Story/Issue
Issue 42

## Branch
`codex/issue-42`

## App / Environment
Local checkout.

## Local Run Details
No app was started.

## Test Cases
- Ran unit tests.

## Data Sent
```bash
./gradlew test
```

## Response Received
```text
BUILD SUCCESSFUL
```

## Pass / Fail
- PASS: unit tests passed.

## Evidence
- `./gradlew test`

## Bugs / Follow-ups
None.
"""

        errors = validate_verification_report_text(report)

        self.assertTrue(any("local app" in error.lower() for error in errors), errors)

    def test_blocked_verification_report_can_record_missing_local_app_testing(self) -> None:
        report = """# Report

## Document Status
blocked

## Story/Issue
Issue 42

## Branch
`codex/issue-42`

## App / Environment
Local checkout only.

## Local Run Details
No app was started because configuration was missing.

## Test Cases
- Unit tests were run, but local app testing is blocked.

## Data Sent
No endpoint request or UI input was sent.

## Response Received
No runtime response was received.

## Pass / Fail
- BLOCKED: local app testing was not performed.

## Evidence
- `./gradlew test` passed before the runtime blocker was found.

## Bugs / Follow-ups
Start the app locally and hit an endpoint before closure.
"""

        self.assertEqual(validate_verification_report_text(report), [])


def markdown_tables(markdown: str) -> list[list[str]]:
    """Each run of consecutive table rows, including rows inside a fenced skeleton, as a list of rows."""
    tables: list[list[str]] = []
    rows: list[str] = []
    for line in markdown.splitlines() + [""]:
        if line.lstrip().startswith("|"):
            rows.append(line.strip())
            continue
        if rows:
            tables.append(rows)
            rows = []
    return tables


def table_cell_count(row: str) -> int:
    return len(re.split(r"(?<!\\)\|", row.strip().strip("|")))


class PresentationFormTests(unittest.TestCase):
    """Readable Markdown forms validate exactly as their plain equivalents do."""

    report_example = ROOT / ".agents/skills/write-verification-report/references/example.md"
    report_template = ROOT / ".agents/skills/write-verification-report/references/template.md"

    def report_run_by(self, run_details: str) -> str:
        return ArtifactQualityTests().local_execution_report(
            run_details,
            "Command arguments: source.csv and result.json.",
            "Exit code: 0; output file result.json contains the two expected records.",
        )

    def test_bold_and_table_local_command_labels_prove_a_run(self) -> None:
        for run_details in ("- **Local command:** `python -m export_tool source.csv result.json`",
                            "- **Local command**: `python -m export_tool source.csv result.json`",
                            "| Setting | Value |\n|---|---|\n| **Local command** | `./queue-worker --once` |"):
            with self.subTest(run_details=run_details):
                self.assertEqual(validate_verification_report_text(self.report_run_by(run_details)), [])

    def test_bold_and_table_test_runner_labels_do_not_prove_a_run(self) -> None:
        for run_details in ("- **Local command:** `pytest tests`",
                            "| **Local command** | `./gradlew test` |"):
            with self.subTest(run_details=run_details):
                errors = validate_verification_report_text(self.report_run_by(run_details))
                self.assertTrue(any("local application command" in error for error in errors), errors)

    def test_environment_table_port_identifies_a_local_run(self) -> None:
        report = self.report_run_by("Started from the candidate checkout.").replace(
            "Candidate checkout with isolated fixture directory.",
            "| Setting | Value |\n|---|---|\n| Port | 8081 |")

        self.assertEqual(validate_verification_report_text(report), [])

    def test_report_example_validates(self) -> None:
        self.assertEqual(validate_verification_report_text(self.report_example.read_text(encoding="utf-8")), [])

    def test_report_project_section_holds_one_slug(self):
        report = self.report_example.read_text(encoding="utf-8")
        self.assertEqual(project_of(report), "example-app")
        self.assertIsNone(project_of(report.split("## Project")[0]))
        invalid = report.replace("## Project\nexample-app", "## Project\nBuilder hub")
        self.assertEqual(validate_verification_report_text(invalid),
                         ["Project must be one lowercase hyphenated project slug, not 'Builder hub'"])

    def test_report_helper_stores_utf8_stdin_unchanged(self) -> None:
        marked_text = "✅ Met — café"
        report = self.report_run_by("- **Local command:** `./export-tool in.csv`").replace("PASS:", f"{marked_text} PASS:")
        scripts = ROOT / ".agents/skills"
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            write_project_registry(root)
            report_with_project = report.replace("## Story/Issue", "## Project\nbuilder\n\n## Story/Issue")
            saved_report = root / "docs/verification-reports/2099-04-05-09-30-builder-encoding.md"
            result = subprocess.run(
                [sys.executable, str(scripts / "write-verification-report/scripts/save_verification_report.py"),
                 "--root", directory, "--date", "2099-04-05", "--time", "09:30", "--title", "Encoding", "--stdin"],
                input=report_with_project.encode("utf-8"), capture_output=True,
            )
            self.assertEqual(result.returncode, 0, result.stderr.decode("utf-8", "replace"))
            self.assertIn(marked_text, saved_report.read_text(encoding="utf-8"))

    def test_validate_script_fails_fast_with_open_stdin_on_invalid_sources(self) -> None:
        validator = ROOT / ".agents/skills/write-verification-report/scripts/validate_verification_report.py"
        cases = (
            ("missing", [], "Provide at least one report file path"),
            ("empty", [""], "must not be blank"),
            ("whitespace", ["   "], "must not be blank"),
            ("duplicate-dash", ["-", "-"], "at most once"),
            ("mixed-blank", ["report.md", ""], "must not be blank"),
        )
        for label, extra_args, expected_message in cases:
            with self.subTest(case=label):
                process = subprocess.Popen(
                    [sys.executable, "-B", str(validator), *extra_args],
                    stdin=subprocess.PIPE,
                    stdout=subprocess.PIPE,
                    stderr=subprocess.PIPE,
                )
                try:
                    exit_code = process.wait(timeout=5)
                except subprocess.TimeoutExpired:
                    process.kill()
                    process.wait(timeout=5)
                    self.fail(f"validate_verification_report.py hung on open stdin for {label}")
                finally:
                    stderr_text = ""
                    if process.stdin is not None:
                        process.stdin.close()
                    if process.stdout is not None:
                        process.stdout.close()
                    if process.stderr is not None:
                        stderr_text = process.stderr.read().decode("utf-8", "replace")
                        process.stderr.close()
                self.assertEqual(exit_code, 2, stderr_text)
                self.assertIn(expected_message, stderr_text)

    def test_validate_script_reads_utf8_stdin_when_dash_is_passed(self) -> None:
        validator = ROOT / ".agents/skills/write-verification-report/scripts/validate_verification_report.py"
        marked_text = "✅ Met — café"
        report = self.report_run_by("- **Local command:** `./export-tool in.csv`").replace("PASS:", f"{marked_text} PASS:")
        result = subprocess.run(
            [sys.executable, "-B", str(validator), "-"],
            input=report.encode("utf-8"),
            capture_output=True,
            timeout=10,
            check=False,
        )
        self.assertEqual(result.returncode, 0, result.stderr.decode("utf-8", "replace"))
        self.assertIn("passed", result.stdout.decode("utf-8", "replace").lower())

    def test_reference_tables_have_matching_column_counts(self) -> None:
        for document in (self.report_example, self.report_template):
            for table in markdown_tables(document.read_text(encoding="utf-8")):
                with self.subTest(document=document.name, header=table[0]):
                    self.assertGreaterEqual(len(table), 2)
                    self.assertRegex(table[1], r"^\|(\s*:?-+:?\s*\|)+$")
                    self.assertEqual({table_cell_count(row) for row in table}, {table_cell_count(table[0])})


class ReportCoverageTests(unittest.TestCase):
    def sample_report(self, *, test_cases: str, pass_fail: str = "| 1 | Health [AC-2] | ✅ PASS | OK |",
                      follow_ups: str = "None.") -> str:
        return f"""# Sample: Verification Report

## Story/Issue
Example change.

## Branch
`codex/sample` at `abc1234`

## Pass / Fail
{pass_fail}

## Test Cases
{test_cases}

## App / Environment
| Setting | Value |
|---|---|
| Port | 8081 |

## Local Run Details
- **Local command:** `./app --port 8081`

## Data Sent
```http
GET /health HTTP/1.1
```

## Response Received
```http
HTTP/1.1 200 OK
```

## Evidence
- Ran against local candidate.

## Bugs / Follow-ups
{follow_ups}

## Document Status
complete

## Project
builder
"""

    def test_report_covers_all_criteria_or_reports_missing_ids(self) -> None:
        covered = self.sample_report(
            pass_fail="| 1 | Missing secret [AC-1] | ✅ PASS | OK |\n| 2 | Health [AC-2] | ✅ PASS | OK |",
            test_cases="1. **Missing secret [AC-1]:** exits.\n2. **Health [AC-2]:** returns 200."
        )
        self.assertEqual(validate_case_coverage(covered, ["AC-1", "AC-2"]), [])

        follow_up_covered = self.sample_report(
            test_cases="1. **Health [AC-2]:** returns 200.",
            follow_ups="- AC-1 verified by native unit tests only.",
        )
        self.assertIn("missing coverage for AC-1", str(validate_case_coverage(follow_up_covered, ["AC-1", "AC-2"])))

        missing = self.sample_report(test_cases="1. **Health [AC-2]:** returns 200.")
        errors = validate_case_coverage(missing, ["AC-1", "AC-2"])
        self.assertEqual(len(errors), 1)
        self.assertIn("missing coverage for AC-1", errors[0])

    def test_unmatched_failed_or_duplicated_rows_cannot_prove_coverage(self):
        row = "| 1 | Health [AC-1, AC-2] | ✅ PASS | OK |"
        for invalid in (row.replace("PASS", "FAIL"), row.replace("1 |", "2 |"),
                        row.replace("Health", "Other"), row + "\n" + row,
                        "```text\n" + row + "\n```"):
            report = self.sample_report(test_cases="1. **Health** [AC-1, AC-2]: verified.", pass_fail=invalid)
            self.assertTrue(validate_case_coverage(report, ["AC-1", "AC-2"]), invalid)

    def test_a_passing_case_cannot_hide_a_conflicting_second_case(self):
        report = self.sample_report(
            test_cases="1. **Health** [AC-1, AC-2]: OK.\n2. **Other** [AC-1]: OK.",
            pass_fail="| 1 | Health [AC-1, AC-2] | PASS | OK |\n| 2 | Conflict [AC-1] | PASS | OK |")
        self.assertIn("case 2", str(validate_case_coverage(report, ["AC-1", "AC-2"])))

    def test_untested_note_cannot_cover_an_absent_case(self):
        report = self.sample_report(test_cases="1. **Health** [AC-1]: returns 200.",
                                    pass_fail="| 1 | Health [AC-1] | ✅ PASS | OK |",
                                    follow_ups="AC-2 was never tested.")
        self.assertIn("missing coverage for AC-2", str(validate_case_coverage(report, ["AC-1", "AC-2"])))

    def test_fenced_code_in_report_does_not_satisfy_ac_coverage(self) -> None:
        fenced_only = self.sample_report(
            test_cases="1. **Health [AC-2]:** returns 200.\n```text\nAC-1 inside code fence\n```"
        )
        errors = validate_case_coverage(fenced_only, ["AC-1", "AC-2"])
        self.assertEqual(len(errors), 1)
        self.assertIn("AC-1", errors[0])


if __name__ == "__main__":
    unittest.main()
