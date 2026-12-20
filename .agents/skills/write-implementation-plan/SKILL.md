---
name: write-implementation-plan
description: Define or review the authoritative change spec and maintain a separate local implementation plan. Validate historical plans when requested.
---

# Write a change spec and plan the work

Use [Simplified Technical English](../write-simplified-technical-english/SKILL.md). Every change requires one spec. Scale the detail to the risk. A short sentence can fill a section. The agent owns the implementation plan and may change its sequence without changing the agreement.

## Change spec

Create `docs/specs/YYYY-MM-DD-HH-MM-project-title.md` in Builder using local time and the registered slug. Resume the same file across sessions. Start with one descriptive H1 and use each H2 below once. Write plain rows separated by literal pipes, one row per line without table headers or outer pipes.

| Section | Required content |
|---|---|
| Project | Active Builder project slug. |
| Status | draft, reviewed, blocked, verified or complete. |
| Problem | Who is affected, under what conditions and the evidence. |
| Intended Outcome | Observable user benefit. |
| Goals | Outcomes and the requirement IDs that deliver them. |
| Non-goals | Exclusions and why they are outside scope. |
| Current Behavior | Inspected baseline, revision and reproduction. |
| Proposed Behavior | Expected behavior on success and failure. |
| Current Architecture | Existing components, boundaries, interfaces and data or control flow at baseline. |
| Proposed Architecture | Target components, boundaries and interfaces, contrasting current with new. |
| Design | Concrete module, API, schema, state transition and error-handling design. |
| Requirements | Consecutive rows like `R-1 \| The footer remains visible.` Include the delivery boundary. |
| Acceptance Criteria | Consecutive testable rows like `AC-1 \| R-1 \| The footer is visible at 320 px.` Cover every requirement. |
| Constraints | Compatibility, cost, authority and data boundaries. |
| Design Decisions | Material choices, alternatives, assumptions, dependencies and reasons. Leave working steps local. |
| Risks | Failure modes, detection, mitigation and recovery. |
| Verification Strategy | For every AC write a row like `AC-1 \| At 320 px check that the full label fits.` Include negative paths and native checks. |
| Proof Mode | `runtime` for runnable changes. Otherwise `native \| concrete reason nothing runs`. |
| Regression Protection | Repeatable checks, including the failing case that prompted a fix. |
| Open Questions | Decision owner and blocked work, or `None.` when resolved. |
| Revision History | Initial authority. Append prior fingerprint, changed obligations, reason, authority and impact for every amendment. |
| Review | After independent review write `reviewer \| fingerprint`. |
| Candidate | Full verified commit SHA. |
| Completion Evidence | One row per criterion like `AC-1 \| PASS \| At 320 px the label fit in 286 px.` Name actual checks and observations. |
| Outcome | Result, combined reviewer and verdict, gaps, recovery or follow-up, merge and deployment readback where applicable. |

Use `Pending.` for Review, Candidate, Completion Evidence and Outcome until available. Run `python .agents/skills/deliver-change/scripts/check_spec.py <spec>` before review. Give the reviewer the exact draft and fingerprint, request, baseline and private plan. Check that all goals map to obligations, criteria are measurable, constraints hold and proposed checks can disprove the claim. Require a ready verdict with zero blockers. Enter the reviewer and fingerprint, set reviewed, validate again and retain a copy outside the checkout.

A fingerprint detects edits. It cannot authenticate a reviewer or decide whether wording is weaker. Compare against the original request and retained reviewed copy with `--previous <copy>` at each review and before publication. Never reset the baseline to hide a change. Preserve prior IDs. Obtain authority for scope changes, record amendments, return to draft, review again and rerun affected checks. Keep failures visible and use blocked when delivery cannot continue. Verified means the local candidate passed. Complete means the evidence and delivery record are ready for final publication. Only remote readback establishes delivery.

## Internal implementation plan

Keep a working checklist outside tracked files. Identify the base revision, inspected files and callers, Before-Edit Brief, sequence, dependencies, checks per criterion and rollback steps. Update it as findings change. Reconstruct from the spec and checkout on resume. Never expand scope through the checklist. For planning-only requests return the requested draft or plan and stop. Publish only on explicit request.

## Historical records

The [previous format](references/plan.md), [updates](references/update.md), [reviews](references/review.md) and [validation](references/validation.md) apply to historical records only. Preserve them in place. When resuming old implementation work, carry its obligations and links into a reviewed spec before new edits.
