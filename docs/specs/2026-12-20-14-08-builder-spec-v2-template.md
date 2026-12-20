# Spec: Adopt structured Spec v2 template for Builder specs

- **Status:** `complete`
- **Project:** `builder`
- **Approval:** `spec-reviewer-spec-v2` (`6404d934a37e5f74823d6286ad1565a4d3973bbbcadd8df7481e2d1886ae64b1`)
- **Revision:** `43026b29fc6281e742686e5a0b513ba954b508e8`
- **Last Updated:** `2026-12-20`
- **Source Repo:** `https://github.com/azurras/builder.git`
- **Implementation Plan:** Local working checklist (`scratch/spec-v2-plan.md`)
- **Proof Mode:** `native` — Builder spec validators, indexers, publication scripts, and tests have no standalone runtime server.

## Problem / Motivation
Builder specs currently spread metadata across 20 flat H2 headings and render `Goals`, `Non-Goals`, `Assumptions`, and `Risks` as plain paragraphs instead of scannable bullet lists.

- Metadata fields (`Status`, `Review`, `Candidate`, `Project`, `Proof Mode`) are scattered across the top and bottom of the document.
- `Goals`, `Non-Goals`, and `Risks` lack enforced bullet-list structure.
- `Architecture` splits current and proposed diagrams into separate top-level sections without an explicit `Impact` subsection.
- Specs lack a `Definition of Done` checklist and `Assumptions` / `Implementation Notes` sections.

## Goals
- Standardize every new Builder spec on the structured `# Spec: <Title>` header and 12 readable sections (`R-1`).
- Enforce bullet lists for `Problem / Motivation`, `Goals`, `Non-Goals`, `Architecture` details/impact, `Assumptions`, `Risks`, `Open Questions`, and `Implementation Notes` (`R-2`).
- Enforce GFM tables for `Requirements`, `Acceptance Criteria`, and unified `Verification`, plus Mermaid flow graphs under `Architecture` and a `Definition of Done` checklist (`R-3`).
- Keep all six completed v1 specs valid through a closed legacy allowlist and update all Builder callers, docs, and tests (`R-4`).

## Non-Goals
- Rewriting the six completed v1 specs already published in `docs/specs/`.
- Changing legacy `docs/implementation-plans/` or `docs/test-reports/` schemas.
- Modifying spoke repositories.

## Requirements
| ID | Requirement |
|---|---|
| R-1 | Require `# Spec: <Title>`, top header metadata bullets (`Status`, `Project`, `Approval`, `Revision`, `Last Updated`, `Source Repo`, `Implementation Plan`, `Proof Mode`), and the 12 v2 sections on all new specs. |
| R-2 | Require bullet lists in `Problem / Motivation`, `Goals`, `Non-Goals`, `Architecture` details and `Impact`, `Assumptions`, `Risks`, `Open Questions`, and `Implementation Notes`, plus Simplified Technical English prose. |
| R-3 | Require GFM tables in `Requirements`, `Acceptance Criteria`, and `Verification`, fenced `mermaid` diagrams in `Current Architecture` and `New Architecture`, and a `Definition of Done` checklist checked off at completion. |
| R-4 | Preserve validation for all six completed v1 specs via a closed allowlist and update `artifact_quality.py`, `builder_hub.py`, `check_spec.py`, `record_run.py`, `publish_builder_changes.py`, `preflight_spoke_pr.py`, skill docs, and tests. |

## Acceptance Criteria
| ID | Requirement | Acceptance Criterion |
|---|---|---|
| AC-1 | R-1 | `validate_spec` accepts a complete v2 spec with `# Spec:` header and all 8 metadata bullets, and rejects missing metadata or missing sections. |
| AC-2 | R-2 | `validate_spec` rejects paragraph-only `Goals`, `Non-Goals`, `Assumptions`, `Risks`, or `Problem / Motivation` without bullets, and enforces STE sentence limits and banned words. |
| AC-3 | R-3 | `validate_spec` enforces GFM tables, Mermaid diagrams under `### Current Architecture` and `### New Architecture` with `#### Impact`, and requires all `Definition of Done` items checked (`- [x]`) and `Verification` rows `PASS` at completion. |
| AC-4 | R-4 | `check_spec.py` passes all six completed v1 specs in `docs/specs/`, `check_hub.py check --root . --seed 42` passes, and `python .agents/run_tests.py` passes all tests. |

## Verification
Run targeted unit tests in `test_change_spec.py`, direct `check_spec.py` checks on all six legacy specs plus this new v2 spec, `check_hub.py`, and the full Builder test suite.

