# Require Mermaid diagrams and labeled metadata in change specs

## Project
builder

## Status
complete

## Problem
Builder change specs still use raw pipe separators in `Proof Mode` and `Review`, which hurts readability outside tables. In addition, `Current Architecture` and `Proposed Architecture` accept plain ASCII art instead of rendered Mermaid diagrams. Readers struggle to scan architecture changes and metadata quickly.

## Intended Outcome
Every new Builder change spec renders crisp Mermaid architecture diagrams and clean labeled bullets for `Proof Mode` and `Review`, with zero raw pipe separators outside Markdown tables.

## Goals
Replace raw pipe syntax in `Proof Mode` and `Review` with labeled Markdown bullets (R-1). Require fenced Mermaid diagrams in `Current Architecture` and `Proposed Architecture` (R-2). Keep all five completed legacy specs valid without rewriting history (R-3). Update skill docs, callers, and unit tests to match (R-4).

## Non-goals
Rewriting the five completed specs already in `docs/specs/`. Validating full Mermaid graph semantics beyond supported diagram headers. Changing spoke repositories.

## Current Behavior
At revision `4e8826380695f00e5c7939292e06cdc2816ab917`, `change_spec.py` requires `native | reason` in `Proof Mode` and `reviewer | fingerprint` in `Review`. Callers compare `fields["Proof Mode"] == "runtime"` directly. Architecture sections accept plain ASCII code blocks without Mermaid.

## Proposed Behavior
For every new spec, `Proof Mode` uses labeled bullets (`- **Mode:** \`runtime\`` or `- **Mode:** \`native\`` plus `- **Reason:** ...`). `Review` uses `- **Reviewer:** ...` and `- **Fingerprint:** ...`. `Current Architecture` and `Proposed Architecture` each require a fenced `mermaid` diagram block. Completed specs in the closed legacy allowlist continue to validate without error.

## Current Architecture
```mermaid
flowchart TD
    Skill["write-implementation-plan/SKILL.md"] --> Validator["change_spec.py"]
    Validator --> RawPipes["Proof Mode & Review (raw pipe parsing)"]
    Validator --> PlainArch["Current & Proposed Architecture (any text/ASCII)"]
    Pub["publish_builder_changes.py"] --> DirectCheck["fields['Proof Mode'] == 'runtime'"]
    Pre["preflight_spoke_pr.py"] --> DirectCheck
```

## Proposed Architecture
```mermaid
flowchart TD
    Skill["write-implementation-plan/SKILL.md"] --> Validator["change_spec.py"]
    Validator --> ProofHelper["proof_mode_of() (labeled Mode & Reason)"]
    Validator --> ReviewHelper["review_of() (labeled Reviewer & Fingerprint)"]
    Validator --> MermaidCheck["validate_mermaid_section() (fenced mermaid block)"]
    Pub["publish_builder_changes.py"] --> ProofHelper
    Pre["preflight_spoke_pr.py"] --> ProofHelper
```

## Design
1. **Labeled `Proof Mode` parser (`proof_mode_of` in `change_spec.py`):**
   - For new specs, parse `- **Mode:** \`runtime\`` (or unquoted `runtime`) and `- **Mode:** \`native\`` with `- **Reason:** <text>`.
   - Reject raw `native | ...` syntax, unknown modes, or missing reasons on new specs.
   - Return `(mode, reason)` so `publish_builder_changes.py` and `preflight_spoke_pr.py` check `proof_mode_of(fields, path)[0] == "runtime"`.
2. **Labeled `Review` parser (`review_of` in `change_spec.py`):**
   - For new specs, parse `- **Reviewer:** <name>` and `- **Fingerprint:** <sha256>` (with optional backticks).
   - Reject raw `reviewer | fingerprint` syntax, pending values, or mismatched fingerprints on non-draft specs.
3. **Mermaid architecture check (`validate_mermaid_section` in `change_spec.py`):**
   - For new specs, require at least one fenced `mermaid` block in both `Current Architecture` and `Proposed Architecture`.
   - Verify the first non-empty line inside each `mermaid` block starts with a supported diagram header (`flowchart`, `graph`, `sequenceDiagram`, `stateDiagram`, `classDiagram`, `erDiagram`).
4. **Closed legacy allowlist (`LEGACY_FORMAT_SPEC_NAMES`):**
   - Include the five completed specs already in `docs/specs/` (from `2026-12-20`) so they validate with legacy `Proof Mode`, `Review`, and ASCII diagrams.
   - Apply the new rules to all other specs and to any non-complete status.
5. **Docs and tests:**
   - Update `write-implementation-plan/SKILL.md`, `spec_fixture.py`, `test_change_spec.py`, `test_publish_builder_changes.py`, and `test_publish_spoke_changes.py`.

