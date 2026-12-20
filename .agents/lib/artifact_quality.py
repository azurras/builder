"""Quality validators for Builder Markdown artifacts."""

from __future__ import annotations

import datetime as dt
from pathlib import Path
import re
import shlex
from typing import Iterator, NamedTuple

from spoke_registry import SLUG_RE


PLAN_STATUSES = {
    "draft",
    "ready-for-review",
    "ready-for-execution",
    "in-progress",
    "blocked",
    "complete",
}

REPORT_STATUSES = {
    "draft",
    "complete",
    "blocked",
    "superseded",
}

PLAN_REQUIRED_SECTIONS = (
    "Document Status",
    "Objective",
    "Goals",
    "Inputs",
    "Branch",
    "Non-Goals",
    "Assumptions",
    "Open Questions",
    "Task Breakdown",
    "Code Changes",
    "Files and Modules",
    "Unit Testing",
    "Local Testing",
    "Validation",
    "Rollback or Recovery",
    "Risks",
    "Completion Criteria",
)

CURRENT_PLAN_FORMAT = "task-contract-v3"


class LivingPlanHeadings(NamedTuple):
    status: str
    requirements: str
    tasks: str
    verification: str
    notes: str


V2_HEADINGS = LivingPlanHeadings("Document Status", "Acceptance Criteria", "Task Breakdown", "Test Plan", "Implementation Log")
V3_HEADINGS = LivingPlanHeadings("Status of Change", "Requirements", "Tasks Instructions", "Verification", "Implementation Notes")

PLAN_V3_REQUIRED_SECTIONS = (
    "Status of Change", "Overview", "Problem", "Goals", "Non Goals", "Requirements", "Design",
    "Decisions", "Open Questions", "Verification", "Implementation Notes", "References", "Tasks Instructions",
    "Branch", "Assumptions", "Expected Changes", "Rollback or Recovery", "Risks", "Outcome", "Project", "Plan Format",
)

PLAN_V2_REQUIRED_SECTIONS = (
    "Plan Format",
    "Document Status",
    "Objective",
    "Background",
    "Goals",
    "Non-Goals",
    "Acceptance Criteria",
    "Inputs",
    "Branch",
    "Assumptions",
    "Open Questions",
    "Design",
    "Expected Changes",
    "Task Breakdown",
    "Test Plan",
    "Rollback or Recovery",
    "Risks",
    "Implementation Log",
    "Outcome",
)

PLAN_LOG_ENTRY_FIELDS = ("Change", "Reason", "Impact")

# Plans and reports name their project here. Documents written before the
# field existed have no such section and remain valid.
PROJECT_SECTION = "Project"

REPORT_REQUIRED_SECTIONS = (
    "Document Status",
    "Story/Issue",
    "Branch",
    "App / Environment",
    "Local Run Details",
    "Test Cases",
    "Data Sent",
    "Response Received",
    "Pass / Fail",
    "Evidence",
    "Bugs / Follow-ups",
)

UNIT_TEST_ONLY_PATTERNS = (
    r"\bunit tests?\b",
    r"\bgradlew\s+test\b",
    r"\bmvn\s+test\b",
    r"\bnpm\s+(run\s+)?test\b",
    r"\bpnpm\s+(run\s+)?test\b",
    r"\byarn\s+test\b",
    r"\bpytest\b",
    r"\bpython\s+-m\s+unittest\b",
    r"\bgo\s+test\b",
    r"\bcargo\s+test\b",
    r"\bdotnet\s+test\b",
    r"\bjest\b",
    r"\bvitest\b",
)

LOCAL_COMMAND_LABEL = (
    r"local\s+(?:(?:app(?:lication)?|cli|worker|desktop|consumer)\s+)?"
    r"(?:command|invocation|launch|run)"
)

LOCAL_APP_RUN_PATTERNS = (
    r"\blocalhost\b",
    r"\b127\.0\.0\.1\b",
    r"\b0\.0\.0\.0\b",
    r"\bserver\.port\b",
    r"\bbase url\b",
    r"\bport\s*(?:[:=]|\|)\s*\d+",
    r"\bbootrun\b",
    r"\bnpm\s+run\s+dev\b",
    r"\byarn\s+dev\b",
    r"\bpnpm\s+dev\b",
    r"\buvicorn\b",
    r"\bflask\s+run\b",
    r"\brails\s+server\b",
    r"\bdotnet\s+run\b",
)

