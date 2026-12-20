from __future__ import annotations

import re
import sys
import importlib.util
import subprocess
import tempfile
from pathlib import Path
import unittest


ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / ".agents" / "lib"))

from artifact_quality import (
    CURRENT_PLAN_FORMAT,
    plan_acceptance_criteria_of,
    plan_format_of,
    project_of,
    validate_implementation_plan_text,
    validate_report_covers_plan,
    validate_test_report_text,
)
from builder_hub import markdown_links
from project_registry_fixture import write_project_registry


VALID_PLAN = """# Sample Plan

## Document Status
ready-for-execution

## Objective
Ship the change.

## Goals
- Goal one.

## Inputs
- Issue 42.

## Branch
`codex/sample-plan`

## Non-Goals
- None.

## Assumptions
- Tests exist.

## Open Questions
None.

## Task Breakdown

### Task 1 - Replace config fallback

Sequence / dependencies:
- First task.

Implementation notes:
- Replace the fallback.

#### Code Edit 1.1
- File: `src/main/java/App.java`
- Lines: 42-58
- Action: replace

Current:
```java
String secret = "fallback";
```

Proposed:
```java
String secret = requiredSecret();
```

Verification:
- `./gradlew test`

## Code Changes
- Task 1.1 replaces `src/main/java/App.java`.

## Files and Modules
- `src/main/java/App.java`

## Unit Testing
- `./gradlew test`

## Local Testing
- Start the app and hit `/health`.

## Validation
- Tests and local check pass.

## Rollback or Recovery
- Revert the commit.

## Risks
- Low.

## Completion Criteria
- PR merged.
"""


