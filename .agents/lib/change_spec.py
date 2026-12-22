"""The durable agreement and its candidate-specific verification record."""
from __future__ import annotations

import hashlib
from pathlib import Path
import re

from artifact_quality import (
    markdown_section_headings,
    markdown_sections,
    mask_fenced_code,
    project_of,
    validate_case_coverage,
    validate_verification_report_text,
)

# Closed allowlists for completed pre-v2 specs already published in docs/specs/.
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
LEGACY_V1_SPEC_NAMES = LEGACY_FORMAT_SPEC_NAMES | frozenset({
    "2026-12-20-13-55-builder-spec-mermaid-and-labeled-fields.md",
})

ARCHITECTURE_SECTIONS = ("Current Architecture", "Proposed Architecture")
ARCHITECTURE_AND_DESIGN_SECTIONS = (*ARCHITECTURE_SECTIONS, "Design")
LEGACY_CONTRACT = (
    "Project", "Problem", "Intended Outcome", "Goals", "Non-goals", "Current Behavior",
    "Proposed Behavior", "Requirements", "Acceptance Criteria", "Constraints", "Design Decisions",
    "Risks", "Verification Strategy", "Proof Mode", "Regression Protection", "Open Questions",
    "Revision History",
)
LEGACY_FIELDS = (*LEGACY_CONTRACT, "Status", "Review", "Candidate", "Completion Evidence", "Outcome")
V1_CONTRACT = (
    "Project", "Problem", "Intended Outcome", "Goals", "Non-goals", "Current Behavior",
    "Proposed Behavior", *ARCHITECTURE_AND_DESIGN_SECTIONS, "Requirements", "Acceptance Criteria",
    "Constraints", "Design Decisions", "Risks", "Verification Strategy", "Proof Mode",
    "Regression Protection", "Open Questions", "Revision History",
)
V1_FIELDS = (*V1_CONTRACT, "Status", "Review", "Candidate", "Completion Evidence", "Outcome")

V2_METADATA_FIELDS = (
    "Status", "Project", "Approval", "Revision", "Last Updated",
    "Source Repo", "Implementation Plan", "Proof Mode",
)
V2_SECTIONS = (
    "Problem / Motivation", "Goals", "Non-Goals", "Requirements", "Acceptance Criteria",
    "Verification", "Architecture", "Assumptions", "Risks", "Definition of Done",
    "Open Questions", "Implementation Notes",
)
FIELDS = V2_SECTIONS
V2_BULLET_ONLY_SECTIONS = (
    "Goals", "Non-Goals", "Assumptions", "Risks", "Open Questions", "Implementation Notes",
)
TABLE_SECTIONS = frozenset({
    "Requirements", "Acceptance Criteria", "Verification",
    "Verification Strategy", "Completion Evidence",
})
STE_EXEMPT_SECTIONS = frozenset({"Project", "Status", "Review", "Candidate", "Proof Mode"})
MAX_STE_SENTENCE_WORDS = 25
PENDING = {"", "pending", "tbd", "todo", "none", "n/a", "-"}
VALID_STATUSES = {"draft", "reviewed", "blocked", "verified", "complete"}

TABLE_SEPARATOR_CELL_RE = re.compile(r"^:?-{3,}:?$")
LABELED_BULLET_RE = re.compile(r"^-\s+\*\*([A-Za-z][A-Za-z0-9 ]*):\*\*\s*(.*)$")
APPROVAL_VALUE_RE = re.compile(r"^`?([^`()\s]+)`?\s*\(`?([0-9a-f]{64})`?\)$")
PROOF_NATIVE_RE = re.compile(r"^`?native`?\s*(?:—|--|-)\s*(.+)$")
ISO_DATE_RE = re.compile(r"^\d{4}-\d{2}-\d{2}$")
CHECKLIST_RE = re.compile(r"^- \[([ xX])\]\s+(.+)$")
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
BRANCH_LINE = re.compile(r"`[^`\r\n]+` at (?:candidate )?`([0-9a-f]{7,64})`")


def missing(value: str) -> bool:
    return value.strip().rstrip(".").lower() in PENDING