RUNTIME_DATA_PATTERNS = (
    r"\bcommand arguments?\b",
    r"\bstdin\b",
    r"\binput file\b",
    r"\bqueue message\b",
    r"\bconsumer input\b",
    r"\b(GET|POST|PUT|PATCH|DELETE|HEAD|OPTIONS)\s+/",
    r"\bcurl\b",
    r"\bhttps?://",
    r"\bquery params?\b",
    r"\brequest body\b",
    r"\bpayload\b",
    r"\bform data\b",
    r"\bui input\b",
    r"\bclicked?\b",
    r"\btyped?\b",
    r"\bbrowser\b",
)

RUNTIME_RESPONSE_PATTERNS = (
    r"\bexit\s+(code|status)\s*[:=]?\s*-?\d+\b",
    r"\b(stdout|stderr)\b",
    r"\boutput (file|artifact)\b",
    r"\bworker result\b",
    r"\bHTTP/1\.[01]\s+\d{3}\b",
    r"\bstatus\s*(code)?\s*[:=]?\s*\d{3}\b",
    r"\b\d{3}\s+(OK|Created|Accepted|No Content|Bad Request|Unauthorized|Forbidden|Not Found|Conflict|Internal Server Error)\b",
    r"\bresponse body\b",
    r"\bredirect\b",
    r"\bscreenshot\b",
    r"\bui (result|state|message)\b",
    r"\blog excerpt\b",
)


def _label(path: Path | None) -> str:
    return f"{path}: " if path else ""


FENCE_LINE = re.compile(r"(?m)^ {0,3}(?P<fence>`{3,}|~{3,})(?P<info>[^\r\n]*)")


def fenced_blocks(markdown: str) -> Iterator[tuple[re.Match[str], re.Match[str] | None]]:
    opening = None
    for boundary in FENCE_LINE.finditer(markdown):
        fence = boundary["fence"]
        if opening is not None:
            if fence.startswith(opening["fence"]) and not boundary["info"].strip():
                yield opening, boundary
                opening = None
        elif fence[0] == "~" or "`" not in boundary["info"]:
            opening = boundary
    if opening is not None:
        yield opening, None


def mask_fenced_code(markdown: str) -> str:
    """Hide examples from structural checks while retaining offsets into the source."""
    parts = []
    cursor = 0
    for opening, closing in fenced_blocks(markdown):
        parts.append(markdown[cursor:opening.start()])
        cursor = closing.end() if closing else len(markdown)
        parts.append(re.sub(r"[^\r\n]+", lambda m: " " * len(m[0]), markdown[opening.start():cursor]))
    parts.append(markdown[cursor:])
    return "".join(parts)


def markdown_section_headings(markdown: str) -> Iterator[re.Match[str]]:
    """Yield H2 locations in the source, excluding headings inside Markdown fences."""
    return re.finditer(r"(?m)^##[ \t]+(?P<heading>[^\r\n]+)", mask_fenced_code(markdown))


def markdown_sections(markdown: str) -> dict[str, str]:
    matches = list(markdown_section_headings(markdown))
    sections: dict[str, str] = {}
    for index, match in enumerate(matches):
        start = match.end()
        end = matches[index + 1].start() if index + 1 < len(matches) else len(markdown)
        sections[match["heading"].strip()] = markdown[start:end].strip()
    return sections


HEADER_PROJECT_RE = re.compile(r"(?im)^-\s+\*\*Project:\*\*\s*`?([a-z0-9-]+)`?\s*$")


def project_of(markdown: str) -> str | None:
    """The Project section or header metadata value with formatting removed, or None when absent."""
    sections = markdown_sections(markdown)
    if PROJECT_SECTION in sections:
        return sections[PROJECT_SECTION].strip().strip("`").strip()
    locations = list(markdown_section_headings(markdown))
    header = markdown[:locations[0].start()] if locations else markdown
    match = HEADER_PROJECT_RE.search(header)
    return match.group(1).strip() if match else None


