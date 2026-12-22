# Spec: Retire session memory

- **Status:** `complete`
- **Project:** `builder`
- **Approval:** `spec_review` (`fa6ded4b60a2648939cefb7b023a3901780363578e8fa537a760fe8c07c04921`)
- **Revision:** `a2b8c2caa864e73a829ad0eb0f54e07cffdc3f4b`
- **Last Updated:** `2026-12-22`
- **Source Repo:** `https://github.com/azurras/builder.git`
- **Implementation Plan:** Local working checklist (`scratch/retire-session-memory-plan.md`)
- **Proof Mode:** `runtime`

## Problem / Motivation
Builder stores daily records beside change specs and reports. The requester wants to retire the workflow and delete its history from the current tree.

- The spoke CLI still writes snapshots. Hub checks and publication support a fourth document folder.
- Historical plans and reports cite files in that folder.

## Goals
- Remove the archive and its writers under R-1.
- Keep three document folders and working delivery tools under R-2.
- Keep historical citations usable under R-3.

## Non-Goals
- Do not rewrite Git history, change personal memory, alter spokes or create a replacement archive.

## Requirements
| ID | Requirement |
|---|---|
| R-1 | Delete all dated entries, the index, the skill, migration code, snapshot mode and related options. |
| R-2 | Retire memory from guidance, evals, checks, indexes and publication. Preserve registry, inspection, coordination and delivery behavior. |
| R-3 | Preserve plans and reports. Redirect local citations to deleted files to the corresponding Git revision. |

## Acceptance Criteria
| ID | Requirement | Acceptance Criterion |
|---|---|---|
| AC-1 | R-1 | The tree contains no archive or memory tools. The CLI rejects snapshot and its project option without writing files. |
| AC-2 | R-2 | Refresh maintains three indexes. Hub validation rejects a fourth folder. Inspection, digest and publication checks work without memory. |
| AC-3 | R-3 | No local citation needs a deleted file. Each redirected citation identifies its original file and preserves its fragment. |

## Verification
Run the Builder commands locally on the committed candidate.

| Criterion | Strategy | Status | Observed Evidence |
|---|---|---|---|
| AC-1 | Inspect the tracked tree and exercise both rejected CLI inputs in isolation. | PASS | All 67 retired paths were absent. Both retired inputs returned exit 2 without writes. |
| AC-2 | Run refresh, a forbidden folder case, inspection, digest, publication dry run and check_all.py with native tests. | PASS | Refresh produced three indexes and rejected an extra folder. Inspection, digest and publication preview passed. All 264 tests passed. |
| AC-3 | Compare citations with the baseline Git objects and check local links across the hub. | PASS | Verified 39 Git targets and fragments across 34 documents. Other text matched. Hub link checks passed. |

## Architecture

### Current Architecture
- The snapshot and save commands append daily files. Hub tools maintain their index.

```mermaid
flowchart TD
    Writers --> Archive --> Index
```

### New Architecture
- Specs hold decisions and verification. Shared instructions hold standing rules. Inspection prints repository state.

```mermaid
flowchart TD
    Records[Specs, plans and reports] --> Hub[Hub validation]
    Plans[Historical citations] --> Git[Prior revision]
```

#### Impact
- Agents use existing specs and handoffs. Users can recover earlier files through Git.

## Assumptions
- The verified parent revision contains the historical files.

## Risks
- Old citations can break. Compare the changed targets against the original files.
- A shared helper can lose a caller. Run the full suite and exercise the CLI.

## Definition of Done
- [x] All acceptance criteria pass verification on the committed candidate.
- [x] Independent combined review returns `ready` with zero blockers.

## Open Questions
- None.

## Implementation Notes
- The requester authorized deletion of the historical entries. No source issue applies.
- spec_review approved the contract with zero blockers against `1759e857ff1e0879d7b62338c0e732e441ef6ac5`.
- Four local cases passed in 58.577 seconds. Seed 221222 covered 128 fragments and 630 transitions. Refresh also passed with seed 7713.
- Regression tests caught the old commands and fourth folder. The test now resolves the Windows short path before comparing diagnostics.
- A clean export excluded the unrelated draft. The hub validated 573 schemas. Eight historical plans retain existing warnings.
- Catalog and grader controls passed. Live model responses were outside scope.
- combined_review inspected the verified revision and evidence. Verdict `ready` with zero blockers and zero warnings.
