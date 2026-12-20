# Upgrade change spec schema with architecture and design sections

## Project
builder

## Status
complete

## Problem
Builder change specs currently have only Current Behavior, Proposed Behavior and Design Decisions. They have no dedicated sections for Current Architecture, Proposed Architecture or Design, and change_spec.py rejects any spec that adds those headings. As a result, multi-component changes lack an explicit architectural before-and-after comparison and concrete module/API design in the reviewed contract.

## Intended Outcome
Every new Builder change spec explicitly documents Current Architecture, Proposed Architecture and Design as part of the reviewed, fingerprinted contract, while existing completed specs remain valid without rewriting history.

## Goals
Require Current Architecture, Proposed Architecture and Design in all new change specs (R-1), include those three sections in the contract fingerprint (R-2), preserve validation of the two existing completed pre-upgrade specs without rewriting history (R-3), and update the spec-authoring skill and unit tests to match (R-4).

## Non-goals
Rewriting the two historical completed specs in docs/specs/, changing docs/implementation-plans/ legacy plan validation, or modifying spoke repositories.

## Current Behavior
At revision 040931aeb18ddbbc80bdaf6c103e006d4556fb31, .agents/lib/change_spec.py defines CONTRACT with 17 sections (omitting Current Architecture, Proposed Architecture and Design) and rejects any spec whose headings do not match FIELDS exactly.

## Proposed Behavior
.agents/lib/change_spec.py requires Current Architecture, Proposed Architecture and Design in CONTRACT and FIELDS for all new specs and includes all three in contract_id(text). Specs whose filename is in the closed two-file LEGACY_SPEC_NAMES set and whose Status is complete continue to validate against LEGACY_CONTRACT and LEGACY_FIELDS without error. Any non-legacy spec missing or duplicating those sections, or leaving them pending, fails validation.

## Current Architecture
```
write-implementation-plan/SKILL.md  (documents 17-section CONTRACT)
        |
        v
.agents/lib/change_spec.py
  - CONTRACT (17 fixed headings, no architecture/design sections)
  - FIELDS = (*CONTRACT, Status, Review, Candidate, Completion Evidence, Outcome)
  - contract_id(text) -> sha256(title + CONTRACT sections)
  - validate_spec(text, path) -> enforces set(headings) == set(FIELDS)
        ^                       ^
        |                       |
check_spec.py          validate_hub_state.py (check_hub.py)
```
Callers in tests: spec_fixture.py reads FIELDS and contract_id; test_change_spec.py checks every section in FIELDS is required and unique.

## Proposed Architecture
```
write-implementation-plan/SKILL.md  (documents 20-section CONTRACT: +Current Architecture, +Proposed Architecture, +Design)
        |
        v
.agents/lib/change_spec.py
  - LEGACY_CONTRACT (original 17 headings, closed set for 2 completed specs)
  - CONTRACT (20 headings: adds Current Architecture, Proposed Architecture, Design)
  - FIELDS = (*CONTRACT, Status, Review, Candidate, Completion Evidence, Outcome)
  - schema_for(sections, path) -> returns (LEGACY_CONTRACT, LEGACY_FIELDS) only when path.name in LEGACY_SPEC_NAMES, Status == complete, and none of the 3 new headings are present; otherwise (CONTRACT, FIELDS)
  - contract_id(text, path=None) -> sha256(title + schema_for(sections, path)[0] sections)
  - validate_spec(text, path=None) -> enforces selected schema and fingerprint
        ^                       ^
        |                       |
check_spec.py          validate_hub_state.py (check_hub.py)
```

## Design
1. Constants in `.agents/lib/change_spec.py`:
   - `LEGACY_SPEC_NAMES`: `frozenset({"2026-12-20-07-15-builder-authoritative-change-spec.md", "2026-12-20-07-36-builder-one-verified-workflow.md"})`.
   - `LEGACY_CONTRACT`: the original 17 headings in their existing order so legacy fingerprints remain identical.
   - `CONTRACT`: adds `"Current Architecture"`, `"Proposed Architecture"`, and `"Design"` immediately after `"Proposed Behavior"`.
   - `FIELDS`: `(*CONTRACT, "Status", "Review", "Candidate", "Completion Evidence", "Outcome")`.
2. Schema selection helper `schema_for(sections, path)`:
   - Returns `(LEGACY_CONTRACT, LEGACY_FIELDS)` if and only if `path is not None and path.name in LEGACY_SPEC_NAMES and sections.get("Status") == "complete"` and none of `"Current Architecture"`, `"Proposed Architecture"`, `"Design"` appear in `sections`.
   - Otherwise returns `(CONTRACT, FIELDS)`.
3. Fingerprint calculation `contract_id(text, path=None)`:
   - Preserves existing single-argument signature (`contract_id(text)` hashes the new 20-section `CONTRACT`).
   - Resolves `selected_contract, _ = schema_for(sections, path)` so both `validate_spec` and `check_spec.py` hash legacy completed specs against `LEGACY_CONTRACT` without `KeyError`.
4. `check_spec.py`:
   - Passes `args.spec` to both `validate_spec(text, args.spec)` and `contract_id(text, args.spec)`, and passes `args.previous` to both `validate_spec(previous, args.previous)` and `contract_id(previous, args.previous)`.
5. `write-implementation-plan/SKILL.md`:
   - Adds `Current Architecture`, `Proposed Architecture`, and `Design` rows to the Change spec table with clear, concise Simplified Technical English descriptions.

