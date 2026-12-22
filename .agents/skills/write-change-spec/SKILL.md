---
name: write-change-spec
description: Define or review the authoritative change spec and maintain a separate local implementation plan.
---

# Write a change spec and plan the work

Use [Simplified Technical English](../write-simplified-technical-english/SKILL.md). Every change requires one spec. Scale detail to risk. The agent owns the local implementation plan and may change its sequence without changing the reviewed agreement.

## Change spec (Spec v2)

Create `docs/specs/YYYY-MM-DD-HH-MM-project-title.md` in Builder using local time and the registered slug (scaffold with `python .agents/skills/write-change-spec/scripts/new_spec.py --project <slug> --title "<title>" --mode native --reason "<reason>"`). Resume the same file across sessions. Start with `# Spec: <Title>` followed by the eight header metadata bullets and the twelve H2 sections below. `check_spec.py` mechanically enforces header fields, bullet lists, GitHub Flavored Markdown tables, Mermaid architecture diagrams, `Definition of Done` checklists, and Simplified Technical English (maximum 25 words per sentence and no vague hedge words outside code blocks and URLs).

### Header Metadata (under `# Spec: <Title>`)

- **Status:** `draft`, `reviewed`, `blocked`, `verified`, or `complete`
- **Project:** Registered Builder project slug
- **Approval:** `Pending.` while draft; `` `<reviewer>` (`<64-hex-fingerprint>`) `` after independent review
- **Revision:** `Pending.` until verified; full 40-character commit SHA when `verified` or `complete`
- **Last Updated:** `YYYY-MM-DD`
- **Source Repo:** Repository URL
- **Implementation Plan:** Local working checklist reference
- **Proof Mode:** `` `runtime` `` for runnable changes, or `` `native` — <concrete reason nothing runs> ``

### Required Sections

| Section | Required format |
|---|---|
| Problem / Motivation | Short description paragraph followed by `- ` bullet points of problems. |
| Goals | `- ` bullet points of goals mapped to requirement IDs. |
| Non-Goals | `- ` bullet points of exclusions. |
| Requirements | GFM table (`\| ID \| Requirement \|`) with consecutive IDs from `R-1`. |
| Acceptance Criteria | GFM table (`\| ID \| Requirement \| Acceptance Criterion \|`) with consecutive IDs from `AC-1` covering every requirement. |
| Verification | Short description paragraph plus GFM table (`\| Criterion \| Strategy \| Status \| Observed Evidence \|`). Set `Status` to `PASS` and populate `Observed Evidence` when `verified` or `complete`. |
| Architecture | `### Current Architecture` (bullets + fenced `mermaid` flow graph) and `### New Architecture` (bullets + fenced `mermaid` flow graph + `#### Impact` bullets). |
| Assumptions | `- ` bullet points of assumptions. |
| Risks | `- ` bullet points of failure modes and mitigations. |
| Definition of Done | Markdown checklist (`- [ ] ...`). Check every item (`- [x] ...`) before setting `Status` to `complete`. |
| Open Questions | `- ` bullet points of open questions, or `- None.` when resolved. |
| Implementation Notes | `- ` bullet points of design notes, prior fingerprints on contract amendments, and final outcome. |

Run `python .agents/skills/deliver-change/scripts/check_spec.py <spec>` before review. Give the independent reviewer the exact draft, fingerprint, request, baseline, and local plan. Require a `ready` verdict with zero blockers. Record `Approval`, set `Status` to `reviewed`, validate again, and retain a copy outside the checkout.

Before presenting a new or revised spec, follow the [spec publication rule](../deliver-change/SKILL.md#2-independently-review-the-spec). Check outgoing commits and publish only the reviewed spec and its index changes to GitHub. Verify the remote copy before sharing a link pinned to that commit. If publication fails, report the blocker and withhold the spec. For planning only, stop there. For authorized delivery, continue automatically. A review-only request leaves files and publication unchanged.

Compare against the retained reviewed copy with `--previous <copy>` at combined review and before publication. Checking off `Definition of Done` items or updating `Verification` status and observed evidence preserves the reviewed contract fingerprint. Changing requirements, criteria, verification strategies, architecture, goals, non-goals, assumptions, or risks invalidates the fingerprint and requires recording the prior fingerprint in `Implementation Notes` plus repeating review.

## Internal implementation plan

Keep a working checklist outside tracked files. Identify the base revision, inspected files and callers, Before-Edit Brief, sequence, dependencies, checks per criterion, and rollback steps. Reconstruct from the spec and checkout on resume. Never expand scope through the checklist.

## Existing specs

Six completed pre-v2 specs in `docs/specs/` remain valid through a closed allowlist.