def _validate_project_shape(markdown: str, path: Path | None, errors: list[str]) -> None:
    project = project_of(markdown)
    if project is not None and not SLUG_RE.fullmatch(project):
        errors.append(f"{_label(path)}Project must be one lowercase hyphenated project slug, not {project!r}")


def _plain_status(value: str) -> str:
    first = value.strip().splitlines()[0].strip() if value.strip() else ""
    first = re.sub(r"^[-*]\s*", "", first).strip()
    return first.strip("`").lower()


def _require_sections(
    sections: dict[str, str],
    required: tuple[str, ...],
    errors: list[str],
    path: Path | None,
) -> None:
    for section in required:
        if section not in sections:
            errors.append(f"{_label(path)}missing required section: {section}")


def _matches_any(value: str, patterns: tuple[str, ...]) -> bool:
    return any(re.search(pattern, value, re.IGNORECASE) for pattern in patterns)


def _has_nonempty_fenced_block(value: str) -> bool:
    return any(closing is not None and value[opening.end():closing.start()].strip()
               for opening, closing in fenced_blocks(value))


def _labeled_field_pattern(label: str) -> str:
    """Match a field written as `Label: value`, `**Label:** value` or a `| Label | value |` table row.

    `label` is a regular expression. The value is captured as `line_value` or `cell_value`.
    """
    name = rf"(?:\*\*)?(?:{label})(?:\*\*)?"
    return (
        r"(?mi)^[ \t]*(?:"
        rf"(?:[-*][ \t]*)?{name}[ \t]*:(?:\*\*)?[ \t]*(?P<line_value>.*)$"
        rf"|\|[ \t]*{name}[ \t]*:?(?:\*\*)?[ \t]*\|(?P<cell_value>(?:\\\||[^|\n])*)"
        r")"
    )


def _labeled_field_values(label: str, text: str) -> list[str]:
    """Every value given for label in text, in order and stripped, including empty values."""
    return [
        (match.group("line_value") or match.group("cell_value") or "").strip()
        for match in re.finditer(_labeled_field_pattern(label), text)
    ]


def _first_labeled_field_value(label: str, text: str) -> str:
    """The first value given for label in text, or an empty string when the label is absent."""
    values = _labeled_field_values(label, text)
    return values[0] if values else ""


PLAN_TASK_FIELDS = (
    "Dependencies", "Files", "Symbols", "Inspection", "Behavior", "Invariants",
    "Boundary/API", "Effects and failures", "Tests and evidence", "Verification",
)


def _validate_legacy_code_edits(
    task: str, status: str, path: Path | None, errors: list[str], *, current_plan: bool = False
) -> None:
    fields = mask_fenced_code(task) if current_plan else task
    headings = list(re.finditer(r"(?m)^####[ \t]+Code Edit[ \t]+", fields))
    for ordinal, heading in enumerate(headings, start=1):
        end = headings[ordinal].start() if ordinal < len(headings) else len(task)
        block = fields[heading.end():end]
        literal_block = task[heading.end():end]
        if not re.search(r"(?m)^-\s*File:\s*`?[^`\n]+`?\s*$", block):
            errors.append(f"{_label(path)}Code Edit {ordinal} missing File")
        line_match = re.search(r"(?m)^-\s*Lines:\s*(.+?)\s*$", block)
        if not line_match:
            errors.append(f"{_label(path)}Code Edit {ordinal} missing Lines")
        else:
            lines = line_match.group(1).strip().lower()
            concrete_line = re.match(r"(before|after)\s+\d+$", lines) or re.match(r"\d+(-\d+)?$", lines)
            pending = lines == "line range pending file inspection"
            if not concrete_line and not pending:
                errors.append(f"{_label(path)}Code Edit {ordinal} has invalid Lines value {lines!r}")
            if pending and (status in {"ready-for-execution", "complete"} or current_plan and status == "in-progress"):
                errors.append(f"{_label(path)}Code Edit {ordinal} has line range pending in {status} plan")
        action = ""
        action_match = re.search(r"(?m)^-\s*Action:\s*(.+?)\s*$", block)
        if not action_match:
            errors.append(f"{_label(path)}Code Edit {ordinal} missing Action")
        else:
            action = action_match.group(1).strip().lower()
            if action not in {"add", "replace", "delete", "move"}:
                errors.append(f"{_label(path)}Code Edit {ordinal} has invalid Action")
        if "Current:" not in block and action != "add":
            errors.append(f"{_label(path)}Code Edit {ordinal} missing Current")
        if "Proposed:" not in block:
            errors.append(f"{_label(path)}Code Edit {ordinal} missing Proposed")
        if "Verification:" not in block:
            errors.append(f"{_label(path)}Code Edit {ordinal} missing Verification")
        has_code = _has_nonempty_fenced_block(literal_block) if current_plan else literal_block.count("```") >= 2
        if not has_code:
            errors.append(f"{_label(path)}Code Edit {ordinal} must include fenced code")