def strip_backticks(value: str) -> str:
    stripped = value.strip()
    if len(stripped) >= 2 and stripped.startswith("`") and stripped.endswith("`") and stripped.count("`") == 2:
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
        fields[match.group(1)] = match.group(2).strip()
    return fields


def is_legacy_v1(text: str, path: Path | None = None) -> bool:
    if path is None or path.name not in LEGACY_V1_SPEC_NAMES:
        return False
    sections = markdown_sections(text)
    return sections.get("Status") == "complete" and "Problem / Motivation" not in sections


def _v1_schema_for(sections: dict[str, str], path: Path | None = None) -> tuple[tuple[str, ...], tuple[str, ...]]:
    has_new = any(section in sections for section in ARCHITECTURE_AND_DESIGN_SECTIONS)
    if path is not None and path.name in LEGACY_SPEC_NAMES and sections.get("Status") == "complete" and not has_new:
        return LEGACY_CONTRACT, LEGACY_FIELDS
    return V1_CONTRACT, V1_FIELDS


def _v1_uses_legacy_rows(sections: dict[str, str], path: Path | None = None) -> bool:
    return path is not None and path.name in LEGACY_ROW_SPEC_NAMES and sections.get("Status") == "complete"


def _v1_uses_legacy_format(sections: dict[str, str], path: Path | None = None) -> bool:
    return path is not None and path.name in LEGACY_FORMAT_SPEC_NAMES and sections.get("Status") == "complete"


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
    allow_intro: bool = False,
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

    if allow_intro:
        table_start = next((idx for idx, line in enumerate(lines) if line.startswith("|")), len(lines))
        if table_start == 0:
            errors.append(f"{key}: include a short description before the Markdown table")
        table_lines = lines[table_start:]
    else:
        table_lines = lines

    if len(table_lines) < 3:
        errors.append(f"{key}: use a Markdown table with a header row, separator row, and data rows")
        return {}
    header = parse_gfm_row(table_lines[0])
    separator = parse_gfm_row(table_lines[1])
    if header is None or len(header) != columns or any(not cell for cell in header):
        errors.append(f"{key}: Markdown table header must have {columns} outer-piped columns")
        return {}
    if separator is None or len(separator) != columns or not all(
        TABLE_SEPARATOR_CELL_RE.fullmatch(cell) for cell in separator
    ):
        errors.append(f"{key}: Markdown table separator must have {columns} columns like |---|---|")
        return {}
    rows = {}
    for line in table_lines[2:]:
        fields = parse_gfm_row(line)
        if fields is None or len(fields) != columns or fields[0] in rows or missing(fields[0]):
            errors.append(f"{key}: expected {columns} populated table cells and a unique ID per row")
            continue
        if key != "Verification" and any(missing(field) for field in fields):
            errors.append(f"{key}: expected {columns} populated table cells and a unique ID per row")
            continue
        if key == "Verification" and missing(fields[1]):
            errors.append(f"{key}: Strategy cell for {fields[0]} must be populated")
            continue
        rows[fields[0]] = fields[1:]
    return rows


def header_metadata_of(text: str) -> dict[str, str] | None:
    locations = list(markdown_section_headings(text))
    prefix = text[:locations[0].start()].strip() if locations else text.strip()
    lines = prefix.splitlines()
    if len(lines) < 2:
        return None
    return labeled_bullets_of("\n".join(lines[1:]))


def _parse_v2_proof_mode(raw: str) -> tuple[str | None, str | None]:
    cleaned = strip_backticks(raw)
    if cleaned == "runtime":
        return "runtime", None
    match = PROOF_NATIVE_RE.fullmatch(raw.strip())
    if match and not missing(match.group(1)):
        return "native", match.group(1).strip()
    return None, None


def _parse_v2_approval(raw: str) -> tuple[str | None, str | None]:
    match = APPROVAL_VALUE_RE.fullmatch(raw.strip())
    if not match or missing(match.group(1)):
        return None, None
    return match.group(1).strip(), match.group(2).strip()