## Requirements
| ID | Requirement |
|---|---|
| R-1 | Require labeled Markdown bullets for `Proof Mode` and `Review` on all new change specs, with no raw pipe separators. |
| R-2 | Require a fenced `mermaid` diagram block with a supported header in both `Current Architecture` and `Proposed Architecture` on new specs. |
| R-3 | Preserve validation for all five completed specs in `docs/specs/` through a closed legacy allowlist. |
| R-4 | Update `publish_builder_changes.py`, `preflight_spoke_pr.py`, skill docs, fixtures, and unit tests, then publish to `main`. |

## Acceptance Criteria
| ID | Requirement | Acceptance Criterion |
|---|---|---|
| AC-1 | R-1 | `validate_spec` accepts labeled `Proof Mode` and `Review` bullets and rejects raw pipe separators or missing fields on new specs. |
| AC-2 | R-2 | `validate_spec` accepts valid `mermaid` blocks in both architecture sections and rejects missing or plain ASCII blocks on new specs. |
| AC-3 | R-3 | `check_spec.py` passes all five completed specs in `docs/specs/`, and unit tests reject legacy pipe or ASCII formats on new specs. |
| AC-4 | R-4 | `publish_builder_changes.py`, `preflight_spoke_pr.py`, and `write-implementation-plan/SKILL.md` use the new format; `check_hub.py` and `run_tests.py` pass. |

## Constraints
Modify only Builder files in the primary checkout. Preserve `validate_spec(text, path=None)` and `contract_id(text, path=None)` signatures. Keep stdlib-only Python, Chris Street Style, and Simplified Technical English. Do not alter the five completed legacy specs.

## Design Decisions
Use labeled Markdown bullets (`- **Key:** value`) for `Proof Mode` and `Review` because they render cleanly in every Markdown viewer without tables or raw pipes. Require `mermaid` fenced blocks with supported headers so architecture comparisons always render visually.

## Risks
Existing tests in `test_publish_builder_changes.py` and `test_publish_spoke_changes.py` pass legacy `mode="native | ..."` strings to `spec_fixture.py`. Mitigate by updating `spec_fixture.py` and those test call sites to construct labeled `Proof Mode` blocks cleanly.

## Verification Strategy
| Criterion | Verification Strategy |
|---|---|
| AC-1 | Add tests in `test_change_spec.py` for labeled `Proof Mode` and `Review` controls plus raw-pipe and missing-field counterexamples. |
| AC-2 | Add tests in `test_change_spec.py` for valid `mermaid` blocks, missing `mermaid` blocks, plain ASCII blocks, and unsupported diagram headers. |
| AC-3 | Run `check_spec.py` on all five completed specs in `docs/specs/` and test legacy allowlist rejection on non-legacy filenames. |
| AC-4 | Inspect updated scripts and `write-implementation-plan/SKILL.md`, run `check_hub.py check --root . --seed 42`, and run `python .agents/run_tests.py`. |

## Proof Mode
- **Mode:** `native`
- **Reason:** Builder spec validators, publication helpers, and skill documents have no standalone runtime server; native tests execute all changed code directly.

## Regression Protection
Unit tests in `.agents/tests/test_change_spec.py`, `test_publish_builder_changes.py`, and `test_publish_spoke_changes.py` verify labeled metadata, Mermaid diagrams, and legacy allowlist boundaries under `python .agents/run_tests.py`.

## Open Questions
None.

## Revision History
Initial authority: user requested removing remaining raw pipe separators and replacing ASCII architecture graphs with readable Mermaid diagrams on 2026-12-20.

## Review
- **Reviewer:** `spec-reviewer-mermaid-fields`
- **Fingerprint:** `049a20359b6b2673ac682e6738e93655e6e38f978b6fb093610a6494a60085a1`

## Candidate
fd3fd00a7a81fc4822873ef47cc96b1b04265dc4

## Completion Evidence
| Criterion | Status | Observed Evidence |
|---|---|---|
| AC-1 | PASS | `test_mermaid_diagrams_and_labeled_metadata_are_required_for_new_specs` verified labeled `Proof Mode` and `Review` pass while raw pipe syntax fails. |
| AC-2 | PASS | `test_mermaid_diagrams_and_labeled_metadata_are_required_for_new_specs` verified valid `mermaid` blocks pass while ASCII blocks and unsupported headers fail. |
| AC-3 | PASS | `check_spec.py` passed all five completed specs in `docs/specs/` with original fingerprints; `LEGACY_FORMAT_SPEC_NAMES` covers only those completed files. |
| AC-4 | PASS | Updated scripts and `SKILL.md` pass `check_hub.py --seed 42` (554 schemas); `run_tests.py` passed 21 of 21 files (244 tests in 33s). |

## Outcome
Builder now requires fenced Mermaid diagrams in `Current Architecture` and `Proposed Architecture` and labeled bullets in `Proof Mode` and `Review`. Updated `change_spec.py`, publication callers, `write-implementation-plan/SKILL.md`, and test fixtures. Combined reviewer `combined-reviewer-mermaid-fields` found `fd3fd00a7a81fc4822873ef47cc96b1b04265dc4` ready with zero blockers. Non-blocking notes: refine `strip_backticks` for multi-span reasons and double-backtick SKILL.md examples in a future touch. No spoke change.