def _validate_task_contracts(
    breakdown: str, status: str, path: Path | None, errors: list[str], section: str = "Task Breakdown"
) -> bool:
    """Validate each ordered task; return whether any task uses a contract."""
    instructions = mask_fenced_code(breakdown)
    headings = list(re.finditer(r"(?m)^###[ \t]+Task[ \t]+(\d+)\b[^\n]*", instructions))
    if not headings:
        errors.append(f"{_label(path)}{section} must include ordered task headings")
    numbers = [int(heading.group(1)) for heading in headings]
    if numbers != list(range(1, len(numbers) + 1)):
        errors.append(f"{_label(path)}Task headings must be sequential starting at Task 1")

    has_contract = False
    for index, heading in enumerate(headings):
        end = headings[index + 1].start() if index + 1 < len(headings) else len(breakdown)
        task = instructions[heading.end():end]
        label = f"{_label(path)}Task {heading.group(1)}"
        if re.search(r"(?m)^####[ \t]+Code Edit[ \t]+", task):
            _validate_legacy_code_edits(breakdown[heading.end():end], status, path, errors,
                                        current_plan=section == V3_HEADINGS.tasks)
            continue
        has_contract = True
        for field in PLAN_TASK_FIELDS:
            value = _first_labeled_field_value(re.escape(field), task)
            if not value:
                errors.append(f"{label} missing {field}: supply a task contract or legacy Code Edit block")
            elif status in {"ready-for-execution", "in-progress", "complete"} and re.search(
                r"(?i)\b(TBD|TODO)\b|pending file inspection|line range pending", value
            ):
                errors.append(f"{label} unresolved {field} in {status} plan")
    return has_contract


def plan_format_of(markdown: str) -> str:
    return markdown_sections(markdown).get("Plan Format", "").strip()


def validate_implementation_plan_text(markdown: str, path: Path | None = None) -> list[str]:
    sections = markdown_sections(markdown)
    plan_format = sections.get("Plan Format", "")
    if plan_format == CURRENT_PLAN_FORMAT:
        errors = _validate_living_plan(sections, V3_HEADINGS, PLAN_V3_REQUIRED_SECTIONS, path)
        titles = re.findall(r"(?m)^#[ \t]+([^\r\n]*)", mask_fenced_code(markdown))
        if len(titles) != 1 or not titles[0].strip(" \t#") or not markdown.lstrip().startswith("# "):
            errors.append(f"{_label(path)}start the plan with one descriptive H1 title")
        seen = set()
        for heading in markdown_section_headings(markdown):
            name = heading["heading"].strip()
            if name in seen and name in PLAN_V3_REQUIRED_SECTIONS:
                errors.append(f"{_label(path)}duplicate required section: {name}")
            seen.add(name)
    elif plan_format == "task-contract-v2":
        errors = _validate_living_plan(sections, V2_HEADINGS, PLAN_V2_REQUIRED_SECTIONS, path)
    else:
        errors = _validate_task_contract_v1_plan(sections, path)
    _validate_project_shape(markdown, path, errors)
    return errors