def _v1_proof_mode_of(sections: dict[str, str], path: Path | None = None) -> tuple[str | None, str | None]:
    raw = sections.get("Proof Mode", "").strip()
    if _v1_uses_legacy_format(sections, path):
        if raw == "runtime":
            return "runtime", None
        if raw.startswith("native | ") and not missing(raw[9:]):
            return "native", raw[9:].strip()
        return None, None
    fields = labeled_bullets_of(raw)
    if fields is None:
        return None, None
    mode = strip_backticks(fields.get("Mode", ""))
    if mode == "runtime" and set(fields) == {"Mode"}:
        return "runtime", None
    if mode == "native" and set(fields) == {"Mode", "Reason"} and not missing(fields["Reason"]):
        return "native", fields["Reason"].strip()
    return None, None


def _v1_review_of(sections: dict[str, str], path: Path | None = None) -> tuple[str | None, str | None]:
    raw = sections.get("Review", "").strip()
    if _v1_uses_legacy_format(sections, path):
        parts = raw.split(" | ")
        if len(parts) == 2 and not missing(parts[0]) and not missing(parts[1]):
            return parts[0].strip(), parts[1].strip()
        return None, None
    fields = labeled_bullets_of(raw)
    if fields is None or set(fields) != {"Reviewer", "Fingerprint"}:
        return None, None
    reviewer = strip_backticks(fields["Reviewer"])
    fingerprint = strip_backticks(fields["Fingerprint"])
    if missing(reviewer) or missing(fingerprint):
        return None, None
    return reviewer, fingerprint


def spec_metadata(text: str, path: Path | None = None) -> dict[str, str]:
    """Canonical metadata view across Spec v2 and closed legacy v1 specs."""
    sections = markdown_sections(text)
    if is_legacy_v1(text, path):
        mode, reason = _v1_proof_mode_of(sections, path)
        reviewer, fingerprint = _v1_review_of(sections, path)
        return {
            "Project": sections.get("Project", "").strip(),
            "Status": sections.get("Status", "").strip(),
            "Candidate": sections.get("Candidate", "").strip(),
            "Proof Mode": mode or "",
            "Proof Reason": reason or "",
            "Approval Reviewer": reviewer or "",
            "Approval Fingerprint": fingerprint or "",
            "Notes": sections.get("Revision History", ""),
            "Evidence Table": sections.get("Completion Evidence", ""),
        }
    header = header_metadata_of(text) or {}
    mode, reason = _parse_v2_proof_mode(header.get("Proof Mode", ""))
    reviewer, fingerprint = _parse_v2_approval(header.get("Approval", ""))
    return {
        "Project": strip_backticks(header.get("Project", "")),
        "Status": strip_backticks(header.get("Status", "")),
        "Candidate": strip_backticks(header.get("Revision", "")),
        "Proof Mode": mode or "",
        "Proof Reason": reason or "",
        "Approval Reviewer": reviewer or "",
        "Approval Fingerprint": fingerprint or "",
        "Notes": sections.get("Implementation Notes", ""),
        "Evidence Table": sections.get("Verification", ""),
    }


def proof_mode_of(sections_or_text: dict[str, str] | str, path: Path | None = None) -> tuple[str | None, str | None]:
    if isinstance(sections_or_text, str):
        meta = spec_metadata(sections_or_text, path)
        mode = meta["Proof Mode"] or None
        reason = meta["Proof Reason"] or None
        return mode, reason
    return _v1_proof_mode_of(sections_or_text, path)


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


def _sub_sections(body: str, level: int) -> dict[str, str]:
    prefix = "#" * level + " "
    pattern = re.compile(rf"(?m)^{re.escape(prefix)}([^\r\n]+)$")
    masked = mask_fenced_code(body)
    matches = list(pattern.finditer(masked))
    result: dict[str, str] = {}
    for idx, match in enumerate(matches):
        start = match.end()
        end = matches[idx + 1].start() if idx + 1 < len(matches) else len(body)
        result[match.group(1).strip()] = body[start:end].strip()
    return result


def _has_bullet_line(text: str) -> bool:
    return any(line.strip().startswith("- ") for line in mask_fenced_code(text).splitlines())


