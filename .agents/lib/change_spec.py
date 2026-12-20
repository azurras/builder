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
LEGACY_ROW_SPEC_NAMES = LEGACY_SPEC_NAMES | frozenset({
    "2026-12-20-13-16-builder-upgrade-spec-architecture-design.md",
    "2026-12-20-13-22-builder-phase1-mechanical-guardrails.md",
})
LEGACY_FORMAT_SPEC_NAMES = LEGACY_ROW_SPEC_NAMES | frozenset({
    "2026-12-20-13-45-builder-spec-tables-and-ste-checks.md",
})
ARCHITECTURE_SECTIONS = ("Current Architecture", "Proposed Architecture")
ARCHITECTURE_AND_DESIGN_SECTIONS = (*ARCHITECTURE_SECTIONS, "Design")
TABLE_SECTIONS = frozenset({"Requirements", "Acceptance Criteria", "Verification Strategy", "Completion Evidence"})
STE_EXEMPT_SECTIONS = frozenset({"Project", "Status", "Review", "Candidate", "Proof Mode"})
MAX_STE_SENTENCE_WORDS = 25
TABLE_SEPARATOR_CELL_RE = re.compile(r"^:?-{3,}:?$")
LABELED_BULLET_RE = re.compile(r"^-\s+\*\*([A-Za-z][A-Za-z0-9 ]*):\*\*\s*(.*)$")
MERMAID_BLOCK_RE = re.compile(r"(?m)^(`{3,}|~{3,})mermaid[ \t]*\r?\n(.*?)\r?\n\1[ \t]*$", re.DOTALL)
SUPPORTED_MERMAID_HEADERS = (
    "flowchart ", "graph ", "sequenceDiagram", "stateDiagram", "classDiagram", "erDiagram",
)
INLINE_CODE_RE = re.compile(r"`[^`\n]+`")
MARKDOWN_LINK_URL_RE = re.compile(r"\]\([^)\n]+\)")
URL_RE = re.compile(r"https?://[^\s'\"`<>)]+")
SENTENCE_SPLIT_RE = re.compile(r"(?<=[.!?])(?:\s+|$)")
BANNED_STE_TERMS = (
    "should", "might", "could", "etc.",
    "utilize", "utilizes", "utilized", "utilizing",
    "leverage", "leverages", "leveraged", "leveraging",
    "simply", "just", "obviously", "basically", "various", "several",
)
BANNED_STE_RE = re.compile(
    r"(?i)(?<!\w)(" + "|".join(re.escape(term) for term in BANNED_STE_TERMS) + r")(?!\w)"
)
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


def uses_legacy_rows(sections: dict[str, str], path: Path | None = None) -> bool:
    return (
        path is not None
        and path.name in LEGACY_ROW_SPEC_NAMES
        and sections.get("Status") == "complete"
    )


def uses_legacy_format(sections: dict[str, str], path: Path | None = None) -> bool:
    return (
        path is not None
        and path.name in LEGACY_FORMAT_SPEC_NAMES
        and sections.get("Status") == "complete"
    )


def strip_backticks(value: str) -> str:
    stripped = value.strip()
    if len(stripped) >= 2 and stripped.startswith("`") and stripped.endswith("`"):
        return stripped[1:-1].strip()
    return stripped


def labeled_bullets_of(text: str) -> dict[str, str] | None:
    fields: dict[str, str] = {}
    lines = [line.strip() for line in text.splitlines() if line.strip()]
    if not lines:
        return None
    for line in lines:
        match = LABELED_BULLET_RE.fullmatch(line)
        if not match or match.group(1) in fields:
            return None
        fields[match.group(1)] = strip_backticks(match.group(2))
    return fields


