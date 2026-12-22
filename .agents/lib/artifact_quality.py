"""Quality validators for Builder Markdown artifacts."""

from __future__ import annotations

from pathlib import Path
import re
import shlex
from typing import Iterator

from spoke_registry import SLUG_RE


REPORT_STATUSES = {
    "draft",
    "complete",
    "blocked",
    "superseded",
}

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


def validate_verification_report_text(markdown: str, path: Path | None = None) -> list[str]:
    errors: list[str] = []
    sections = markdown_sections(markdown)
    _require_sections(sections, REPORT_REQUIRED_SECTIONS, errors, path)
    _validate_project_shape(markdown, path, errors)

    status = _plain_status(sections.get("Document Status", ""))
    if status and status not in REPORT_STATUSES:
        errors.append(f"{_label(path)}invalid verification report status {status!r}")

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
                f"{_label(path)}complete verification report must identify the local application command, runtime, port, or base URL under test"
            )
        if not has_runtime_data:
            errors.append(
                f"{_label(path)}complete verification report Data Sent must contain a fenced block of the actual input (request, command arguments, fixture or message)"
            )
        if not has_runtime_response:
            errors.append(
                f"{_label(path)}complete verification report Response Received must contain a fenced block of the actual output (response, exit status, artifact or log excerpt)"
            )
    if status == "complete" and mentions_unit_tests and not (
        has_local_app_run and has_runtime_data and has_runtime_response
    ):
        errors.append(
            f"{_label(path)}verification reports are for local app verification; unit test output alone is not sufficient evidence"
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
        return ["No criteria found. Supply a reviewed spec or a criterion count."]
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
