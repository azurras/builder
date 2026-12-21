# Spec: Detect failed post-merge workflows while waiting for deployment

- **Status:** `complete`
- **Project:** `builder`
- **Approval:** `deploy-monitor-spec-reviewer` (`860c51138eeab13141c440d834f2b365841df6fa753e5a7dfe2979f4ba7f984c`)
- **Revision:** `7ad38b75467d5e14f02fb0646d86ecb53d6b5bf5`
- **Last Updated:** `2026-12-20`
- **Source Repo:** `https://github.com/azurras/builder.git`
- **Implementation Plan:** Local working checklist (`scratch/detect-failed-post-merge-workflows-while-waiting-for-deploym-plan.md`)
- **Proof Mode:** `native` — Builder Python script and unit tests have no local server to start; verified with `check_all.py` and `unittest`.

## Problem / Motivation
Deployment waits in `wait_for_github.py` poll only the live endpoint and ignore post-merge GitHub Actions workflow runs for the target commit.

- When a post-merge build fails (for example, `christopherbell.dev` run `50707081049` failed on Maven Central HTTP 429), `deployed` and `queue` wait until the 60-minute timeout.
- Agents and users see no failure signal, no automatic retry, and no run ID until the timeout expires.

## Goals
- Inspect post-merge GitHub Actions runs for the target commit during `deployed` and `queue` waits.
- Trigger one automatic `gh run rerun <run_id> --failed` per failed run ID so transient failures recover without manual intervention.
- Exit immediately with code `1` and the workflow name, run ID, conclusion, and URL when a rerun fails again or is refused.

## Non-Goals
- Changing spoke `Dockerfile` or CI workflows in `christopherbell.dev` or other spoke repositories.
- Changing `pr` or `live` wait behavior in `wait_for_github.py`.
- Adding external Python dependencies outside the standard library.

## Requirements
| ID | Requirement |
|---|---|
| R-1 | Check GitHub Actions workflow runs for the target commit when live readback does not yet contain that commit in `wait_for_deployed_commit` and `wait_for_default_branch_live`. |
| R-2 | Select the latest run per workflow (`workflow_id` or fallback `name`) so a newer passing or active run supersedes an older failed run. |
| R-3 | Trigger `gh run rerun <run_id> --failed --repo <repository>` at most once per failed run ID and log the retry to stdout. |
| R-4 | Exit with code `1` naming the workflow, run ID, conclusion, and URL when a failed run is refused for rerun or fails again after one rerun. |
| R-5 | Preserve existing behavior when production already serves the target commit, when no workflow runs exist, or when the runs API call fails transiently. |

## Acceptance Criteria
| ID | Requirement | Acceptance Criterion |
|---|---|---|
| AC-1 | R-1 | Exact or descendant live commits return exit `0` without querying `actions/runs`. |
| AC-2 | R-3 | A failed post-merge workflow triggers one `gh run rerun <id> --failed` call and succeeds with exit `0` when the retry deploys. |
| AC-3 | R-4 | A workflow that fails again after one rerun, or whose rerun fails, exits with code `1` naming the workflow, run ID, conclusion, and URL. |
| AC-4 | R-2 | `wait_for_default_branch_live` uses the same workflow check for the default branch head. A newer active or passing run supersedes an older failed run. |
| AC-5 | R-5 | Empty or failed `actions/runs` responses fall back to normal live polling and time out with exit `2` without crashing. |

## Verification
Run targeted unit tests in `.agents/tests/test_wait_for_github.py` and full Builder checks via `python .agents/check_all.py --seed 42`.