def proof_mode_of(sections: dict[str, str], path: Path | None = None) -> tuple[str | None, str | None]:
    raw = sections.get("Proof Mode", "").strip()
    if uses_legacy_format(sections, path):
        if raw == "runtime":
            return "runtime", None
        if raw.startswith("native | ") and not missing(raw[9:]):
            return "native", raw[9:].strip()
        return None, None
    fields = labeled_bullets_of(raw)
    if fields is None:
        return None, None
    mode = fields.get("Mode", "")
    if mode == "runtime" and set(fields) == {"Mode"}:
        return "runtime", None
    if mode == "native" and set(fields) == {"Mode", "Reason"} and not missing(fields["Reason"]):
        return "native", fields["Reason"]
    return None, None


def review_of(sections: dict[str, str], path: Path | None = None) -> tuple[str | None, str | None]:
    raw = sections.get("Review", "").strip()
    if uses_legacy_format(sections, path):
        parts = raw.split(" | ")
        if len(parts) == 2 and not missing(parts[0]) and not missing(parts[1]):
            return parts[0].strip(), parts[1].strip()
        return None, None
    fields = labeled_bullets_of(raw)
    if fields is None or set(fields) != {"Reviewer", "Fingerprint"}:
        return None, None
    reviewer, fingerprint = fields["Reviewer"], fields["Fingerprint"]
    if missing(reviewer) or missing(fingerprint):
        return None, None
    return reviewer, fingerprint


def validate_mermaid_section(key: str, body: str, errors: list[str]) -> None:
    blocks = list(MERMAID_BLOCK_RE.finditer(body))
    if not blocks:
        errors.append(f"{key}: include a fenced mermaid diagram block (```mermaid) instead of plain text or ASCII art")
        return
    for block in blocks:
        lines = [line.strip() for line in block.group(2).splitlines() if line.strip() and not line.strip().startswith("%%")]
        if not lines or not any(lines[0].startswith(header) for header in SUPPORTED_MERMAID_HEADERS):
            errors.append(
                f"{key}: mermaid block must start with a supported diagram type "
                "(flowchart, graph, sequenceDiagram, stateDiagram, classDiagram, erDiagram)"
            )
            return


def parse_gfm_row(line: str) -> list[str] | None:
    stripped = line.strip()
    if not (stripped.startswith("|") and stripped.endswith("|") and len(stripped) >= 2):
        return None
    return [cell.strip() for cell in stripped[1:-1].split("|")]


def rows_of(
    sections: dict[str, str],
    key: str,
    columns: int,
    errors: list[str],
    *,
    allow_legacy_rows: bool = False,
) -> dict[str, list[str]]:
    lines = [line.strip() for line in mask_fenced_code(sections.get(key, "")).splitlines() if line.strip()]
    if allow_legacy_rows:
        rows: dict[str, list[str]] = {}
        for line in lines:
            fields = [field.strip() for field in line.split("|")]
            if len(fields) != columns or any(missing(field) for field in fields) or fields[0] in rows:
                errors.append(f"{key}: expected {columns} populated fields and a unique ID per row")
                continue
            rows[fields[0]] = fields[1:]
        return rows

    if len(lines) < 3:
        errors.append(f"{key}: use a Markdown table with a header row, separator row, and data rows")
        return {}
    header = parse_gfm_row(lines[0])
    separator = parse_gfm_row(lines[1])
    if header is None or len(header) != columns or any(not cell for cell in header):
        errors.append(f"{key}: Markdown table header must have {columns} outer-piped columns")
        return {}
    if separator is None or len(separator) != columns or not all(
        TABLE_SEPARATOR_CELL_RE.fullmatch(cell) for cell in separator
    ):
        errors.append(f"{key}: Markdown table separator must have {columns} columns like |---|---|")
        return {}
    rows = {}
    for line in lines[2:]:
        fields = parse_gfm_row(line)
        if fields is None or len(fields) != columns or any(missing(field) for field in fields) or fields[0] in rows:
            errors.append(f"{key}: expected {columns} populated table cells and a unique ID per row")
            continue
        rows[fields[0]] = fields[1:]
    return rows