class ArtifactQualityTests(unittest.TestCase):
    def contract_plan(self) -> str:
        start = VALID_PLAN.index("### Task 1")
        end = VALID_PLAN.index("## Code Changes")
        return VALID_PLAN[:start].replace("## Document Status", "## Plan Format\ntask-contract-v1\n\n## Document Status") + """### Task 1 - Reject missing configuration
Dependencies: None; first task.
Files: `src/main/java/App.java`
Symbols: `App.requiredSecret`
Inspection: Read implementation and caller at baseline commit abc1234.
Required skill: write-chris-street-style-code before code edits.
Behavior: Reject missing configuration at startup.
Invariants: No fallback secret is accepted.
Boundary/API: Keep existing startup configuration interface.
Effects and failures: Missing input fails startup with a redacted error.
Tests and evidence: Regression for absent secret; valid configuration remains accepted.
Verification: `./gradlew test --tests AppTest`

""" + VALID_PLAN[end:]

    def test_hub_validates_new_plans_without_literal_code_edits(self) -> None:
        script = ROOT / ".agents/skills/publish-builder-changes/scripts/validate_hub_state.py"
        spec = importlib.util.spec_from_file_location("hub_validation", script)
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            write_project_registry(root)
            for name in module.ARTIFACT_DIRS:
                (root / name).mkdir(parents=True, exist_ok=True)
            for name in module.INDEX_FILES:
                target = root / name
                target.parent.mkdir(parents=True, exist_ok=True)
                target.write_text("# Fixture\n", encoding="utf-8")
            plan = root / "docs/implementation-plans/2099-04-05-new-plan.md"
            for content, expected in ((self.contract_plan(), 0), ("# Vague new plan\nDo something.\n", 1)):
                plan.write_text(content, encoding="utf-8")
                result = subprocess.run([sys.executable, str(script), "--root", str(root)], text=True, capture_output=True)
                self.assertEqual(result.returncode, expected, result.stdout + result.stderr)

    def test_markdown_links_ignore_code_spans_and_fences(self) -> None:
        markdown = (
            "See the [plan](plan.md) and `[this](std::stop_token token)`.\n"
            "```cpp\nauto worker = [this](std::stop_token token) {};\n```\n"
            "Then the [report](report.md).\n"
        )
        self.assertEqual(markdown_links(markdown), ["plan.md", "report.md"])

    def test_inspected_symbol_contract_does_not_require_literal_patch(self) -> None:
        self.assertEqual(validate_implementation_plan_text(self.contract_plan()), [])

    def test_contract_requires_each_actionable_field(self) -> None:
        import re
        for field in ("Dependencies", "Files", "Symbols", "Inspection", "Behavior", "Invariants", "Boundary/API", "Effects and failures", "Tests and evidence", "Verification"):
            with self.subTest(field=field):
                invalid = re.sub(rf"(?m)^{re.escape(field)}:.*$", f"{field}:", self.contract_plan())
                self.assertTrue(any(field in error for error in validate_implementation_plan_text(invalid)))

    def test_each_task_needs_its_own_contract_or_patch(self) -> None:
        invalid = self.contract_plan().replace("## Code Changes", "### Task 2 - Unspecified work\nDo something later.\n\n## Code Changes")
        self.assertTrue(any("Task 2" in error for error in validate_implementation_plan_text(invalid)))

    def test_legacy_plan_retains_non_edit_delivery_tasks(self) -> None:
        historical = VALID_PLAN.replace("## Code Changes", "### Task 2 - Publish verified result\nRun the existing delivery workflow after Task 1.\n\n## Code Changes")
        self.assertEqual(validate_implementation_plan_text(historical), [])

    def test_versioned_literal_plan_requires_nonempty_document_sections(self) -> None:
        import re
        versioned = VALID_PLAN.replace("## Document Status", "## Plan Format\ntask-contract-v1\n\n## Document Status")
        for section in ("Risks", "Branch", "Rollback or Recovery"):
            with self.subTest(section=section):
                invalid = re.sub(rf"(?ms)(^## {re.escape(section)}\n).*?(?=^## |\Z)", r"\1\n", versioned)
                self.assertTrue(any(section in error for error in validate_implementation_plan_text(invalid)))

    def test_ready_contract_rejects_unresolved_inspection(self) -> None:
        invalid = self.contract_plan().replace("Read implementation and caller at baseline commit abc1234.", "pending file inspection")
        self.assertTrue(any("Inspection" in error for error in validate_implementation_plan_text(invalid)))

    def test_status_must_be_present_and_nonempty(self) -> None:
        invalid = self.contract_plan().replace("ready-for-execution", "")
        self.assertTrue(any("status" in error.lower() for error in validate_implementation_plan_text(invalid)))

    def test_valid_implementation_plan_passes(self) -> None:
        self.assertEqual(validate_implementation_plan_text(VALID_PLAN), [])

    def test_ready_plan_rejects_pending_line_ranges(self) -> None:
        invalid = VALID_PLAN.replace("- Lines: 42-58", "- Lines: line range pending file inspection")

        errors = validate_implementation_plan_text(invalid)

        self.assertTrue(any("line range pending" in error for error in errors), errors)

    def test_plan_rejects_task_without_code_edit(self) -> None:
        invalid = VALID_PLAN.replace("#### Code Edit 1.1", "#### Edit 1.1")

        errors = validate_implementation_plan_text(invalid)

        self.assertTrue(any("Code Edit" in error for error in errors), errors)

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
                self.assertEqual(validate_test_report_text(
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
                self.assertTrue(validate_test_report_text(self.local_execution_report(*incomplete_fields)))

    def test_local_command_labels_do_not_turn_unit_tests_into_application_execution(self) -> None:
        for command in ("pytest -q", "python -m unittest discover", "python -B -m unittest discover",
                        "python3 -m unittest discover", "cargo test --lib", "dotnet test"):
            with self.subTest(command=command):
                report = self.local_execution_report(
                    f"Local command: `{command}`.",
                    "Command arguments: native test options; ran unit tests only.",
                    "Exit code: 0; stdout: all unit tests passed.",
                )
                self.assertTrue(validate_test_report_text(report))

    def test_report_accepts_application_execution_alongside_unit_tests(self) -> None:
        report = self.local_execution_report(
            "Local command: `pytest -q`.\nLocal command: `./exporter source.csv result.json`.",
            "Command arguments: source.csv and result.json.",
            "Exit code: 0; output file result.json contains expected records.",
        )
        self.assertEqual(validate_test_report_text(report), [])

    def test_fenced_input_and_output_blocks_prove_runtime_data_without_keywords(self) -> None:
        report = self.local_execution_report(
            "Local command: `./exporter source.csv result.json`.",
            "### 1. Export\n\n```text\nsource.csv with 3 rows\n```",
            "### 1. Export\n\n```json\n{\"exported\": 3}\n```",
        )

        self.assertEqual(validate_test_report_text(report), [])

    def test_markdown_input_headings_remain_part_of_report_evidence(self) -> None:
        report = self.local_execution_report(
            "Local command: `./render-markdown source.md`.",
            "```markdown\n## Example heading\nThe source text.\n```",
            "```html\n<h2>Example heading</h2>\n```",
        )
        self.assertEqual(validate_test_report_text(report), [])

    def test_empty_fenced_blocks_do_not_prove_runtime_data(self) -> None:
        report = self.local_execution_report(
            "Local command: `./exporter source.csv result.json`.",
            "### 1. Export\n\n```text\n\n```",
            "### 1. Export\n\n```\n   \n```",
        )

        errors = validate_test_report_text(report)

        self.assertTrue(any("Data Sent" in error for error in errors), errors)
        self.assertTrue(any("Response Received" in error for error in errors), errors)

    def test_application_arguments_can_contain_test_runner_names(self) -> None:
        report = self.local_execution_report(
            "Local command: `./exporter pytest-results.csv result.json`.",
            "Command arguments: pytest-results.csv and result.json.",
            "Exit code: 0; output file result.json contains expected records.",
        )
        self.assertEqual(validate_test_report_text(report), [])

    def test_test_report_requires_request_response_evidence(self) -> None:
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

        errors = validate_test_report_text(report)

        self.assertTrue(any("Data Sent" in error for error in errors), errors)
        self.assertTrue(any("Response Received" in error for error in errors), errors)
        self.assertTrue(any("Evidence" in error for error in errors), errors)

    def test_test_report_rejects_unit_test_only_evidence(self) -> None:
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

        errors = validate_test_report_text(report)

        self.assertTrue(any("local app" in error.lower() for error in errors), errors)

    def test_blocked_test_report_can_record_missing_local_app_testing(self) -> None:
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

        self.assertEqual(validate_test_report_text(report), [])


LIVING_PLAN = """# Sample Living Plan

## Plan Format
task-contract-v2

## Document Status
ready-for-execution

## Project
builder

## Objective
Reject startup when the signing secret is missing.

## Background
The app silently falls back to a shared development secret.

## Goals
- Startup fails fast without `JWT_SECRET`, measured by AC-1.

## Non-Goals
- Rotating existing secrets: operations owns rotation.

## Acceptance Criteria
- AC-1: Starting without `JWT_SECRET` exits with a redacted error.
- AC-2: Starting with `JWT_SECRET` serves `/health` with 200.

## Inputs
Issue 42.

## Branch
`codex/issue-42-require-secret` from `main`.

## Assumptions
Configuration loads through `App.requiredSecret`.

## Open Questions
None.

## Design
Replace the fallback with a required lookup. Rejected: logging a warning, because the app would still run insecurely.

## Expected Changes
- `src/main/java/App.java`: required secret lookup.

## Task Breakdown

### Task 1 - Reject missing configuration
Dependencies: None; first task.
Files: `src/main/java/App.java`
Symbols: `App.requiredSecret`
Inspection: Read implementation and caller at baseline commit abc1234.
Behavior: Reject missing configuration at startup.
Invariants: No fallback secret is accepted.
Boundary/API: Keep existing startup configuration interface.
Effects and failures: Missing input fails startup with a redacted error.
Tests and evidence: Regression for absent secret; valid configuration remains accepted.
Verification: `./gradlew test --tests AppTest`

## Test Plan
- AC-1: `AppTest.rejectsMissingSecret`, then start locally without the variable.
- AC-2: Start locally with the variable and request `/health`.

## Rollback or Recovery
Revert the commit.

## Risks
Developers without `JWT_SECRET` must set one.

## Implementation Log
No entries yet.

## Outcome
Pending.
"""

LOG_ENTRY = """- Change: Read the secret through `Environment` instead of `System.getenv`.
- Reason: Tests inject configuration through `Environment`.
- Impact: Task 1 Symbols updated; no acceptance change.
"""


def plan_with_required_sections(v2_plan: str) -> str:
    heading_changes = {
        "Document Status": "Status of Change",
        "Objective": "Overview",
        "Background": "Problem",
        "Non-Goals": "Non Goals",
        "Acceptance Criteria": "Requirements",
        "Inputs": "References",
        "Task Breakdown": "Tasks Instructions",
        "Test Plan": "Verification",
        "Implementation Log": "Implementation Notes",
    }
    plan = v2_plan.replace("task-contract-v2", "task-contract-v3")
    for old_heading, new_heading in heading_changes.items():
        plan = plan.replace(f"## {old_heading}\n", f"## {new_heading}\n")
    return plan.replace("## Expected Changes", "## Decisions\nReject startup without a secret.\n\n## Expected Changes")


V3_PLAN = plan_with_required_sections(LIVING_PLAN)


class LivingPlanTests(unittest.TestCase):
    save_script = ROOT / ".agents/skills/write-implementation-plan/scripts/save_implementation_plan.py"
    log_script = ROOT / ".agents/skills/write-implementation-plan/scripts/log_plan_change.py"

    def errors_for(self, plan: str) -> list[str]:
        return validate_implementation_plan_text(plan)

    def without_section(self, section: str) -> str:
        return re.sub(rf"(?ms)^## {re.escape(section)}\n.*?(?=^## |\Z)", "", LIVING_PLAN)

    def completed_plan(self, outcome: str) -> str:
        return LIVING_PLAN.replace("ready-for-execution", "complete").replace("## Outcome\nPending.", f"## Outcome\n{outcome}")

    def run_script(self, script: Path, *arguments: str, stdin: str) -> subprocess.CompletedProcess[str]:
        return subprocess.run([sys.executable, str(script), *arguments], input=stdin, text=True, capture_output=True)

    def test_living_plan_passes(self) -> None:
        self.assertEqual(self.errors_for(LIVING_PLAN), [])
        self.assertEqual(self.errors_for(V3_PLAN), [])

    def test_v3_plan_requires_a_title_outside_fenced_examples(self) -> None:
        for replacement in ("", "#   ", "### Sample title", "```markdown\n# Sample title\n```",
                            "# First title\n\n# Second title"):
            with self.subTest(replacement=replacement):
                invalid = V3_PLAN.replace("# Sample Living Plan", replacement)
                self.assertTrue(self.errors_for(invalid))

    def test_v3_plan_requires_content_in_each_named_section(self) -> None:
        sections = ("Status of Change", "Overview", "Problem", "Goals", "Non Goals", "Requirements",
                    "Design", "Decisions", "Open Questions", "Verification", "Implementation Notes",
                    "References", "Tasks Instructions", "Branch", "Assumptions", "Expected Changes",
                    "Rollback or Recovery", "Risks", "Outcome", "Project", "Plan Format")
        for section in sections:
            for heading in ("", f"## {section}\n  \n"):
                with self.subTest(section=section, heading=heading):
                    invalid = re.sub(rf"(?ms)^## {re.escape(section)}\n.*?(?=^## |\Z)", heading, V3_PLAN)
                    self.assertTrue(self.errors_for(invalid))

    def test_example_headings_do_not_satisfy_missing_plan_sections(self) -> None:
        for fence in ("```", "~~~"):
            with self.subTest(fence=fence):
                invalid = V3_PLAN.replace("## Decisions\nReject startup without a secret.",
                                          f"{fence}markdown\n## Decisions\nExample decision.\n{fence}")
                self.assertIn("missing required section: Decisions", self.errors_for(invalid))

    def test_v3_allows_extra_sections_and_rejects_ambiguous_required_sections(self) -> None:
        with_ledger = V3_PLAN + "\n## Delivery Ledger\nTask 1 is ready.\n"
        self.assertEqual(self.errors_for(with_ledger), [])
        duplicate = with_ledger + "\n## Decisions\nAllow development secrets.\n"
        self.assertTrue(any("Decisions" in error for error in self.errors_for(duplicate)))

    def test_example_task_cannot_supply_the_only_task_instructions(self) -> None:
        fenced_task = V3_PLAN.replace("### Task 1", "```markdown\n### Task 1")
        fenced_task = fenced_task.replace("\n## Verification", "\n```\n\n## Verification")
        errors = self.errors_for(fenced_task)
        self.assertTrue(any("task" in error.lower() for error in errors), errors)

    def test_v3_requires_valid_state_tasks_notes_and_verification_for_each_requirement(self) -> None:
        cases = (
            ("ready-for-execution", "finished", "status"),
            ("ready-for-execution", "READY-FOR-EXECUTION", "status"),
            ("ready-for-execution", "`ready-for-execution`", "status"),
            ("ready-for-execution", "- ready-for-execution", "status"),
            ("ready-for-execution", "ready-for-execution\nImplementation starts tomorrow.", "status"),
            ("AC-2: Starting with", "AC-3: Starting with", "Requirements"),
            ("AC-2: Start locally", "Start locally", "Verification"),
            ("Symbols: `App.requiredSecret`", "Symbols:", "Symbols"),
            ("No entries yet.", "### 2026-10-04 - Config change\n- Change: Required the secret.", "Reason"),
            ("No entries yet.", "Work started today.", "Implementation Notes"),
        )
        for original, replacement, diagnostic in cases:
            with self.subTest(diagnostic=diagnostic):
                errors = self.errors_for(V3_PLAN.replace(original, replacement))
                self.assertTrue(any(diagnostic.lower() in error.lower() for error in errors), errors)

        complete = V3_PLAN.replace("ready-for-execution", "complete")
        self.assertTrue(self.errors_for(complete))
        missing_result = complete.replace("Pending.", "AC-1 met.")
        self.assertTrue(any("AC-2" in error for error in self.errors_for(missing_result)))
        self.assertEqual(self.errors_for(complete.replace("Pending.", "AC-1 met. AC-2 met.")), [])

    def test_living_plan_requires_each_section(self) -> None:
        for section in ("Background", "Non-Goals", "Acceptance Criteria", "Design", "Expected Changes",
                        "Test Plan", "Implementation Log", "Outcome"):
            with self.subTest(section=section):
                errors = self.errors_for(self.without_section(section))
                self.assertIn(f"missing required section: {section}", errors)

    def test_v3_literal_edits_accept_markdown_code_and_reject_pending_active_ranges(self) -> None:
        task = VALID_PLAN.split("## Task Breakdown\n", 1)[1].split("## Code Changes\n", 1)[0]
        task = task.replace("```java", "~~~markdown").replace("```", "~~~")
        task = task.replace("String secret = requiredSecret();", "#### Code Edit example\n## Example heading")
        before, rest = V3_PLAN.split("## Tasks Instructions\n", 1)
        _, after = rest.split("## Verification\n", 1)
        plan = before + "## Tasks Instructions\n" + task + "## Verification\n" + after
        self.assertEqual(self.errors_for(plan), [])
        pending = plan.replace("ready-for-execution", "in-progress").replace("42-58", "line range pending file inspection")
        self.assertTrue(any("line range pending" in error for error in self.errors_for(pending)))

    def test_acceptance_criteria_must_be_sequential(self) -> None:
        criteria_lines = ("- AC-1: Starting without `JWT_SECRET` exits with a redacted error.\n"
                          "- AC-2: Starting with `JWT_SECRET` serves `/health` with 200.")
        for criteria in ("- Starting fails without a secret.", "- AC-1: Fails.\n- AC-3: Serves health."):
            with self.subTest(criteria=criteria):
                invalid = LIVING_PLAN.replace(criteria_lines, criteria)
                self.assertTrue(any("Acceptance Criteria" in error for error in self.errors_for(invalid)))

    def test_test_plan_must_cover_every_criterion(self) -> None:
        invalid = LIVING_PLAN.replace("- AC-2: Start locally", "- Start locally")
        self.assertEqual(self.errors_for(invalid), ["Test Plan does not cover AC-2"])

    def test_log_entries_need_date_and_change_reason_impact(self) -> None:
        without_reason = LOG_ENTRY.replace("- Reason: Tests inject configuration through `Environment`.\n", "")
        cases = (
            ("### Switched config source\n" + LOG_ENTRY, "must be titled 'YYYY-MM-DD - Title'"),
            ("### 2026-10-04 - Switched config source\n" + without_reason, "missing Reason"),
        )
        for log, expected in cases:
            with self.subTest(expected=expected):
                invalid = LIVING_PLAN.replace("## Implementation Log\nNo entries yet.", f"## Implementation Log\n{log}")
                errors = self.errors_for(invalid)
                self.assertTrue(any(expected in error for error in errors), errors)

    def test_complete_plan_reports_every_criterion(self) -> None:
        self.assertEqual(self.errors_for(self.completed_plan("- AC-1: Met.\n- AC-2: Met.")), [])
        self.assertIn("complete plan Outcome must not be pending", self.errors_for(self.completed_plan("Pending.")))
        self.assertEqual(self.errors_for(self.completed_plan("- AC-1: Met.")),
                         ["complete plan Outcome does not report AC-2"])

    def test_unknown_plan_format_is_still_rejected(self) -> None:
        unknown = LIVING_PLAN.replace("task-contract-v2", "task-contract-v9")
        self.assertTrue(any("unsupported Plan Format" in error for error in self.errors_for(unknown)))

    def test_save_cli_requires_current_format_for_new_plans(self) -> None:
        v1_plan = ArtifactQualityTests().contract_plan()
        with tempfile.TemporaryDirectory() as directory:
            write_project_registry(Path(directory))
            plans = Path(directory) / "docs/implementation-plans"
            cases = (
                ("Living", V3_PLAN, 0),
                ("Incomplete", V3_PLAN.replace("Symbols: `App.requiredSecret`", "Symbols:"), 1),
                ("Previous", LIVING_PLAN, 1),
                ("Contract", v1_plan, 1),
                ("Unversioned", VALID_PLAN, 1),
            )
            for title, content, expected in cases:
                with self.subTest(title=title):
                    result = self.run_script(self.save_script, "--root", directory, "--date", "2099-04-05",
                                             "--time", "09:30", "--title", title, stdin=content)
                    self.assertEqual(result.returncode, expected, result.stdout + result.stderr)
                    saved_names = {path.name for path in plans.glob("*.md")} if plans.exists() else set()
                    self.assertEqual(f"2099-04-05-09-30-builder-{title.lower()}.md" in saved_names, expected == 0)
                    self.assertNotIn(f"2099-04-05-{title.lower()}.md", saved_names)

            existing_v1_plan = plans / "2099-04-05-existing.md"
            existing_v1_plan.write_text(v1_plan, encoding="utf-8")
            replaced = self.run_script(self.save_script, "--root", directory, "--date", "2099-04-05",
                                       "--title", "Existing", "--overwrite",
                                       stdin=v1_plan.replace("Ship the change.", "Ship it."))
            self.assertEqual(replaced.returncode, 0, replaced.stdout + replaced.stderr)
            self.assertIn("Ship it.", existing_v1_plan.read_text(encoding="utf-8"))

    def test_overwrite_preserves_v3_format_and_allows_edits_to_v2(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            write_project_registry(root)
            plans = root / "docs/implementation-plans"
            plans.mkdir(parents=True)
            target = plans / "2099-04-05-09-30-builder-existing.md"
            arguments = ("--root", directory, "--date", "2099-04-05", "--title", "Existing", "--overwrite")
            target.write_bytes(V3_PLAN.encode("utf-8"))
            refused = self.run_script(self.save_script, *arguments, stdin=LIVING_PLAN)
            self.assertNotEqual(refused.returncode, 0)
            self.assertEqual(target.read_bytes(), V3_PLAN.encode("utf-8"))

            target.write_bytes(LIVING_PLAN.encode("utf-8"))
            edited_v2 = LIVING_PLAN.replace("Pending.", "Local verification pending.")
            replaced = self.run_script(self.save_script, *arguments, stdin=edited_v2)
            self.assertEqual(replaced.returncode, 0, replaced.stdout + replaced.stderr)
            self.assertEqual(target.read_text(encoding="utf-8"), edited_v2)

    def test_save_cli_names_the_project_in_new_plans(self) -> None:
        unlabeled_plan = LIVING_PLAN.replace("## Project\nbuilder\n\n", "")
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            write_project_registry(root, active=("home-lab",), retired=("old-shop",))
            plans = root / "docs/implementation-plans"
            refusals = (
                ("Unlabeled", V3_PLAN.replace("## Project\nbuilder\n\n", ""), "Project"),
                ("Unknown", V3_PLAN.replace("## Project\nbuilder", "## Project\nstranger"), "Unknown project"),
                ("Retired", V3_PLAN.replace("## Project\nbuilder", "## Project\nold-shop"), "retired"),
            )
            for title, content, expected_message in refusals:
                with self.subTest(title=title):
                    result = self.run_script(self.save_script, "--root", directory, "--date", "2099-04-05",
                                             "--title", title, stdin=content)
                    self.assertEqual(result.returncode, 1, result.stdout + result.stderr)
                    self.assertIn(expected_message, result.stderr)
            self.assertFalse(plans.exists())

            standalone_plan = V3_PLAN.replace("## Project\nbuilder", "## Project\n`home-lab`")
            # The second title already starts with the project, so it names the same file instead of doubling it.
            for title in ("Router upgrade", "Home lab router upgrade"):
                with self.subTest(title=title):
                    result = self.run_script(self.save_script, "--root", directory, "--date", "2099-04-05",
                                             "--time", "09:30", "--title", title, "--overwrite", stdin=standalone_plan)
                    self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
            self.assertEqual([path.name for path in plans.glob("*.md")],
                             ["2099-04-05-09-30-home-lab-router-upgrade.md"])

            historical_plan = plans / "2099-04-05-historical.md"
            historical_plan.write_text(unlabeled_plan, encoding="utf-8")
            replaced = self.run_script(self.save_script, "--root", directory, "--date", "2099-04-05",
                                       "--title", "Historical", "--overwrite",
                                       stdin=unlabeled_plan.replace("Pending.", "Still pending."))
            self.assertEqual(replaced.returncode, 0, replaced.stdout + replaced.stderr)
            self.assertIn("Still pending.", historical_plan.read_text(encoding="utf-8"))

    def test_project_section_holds_one_slug(self) -> None:
        self.assertEqual(project_of(LIVING_PLAN), "builder")
        self.assertIsNone(project_of(LIVING_PLAN.replace("## Project\nbuilder\n\n", "")))
        invalid = LIVING_PLAN.replace("## Project\nbuilder", "## Project\nBuilder hub")
        self.assertEqual(self.errors_for(invalid),
                         ["Project must be one lowercase hyphenated project slug, not 'Builder hub'"])

    def test_log_helper_appends_entries_in_order_and_sets_status(self) -> None:
        crlf_entry = LOG_ENTRY.strip().replace("\n", "\r\n")
        with tempfile.TemporaryDirectory() as directory:
            plan_file = Path(directory) / "plan.md"
            plan_file.write_bytes(LIVING_PLAN.replace("\n", "\r\n").encode("utf-8"))
            for title, status in (("Switched config source", "in-progress"), ("Added health retry", None)):
                status_arguments = ["--status", status] if status else []
                result = self.run_script(self.log_script, "--plan", str(plan_file), "--date", "2026-10-04",
                                         "--title", title, *status_arguments, stdin=LOG_ENTRY)
                self.assertEqual(result.returncode, 0, result.stdout + result.stderr)

            updated_plan = plan_file.read_bytes().decode("utf-8")
            expected_ending = ("## Implementation Log\r\n\r\n"
                               "### 2026-10-04 - Switched config source\r\n\r\n" + crlf_entry + "\r\n\r\n"
                               "### 2026-10-04 - Added health retry\r\n\r\n" + crlf_entry + "\r\n\r\n"
                               "## Outcome\r\nPending.\r\n")
            self.assertTrue(updated_plan.endswith(expected_ending), updated_plan[-700:])
            untouched_prefix = LIVING_PLAN[:LIVING_PLAN.index("## Implementation Log")]
            expected_prefix = untouched_prefix.replace("ready-for-execution", "in-progress").replace("\n", "\r\n")
            self.assertTrue(updated_plan.startswith(expected_prefix))
            self.assertEqual(validate_implementation_plan_text(updated_plan), [])

    def test_v3_log_append_preserves_notes_fenced_examples_and_other_bytes(self) -> None:
        example = "```markdown\n# Sample title\n## Status of Change\ndraft\n\n## Implementation Notes\nExample text.\n```"
        notes = "~~~markdown\n## Outcome\n### Sample output\nNo entries yet.\n~~~\n\nPreserve café fixture details.  "
        initial_notes = f"{notes}\n\nNo entries yet."
        original = V3_PLAN.replace("## Plan Format", f"{example}\n\n## Plan Format").replace("No entries yet.", initial_notes)
        self.assertEqual(self.errors_for(original), [])
        with tempfile.TemporaryDirectory() as directory:
            plan_file = Path(directory) / "plan.md"
            plan_file.write_bytes(original.replace("\n", "\r\n").encode("utf-8"))
            expected = original.replace("ready-for-execution", "in-progress").replace(initial_notes, notes)
            for title in ("Switched config source", "Added health retry"):
                result = self.run_script(self.log_script, "--plan", str(plan_file), "--date", "2026-10-04",
                                         "--title", title, "--status", "in-progress", stdin=LOG_ENTRY)
                self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
                entry = f"### 2026-10-04 - {title}\n\n{LOG_ENTRY.strip()}"
                expected = expected.replace("## Outcome\nPending.", f"{entry}\n\n## Outcome\nPending.")
                self.assertEqual(plan_file.read_bytes(), expected.replace("\n", "\r\n").encode("utf-8"))

    def test_log_helper_creates_missing_section_before_outcome_in_older_formats(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            plan_file = Path(directory) / "plan.md"
            for name, original in (("v1", ArtifactQualityTests().contract_plan()), ("unversioned", VALID_PLAN)):
                with self.subTest(plan_format=name):
                    outcome = "## Outcome\nPending.\n"
                    plan_file.write_bytes((original + "\n" + outcome).encode("utf-8"))
                    result = self.run_script(self.log_script, "--plan", str(plan_file), "--date", "2026-10-04",
                                             "--title", "Closed out", stdin=LOG_ENTRY)
                    self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
                    entry = f"## Implementation Log\n\n### 2026-10-04 - Closed out\n\n{LOG_ENTRY}\n"
                    self.assertEqual(plan_file.read_bytes(), (original + "\n" + entry + outcome).encode("utf-8"))

    def test_log_helper_leaves_plan_unchanged_when_result_is_invalid(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            plan_file = Path(directory) / "plan.md"
            plan_file.write_text(LIVING_PLAN, encoding="utf-8", newline="\n")
            original_bytes = plan_file.read_bytes()
            cases = (
                (["--status", "finished"], LOG_ENTRY, 2),
                ([], "- Change: Something without a reason.", 1),
                (["--status", "complete"], LOG_ENTRY, 1),
            )
            for extra_arguments, entry, expected in cases:
                with self.subTest(arguments=extra_arguments, entry=entry):
                    result = self.run_script(self.log_script, "--plan", str(plan_file), "--title", "Attempt",
                                             *extra_arguments, stdin=entry)
                    self.assertEqual(result.returncode, expected, result.stdout + result.stderr)
                    self.assertEqual(plan_file.read_bytes(), original_bytes)


PLAIN_CRITERIA = ("- AC-1: Starting without `JWT_SECRET` exits with a redacted error.\n"
                  "- AC-2: Starting with `JWT_SECRET` serves `/health` with 200.")

TABLE_CRITERIA = ("| ID | Done when |\n"
                  "|---|---|\n"
                  "| **AC-1** | Starting without `JWT_SECRET` exits with a redacted error. |\n"
                  "| AC-2 | Starting with `JWT_SECRET` serves `/health` with 200. |")

PLAIN_TASK_CONTRACT = LIVING_PLAN[LIVING_PLAN.index("Dependencies:"):LIVING_PLAN.index("\n\n## Test Plan")]

TABLE_TASK_CONTRACT = """| Contract | Detail |
|---|---|
| **Dependencies** | None; first task. |
| **Files** | `src/main/java/App.java` |
| **Symbols** | `App.requiredSecret` |
| **Inspection** | Read implementation and caller at baseline commit abc1234. |
| Behavior | Reject missing configuration at startup. |
| Invariants | No fallback secret is accepted. |
| Boundary/API | Keep existing startup configuration interface. |
| Effects and failures | Missing input fails startup with a redacted error. |
| Tests and evidence | Regression for absent secret; valid configuration remains accepted. |
| Verification | `./gradlew test --tests AppTest` |"""

BOLD_LOG_ENTRY = """### 2026-10-04 - Read the secret through Environment

- **Change:** Read the secret through `Environment` instead of `System.getenv`.
- **Reason:** Tests inject configuration through `Environment`.
- **Impact:** Task 1 Symbols updated; no acceptance change.
"""


def pretty_living_plan() -> str:
    return (LIVING_PLAN.replace(PLAIN_CRITERIA, TABLE_CRITERIA)
            .replace(PLAIN_TASK_CONTRACT, TABLE_TASK_CONTRACT)
            .replace("## Implementation Log\nNo entries yet.", f"## Implementation Log\n{BOLD_LOG_ENTRY}"))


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

    plan_example = ROOT / ".agents/skills/write-implementation-plan/references/example.md"
    report_example = ROOT / ".agents/skills/write-test-report/references/example.md"
    report_template = ROOT / ".agents/skills/write-test-report/references/template.md"

    def test_table_and_bold_plan_forms_validate(self) -> None:
        pretty_plan = pretty_living_plan()

        self.assertNotIn("Dependencies:", pretty_plan)
        self.assertEqual(validate_implementation_plan_text(pretty_plan), [])

    def test_table_and_bold_plan_forms_still_require_values(self) -> None:
        pretty_plan = pretty_living_plan()
        cases = (
            (pretty_plan.replace("| Behavior | Reject missing configuration at startup. |", "| Behavior | |"),
             "Task 1 missing Behavior"),
            (pretty_plan.replace("| AC-2 | Starting", "| AC-3 | Starting"), "Acceptance Criteria IDs must be sequential"),
            (pretty_plan.replace("- **Reason:** Tests inject configuration through `Environment`.\n", ""),
             "missing Reason"),
        )
        for invalid_plan, expected_error in cases:
            with self.subTest(expected_error=expected_error):
                errors = validate_implementation_plan_text(invalid_plan)
                self.assertTrue(any(expected_error in error for error in errors), errors)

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
                self.assertEqual(validate_test_report_text(self.report_run_by(run_details)), [])

    def test_bold_and_table_test_runner_labels_do_not_prove_a_run(self) -> None:
        for run_details in ("- **Local command:** `pytest tests`",
                            "| **Local command** | `./gradlew test` |"):
            with self.subTest(run_details=run_details):
                errors = validate_test_report_text(self.report_run_by(run_details))
                self.assertTrue(any("local application command" in error for error in errors), errors)

    def test_environment_table_port_identifies_a_local_run(self) -> None:
        report = self.report_run_by("Started from the candidate checkout.").replace(
            "Candidate checkout with isolated fixture directory.",
            "| Setting | Value |\n|---|---|\n| Port | 8081 |")

        self.assertEqual(validate_test_report_text(report), [])

    def test_reference_examples_validate(self) -> None:
        plan_example = self.plan_example.read_text(encoding="utf-8")
        self.assertEqual(plan_format_of(plan_example), CURRENT_PLAN_FORMAT)
        self.assertEqual(validate_implementation_plan_text(plan_example), [])
        self.assertEqual(validate_test_report_text(self.report_example.read_text(encoding="utf-8")), [])

    def test_helpers_store_utf8_stdin_unchanged(self) -> None:
        marked_text = "✅ Met — café"
        plan = plan_with_required_sections(pretty_living_plan()).replace(
            "shared development secret.", f"shared development secret. {marked_text}")
        report = self.report_run_by("- **Local command:** `./export-tool in.csv`").replace("PASS:", f"{marked_text} PASS:")
        scripts = ROOT / ".agents/skills"
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            write_project_registry(root)
            report_with_project = report.replace("## Story/Issue", "## Project\nbuilder\n\n## Story/Issue")
            saved_plan = root / "docs/implementation-plans/2099-04-05-09-30-builder-encoding.md"
            runs = (
                ("save plan", [scripts / "write-implementation-plan/scripts/save_implementation_plan.py",
                               "--root", directory, "--date", "2099-04-05", "--time", "09:30", "--title", "Encoding"], plan,
                 saved_plan),
                ("log plan change", [scripts / "write-implementation-plan/scripts/log_plan_change.py",
                                     "--plan", str(saved_plan), "--date", "2099-04-06", "--title", "Logged"],
                 f"- **Change:** {marked_text}\n- **Reason:** Probe.\n- **Impact:** None.", saved_plan),
                ("save report", [scripts / "write-test-report/scripts/save_test_report.py",
                                 "--root", directory, "--date", "2099-04-05", "--time", "09:30", "--title", "Encoding"],
                 report_with_project, root / "docs/test-reports/2099-04-05-09-30-builder-encoding.md"),
                ("save memory", [scripts / "save-session-memory/scripts/save_session_memory.py",
                                 "--root", directory, "--project", "builder", "--title", "Probe",
                                 "--date", "2099-04-05", "--time", "09:00"],
                 f"- {marked_text}", root / "docs/session-memory/2099-04-05.md"),
            )
            for name, arguments, stdin_text, stored_file in runs:
                with self.subTest(helper=name):
                    result = subprocess.run([sys.executable, *map(str, arguments)],
                                            input=stdin_text.encode("utf-8"), capture_output=True)
                    self.assertEqual(result.returncode, 0, result.stderr.decode("utf-8", "replace"))
                    self.assertIn(marked_text, stored_file.read_text(encoding="utf-8"))

    def test_reference_tables_have_matching_column_counts(self) -> None:
        for document in (self.plan_example, self.report_example, self.report_template):
            for table in markdown_tables(document.read_text(encoding="utf-8")):
                with self.subTest(document=document.name, header=table[0]):
                    self.assertGreaterEqual(len(table), 2)
                    self.assertRegex(table[1], r"^\|(\s*:?-+:?\s*\|)+$")
                    self.assertEqual({table_cell_count(row) for row in table}, {table_cell_count(table[0])})


class PlanToReportCoverageTests(unittest.TestCase):
    validate_report_script = ROOT / ".agents/skills/write-test-report/scripts/validate_test_report.py"

    def sample_report(self, *, test_cases: str, pass_fail: str = "| 1 | Health [AC-2] | ✅ PASS | OK |",
                      follow_ups: str = "None.") -> str:
        return f"""# Sample: Test Report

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

    def test_plan_acceptance_criteria_extracts_v3_v2_and_skips_legacy(self) -> None:
        self.assertEqual(plan_acceptance_criteria_of(V3_PLAN), ["AC-1", "AC-2"])
        self.assertEqual(plan_acceptance_criteria_of(LIVING_PLAN), ["AC-1", "AC-2"])
        self.assertEqual(plan_acceptance_criteria_of(VALID_PLAN), [])

    def test_report_covers_all_plan_criteria_or_reports_missing_ids(self) -> None:
        covered = self.sample_report(
            pass_fail="| 1 | Missing secret [AC-1] | ✅ PASS | OK |\n| 2 | Health [AC-2] | ✅ PASS | OK |",
            test_cases="1. **Missing secret [AC-1]:** exits.\n2. **Health [AC-2]:** returns 200."
        )
        self.assertEqual(validate_report_covers_plan(covered, V3_PLAN), [])

        follow_up_covered = self.sample_report(
            test_cases="1. **Health [AC-2]:** returns 200.",
            follow_ups="- AC-1 verified by native unit tests only.",
        )
        self.assertIn("missing coverage for AC-1", str(validate_report_covers_plan(follow_up_covered, V3_PLAN)))

        missing = self.sample_report(test_cases="1. **Health [AC-2]:** returns 200.")
        errors = validate_report_covers_plan(missing, V3_PLAN)
        self.assertEqual(len(errors), 1)
        self.assertIn("missing coverage for AC-1", errors[0])

    def test_unmatched_failed_or_duplicated_rows_cannot_prove_coverage(self):
        row = "| 1 | Health [AC-1, AC-2] | ✅ PASS | OK |"
        for invalid in (row.replace("PASS", "FAIL"), row.replace("1 |", "2 |"),
                        row.replace("Health", "Other"), row + "\n" + row,
                        "```text\n" + row + "\n```"):
            report = self.sample_report(test_cases="1. **Health** [AC-1, AC-2]: verified.", pass_fail=invalid)
            self.assertTrue(validate_report_covers_plan(report, V3_PLAN), invalid)

    def test_a_passing_case_cannot_hide_a_conflicting_second_case(self):
        report = self.sample_report(
            test_cases="1. **Health** [AC-1, AC-2]: OK.\n2. **Other** [AC-1]: OK.",
            pass_fail="| 1 | Health [AC-1, AC-2] | PASS | OK |\n| 2 | Conflict [AC-1] | PASS | OK |")
        self.assertIn("case 2", str(validate_report_covers_plan(report, V3_PLAN)))

    def test_untested_note_cannot_cover_an_absent_case(self):
        report = self.sample_report(test_cases="1. **Health** [AC-1]: returns 200.",
                                    pass_fail="| 1 | Health [AC-1] | ✅ PASS | OK |",
                                    follow_ups="AC-2 was never tested.")
        self.assertIn("missing coverage for AC-2", str(validate_report_covers_plan(report, V3_PLAN)))

    def test_fenced_code_in_report_does_not_satisfy_ac_coverage(self) -> None:
        fenced_only = self.sample_report(
            test_cases="1. **Health [AC-2]:** returns 200.\n```text\nAC-1 inside code fence\n```"
        )
        errors = validate_report_covers_plan(fenced_only, V3_PLAN)
        self.assertEqual(len(errors), 1)
        self.assertIn("AC-1", errors[0])

    def test_legacy_plan_without_criteria_requires_no_extra_coverage(self) -> None:
        report = self.sample_report(test_cases="1. **Health:** returns 200.")
        self.assertEqual(validate_report_covers_plan(report, VALID_PLAN), [])

    def test_validate_test_report_cli_accepts_optional_plan_flag(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            temp_dir = Path(directory)
            plan_file = temp_dir / "plan.md"
            report_file = temp_dir / "report.md"
            plan_file.write_text(V3_PLAN, encoding="utf-8")

            report_file.write_text(
                self.sample_report(test_cases="1. **Secret [AC-1, AC-2]:** verified.",
                                   pass_fail="| 1 | Secret [AC-1, AC-2] | ✅ PASS | exit 0 |"),
                encoding="utf-8",
            )
            passed = subprocess.run(
                [sys.executable, "-B", str(self.validate_report_script), "--plan", str(plan_file), str(report_file)],
                capture_output=True, text=True, encoding="utf-8", timeout=30,
            )
            self.assertEqual(passed.returncode, 0, passed.stdout + passed.stderr)

            report_file.write_text(
                self.sample_report(test_cases="1. **Health [AC-2]:** verified."),
                encoding="utf-8",
            )
            failed = subprocess.run(
                [sys.executable, "-B", str(self.validate_report_script), "--plan", str(plan_file), str(report_file)],
                capture_output=True, text=True, encoding="utf-8", timeout=30,
            )
            self.assertEqual(failed.returncode, 1, failed.stdout + failed.stderr)
            self.assertIn("missing coverage for AC-1", failed.stdout)

            missing_plan = subprocess.run(
                [sys.executable, "-B", str(self.validate_report_script), "--plan", str(temp_dir / "missing.md"), str(report_file)],
                capture_output=True, text=True, encoding="utf-8", timeout=30,
            )
            self.assertEqual(missing_plan.returncode, 2)


if __name__ == "__main__":
    unittest.main()
