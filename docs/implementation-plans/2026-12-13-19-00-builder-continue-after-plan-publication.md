# Continue authorized work after plan publication

## Status of Change
complete

## Overview
Builder agents can start authorized implementation when the reviewed plan is published.

## Problem
AGENTS.md and the delivery instructions require a second decision even when the requester authorized delivery. This delayed Survive work.

## Goals
Remove the routine pause (AC-1) and retain scope and review controls (AC-2).

## Non Goals
Leave deployment permissions and historical records intact because the request concerns plans only.

## Requirements
- AC-1. Both tracks, resumed work and material revisions proceed after review and publication without asking for plan approval.
- AC-2. Limited requests still stop at their boundary. Independent reviews and other authority checks remain. Publish to Builder main.

## Design
Make step 5 a scope check. Continue automatically within authority and stop for a genuine scope decision.

## Decisions
Keep step numbering to preserve existing links. The requester explicitly waived the plan approval requirement.

## Open Questions
None.

## Verification
- AC-1. Search live guidance for obsolete approval language and walk both routes after publication.
- AC-2. Check limited requests and changed scope against the authority table. Run Builder tests and hub validation and compare remote main.
- **Runtime proof not applicable:** Only workflow prose and skill discovery text change. There is no application to launch.

## Implementation Notes
### 2026-12-13 - Plan review

- **Change:** Independent reviewer review found zero blockers in draft 875b41d4 and returned ready.
- **Reason:** The requester authorized automatic continuation after publication.
- **Impact:** All five guidance files are covered.

## References
User instruction in the Survive conversation on 2026-12-13. Inspected AGENTS.md and delivery and planning skills at fd8f344.

## Tasks Instructions
### Task 1 - Align the workflow
Update the authority table and fast track in AGENTS.md, delivery steps and resume rules in deliver-change/SKILL.md, its coordination reference and agent prompt, and write-implementation-plan/SKILL.md. Check links and trace both paths through publication and scope review. Run the verification checks above.

Required skill: write-chris-street-style-code

| Contract | Detail |
|---|---|
| Dependencies | Existing dev loop and authority table |
| Files | AGENTS.md and the four skill files above |
| Symbols | Step 5, Resume, Fast Track and default_prompt |
| Inspection | fd8f344 requires requester confirmation after publication |
| Behavior | Continue within scope after publication |
| Invariants | Preserve review, publication and limited requests |
| Boundary/API | Instructions and discovery metadata only |
| Effects and failures | Pause if authorization is missing |
| Tests and evidence | Search, native tests and route walkthrough |
| Verification | Hub check and remote readback |

## Branch
Builder main at fd8f344.

## Assumptions
The request covers all authorized plans. Check both fast and full routes.

## Expected Changes
Five guidance files listed in Task 1 and the required delivery records.

## Rollback or Recovery
Revert the scoped guidance commit and rerun hub validation. No data changes.

## Risks
A broad waiver could allow implementation after planning-only requests. Verify explicit stop conditions remain.

### 2026-12-13 - Delivery

- **Change:** Independent reviewer review returned ready with zero blockers on diff f1cdb46b against 602fde6.
- **Reason:** The requester waived routine approval for reviewed plans.
- **Impact:** Two retired skill folders held only Python caches. Moving them outside discovery restored the expected skill list. All 189 tests passed.

## Outcome
- AC-1 passed. Both tracks and resumed work use the scope check. Material revisions repeat review and publication.
- AC-2 passed. Limited requests retain their stop conditions. The authority table and independent reviews remain in effect. Hub validation and all 16 test files passed. Remote main confirmed [55dda20](https://github.com/azurras/builder/commit/55dda206638985d641e0abb74c002079231c3ac2).

## Project
builder

## Plan Format
task-contract-v3
