# Enforce skill import boundaries

## Status of Change

complete

## Overview

Make Builder detect cross-skill Python imports during the hub check. Share runtime evidence through the library.

## Problem

At 35edc91 verify_features.py adds write-test-report/scripts to the Python path and imports record_run. This couples two skill entrypoints despite the shared library convention. The hub check accepts that dependency.

## Goals

- Enforce the library boundary and show the repair at the offending line (AC-1).
- Keep the runner and recorder compatible and publish the verified fix (AC-2, AC-3).

## Non Goals

Skip dynamic imports and general package resolution. Builder uses direct script module imports. Leave spoke languages and delivery authority unchanged.

## Requirements

| ID | Requirement |
|---|---|
| AC-1 | The hub check rejects direct absolute imports of another skill script from a skill or shared library. Report path, line and repair. Allow local helpers and library imports. |
| AC-2 | Both CLIs use the shared runtime library. Keep their arguments, evidence format, masking and results. |
| AC-3 | Verify the committed tools and publish the reviewed change and report to Builder main. |

## Design

Index the stems of Python scripts by skill. Parse Python source with ast without executing it. Check import and from-import statements against the index. Exclude tests. Move the shared observation functions into runtime_evidence.py. Keep report rendering in the report skill.

## Decisions

The user requested deterministic constraints in the loop. Use the full loop for this shared validation change. Enforce the existing shared library rule in check_hub.py through its validator. Reserve script names for unambiguous imports and explain name conflicts.

## Open Questions

None.

## Verification

| ID | Check | Expected result |
|---|---|---|
| AC-1 | Check the original import, an alias, an illegal library import and valid controls. Run hub validation against an isolated copy with the original error. | The copy fails at the import and suggests .agents/lib. Valid imports pass. |
| AC-2 | Run the feature map and render its JSONL. Run the native suite including redaction tests. | Three checks pass. The report identifies one candidate. |
| AC-3 | Run the hub check and compare published files with the committed candidate. | The check passes and the remote matches. |

## Implementation Notes

### 2026-12-19 - Review the dependency rule

- **Change:** Independent reviewer /root/plan found d540cb27 ready with zero blockers.
- **Reason:** The check covers direct imports in the current script layout.
- **Impact:** Dynamic loading remains outside the rule. Avoid script names that collide with imported packages.

### 2026-12-19 - Verify the original violation

- **Change:** The hub check rejected verify_features.py line 15 before the move. It passed after the move. Restored the regular expression import that the renderer still uses.
- **Reason:** The shared code belongs in the library. The report renderer still owns candidate validation.
- **Impact:** Reviewer /root/implementation found 45fd9684c925125f0e484b8b37938fa6895ff3e9 ready with zero blockers. All 18 focused tests passed. The moved functions and constants retained their syntax trees.

### 2026-12-19 - Verify the static check and both callers

- **Change:** Independent reviewer /root/verification found report 0e69f554 ready with zero blockers for 6c06fa7.
- **Reason:** The isolated violation failed at the expected line. Both controls passed. The recorder rendered the actual replay.
- **Impact:** The hub enforces the direct import rule during check and refresh. Dynamic loading remains outside its scope.

## References

- [Prior change](2026-12-19-21-28-builder-enforce-replayable-verification-in-the-dev-loop.md) and the request for shared enforcement on 2026-12-19.
- [Builder rules](../../AGENTS.md) at 35edc91.

## Tasks Instructions

### Task 1 - Reject imports across skill boundaries

Required skill: write-chris-street-style-code

1. Write negative and control fixtures. Add the static check and observe the existing violation.
2. Move recording logic to the library. Update both callers. Explain the rule in the publication skill.
3. Run native tests and review. Verify the committed candidate with the real CLI and a scratch copy. Publish and compare remote contents.

| Contract | Detail |
|---|---|
| **Dependencies** | None. |
| **Files** | Edit .agents/skills/publish-builder-changes/scripts/validate_hub_state.py and its skill guidance. Add .agents/lib/runtime_evidence.py beside artifact_quality.py. Update .agents/skills/write-test-report/scripts/record_run.py and .agents/skills/verify-local-app/scripts/verify_features.py. Add .agents/tests/test_skill_imports.py beside test_skill_consolidation.py. |
| **Symbols** | Add validate_skill_imports and move RecordedCase, record_command and shared helpers into runtime_evidence. |
| **Inspection** | At 35edc91 verify_features.py imports record_run on line 15. validate_hub_state.py checks skill frontmatter only for this concern. |
| **Behavior** | Fail check and refresh on direct cross-skill script imports. Allow imports from .agents/lib. |
| **Invariants** | Do not run inspected code. Keep CLI inputs, outputs and status codes. |
| **Boundary/API** | Scan production Python under .agents/lib and .agents/skills/*/scripts. Check absolute top-level module names. |
| **Effects and failures** | Read source only. Report invalid syntax and dependency errors with a location. |
| **Tests and evidence** | Preserve the prior import as a counterexample. Verify both CLIs and an isolated violation. |
| **Verification** | Run python .agents/run_tests.py, check_hub.py check and local replay for AC-1 through AC-3. |

## Branch

Builder main at 35edc91.

## Assumptions

The script stems are distinct from imported packages. Scan current code before enabling the check.

## Expected Changes

Add a library module, static analysis, fixtures and guidance. Remove the cross-skill import from the replay command.

## Rollback or Recovery

Revert the scoped commit through Builder publication. Rerun the suite and hub check. No data migration applies.

## Risks

A new script name can collide with an external module. Rename the script to clarify its purpose. The check covers direct imports only.

## Outcome

[Runtime evidence](../test-reports/2026-12-19-21-40-builder-enforce-skill-import-boundaries.md) covers six CLI cases.

- AC-1 met. A direct import of record_run failed with the source path, line 1 and repair. The library control passed before and after.
- AC-2 met. The shared library recorded three scenarios in 217 ms of driver time. The renderer marked all three complete for 6c06fa7. All 211 tests passed.
- AC-3 met. The committed hub passed. Remote main at 8132e3f contained the unchanged implementation from 6c06fa7 and the reviewed report blob 0e69f554.

## Project

builder

## Plan Format

task-contract-v3
