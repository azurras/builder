"""The durable agreement and its candidate-specific verification record."""
import hashlib
from pathlib import Path
import re

from artifact_quality import (markdown_section_headings, markdown_sections, mask_fenced_code,
                              project_of, validate_case_coverage, validate_test_report_text)

LEGACY_SPEC_NAMES = frozenset({
    "2026-12-20-07-15-builder-authoritative-change-spec.md",
    "2026-12-20-07-36-builder-one-verified-workflow.md",
})
ARCHITECTURE_AND_DESIGN_SECTIONS = ("Current Architecture", "Proposed Architecture", "Design")
LEGACY_CONTRACT = (
    "Project", "Problem", "Intended Outcome", "Goals", "Non-goals", "Current Behavior",
    "Proposed Behavior", "Requirements", "Acceptance Criteria", "Constraints", "Design Decisions",
    "Risks", "Verification Strategy", "Proof Mode", "Regression Protection", "Open Questions",
    "Revision History",
)
LEGACY_FIELDS = (*LEGACY_CONTRACT, "Status", "Review", "Candidate", "Completion Evidence", "Outcome")
CONTRACT = (
    "Project", "Problem", "Intended Outcome", "Goals", "Non-goals", "Current Behavior",
    "Proposed Behavior", *ARCHITECTURE_AND_DESIGN_SECTIONS, "Requirements", "Acceptance Criteria",
    "Constraints", "Design Decisions", "Risks", "Verification Strategy", "Proof Mode",
    "Regression Protection", "Open Questions", "Revision History",
)
FIELDS = (*CONTRACT, "Status", "Review", "Candidate", "Completion Evidence", "Outcome")
PENDING = {"", "pending", "tbd", "todo", "none", "n/a", "-"}


def missing(value: str) -> bool:
    return value.strip().rstrip(".").lower() in PENDING


def schema_for(sections: dict[str, str], path: Path | None = None) -> tuple[tuple[str, ...], tuple[str, ...]]:
    has_new_sections = any(section in sections for section in ARCHITECTURE_AND_DESIGN_SECTIONS)
    if (
        path is not None
        and path.name in LEGACY_SPEC_NAMES
        and sections.get("Status") == "complete"
        and not has_new_sections
    ):
        return LEGACY_CONTRACT, LEGACY_FIELDS
    return CONTRACT, FIELDS


def contract_id(text: str, path: Path | None = None) -> str:
    sections = markdown_sections(text)
    selected_contract, _ = schema_for(sections, path)
    parts = [text.splitlines()[0], *(sections[key] for key in selected_contract)]
    return hashlib.sha256("\0".join(parts).encode()).hexdigest()


def rows_of(sections: dict[str, str], key: str, columns: int, errors: list[str]) -> dict[str, list[str]]:
    rows = {}
    for line in mask_fenced_code(sections.get(key, "")).splitlines():
        if not line.strip():
            continue
        fields = [field.strip() for field in line.split("|")]
        if len(fields) != columns or any(missing(field) for field in fields) or fields[0] in rows:
            errors.append(f"{key}: expected {columns} populated fields and a unique ID per row")
            continue
        rows[fields[0]] = fields[1:]
    return rows


def criteria_of(text: str) -> list[str]:
    return list(rows_of(markdown_sections(text), "Acceptance Criteria", 3, []))


def validate_spec(text: str, path: Path | None = None) -> list[str]:
    errors = []
    sections = markdown_sections(text)
    locations = list(markdown_section_headings(text))
    if locations and len(text[:locations[0].start()].strip().splitlines()) != 1:
        errors.append("Put all scope text in the reviewed sections after the title")
    headings = [match["heading"].strip() for match in locations]
    if not re.match(r"^# [^\s]", text) or len(re.findall(r"(?m)^# ", mask_fenced_code(text))) != 1:
        errors.append("Start with a single descriptive title")
    selected_contract, selected_fields = schema_for(sections, path)
    if len(headings) != len(set(headings)) or set(headings) != set(selected_fields):
        errors.append(
            f"Use each spec section once. Missing or unexpected: {sorted(set(headings) ^ set(selected_fields))}"
        )
    for key in selected_contract:
        content = sections.get(key, "")
        if missing(content) and not (key == "Open Questions" and content == "None."):
            errors.append(f"Missing {key}")
    requirements = rows_of(sections, "Requirements", 2, errors)
    criteria = rows_of(sections, "Acceptance Criteria", 3, errors)
    checks = rows_of(sections, "Verification Strategy", 2, errors)
    for prefix, items in (("R", requirements), ("AC", criteria)):
        if not items or list(items) != [f"{prefix}-{i+1}" for i in range(len(items))]:
            errors.append(f"Use consecutive IDs from {prefix}-1")
    if {row[0] for row in criteria.values()} != set(requirements):
        errors.append("Map each criterion to one defined requirement and cover every requirement")
    if checks.keys() != criteria.keys():
        errors.append("Give each criterion exactly one verification strategy")
    mode = sections.get("Proof Mode", "")
    if mode != "runtime" and (not mode.startswith("native | ") or missing(mode[9:])):
        errors.append("Proof Mode requires runtime or native | reason nothing runs")
    status = sections.get("Status")
    if status not in {"draft", "reviewed", "blocked", "verified", "complete"}:
        errors.append("Invalid Status")
    if status != "draft" and not errors:
        review = sections["Review"].split(" | ")
        if len(review) != 2 or missing(review[0]) or review[1] != contract_id(text, path):
            errors.append("Review must name the reviewer and match the current contract fingerprint")
    if status in {"verified", "complete"}:
        if sections.get("Open Questions") != "None." or missing(sections.get("Outcome", "")):
            errors.append("Resolve open questions and record the actual outcome")
        if not re.fullmatch("[0-9a-f]{40}", sections.get("Candidate", "")):
            errors.append("Candidate must be the full verified commit ID")
        results = rows_of(sections, "Completion Evidence", 3, errors)
        if results.keys() != criteria.keys() or any(row[0] != "PASS" for row in results.values()):
            errors.append("Require one PASS and observed result per acceptance criterion")
    return [f"{path}: {error}" if path else error for error in errors]


BRANCH_LINE = re.compile(r"`[^`\r\n]+` at (?:candidate )?`([0-9a-f]{7,64})`")


def branch_revision(report: str) -> str | None:
    headings = [match["heading"].strip() for match in markdown_section_headings(report)]
    if headings.count("Branch") != 1:
        return None
    identity = BRANCH_LINE.fullmatch(markdown_sections(report)["Branch"])
    return identity.group(1) if identity else None


def report_errors(spec: str, report: str) -> list[str]:
    errors = validate_test_report_text(report)
    fields = markdown_sections(spec)
    sections = markdown_sections(report)
    status = sections.get("Document Status", "")
    if status != "complete":
        errors.append(f"Document Status is {status}, not complete")
    if project_of(report) != fields["Project"]:
        errors.append(f"report Project is {project_of(report)}, expected {fields['Project']}")
    if branch_revision(report) != fields["Candidate"]:
        errors.append(f"report does not name candidate {fields['Candidate']}")
    if not sections.get("Evidence", "").startswith(f"Spec {contract_id(spec)}\n"):
        errors.append("Render evidence against this spec with --spec")
    errors.extend(validate_case_coverage(report, criteria_of(spec)))
    return errors