def _validate_living_plan(
    sections: dict[str, str], headings: LivingPlanHeadings, required: tuple[str, ...], path: Path | None
) -> list[str]:
    errors: list[str] = []
    _require_sections(sections, required, errors, path)
    for section in required:
        if section in sections and not sections[section].strip():
            errors.append(f"{_label(path)}{section} must not be empty")
    status_field = sections.get(headings.status, "")
    status = status_field if headings == V3_HEADINGS else _plain_status(status_field)
    if status not in PLAN_STATUSES:
        errors.append(f"{_label(path)}invalid or empty plan status {status!r}")

    _validate_task_contracts(sections.get(headings.tasks, ""), status, path, errors, headings.tasks)
    criterion_ids = _acceptance_criterion_ids(sections.get(headings.requirements, ""), path, errors, headings.requirements)
    test_plan = mask_fenced_code(sections.get(headings.verification, ""))
    for criterion_id in criterion_ids:
        if not re.search(rf"\b{criterion_id}\b", test_plan):
            errors.append(f"{_label(path)}{headings.verification} does not cover {criterion_id}")
    notes = mask_fenced_code(sections.get(headings.notes, ""))
    _validate_log_entries(notes, path, errors, headings.notes)
    if headings == V3_HEADINGS and headings.notes in sections and not re.search(r"(?m)^###[ \t]+", notes):
        if "No entries yet." not in (line.strip() for line in notes.splitlines()):
            errors.append(f"{_label(path)}{headings.notes} needs a dated entry or 'No entries yet.'")

    outcome = mask_fenced_code(sections.get("Outcome", ""))
    if status == "complete":
        if re.match(r"(?i)\s*pending\b", outcome):
            errors.append(f"{_label(path)}complete plan Outcome must not be pending")
        for criterion_id in criterion_ids:
            if not re.search(rf"\b{criterion_id}\b", outcome):
                errors.append(f"{_label(path)}complete plan Outcome does not report {criterion_id}")
    return errors


AC_DEFINITION_RE = re.compile(r"(?m)^[ \t]*(?:[-*|][ \t]*)?\**AC-(\d+)\b")


def _acceptance_criterion_ids(criteria: str, path: Path | None, errors: list[str], section: str) -> list[str]:
    numbers = [int(number) for number in AC_DEFINITION_RE.findall(mask_fenced_code(criteria))]
    if not numbers:
        errors.append(f"{_label(path)}{section} must define AC-1 and onward")
    elif numbers != list(range(1, len(numbers) + 1)):
        errors.append(f"{_label(path)}{section} IDs must be sequential starting at AC-1")
    return [f"AC-{number}" for number in numbers]


def plan_acceptance_criteria_of(plan_markdown: str) -> list[str]:
    """Ordered AC-N IDs defined in a living implementation plan, or [] for legacy plans."""
    sections = markdown_sections(plan_markdown)
    plan_format = sections.get("Plan Format", "").strip()
    if plan_format == CURRENT_PLAN_FORMAT:
        criteria_section = sections.get(V3_HEADINGS.requirements, "")
    elif plan_format == "task-contract-v2":
        criteria_section = sections.get(V2_HEADINGS.requirements, "")
    else:
        return []
    seen: set[int] = set()
    ordered_ids: list[str] = []
    for raw_number in AC_DEFINITION_RE.findall(mask_fenced_code(criteria_section)):
        number = int(raw_number)
        if number not in seen:
            seen.add(number)
            ordered_ids.append(f"AC-{number}")
    return ordered_ids


def _validate_log_entries(log: str, path: Path | None, errors: list[str], section: str) -> None:
    headings = list(re.finditer(r"(?m)^###[ \t]+(.*)$", log))
    for index, heading in enumerate(headings):
        title = heading.group(1).strip()
        label = f"{_label(path)}{section} entry {title!r}"
        date_match = re.match(r"(\d{4}-\d{2}-\d{2}) - \S", title)
        try:
            dt.date.fromisoformat(date_match.group(1) if date_match else "")
        except ValueError:
            errors.append(f"{label} must be titled 'YYYY-MM-DD - Title'")
        end = headings[index + 1].start() if index + 1 < len(headings) else len(log)
        entry = log[heading.end():end]
        for field in PLAN_LOG_ENTRY_FIELDS:
            if not _first_labeled_field_value(re.escape(field), entry):
                errors.append(f"{label} missing {field}")