def _non_bullet_lines(text: str) -> list[str]:
    bad: list[str] = []
    for line in mask_fenced_code(text).splitlines():
        stripped = line.strip()
        if not stripped:
            continue
        if not stripped.startswith("- "):
            bad.append(stripped)
    return bad


def _verification_contract_text(body: str) -> str:
    lines = [line.strip() for line in mask_fenced_code(body).splitlines() if line.strip()]
    table_start = next((idx for idx, line in enumerate(lines) if line.startswith("|")), len(lines))
    intro = "\n".join(lines[:table_start])
    rows = rows_of({"Verification": body}, "Verification", 4, [], allow_intro=True)
    stable_rows = "\n".join(f"{ac} | {cols[0]}" for ac, cols in rows.items())
    return f"{intro}\n{stable_rows}".strip()


def _dod_contract_text(body: str) -> str:
    items: list[str] = []
    for line in mask_fenced_code(body).splitlines():
        stripped = line.strip()
        match = CHECKLIST_RE.fullmatch(stripped)
        items.append(match.group(2).strip() if match else stripped)
    return "\n".join(item for item in items if item)


def contract_id(text: str, path: Path | None = None) -> str:
    sections = markdown_sections(text)
    if is_legacy_v1(text, path):
        selected_contract, _ = _v1_schema_for(sections, path)
        parts = [text.splitlines()[0], *(sections[key] for key in selected_contract)]
        return hashlib.sha256("\0".join(parts).encode()).hexdigest()

    header = header_metadata_of(text) or {}
    parts = [
        text.splitlines()[0].strip() if text.splitlines() else "",
        strip_backticks(header.get("Project", "")),
        strip_backticks(header.get("Source Repo", "")),
        header.get("Proof Mode", "").strip(),
        sections.get("Problem / Motivation", ""),
        sections.get("Goals", ""),
        sections.get("Non-Goals", ""),
        sections.get("Requirements", ""),
        sections.get("Acceptance Criteria", ""),
        _verification_contract_text(sections.get("Verification", "")),
        sections.get("Architecture", ""),
        sections.get("Assumptions", ""),
        sections.get("Risks", ""),
        _dod_contract_text(sections.get("Definition of Done", "")),
        sections.get("Open Questions", ""),
    ]
    return hashlib.sha256("\0".join(parts).encode()).hexdigest()


def prose_segments(key: str, body: str) -> list[str]:
    masked = mask_fenced_code(body)
    segments: list[str] = []
    non_empty = [line.strip() for line in masked.splitlines() if line.strip()]
    if key in TABLE_SECTIONS:
        table_start = next((idx for idx, line in enumerate(non_empty) if line.startswith("|")), len(non_empty))
        segments.extend(non_empty[:table_start])
        for offset, line in enumerate(non_empty[table_start:]):
            if offset < 2:
                continue
            cells = parse_gfm_row(line)
            if cells is not None:
                segments.extend(cells[1:])
        return segments
    for line in non_empty:
        if line.startswith("#"):
            continue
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
    legacy = is_legacy_v1(text, path) and _v1_uses_legacy_rows(sections, path)
    return list(rows_of(sections, "Acceptance Criteria", 3, [], allow_legacy_rows=legacy))