def prose_segments(key: str, body: str) -> list[str]:
    masked = mask_fenced_code(body)
    segments: list[str] = []
    non_empty = [line.strip() for line in masked.splitlines() if line.strip()]
    if key in TABLE_SECTIONS:
        for index, line in enumerate(non_empty):
            if index < 2:
                continue
            cells = parse_gfm_row(line)
            if cells is not None:
                segments.extend(cells[1:])
        return segments
    for line in non_empty:
        if line.startswith("|") and line.endswith("|"):
            cells = parse_gfm_row(line)
            if cells and all(TABLE_SEPARATOR_CELL_RE.fullmatch(cell) for cell in cells):
                continue
        segments.append(line)
    return segments


def validate_ste_prose(sections: dict[str, str], errors: list[str]) -> None:
    for key, body in sections.items():
        if key in STE_EXEMPT_SECTIONS or missing(body):
            continue
        for segment in prose_segments(key, body):
            scrubbed = URL_RE.sub("", MARKDOWN_LINK_URL_RE.sub("]", INLINE_CODE_RE.sub("", segment)))
            for match in BANNED_STE_RE.finditer(scrubbed):
                word = match.group(1)
                errors.append(
                    f"{key}: avoid non-STE word {word!r}. Use direct Simplified Technical English."
                )
            for sentence in SENTENCE_SPLIT_RE.split(scrubbed):
                words = [token for token in sentence.split() if any(ch.isalnum() for ch in token)]
                if len(words) > MAX_STE_SENTENCE_WORDS:
                    errors.append(
                        f"{key}: sentence has {len(words)} words (limit {MAX_STE_SENTENCE_WORDS}). "
                        "Split it into shorter Simplified Technical English sentences."
                    )


def criteria_of(text: str, path: Path | None = None) -> list[str]:
    sections = markdown_sections(text)
    return list(rows_of(sections, "Acceptance Criteria", 3, [], allow_legacy_rows=uses_legacy_rows(sections, path)))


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
    legacy_rows = uses_legacy_rows(sections, path)
    requirements = rows_of(sections, "Requirements", 2, errors, allow_legacy_rows=legacy_rows)
    criteria = rows_of(sections, "Acceptance Criteria", 3, errors, allow_legacy_rows=legacy_rows)
    checks = rows_of(sections, "Verification Strategy", 2, errors, allow_legacy_rows=legacy_rows)
    if not legacy_rows:
        validate_ste_prose(sections, errors)
    for prefix, items in (("R", requirements), ("AC", criteria)):
        if not items or list(items) != [f"{prefix}-{i+1}" for i in range(len(items))]:
            errors.append(f"Use consecutive IDs from {prefix}-1")
    if {row[0] for row in criteria.values()} != set(requirements):
        errors.append("Map each criterion to one defined requirement and cover every requirement")
    if checks.keys() != criteria.keys():
        errors.append("Give each criterion exactly one verification strategy")
    legacy_format = uses_legacy_format(sections, path)
    if not legacy_format:
        for arch_key in ARCHITECTURE_SECTIONS:
            if arch_key in sections:
                validate_mermaid_section(arch_key, sections[arch_key], errors)
    mode, _ = proof_mode_of(sections, path)
    if mode is None:
        errors.append(
            "Proof Mode requires `- **Mode:** `runtime`` or `- **Mode:** `native`` with `- **Reason:** <reason>`"
        )
    status = sections.get("Status")
    if status not in {"draft", "reviewed", "blocked", "verified", "complete"}:
        errors.append("Invalid Status")
    if status != "draft" and not errors:
        reviewer, fingerprint = review_of(sections, path)
        if reviewer is None or fingerprint != contract_id(text, path):
            errors.append(
                "Review must use `- **Reviewer:**` and `- **Fingerprint:**` matching the current contract fingerprint"
            )
    if status in {"verified", "complete"}:
        if sections.get("Open Questions") != "None." or missing(sections.get("Outcome", "")):
            errors.append("Resolve open questions and record the actual outcome")
        if not re.fullmatch("[0-9a-f]{40}", sections.get("Candidate", "")):
            errors.append("Candidate must be the full verified commit ID")
        results = rows_of(sections, "Completion Evidence", 3, errors, allow_legacy_rows=legacy_rows)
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