def _validate_task_contract_v1_plan(sections: dict[str, str], path: Path | None) -> list[str]:
    errors: list[str] = []
    _require_sections(sections, PLAN_REQUIRED_SECTIONS, errors, path)
    status = _plain_status(sections.get("Document Status", ""))
    if status not in PLAN_STATUSES:
        errors.append(f"{_label(path)}invalid or empty plan status {status!r}")

    breakdown = sections.get("Task Breakdown", "")
    plan_format = sections.get("Plan Format", "").strip()
    if plan_format and plan_format != "task-contract-v1":
        errors.append(f"{_label(path)}unsupported Plan Format {plan_format!r}")
    # Unversioned literal-patch plans keep their original whole-plan checks.
    # Their non-edit delivery tasks predate the per-task contract format.
    if not plan_format and "#### Code Edit" in breakdown:
        if not re.search(r"(?m)^###\s+Task\s+\d+\b", breakdown):
            errors.append(f"{_label(path)}Task Breakdown must include ordered task headings")
        _validate_legacy_code_edits(breakdown, status, path, errors)
        return errors

    has_contract = _validate_task_contracts(breakdown, status, path, errors)

    if has_contract or plan_format == "task-contract-v1":
        for section in PLAN_REQUIRED_SECTIONS:
            if section in sections and not sections[section].strip():
                errors.append(f"{_label(path)}{section} must not be empty")
    return errors


def _is_test_command(command: str) -> bool:
    invocation = command.strip().lstrip("`").split("`", 1)[0]
    try:
        tokens = shlex.split(invocation, posix=False)
    except ValueError:
        return True  # An unparseable invocation cannot establish application execution.
    if not tokens:
        return True
    executable = re.split(r"[/\\]", tokens[0].strip("\"'"))[-1].lower().removesuffix(".exe")
    arguments = [token.strip("\"'") for token in tokens[1:]]
    if executable in {"pytest", "jest", "vitest"}:
        return True
    if re.fullmatch(r"python(?:\d+(?:\.\d+)*)?|py", executable):
        return any(argument == "-m" and arguments[index + 1] in {"unittest", "pytest"}
                   for index, argument in enumerate(arguments[:-1]))
    if executable in {"gradle", "gradlew", "gradlew.bat", "mvn", "mvnw", "mvnw.cmd"}:
        return any(argument.rsplit(":", 1)[-1] == "test" for argument in arguments)
    if executable in {"cargo", "go", "dotnet", "npm", "pnpm", "yarn", "npx"}:
        subcommands = [argument for argument in arguments if not argument.startswith("-")]
        return bool(subcommands) and (
            subcommands[0] in {"test", "jest", "vitest"}
            or subcommands[:2] in (["run", "test"], ["exec", "jest"], ["exec", "vitest"])
        )
    return False