def _validate_v1_spec(text: str, path: Path | None) -> list[str]:
    errors: list[str] = []
    sections = markdown_sections(text)
    locations = list(markdown_section_headings(text))
    if locations and len(text[:locations[0].start()].strip().splitlines()) != 1:
        errors.append("Put all scope text in the reviewed sections after the title")
    headings = [match["heading"].strip() for match in locations]
    if not re.match(r"^# [^\s]", text) or len(re.findall(r"(?m)^# ", mask_fenced_code(text))) != 1:
        errors.append("Start with a single descriptive title")
    selected_contract, selected_fields = _v1_schema_for(sections, path)
    if len(headings) != len(set(headings)) or set(headings) != set(selected_fields):
        errors.append(
            f"Use each spec section once. Missing or unexpected: {sorted(set(headings) ^ set(selected_fields))}"
        )
    for key in selected_contract:
        content = sections.get(key, "")
        if missing(content) and not (key == "Open Questions" and content == "None."):
            errors.append(f"Missing {key}")
    legacy_rows = _v1_uses_legacy_rows(sections, path)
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
    if not _v1_uses_legacy_format(sections, path):
        for arch_key in ARCHITECTURE_SECTIONS:
            if arch_key in sections:
                validate_mermaid_section(arch_key, sections[arch_key], errors)
    mode, _ = _v1_proof_mode_of(sections, path)
    if mode is None:
        errors.append("Invalid Proof Mode")
    status = sections.get("Status")
    if status not in VALID_STATUSES:
        errors.append("Invalid Status")
    if status != "draft" and not errors:
        reviewer, fingerprint = _v1_review_of(sections, path)
        if reviewer is None or fingerprint != contract_id(text, path):
            errors.append("Review must match the current contract fingerprint")
    if status in {"verified", "complete"}:
        if sections.get("Open Questions") != "None." or missing(sections.get("Outcome", "")):
            errors.append("Resolve open questions and record the actual outcome")
        if not re.fullmatch("[0-9a-f]{40}", sections.get("Candidate", "")):
            errors.append("Candidate must be the full verified commit ID")
        results = rows_of(sections, "Completion Evidence", 3, errors, allow_legacy_rows=legacy_rows)
        if results.keys() != criteria.keys() or any(row[0] != "PASS" for row in results.values()):
            errors.append("Require one PASS and observed result per acceptance criterion")
    return [f"{path}: {error}" if path else error for error in errors]


