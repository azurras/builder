#!/usr/bin/env python3
"""Scaffold a valid Spec v2 draft under docs/specs/ for an active Builder project."""
from __future__ import annotations

import argparse
import datetime as dt
from pathlib import Path
import sys

LIB = Path(__file__).resolve().parents[3] / "lib"
sys.path.insert(0, str(LIB))

from builder_hub import slugify, write_text
from change_spec import validate_spec
from spoke_registry import find_spoke, require_active_project

BUILDER_REPOSITORY = "https://github.com/azurras/builder.git"


def resolve_source_repo(root: Path, project: str, explicit: str | None) -> str:
    if explicit and explicit.strip():
        return explicit.strip()
    if project == "builder":
        return BUILDER_REPOSITORY
    try:
        spoke = find_spoke(root, project)
        return spoke.repository
    except ValueError:
        return "Local project (no repository)"


def render_spec_v2(
    *,
    title: str,
    project: str,
    source_repo: str,
    mode: str,
    reason: str | None,
    today: str,
    plan_note: str,
) -> str:
    proof_line = "`runtime`" if mode == "runtime" else f"`native` — {reason}"
    return f"""# Spec: {title}

- **Status:** `draft`
- **Project:** `{project}`
- **Approval:** Pending.
- **Revision:** Pending.
- **Last Updated:** `{today}`
- **Source Repo:** `{source_repo}`
- **Implementation Plan:** {plan_note}
- **Proof Mode:** {proof_line}

## Problem / Motivation
Describe who is affected and what concrete failure or gap exists today.

- State the first observed problem with evidence.

## Goals
- Deliver the primary outcome mapped to `R-1`.

## Non-Goals
- List work explicitly excluded from this change.

## Requirements
| ID | Requirement |
|---|---|
| R-1 | State the first testable requirement and delivery boundary. |

## Acceptance Criteria
| ID | Requirement | Acceptance Criterion |
|---|---|---|
| AC-1 | R-1 | State the observable condition that proves `R-1` passed. |

## Verification
Run targeted checks covering both passing controls and negative counterexamples.

| Criterion | Strategy | Status | Observed Evidence |
|---|---|---|---|
| AC-1 | Describe the command, test, or runtime check that disproves `AC-1`. | Pending | Pending. |

## Architecture

### Current Architecture
- Summarize existing components, boundaries, and control flow at baseline.

```mermaid
flowchart TD
    Current["Current Component"] --> Baseline["Baseline Behavior"]
```

### New Architecture
- Summarize target components, boundaries, and interfaces for the new design.

```mermaid
flowchart TD
    NewComp["Updated Component"] --> Target["Target Behavior"]
```

#### Impact
- Summarize user, operational, and compatibility impact.

## Assumptions
- Record key environment or scope assumptions.

## Risks
- Record primary failure modes and how tests or checks mitigate them.

## Definition of Done
- [ ] All acceptance criteria pass verification on the committed candidate.
- [ ] Independent combined review returns `ready` with zero blockers.

## Open Questions
- None.

## Implementation Notes
- Initial authority: scaffolded on `{today}` for project `{project}`.
"""


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--project", required=True, help="Active Builder project slug")
    parser.add_argument("--title", required=True, help="Short imperative spec title")
    parser.add_argument("--mode", choices=("runtime", "native"), default="native", help="Proof mode")
    parser.add_argument("--reason", help="Required when --mode native: concrete reason nothing runs")
    parser.add_argument("--source-repo", help="Optional override for Source Repo metadata")
    parser.add_argument("--root", type=Path, default=Path("."), help="Builder repository root")
    parser.add_argument("--output", type=Path, help="Optional explicit output file path")
    args = parser.parse_args(argv)

    root = args.root.expanduser().resolve()
    title = args.title.strip()
    if not title:
        print("Title must be non-empty.", file=sys.stderr)
        return 2
    if args.mode == "native" and not (args.reason and args.reason.strip()):
        print("--reason is required when --mode is native.", file=sys.stderr)
        return 2

    try:
        require_active_project(root, args.project)
    except ValueError as error:
        print(error, file=sys.stderr)
        return 2

    now = dt.datetime.now().astimezone()
    today = now.date().isoformat()
    slug = slugify(title, fallback="change", max_length=60)
    output_path = (
        args.output.expanduser().resolve()
        if args.output
        else root / "docs" / "specs" / f"{now.strftime('%Y-%m-%d-%H-%M')}-{args.project}-{slug}.md"
    )
    if output_path.exists():
        print(f"Refusing to overwrite existing spec: {output_path}", file=sys.stderr)
        return 1

    source_repo = resolve_source_repo(root, args.project, args.source_repo)
    content = render_spec_v2(
        title=title,
        project=args.project,
        source_repo=source_repo,
        mode=args.mode,
        reason=args.reason.strip() if args.reason else None,
        today=today,
        plan_note=f"Local working checklist (`scratch/{slug}-plan.md`)",
    )
    problems = validate_spec(content, output_path)
    if problems:
        print("\n".join(problems), file=sys.stderr)
        return 1

    write_text(output_path, content)
    print(output_path)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