def validate_test_report_text(markdown: str, path: Path | None = None) -> list[str]:
    errors: list[str] = []
    sections = markdown_sections(markdown)
    _require_sections(sections, REPORT_REQUIRED_SECTIONS, errors, path)
    _validate_project_shape(markdown, path, errors)

    status = _plain_status(sections.get("Document Status", ""))
    if status and status not in REPORT_STATUSES:
        errors.append(f"{_label(path)}invalid test report status {status!r}")

    for section in ("Data Sent", "Response Received", "Pass / Fail", "Evidence"):
        if section in sections and not sections[section].strip():
            errors.append(f"{_label(path)}{section} must not be empty")

    app_context = "\n".join(
        sections.get(section, "")
        for section in ("App / Environment", "Local Run Details", "Evidence")
    )
    data_sent = sections.get("Data Sent", "")
    response_received = sections.get("Response Received", "")
    report_body = "\n".join(sections.values())

    local_commands = _labeled_field_values(LOCAL_COMMAND_LABEL, app_context)
    has_application_command = any(
        not _is_test_command(command)
        for command in local_commands
    )
    has_local_app_run = has_application_command or _matches_any(app_context, LOCAL_APP_RUN_PATTERNS)
    # A non-empty fenced block of actual input or output is the primary evidence; the phrase
    # lists still accept older reports written before that rule.
    has_runtime_data = (_has_nonempty_fenced_block(data_sent)
                        or _matches_any(data_sent, RUNTIME_DATA_PATTERNS))
    has_runtime_response = (_has_nonempty_fenced_block(response_received)
                            or _matches_any(response_received, RUNTIME_RESPONSE_PATTERNS))
    mentions_unit_tests = _matches_any(report_body, UNIT_TEST_ONLY_PATTERNS)

    if status == "complete":
        if not has_local_app_run:
            errors.append(
                f"{_label(path)}complete test report must identify the local application command, runtime, port, or base URL under test"
            )
        if not has_runtime_data:
            errors.append(
                f"{_label(path)}complete test report Data Sent must contain a fenced block of the actual input (request, command arguments, fixture or message)"
            )
        if not has_runtime_response:
            errors.append(
                f"{_label(path)}complete test report Response Received must contain a fenced block of the actual output (response, exit status, artifact or log excerpt)"
            )
    if status == "complete" and mentions_unit_tests and not (
        has_local_app_run and has_runtime_data and has_runtime_response
    ):
        errors.append(
            f"{_label(path)}test reports are for local app verification; unit test output alone is not sufficient evidence"
        )

    return errors


CASE_TAGS = re.compile(r"\[(AC-[1-9][0-9]*(?:, *AC-[1-9][0-9]*)*)\]$")
CASE_LINE = re.compile(r"^ *(\d+)\. +(.+?\](?:\*\*)?):(?:\*\*)? +.+$")
RESULT_LINE = re.compile(r"^ *\| *(\d+) *\|([^|]+)\|([^|]+)\|.*\| *$")


def compact_criteria(count: int) -> list[str]:
    if not 1 <= count <= 1000:
        raise ValueError("--criteria-count must be between 1 and 1000")
    return [f"AC-{number}" for number in range(1, count + 1)]


def validate_case_coverage(report: str, required: list[str], source: str = "scope") -> list[str]:
    """Count a tag only on the same numbered case and passing result."""
    if not required:
        return ["No criteria found. Supply a living plan or the compact criterion count."]
    sections = markdown_sections(report)
    cases: dict[str, str] = {}
    results: dict[str, str] = {}
    errors: list[str] = []
    for section, pattern, labels in (("Test Cases", CASE_LINE, cases), ("Pass / Fail", RESULT_LINE, results)):
        for line in mask_fenced_code(sections.get(section, "")).splitlines():
            match = pattern.fullmatch(line)
            if not match:
                continue
            number, label = match[1], match[2].replace("**", "").strip()
            if number in labels:
                errors.append(f"duplicate case {number} in {section}")
            if section == "Pass / Fail" and match[3].strip() not in {"✅ PASS", "PASS"}:
                errors.append(f"case {number} did not pass")
                continue
            labels[number] = label
    covered: set[str] = set()
    for number in sorted(cases.keys() | results.keys()):
        case = cases.get(number, "")
        result = results.get(number, "")
        tags = CASE_TAGS.search(case)
        if case != result and (tags or CASE_TAGS.search(result)):
            errors.append(f"case {number} must have the same name and tags in Test Cases and Pass / Fail")
        elif tags:
            covered.update(tag.strip() for tag in tags[1].split(","))
    errors.extend(f"missing coverage for {criterion} from {source}. Match the numbered case and PASS row."
                  for criterion in required if criterion not in covered)
    errors.extend(f"unexpected criterion {tag} outside {source}" for tag in sorted(covered.difference(required)))
    return errors


def validate_report_covers_plan(
    report_markdown: str,
    plan_markdown: str,
    report_path: Path | None = None,
    plan_path: Path | None = None,
) -> list[str]:
    criterion_ids = plan_acceptance_criteria_of(plan_markdown)
    if not criterion_ids:
        return []
    errors = validate_case_coverage(report_markdown, criterion_ids, str(plan_path or "plan"))
    return [f"{_label(report_path)}{error}" for error in errors]