| Criterion | Strategy | Status | Observed Evidence |
|---|---|---|---|
| AC-1 | Test valid v2 spec, missing title prefix, missing metadata bullets, and missing H2 sections in `test_change_spec.py`. | PASS | `test_every_v2_section_and_header_bullet_is_required_and_unique` passed on valid controls and failed on missing headers, metadata, or sections. |
| AC-2 | Test paragraph-only `Goals` / `Non-Goals` / `Risks` rejection, STE length and banned-word checks, and valid bullet controls. | PASS | `test_bullet_lists_tables_mermaid_impact_and_dod_are_enforced` and `test_ste_prose_enforces_sentence_length_and_banned_terms_outside_code` passed. |
| AC-3 | Test GFM tables, Mermaid under `### Current Architecture` / `### New Architecture`, missing `#### Impact`, unchecked `Definition of Done` at `complete`, and fingerprint stability across status/evidence updates. | PASS | `test_bullet_lists_tables_mermaid_impact_and_dod_are_enforced` and `test_fingerprint_ignores_completion_progress_but_catches_contract_edits` passed. |
| AC-4 | Run `check_spec.py` on all six completed v1 specs, run `check_hub.py check --root . --seed 42`, and run `python .agents/run_tests.py`. | PASS | `check_spec.py` passed all six legacy v1 specs; `check_hub.py --seed 42` checked 555 schemas; `run_tests.py` passed 21 of 21 files (242 tests in 29s). |

## Architecture

### Current Architecture
- `change_spec.py` validates 20 flat H2 sections with metadata split across `## Project`, `## Status`, `## Proof Mode`, `## Review`, and `## Candidate`.
- `publish_builder_changes.py`, `preflight_spoke_pr.py`, `check_spec.py`, and `record_run.py` read raw H2 section keys directly.
- `artifact_quality.project_of` and `builder_hub.extract_status` read only H2 sections or unbolded status lines.

```mermaid
flowchart TD
    V1["Flat 20-H2 Spec (v1)"] --> CS["change_spec.py"]
    V1 --> AQ["artifact_quality.project_of (H2 only)"]
    V1 --> BH["builder_hub.extract_status"]
    CS --> Pub["publish_builder_changes.py (raw H2 keys)"]
    CS --> Pre["preflight_spoke_pr.py (raw H2 keys)"]
    CS --> Chk["check_spec.py (raw H2 keys)"]
    CS --> Rec["record_run.py (raw H2 Status)"]
```

### New Architecture
- `change_spec.py` enforces the structured Spec v2 template for all new specs while routing the six closed v1 filenames through the legacy v1 path.
- `spec_metadata(text, path)` provides one canonical metadata dictionary (`Project`, `Status`, `Candidate`, `Proof Mode`, `Proof Reason`, `Approval Reviewer`, `Approval Fingerprint`, `Notes`) across both v2 and legacy v1 specs.
- `artifact_quality.project_of` and `builder_hub.extract_status` support top-block bold metadata bullets so `update_hub_indexes.py` and `validate_hub_state.py` index v2 specs automatically.

```mermaid
flowchart TD
    V2["Structured Spec v2 (# Spec: + metadata + 12 H2s)"] --> CS["change_spec.py (v2 + closed v1 allowlist)"]
    V2 --> AQ["artifact_quality.project_of (H2 + header bullet)"]
    V2 --> BH["builder_hub.extract_status (+ bold Status bullet)"]
    CS --> Meta["spec_metadata(text, path)"]
    Meta --> Pub["publish_builder_changes.py"]
    Meta --> Pre["preflight_spoke_pr.py"]
    Meta --> Chk["check_spec.py"]
    Meta --> Rec["record_run.py"]
```

#### Impact
- All future Builder and spoke specs render with a compact metadata block, bullet lists, tables, Mermaid diagrams, and a `Definition of Done` checklist.
- Checking off `Definition of Done` items or filling in `Verification` status/evidence does not invalidate the reviewed contract fingerprint.
- Six already-published v1 specs remain untouched and valid.

## Assumptions
- Every new Builder and spoke spec uses `YYYY-MM-DD-HH-MM-<project>-<slug>.md` naming under `docs/specs/`.
- Python stdlib remains sufficient for Markdown, metadata, table, checklist, and Mermaid validation.

## Risks
- Callers reading raw `markdown_sections(text)["Status"]` or `["Candidate"]` would fail on v2 specs if not migrated to `spec_metadata(text, path)`.
- Hashing the full `Verification` section in `contract_id` would break the review fingerprint when `Status` and `Observed Evidence` are filled in; hashing only `Criterion` + `Strategy` plus the `Verification` intro prevents this.

## Definition of Done
- [x] `change_spec.py`, `artifact_quality.py`, and `builder_hub.py` implement Spec v2 validation and canonical `spec_metadata` extraction.
- [x] `check_spec.py`, `record_run.py`, `publish_builder_changes.py`, `preflight_spoke_pr.py`, and `write-implementation-plan/SKILL.md` support Spec v2.
- [x] `spec_fixture.py` and `test_change_spec.py` cover all v2 rules and closed v1 allowlist boundaries.
- [x] `check_hub.py check --root . --seed 42` and `python .agents/run_tests.py` pass with zero errors.
- [x] Independent combined reviewer returns `ready` with zero blockers and remote `origin/main` readback confirms publication.

## Open Questions
- None.

## Implementation Notes
- Initial authority: user specified the exact Spec v2 sections, bullet lists, tables, Architecture subsections, and Definition of Done checklist on 2026-12-20.
- Combined reviewer `combined-reviewer-spec-v2` found `43026b29fc6281e742686e5a0b513ba954b508e8` ready with zero blockers.
- Non-blocking notes: remove unused `markdown_sections` imports in three callers and align minor v1 section names in `ste-rules.md` in a future touch.
