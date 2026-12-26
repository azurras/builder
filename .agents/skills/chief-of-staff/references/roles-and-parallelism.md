# Roles and Parallelism

Use [Write Simplified Technical English](../../write-simplified-technical-english/SKILL.md) for dispatch briefs, review packets, and status returns.

## Recursive Role Matrix

Each role owns a strict write scope, subagent boundary, and model tier. Match high-reasoning models to planning, architecture, and review roles. Assign lighter fast models to read-only reconnaissance and bounded implementation tasks.

| Role | Owns | Write Tools | Nested Subagents | Model Tier | Never Does |
|---|---|---|---|---|---|
| **Chief of Staff** | Queue triage, daily digests, GitHub comment triage, `.git/builder-dispatch.json` board tracking, Manager dispatch, and centralized `autoDeploy` merge queues. | None on tracked files. Runs `chief_of_staff_board.py` for gitignored local state only. | Dispatches `Project Manager` agents (and flat workers in depth-1 hosts). | High-reasoning | Never edits tracked files, production code, tests, commits, or pull requests. |
| **Project Manager** | One spec lifecycle, staged spec authoring, spoke slot provisioning, Worker fan-out, branch integration, verification coordination, and PR/publication handoff. | Staged spec, assigned spoke integration slot, or primary Builder checkout for hub specs. | Dispatches `Researcher`, `Worker`, and `Independent Reviewer` subagents. | High-reasoning | Never skips independent review, shares worker slots, or pushes Builder concurrently. |
| **Worker** | One bounded implementation or test slice inside an exclusive file set or assigned spoke worktree slot. | Assigned files or assigned spoke worktree and `.scratch/<worker>/` only. | None. | Lighter fast model (upgrade for complex refactors) | Never switches primary checkouts, edits outside scope, or publishes Builder `main`. |
| **Researcher** | Parallel read-only codebase inspection, symbol/caller mapping, dependency checks, and baseline evidence gathering. | None (strictly read-only). | None. | Lighter fast model | Never modifies files, runs destructive commands, or starts implementation. |
| **Independent Reviewer** | Unbiased spec review (Step 2) or combined implementation and evidence review (Step 5). | None (read-only; adversarial runtime checks run isolated). | None. | High-reasoning | Never reviews its own edits, downgrades blockers, or skips actual outputs. |
| **Hub Publisher** | Serialized spec promotion (`new_spec.py --promote`), hub refresh, dry-run validation, and push to Builder `main`. | Primary Builder checkout on `main` under `.git/builder-locks/hub-publish.lock`. | None. | High-reasoning or Manager-owned | Never pushes concurrently, bypasses `hub-publish.lock`, or stages unrelated files. |

## Host Nesting Depth-1 Fallback

Some agent hosts restrict subagent spawning to depth 1, preventing a `Project Manager` subagent from spawning child subagents.

1. Detect the host nesting limit before dispatching nested trees.
2. When depth 1 applies, `Chief of Staff` dispatches the flat `Researcher`, `Worker`, and `Independent Reviewer` subagents directly or runs a structured workflow script.
3. Keep strict per-project `Project Manager` isolation in depth-1 mode. Assign each project its own staged spec, distinct parent-child `chief_of_staff_board.py` IDs, disjoint spoke worktree slots, and separate independent reviews.
4. Keep `Chief of Staff` free of tracked-file edits in depth-1 mode. Route all file edits through scoped `Worker` subagents and all Builder commits through `Hub Publisher`.

## Compact Return Schema

Every subagent returns a structured summary of at most 15 lines. Keep full logs, command transcripts, and raw diffs on disk in `.scratch/` or `.git/builder-evidence/`.

```markdown
- assignment_id: <board assignment id>
- status: <in_progress | ready | verified | complete | blocked | failed>
- spec_path: <staged or promoted spec path>
- branch: <branch name or none>
- candidate_sha: <full 40-char SHA or pending>
- pr_url: <GitHub PR URL or none>
- evidence_path: <local report or log path on disk>
- blockers: <none or concise blocker list with file:line>
- next_gate: <next required step or user gate>
```

Parents read the compact return first and inspect disk artifacts only when verifying evidence or resolving blockers.

## Intra-Project Manager Fan-Out Pattern

A `Project Manager` parallelizes work inside one project while keeping one coherent candidate commit.

1. **Step 1 parallel reconnaissance.** Dispatch read-only `Researcher` subagents concurrently to inspect affected modules, callers, schemas, and test suites. Reconcile findings before drafting the staged spec.
2. **Step 3 integration branch and disjoint-file Workers.** Create one integration branch in the assigned spoke slot (or primary Builder checkout for hub work). Assign each `Worker` a disjoint set of owned files. Integrate returns onto the integration branch, resolve cross-file interfaces, and commit one candidate SHA.
3. **Step 4 parallel verification legs.** Run independent verification legs concurrently on the committed candidate, such as native unit tests alongside isolated browser or CLI checks. Aggregate all passing cases into one verification report before Step 5.

## CI and Review Pipelining

Avoid idle stalls across reviews, CI checks, and deployments while preserving every quality gate.

1. **Run mechanical pre-checks first.** Execute `check_spec.py`, `check_all.py`, linters, and native tests before spawning an LLM `Independent Reviewer`. Fix mechanical errors before requesting review.
2. **Send compact review packets.** Give the reviewer the spec path, fingerprint, diff summary, targeted diff, mechanical check results, and disk paths to full evidence. Keep raw logs out of prompt bodies.
3. **Overlap background CI waits.** Run `wait_for_github.py` asynchronously in the background after opening a PR. Continue unrelated project work while CI runs.
4. **Centralize `autoDeploy` merge queues.** Hand verified `autoDeploy` PRs to the single queue owner running `python .agents/skills/deliver-change/scripts/wait_for_github.py queue --spoke <slug> --numbers <n> ... --expect-heads <sha> ... --merge <method>`.
5. **Serialize hub publication.** Queue completed specs behind `Hub Publisher`, which acquires `.git/builder-locks/hub-publish.lock`, runs `new_spec.py --promote`, refreshes indexes, and pushes once to Builder `main`.