| Criterion | Strategy | Status | Observed Evidence |
|---|---|---|---|
| AC-1 | Run `test_exact_live_commit_needs_no_compare` and `test_a_later_live_commit_that_contains_the_merge_counts_as_live`. | PASS | Both tests pass and assert zero `actions/runs` calls when live already contains the commit. |
| AC-2 | Add and run unit test for single automatic rerun followed by successful deployment. | PASS | `test_failed_post_merge_workflow_is_rerun_once_and_recovers` passes with one `gh run rerun --failed` call and exit `0`. |
| AC-3 | Add and run unit tests for repeated failure after rerun and refused rerun returning exit `1` with run details. | PASS | Repeat-failure and refused-rerun tests pass with exit `1`, workflow name, run ID, conclusion, cause, and URL. |
| AC-4 | Add and run unit tests for `merge_queue` default-branch wait and superseded older failed workflow run. | PASS | `test_queue_fails_fast_when_default_branch_workflow_fails_again` and `test_newer_workflow_run_supersedes_older_retried_failure` pass. |
| AC-5 | Run existing timeout test plus unit test for API error fallback, then run `python .agents/check_all.py --seed 42`. | PASS | Timeout and bad-API fallback tests pass (29/29 in `test_wait_for_github.py`); full `check_all.py` passes. |

## Architecture

### Current Architecture
- `wait_for_deployed_commit` polls `live_commit_of` and `is_commit_in_live` until timeout.
- `wait_for_default_branch_live` polls `default_branch_head_of` and `live_commit_of` until timeout.
- Neither function queries GitHub Actions runs for the target commit.

```mermaid
flowchart TD
    Poll["Poll live commit"] --> Match{"Target live?"}
    Match -- Yes --> Done["Exit 0: live"]
    Match -- No --> Timeout{"Deadline passed?"}
    Timeout -- No --> Sleep["Sleep interval"] --> Poll
    Timeout -- Yes --> Fail["Exit 2: timed out"]
```

### New Architecture
- Add `read_workflow_runs` and `latest_workflow_runs` to query `repos/{repository}/actions/runs?head_sha={commit}&per_page=100` and select the newest run per workflow by `(id, run_attempt)`.
- Add `rerun_or_fail_post_merge_workflows` to rerun each failed run ID once via `gh run rerun <run_id> --failed --repo <repository>` and exit `1` on rerun refusal or repeat failure.
- Call `rerun_or_fail_post_merge_workflows` from both `wait_for_deployed_commit` and `wait_for_default_branch_live` when production is still behind.

```mermaid
flowchart TD
    Poll["Poll live commit"] --> Match{"Target live?"}
    Match -- Yes --> Done["Exit 0: live"]
    Match -- No --> Runs["Query actions/runs for commit"]
    Runs --> Failed{"Latest workflow run failed?"}
    Failed -- No --> Timeout{"Deadline passed?"}
    Failed -- Yes --> Retried{"Run ID retried?"}
    Retried -- No --> Rerun["Run gh run rerun --failed"]
    Rerun --> RerunOk{"Rerun accepted?"}
    RerunOk -- Yes --> Timeout
    RerunOk -- No --> FastFail["Exit 1: name, run ID, URL"]
    Retried -- Yes --> FastFail
    Timeout -- No --> Sleep["Sleep interval"] --> Poll
    Timeout -- Yes --> WaitOut["Exit 2: timed out"]
```

#### Impact
- `deployed` and `queue` modes recover automatically from single transient post-merge build errors and stop quickly on persistent failures.
- Existing `pr` and `live` modes and all existing unit tests remain compatible.

## Assumptions
- Spoke auto-deploy pipelines run GitHub Actions workflows associated with the merged commit SHA on the default branch.
- `gh` CLI authentication has permission to read Actions runs and invoke `gh run rerun --failed`.

## Risks
- A short 7-character commit passed to `deployed` may return no `head_sha` matches from GitHub; the helper falls back to live polling cleanly.
- A transient GitHub API error on `actions/runs` can occur during a healthy deploy; ignoring non-zero API reads avoids false aborts.

## Definition of Done
- [x] All acceptance criteria pass verification on the committed candidate.
- [x] Independent combined review returns `ready` with zero blockers.

## Open Questions
- None.

## Implementation Notes
- Initial authority: user request on `2026-12-20` after `christopherbell.dev` post-merge run `50707081049` stalled deployment wait on HTTP 429.
- Independent combined review (`deploy-monitor-combined-reviewer`) returned `ready` with zero blockers on `7ad38b75467d5e14f02fb0646d86ecb53d6b5bf5`.