def validate_spec(text: str, path: Path | None = None) -> list[str]:
    if is_legacy_v1(text, path):
        return _validate_v1_spec(text, path)

    errors: list[str] = []
    if not re.match(r"^# Spec: [^\s]", text) or len(re.findall(r"(?m)^# ", mask_fenced_code(text))) != 1:
        errors.append("Start with a single `# Spec: <Title>` heading")

    header = header_metadata_of(text)
    if header is None or set(header) != set(V2_METADATA_FIELDS):
        missing_or_extra = sorted(set(header or {}) ^ set(V2_METADATA_FIELDS))
        errors.append(f"Header metadata must include each required bullet once. Missing or unexpected: {missing_or_extra}")
        header = header or {}

    status = strip_backticks(header.get("Status", ""))
    if status not in VALID_STATUSES:
        errors.append("Header `Status` must be one of draft, reviewed, blocked, verified, complete")
    if missing(strip_backticks(header.get("Project", ""))):
        errors.append("Header `Project` must name an active project slug")
    if not ISO_DATE_RE.fullmatch(strip_backticks(header.get("Last Updated", ""))):
        errors.append("Header `Last Updated` must use YYYY-MM-DD")
    for field in ("Source Repo", "Implementation Plan"):
        if missing(strip_backticks(header.get(field, ""))):
            errors.append(f"Header `{field}` must be populated")
    mode, _ = _parse_v2_proof_mode(header.get("Proof Mode", ""))
    if mode is None:
        errors.append("Header `Proof Mode` must be `runtime` or `native` — <reason>")

    locations = list(markdown_section_headings(text))
    headings = [match["heading"].strip() for match in locations]
    if len(headings) != len(set(headings)) or set(headings) != set(V2_SECTIONS):
        errors.append(
            f"Use each Spec v2 section once. Missing or unexpected: {sorted(set(headings) ^ set(V2_SECTIONS))}"
        )

    sections = markdown_sections(text)
    problem = sections.get("Problem / Motivation", "")
    problem_lines = [line.strip() for line in mask_fenced_code(problem).splitlines() if line.strip()]
    if not problem_lines or problem_lines[0].startswith("- ") or not _has_bullet_line(problem):
        errors.append("Problem / Motivation: include a short description paragraph followed by bullet points")

    for section_key in V2_BULLET_ONLY_SECTIONS:
        body = sections.get(section_key, "")
        if not _has_bullet_line(body) or _non_bullet_lines(body):
            errors.append(f"{section_key}: format as a bullet list (`- ...`)")

    requirements = rows_of(sections, "Requirements", 2, errors)
    criteria = rows_of(sections, "Acceptance Criteria", 3, errors)
    verification = rows_of(sections, "Verification", 4, errors, allow_intro=True)

    for prefix, items in (("R", requirements), ("AC", criteria)):
        if not items or list(items) != [f"{prefix}-{i+1}" for i in range(len(items))]:
            errors.append(f"Use consecutive IDs from {prefix}-1")
    if {row[0] for row in criteria.values()} != set(requirements):
        errors.append("Map each criterion to one defined requirement and cover every requirement")
    if verification.keys() != criteria.keys():
        errors.append("Verification table must have one row per acceptance criterion")

    arch_subs = _sub_sections(sections.get("Architecture", ""), 3)
    for sub in ("Current Architecture", "New Architecture"):
        sub_body = arch_subs.get(sub, "")
        if not sub_body:
            errors.append(f"Architecture: missing `### {sub}` subsection")
            continue
        if not _has_bullet_line(sub_body):
            errors.append(f"Architecture / {sub}: include bullet points of important details")
        validate_mermaid_section(f"Architecture / {sub}", sub_body, errors)
    new_arch_body = arch_subs.get("New Architecture", "")
    impact_subs = _sub_sections(new_arch_body, 4)
    if not impact_subs.get("Impact") or not _has_bullet_line(impact_subs.get("Impact", "")):
        errors.append("Architecture / New Architecture: include `#### Impact` with bullet points")

    dod_lines = [line.strip() for line in mask_fenced_code(sections.get("Definition of Done", "")).splitlines() if line.strip()]
    dod_matches = [CHECKLIST_RE.fullmatch(line) for line in dod_lines]
    if not dod_lines or not all(dod_matches):
        errors.append("Definition of Done: format every item as a checklist (`- [ ] ...` or `- [x] ...`)")

    validate_ste_prose(sections, errors)

    if status != "draft" and not errors:
        reviewer, fingerprint = _parse_v2_approval(header.get("Approval", ""))
        if reviewer is None or fingerprint != contract_id(text, path):
            errors.append("Header `Approval` must be `<reviewer>` (`<fingerprint>`) matching the current contract")

    if status in {"verified", "complete"}:
        open_q = [line.strip() for line in sections.get("Open Questions", "").splitlines() if line.strip()]
        if open_q != ["- None."]:
            errors.append("Open Questions must be `- None.` when verified or complete")
        revision = strip_backticks(header.get("Revision", ""))
        if not re.fullmatch("[0-9a-f]{40}", revision):
            errors.append("Header `Revision` must be the full 40-character verified commit SHA")
        if any(row[1] != "PASS" or missing(row[2]) for row in verification.values()):
            errors.append("Verification table requires `PASS` and observed evidence for every acceptance criterion")
        if status == "complete" and any(match is None or match.group(1).lower() != "x" for match in dod_matches):
            errors.append("Definition of Done: check off every item (`- [x]`) before setting Status to complete")

    return [f"{path}: {error}" if path else error for error in errors]


def branch_revision(report: str) -> str | None:
    headings = [match["heading"].strip() for match in markdown_section_headings(report)]
    if headings.count("Branch") != 1:
        return None
    identity = BRANCH_LINE.fullmatch(markdown_sections(report)["Branch"])
    return identity.group(1) if identity else None


def report_errors(spec: str, report: str, path: Path | None = None) -> list[str]:
    errors = validate_verification_report_text(report)
    meta = spec_metadata(spec, path)
    sections = markdown_sections(report)
    status = sections.get("Document Status", "")
    if status != "complete":
        errors.append(f"Document Status is {status}, not complete")
    if project_of(report) != meta["Project"]:
        errors.append(f"report Project is {project_of(report)}, expected {meta['Project']}")
    if branch_revision(report) != meta["Candidate"]:
        errors.append(f"report does not name candidate {meta['Candidate']}")
    if not sections.get("Evidence", "").startswith(f"Spec {contract_id(spec, path)}\n"):
        errors.append("Render evidence against this spec with --spec")
    errors.extend(validate_case_coverage(report, criteria_of(spec, path)))
    return errors