## Requirements
R-1 | Require Current Architecture, Proposed Architecture and Design sections in all new Builder change specs.
R-2 | Include Current Architecture, Proposed Architecture and Design in the reviewed contract fingerprint so edits to architecture or design invalidate prior review approval.
R-3 | Preserve validation of the two existing completed specs in docs/specs/ without rewriting them or weakening validation for any other spec.
R-4 | Update write-implementation-plan/SKILL.md and unit tests to document and verify the upgraded spec schema and legacy compatibility boundary, then publish to Builder main.

## Acceptance Criteria
AC-1 | R-1 | validate_spec rejects any new spec missing, duplicating, or leaving pending Current Architecture, Proposed Architecture, or Design, and accepts a complete spec that populates all 20 contract sections.
AC-2 | R-2 | Editing text inside Current Architecture, Proposed Architecture, or Design changes contract_id(text) and causes validate_spec to fail the Review fingerprint check.
AC-3 | R-3 | validate_spec accepts the two existing completed specs in docs/specs/ by filename with their original fingerprints, and rejects a non-legacy filename or non-complete status missing the three new sections.
AC-4 | R-4 | write-implementation-plan/SKILL.md documents all three new sections, check_hub.py passes on the repository including both legacy specs and this new spec, and python .agents/run_tests.py passes all spec and hub tests.

## Constraints
Modify only Builder files in the primary checkout. Preserve existing function signatures (`validate_spec(text, path=None)`, `contract_id(text)`). Keep stdlib-only Python, Chris Street Style, and Simplified Technical English. Do not alter the two completed legacy specs in docs/specs/.

## Design Decisions
Use an explicit closed `LEGACY_SPEC_NAMES` allowlist (matching the pattern already used for `LEGACY_PLAN_NAMES` in validate_hub_state.py) rather than making the three new sections optional globally, because making them optional globally would let future specs silently skip architecture and design.

## Risks
If `check_spec.py` fails to pass `path` to `validate_spec`, checking a legacy spec directly would disagree with `validate_hub_state.py`. Mitigate by passing `args.spec` in `check_spec.py` and testing both direct and hub validation.

## Verification Strategy
AC-1 | Run test_change_spec.py covering missing, duplicate, and Pending values for Current Architecture, Proposed Architecture, and Design plus a valid control.
AC-2 | Add a test in test_change_spec.py modifying each of Current Architecture, Proposed Architecture, and Design and asserting validate_spec rejects the stale Review fingerprint.
AC-3 | Add a test in test_change_spec.py verifying legacy completed filenames pass while non-legacy filenames or draft/reviewed legacy filenames missing the new sections fail; run check_spec.py directly on a legacy completed spec in docs/specs/ and run check_hub.py against the real docs/specs/ directory.
AC-4 | Inspect write-implementation-plan/SKILL.md, run check_hub.py check --root . --seed 42, and run python .agents/run_tests.py.

## Proof Mode
native | Builder spec validator, CLI helper and skill documentation have no standalone server or runtime process; native unit tests, check_spec.py and check_hub.py directly execute the changed validator.

## Regression Protection
Unit tests in .agents/tests/test_change_spec.py verify all 20 contract sections, fingerprint sensitivity for architecture and design edits, and the closed legacy allowlist boundary; check_hub.py enforces the upgraded schema on every Builder validation.

## Open Questions
None.

## Revision History
Initial authority: user requested upgrading Builder's change spec schema to require architecture (current vs. proposed) and design sections before finishing Phase 1 on 2026-12-20.

## Review
spec-reviewer-schema-upgrade | a4a55c12e3f0f0e852dac1cb27ee1be8adc19907c65622b5a19fb3f02792b679

## Candidate
bcd6f096d3690843271a9e1ecab199debc6c722c

## Completion Evidence
AC-1 | PASS | test_change_spec.py (4 tests) verified missing, duplicate and Pending values fail for Current Architecture, Proposed Architecture and Design, while a 20-section spec passes.
AC-2 | PASS | test_architecture_and_design_sections_are_required_and_fingerprinted proved editing each of the three sections changes contract_id and fails validate_spec.
AC-3 | PASS | test_legacy_completed_specs_validate_only_for_closed_allowlist passed; check_spec.py directly validated docs/specs/2026-12-20-07-36-builder-one-verified-workflow.md (status complete, fingerprint e9ce657ca43e6763fbde871ba3dea5a9035aacd5c2e3833282ce03ad440d02e8); check_hub.py checked 551 document schemas with zero errors.
AC-4 | PASS | write-implementation-plan/SKILL.md documents all three sections; check_hub.py --seed 42 passed 128 fragments, 63 states, 630 transitions and 551 schemas (only docs/specs/index.md awaiting refresh); python .agents/run_tests.py passed 20 of 20 test files (236 tests in 29s).

## Outcome
Upgraded change_spec.py, check_spec.py, write-implementation-plan/SKILL.md and test_change_spec.py so all new Builder change specs require Current Architecture, Proposed Architecture and Design in the fingerprinted contract while the two completed legacy specs remain valid. Combined reviewer combined-reviewer-schema-upgrade found bcd6f096d3690843271a9e1ecab199debc6c722c ready with zero blockers (non-blocking note: publish_builder_changes.py calls contract_id without Path(path), which only affects hypothetical future edits to legacy completed specs). No application or spoke change.
