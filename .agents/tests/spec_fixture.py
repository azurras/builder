"""One small reviewed Spec v2 contract for isolated Git fixtures."""
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "lib"))
from change_spec import contract_id


def gfm_table(headers: tuple[str, ...], rows: list[tuple[str, ...]]) -> str:
    header_line = "| " + " | ".join(headers) + " |"
    separator_line = "| " + " | ".join("---" for _ in headers) + " |"
    body_lines = ["| " + " | ".join(row) + " |" for row in rows]
    return "\n".join([header_line, separator_line, *body_lines])


def format_proof_mode(mode: str) -> str:
    if mode == "runtime":
        return "`runtime`"
    if mode.startswith("native | "):
        return f"`native` — {mode[9:]}"
    return mode


DEFAULT_MERMAID = "```mermaid\nflowchart TD\n    A[Start] --> B[End]\n```"


def reviewed_spec(candidate, *, project="site-dev", mode="runtime", count=1):
    status = "complete" if project == "builder" else "verified"
    requirements = gfm_table(("ID", "Requirement"), [("R-1", "The footer is visible.")])
    criteria = gfm_table(
        ("ID", "Requirement", "Acceptance Criterion"),
        [(f"AC-{i}", "R-1", f"View {i} shows the footer.") for i in range(1, count + 1)],
    )
    verification = "Check every view locally.\n\n" + gfm_table(
        ("Criterion", "Strategy", "Status", "Observed Evidence"),
        [(f"AC-{i}", f"Inspect view {i}.", "PASS", f"Footer visible in view {i}.") for i in range(1, count + 1)],
    )
    text = f"""# Spec: Show footer

- **Status:** `{status}`
- **Project:** `{project}`
- **Approval:** `independent` (`FINGERPRINT`)
- **Revision:** `{candidate}`
- **Last Updated:** `2026-12-20`
- **Source Repo:** `https://github.com/azurras/builder.git`
- **Implementation Plan:** Local working checklist
- **Proof Mode:** {format_proof_mode(mode)}

## Problem / Motivation
Keep the footer legible on narrow screens.

- The footer clips on mobile viewports.

## Goals
- Keep the footer visible on every view.

## Non-Goals
- Redesigning the page header.

## Requirements
{requirements}

## Acceptance Criteria
{criteria}

## Verification
{verification}

## Architecture

### Current Architecture
- Footer renders in one static block.

{DEFAULT_MERMAID}

### New Architecture
- Footer wraps cleanly inside the layout grid.

{DEFAULT_MERMAID}

#### Impact
- Footer stays readable on every viewport.

## Assumptions
- Viewport width starts at 320 px.

## Risks
- Narrow viewports can wrap long labels.

## Definition of Done
- [x] Footer renders cleanly on every view.

## Open Questions
- None.

## Implementation Notes
- Verified locally with zero blockers.
"""
    return text.replace("FINGERPRINT", contract_id(text))
