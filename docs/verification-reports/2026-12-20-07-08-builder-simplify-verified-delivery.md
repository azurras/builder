# Simplify verified delivery: Test Report

## Story/Issue
Verify the shared delivery loop and both audit regressions.

## Branch
`main` at candidate `0c1f902899d7102fb0cdbd29dfaaa98945744dce`

## Pass / Fail

> [!TIP]
> 13 of 13 cases passed on candidate `0c1f902899d7102fb0cdbd29dfaaa98945744dce`.

| # | Test case | Result | Why |
|---|---|---|---|
| 1 | Note alone cannot prove AC-2 [AC-1] | ✅ PASS | Expected exit code 1 |
| 2 | Two passing cases match the published plan [AC-1] | ✅ PASS | Expected exit code 0 |
| 3 | Compact scope with two criteria [AC-3] | ✅ PASS | Expected exit code 0 |
| 4 | Missing coverage scope [AC-3] | ✅ PASS | Expected exit code 2 |
| 5 | Simulated CI replacement and pinned merge control [AC-2] | ✅ PASS | Expected exit code 0 |
| 6 | Refuse unpinned merge before network access [AC-2] | ✅ PASS | Expected exit code 2 |
| 7 | Validate new document [AC-4] | ✅ PASS | Expected exit code 0 |
| 8 | Reuse identical schema [AC-4] | ✅ PASS | Expected exit code 0 |
| 9 | Invalid edit after successful cache [AC-4] | ✅ PASS | Expected exit code 1 |
| 10 | Force full validation on restored source [AC-4] | ✅ PASS | Expected exit code 0 |
| 11 | Check all Builder records [AC-5] | ✅ PASS | Expected exit code 0 |
| 12 | Reuse Builder schemas during refresh [AC-4] | ✅ PASS | Expected exit code 0 |
| 13 | Parallel workers report failing and empty files [AC-4] | ✅ PASS | Expected exit code 1 |

## Test Cases
1. **Note alone cannot prove AC-2** [AC-1]: command `python .agents/skills/publish-spoke-changes/scripts/preflight_spoke_pr.py --root <scratch>/gap --spoke site-dev --path <scratch>/spoke --report docs/test-reports/2026-10-04-sample-runtime-verification.md --plan docs/implementation-plans/2026-10-05-09-00-site-dev-workflow-only.md`
2. **Two passing cases match the published plan** [AC-1]: command `python .agents/skills/publish-spoke-changes/scripts/preflight_spoke_pr.py --root <scratch>/covered --spoke site-dev --path <scratch>/spoke --report docs/test-reports/2026-10-04-sample-runtime-verification.md --plan docs/implementation-plans/2026-10-05-09-00-site-dev-workflow-only.md`
3. **Compact scope with two criteria** [AC-3]: command `python .agents/skills/publish-spoke-changes/scripts/preflight_spoke_pr.py --root <scratch>/covered --spoke site-dev --path <scratch>/spoke --report docs/test-reports/2026-10-04-sample-runtime-verification.md --criteria-count 2`
4. **Missing coverage scope** [AC-3]: command `python .agents/skills/publish-spoke-changes/scripts/preflight_spoke_pr.py --root <scratch>/covered --spoke site-dev --path <scratch>/spoke --report docs/test-reports/2026-10-04-sample-runtime-verification.md`
5. **Simulated CI replacement and pinned merge control** [AC-2]: command `python -B <scratch>/merge-controls.py`
6. **Refuse unpinned merge before network access** [AC-2]: command `python .agents/skills/deliver-change/scripts/wait_for_github.py pr --repo example/site.dev --number 7 --merge squash`
7. **Validate new document** [AC-4]: command `python .agents/skills/publish-builder-changes/scripts/check_hub.py refresh --root <scratch>/hub`
8. **Reuse identical schema** [AC-4]: command `python .agents/skills/publish-builder-changes/scripts/check_hub.py refresh --root <scratch>/hub`
9. **Invalid edit after successful cache** [AC-4]: command `python .agents/skills/publish-builder-changes/scripts/check_hub.py refresh --root <scratch>/hub`
10. **Force full validation on restored source** [AC-4]: command `python .agents/skills/publish-builder-changes/scripts/check_hub.py refresh --root <scratch>/hub --full`
11. **Check all Builder records** [AC-5]: command `python .agents/skills/publish-builder-changes/scripts/check_hub.py check --root .`
12. **Reuse Builder schemas during refresh** [AC-4]: command `python .agents/skills/publish-builder-changes/scripts/check_hub.py refresh --root .`
13. **Parallel workers report failing and empty files** [AC-4]: command `python -B <scratch>/worker-controls.py`

## App / Environment

| Setting | Value |
|---|---|
| Runtime | Python 3.12.6 on Windows |
| Inputs | Local Git fixtures and simulated GitHub. No database or service. |

## Local Run Details
- **Local command:** `python .agents/skills/publish-spoke-changes/scripts/preflight_spoke_pr.py --root <scratch>/gap --spoke site-dev --path <scratch>/spoke --report docs/test-reports/2026-10-04-sample-runtime-verification.md --plan docs/implementation-plans/2026-10-05-09-00-site-dev-workflow-only.md` in `<Builder>`
- **Local command:** `python .agents/skills/publish-spoke-changes/scripts/preflight_spoke_pr.py --root <scratch>/covered --spoke site-dev --path <scratch>/spoke --report docs/test-reports/2026-10-04-sample-runtime-verification.md --plan docs/implementation-plans/2026-10-05-09-00-site-dev-workflow-only.md` in `<Builder>`
- **Local command:** `python .agents/skills/publish-spoke-changes/scripts/preflight_spoke_pr.py --root <scratch>/covered --spoke site-dev --path <scratch>/spoke --report docs/test-reports/2026-10-04-sample-runtime-verification.md --criteria-count 2` in `<Builder>`
- **Local command:** `python .agents/skills/publish-spoke-changes/scripts/preflight_spoke_pr.py --root <scratch>/covered --spoke site-dev --path <scratch>/spoke --report docs/test-reports/2026-10-04-sample-runtime-verification.md` in `<Builder>`
- **Local command:** `python -B <scratch>/merge-controls.py` in `<Builder>`
- **Local command:** `python .agents/skills/deliver-change/scripts/wait_for_github.py pr --repo example/site.dev --number 7 --merge squash` in `<Builder>`
- **Local command:** `python .agents/skills/publish-builder-changes/scripts/check_hub.py refresh --root <scratch>/hub` in `<Builder>`
- **Local command:** `python .agents/skills/publish-builder-changes/scripts/check_hub.py refresh --root <scratch>/hub` in `<Builder>`
- **Local command:** `python .agents/skills/publish-builder-changes/scripts/check_hub.py refresh --root <scratch>/hub` in `<Builder>`
- **Local command:** `python .agents/skills/publish-builder-changes/scripts/check_hub.py refresh --root <scratch>/hub --full` in `<Builder>`
- **Local command:** `python .agents/skills/publish-builder-changes/scripts/check_hub.py check --root .` in `<Builder>`
- **Local command:** `python .agents/skills/publish-builder-changes/scripts/check_hub.py refresh --root .` in `<Builder>`
- **Local command:** `python -B <scratch>/worker-controls.py` in `<Builder>`
- **Candidate identity:** `0c1f902899d7102fb0cdbd29dfaaa98945744dce`
- **Cleanup:** CLI processes exited. Restored the fixture. Scratch evidence retained for review. No live merge or deployment.

## Data Sent

### 1. Note alone cannot prove AC-2

```text
python .agents/skills/publish-spoke-changes/scripts/preflight_spoke_pr.py --root <scratch>/gap --spoke site-dev --path <scratch>/spoke --report docs/test-reports/2026-10-04-sample-runtime-verification.md --plan docs/implementation-plans/2026-10-05-09-00-site-dev-workflow-only.md
```

### 2. Two passing cases match the published plan

```text
python .agents/skills/publish-spoke-changes/scripts/preflight_spoke_pr.py --root <scratch>/covered --spoke site-dev --path <scratch>/spoke --report docs/test-reports/2026-10-04-sample-runtime-verification.md --plan docs/implementation-plans/2026-10-05-09-00-site-dev-workflow-only.md
```

### 3. Compact scope with two criteria

```text
python .agents/skills/publish-spoke-changes/scripts/preflight_spoke_pr.py --root <scratch>/covered --spoke site-dev --path <scratch>/spoke --report docs/test-reports/2026-10-04-sample-runtime-verification.md --criteria-count 2
```

### 4. Missing coverage scope

```text
python .agents/skills/publish-spoke-changes/scripts/preflight_spoke_pr.py --root <scratch>/covered --spoke site-dev --path <scratch>/spoke --report docs/test-reports/2026-10-04-sample-runtime-verification.md
```

### 5. Simulated CI replacement and pinned merge control

```text
python -B <scratch>/merge-controls.py
```

### 6. Refuse unpinned merge before network access

```text
python .agents/skills/deliver-change/scripts/wait_for_github.py pr --repo example/site.dev --number 7 --merge squash
```

### 7. Validate new document

```text
python .agents/skills/publish-builder-changes/scripts/check_hub.py refresh --root <scratch>/hub
```

### 8. Reuse identical schema

```text
python .agents/skills/publish-builder-changes/scripts/check_hub.py refresh --root <scratch>/hub
```

### 9. Invalid edit after successful cache

```text
python .agents/skills/publish-builder-changes/scripts/check_hub.py refresh --root <scratch>/hub
```

### 10. Force full validation on restored source

```text
python .agents/skills/publish-builder-changes/scripts/check_hub.py refresh --root <scratch>/hub --full
```

### 11. Check all Builder records

```text
python .agents/skills/publish-builder-changes/scripts/check_hub.py check --root .
```

### 12. Reuse Builder schemas during refresh

```text
python .agents/skills/publish-builder-changes/scripts/check_hub.py refresh --root .
```

### 13. Parallel workers report failing and empty files

```text
python -B <scratch>/worker-controls.py
```

## Response Received

### 1. Note alone cannot prove AC-2

```text
exit code: 1
--- stdout ---
[pass] checkout: <scratch>\spoke with origin matching https://github.com/example/site.dev.git
[pass] branch: codex/footer-20261004
[pass] committed candidate: no modified or staged tracked files
[pass] commits ahead: 1 commit(s) ahead of origin/main
[pass] report: docs/test-reports/2026-10-04-sample-runtime-verification.md is a complete report
[pass] report project: report Project is site-dev
[pass] report published: identical on Builder origin/main
[pass] report names candidate: report names 3d6d08b167419b55695d4959d31cb16646deccb8
[FAIL] report covers plan: missing coverage for AC-2 from docs/implementation-plans/2026-10-05-09-00-site-dev-workflow-only.md. Match the numbered case and PASS row.
Preflight failed; do not push or open the pull request until every check passes.
```

### 2. Two passing cases match the published plan

```text
exit code: 0
--- stdout ---
[pass] checkout: <scratch>\spoke with origin matching https://github.com/example/site.dev.git
[pass] branch: codex/footer-20261004
[pass] committed candidate: no modified or staged tracked files
[pass] commits ahead: 1 commit(s) ahead of origin/main
[pass] report: docs/test-reports/2026-10-04-sample-runtime-verification.md is a complete report
[pass] report project: report Project is site-dev
[pass] report published: identical on Builder origin/main
[pass] report names candidate: report names 3d6d08b167419b55695d4959d31cb16646deccb8
[pass] report covers plan: report covers all acceptance criteria in docs/implementation-plans/2026-10-05-09-00-site-dev-workflow-only.md

Candidate 3d6d08b167419b55695d4959d31cb16646deccb8 is ready. Add to the pull request body:

## Local Verification
Runtime report for candidate `3d6d08b`: https://github.com/example/builder/blob/main/docs/test-reports/2026-10-04-sample-runtime-verification.md
```

### 3. Compact scope with two criteria

```text
exit code: 0
--- stdout ---
[pass] checkout: <scratch>\spoke with origin matching https://github.com/example/site.dev.git
[pass] branch: codex/footer-20261004
[pass] committed candidate: no modified or staged tracked files
[pass] commits ahead: 1 commit(s) ahead of origin/main
[pass] report: docs/test-reports/2026-10-04-sample-runtime-verification.md is a complete report
[pass] report project: report Project is site-dev
[pass] report published: identical on Builder origin/main
[pass] report names candidate: report names 3d6d08b167419b55695d4959d31cb16646deccb8
[pass] compact coverage: all criteria passed

Candidate 3d6d08b167419b55695d4959d31cb16646deccb8 is ready. Add to the pull request body:

## Local Verification
Runtime report for candidate `3d6d08b`: https://github.com/example/builder/blob/main/docs/test-reports/2026-10-04-sample-runtime-verification.md
```

### 4. Missing coverage scope

```text
exit code: 2
--- stdout ---

--- stderr ---
usage: preflight_spoke_pr.py [-h] --spoke SPOKE [--path PATH]
                             (--report REPORT | --no-runtime-plan NO_RUNTIME_PLAN)
                             [--plan PLAN | --criteria-count CRITERIA_COUNT]
                             [--root ROOT] [--fetch]
preflight_spoke_pr.py: error: --report requires --plan or --criteria-count
```

### 5. Simulated CI replacement and pinned merge control

```text
exit code: 0
--- stdout ---
changed 1 PR #7 head differs from 49700a7c0ffee000000000000000000000000000. Review and reverify the new candidate before merging. merge requests []
Merge requested for PR #7 at 49700a7.
verified 0 PR #7 merged as cccccccccccccccccccccccccccccccccccccccc. merge requests [['pr', 'merge', '7', '--repo', 'example/site.dev', '--squash', '--match-head-commit', '49700a7c0ffee000000000000000000000000000']]
Production serves main head aaaaaaa.
PR #7 head differs from 49700a7c0ffee000000000000000000000000000. Review and reverify the new candidate before merging.
queue 1 PR #7 head differs from 49700a7c0ffee000000000000000000000000000. Review and reverify the new candidate before merging.
```

### 6. Refuse unpinned merge before network access

```text
exit code: 2
--- stdout ---
Pass --expect-head with the full verified 40-character commit ID.
```

### 7. Validate new document

```text
exit code: 0
--- stdout ---
Local quality checks: {"generated": 128, "seed": 3664922183, "states": 63, "transitions": 630}
Updated indexes:
<scratch>\hub\docs\implementation-plans\index.md
<scratch>\hub\docs\test-reports\index.md
<scratch>\hub\docs\session-memory\index.md
Document schemas: 1 checked, 0 reused.
Hub state validation passed.
```

### 8. Reuse identical schema

```text
exit code: 0
--- stdout ---
Local quality checks: {"generated": 128, "seed": 4238612808, "states": 63, "transitions": 630}
Hub indexes are current.
Document schemas: 0 checked, 1 reused.
Hub state validation passed.
```

### 9. Invalid edit after successful cache

```text
exit code: 1
--- stdout ---
Local quality checks: {"generated": 128, "seed": 1190898704, "states": 63, "transitions": 630}
Hub indexes are current.
Document schemas: 1 checked, 0 reused.
Errors:
- <scratch>\hub\docs\test-reports\2026-12-20-06-59-example-app-check.md: missing required section: Test Cases
```

### 10. Force full validation on restored source

```text
exit code: 0
--- stdout ---
Local quality checks: {"generated": 128, "seed": 625876971, "states": 63, "transitions": 630}
Hub indexes are current.
Document schemas: 1 checked, 0 reused.
Hub state validation passed.
```

### 11. Check all Builder records

```text
exit code: 0
--- stdout ---
Local quality checks: {"generated": 128, "seed": 1531021146, "states": 63, "transitions": 630}
Hub indexes are current.
Document schemas: 547 checked, 0 reused.
Warnings:
- <Builder>\docs\implementation-plans\2026-07-08-complete-christopherbell-dev-issues-1105-1109.md: historical implementation plan predates the quality schema
- <Builder>\docs\implementation-plans\2026-07-09-issue-1090-production-jwt-secret-fallback.md: historical implementation plan predates the quality schema
- <Builder>\docs\implementation-plans\2026-07-09-issue-1091-trusted-client-ip-resolution.md: historical implementation plan predates the quality schema
- <Builder>\docs\implementation-plans\2026-07-09-issue-1092-request-body-size-enforcement.md: historical implementation plan predates the quality schema
- <Builder>\docs\implementation-plans\2026-07-09-issue-1093-password-reset-token-logging.md: historical implementation plan predates the quality schema
- <Builder>\docs\implementation-plans\2026-07-09-issue-1094-generic-controller-exception-fallback.md: historical implementation plan predates the quality schema
- <Builder>\docs\implementation-plans\2026-07-09-issue-1095-endpoint-aware-rate-limits.md: historical implementation plan predates the quality schema
- <Builder>\docs\implementation-plans\2026-07-09-issue-1096-bean-validation-request-dto.md: historical implementation plan predates the quality schema
Hub state validation passed.
```

### 12. Reuse Builder schemas during refresh

```text
exit code: 0
--- stdout ---
Local quality checks: {"generated": 128, "seed": 3947860369, "states": 63, "transitions": 630}
Hub indexes are current.
Document schemas: 0 checked, 547 reused.
Warnings:
- <Builder>\docs\implementation-plans\2026-07-08-complete-christopherbell-dev-issues-1105-1109.md: historical implementation plan predates the quality schema
- <Builder>\docs\implementation-plans\2026-07-09-issue-1090-production-jwt-secret-fallback.md: historical implementation plan predates the quality schema
- <Builder>\docs\implementation-plans\2026-07-09-issue-1091-trusted-client-ip-resolution.md: historical implementation plan predates the quality schema
- <Builder>\docs\implementation-plans\2026-07-09-issue-1092-request-body-size-enforcement.md: historical implementation plan predates the quality schema
- <Builder>\docs\implementation-plans\2026-07-09-issue-1093-password-reset-token-logging.md: historical implementation plan predates the quality schema
- <Builder>\docs\implementation-plans\2026-07-09-issue-1094-generic-controller-exception-fallback.md: historical implementation plan predates the quality schema
- <Builder>\docs\implementation-plans\2026-07-09-issue-1095-endpoint-aware-rate-limits.md: historical implementation plan predates the quality schema
- <Builder>\docs\implementation-plans\2026-07-09-issue-1096-bean-validation-request-dto.md: historical implementation plan predates the quality schema
Hub state validation passed.
```

### 13. Parallel workers report failing and empty files

```text
exit code: 1
--- stdout ---
[FAIL] worker-fixtures/test_empty.py: 0 tests (0.1s)
[FAIL] worker-fixtures/test_failure.py: 1 tests (0.1s)

===== worker-fixtures/test_empty.py =====
----------------------------------------------------------------------
Ran 0 tests in 0.000s

NO TESTS RAN

===== worker-fixtures/test_failure.py =====
F
======================================================================
FAIL: test_control (test_failure.TestFail.test_control)
----------------------------------------------------------------------
Traceback (most recent call last):
  File "<scratch>\worker-fixtures\test_failure.py", line 3, in test_control
    def test_control(self): self.fail('negative control')
                            ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
AssertionError: negative control

----------------------------------------------------------------------
Ran 1 test in 0.000s

FAILED (failures=1)

0 of 2 test files passed; 1 tests ran.
```

## Evidence

- [Plan](https://github.com/azurras/builder/blob/d94c692ad8c68211b3045f41f588871dffb43620/docs/implementation-plans/2026-12-19-22-15-builder-simplify-verified-delivery.md). The native suite passed all 230 tests in 19 files in 30.6 seconds.
- The local spoke fixtures used the same candidate. One report mentioned the second requirement only in follow-ups. The other paired both cases with passing results.
- The merge control used simulated GitHub and production responses. It changed the head during CI and checked the merge count. It also checked a stable head and a stale queue entry.
- I checked routing for a harmless Builder correction, a small executable change and a shared gate change. They require direct checks, a combined independent review and full review respectively. Application changes still require local proof.
- The fixture changed the Test Cases heading after a successful refresh. The worker control supplied one empty file and one failing test. The real hub refresh changed only local cache state. Timings represent individual runs.
- 13 cases, 0 failures, 5468 ms of recorded execution.
- Case 1 started 2026-12-20T07:06:31-06:00, took 235 ms, candidate `0c1f902899d7102fb0cdbd29dfaaa98945744dce`
- Case 2 started 2026-12-20T07:06:31-06:00, took 264 ms, candidate `0c1f902899d7102fb0cdbd29dfaaa98945744dce`
- Case 3 started 2026-12-20T07:06:32-06:00, took 235 ms, candidate `0c1f902899d7102fb0cdbd29dfaaa98945744dce`
- Case 4 started 2026-12-20T07:06:32-06:00, took 63 ms, candidate `0c1f902899d7102fb0cdbd29dfaaa98945744dce`
- Case 5 started 2026-12-20T07:06:32-06:00, took 125 ms, candidate `0c1f902899d7102fb0cdbd29dfaaa98945744dce`
- Case 6 started 2026-12-20T07:06:32-06:00, took 108 ms, candidate `0c1f902899d7102fb0cdbd29dfaaa98945744dce`
- Case 7 started 2026-12-20T07:06:45-06:00, took 265 ms, candidate `0c1f902899d7102fb0cdbd29dfaaa98945744dce`
- Case 8 started 2026-12-20T07:06:45-06:00, took 266 ms, candidate `0c1f902899d7102fb0cdbd29dfaaa98945744dce`
- Case 9 started 2026-12-20T07:06:46-06:00, took 250 ms, candidate `0c1f902899d7102fb0cdbd29dfaaa98945744dce`
- Case 10 started 2026-12-20T07:06:46-06:00, took 250 ms, candidate `0c1f902899d7102fb0cdbd29dfaaa98945744dce`
- Case 11 started 2026-12-20T07:06:47-06:00, took 2063 ms, candidate `0c1f902899d7102fb0cdbd29dfaaa98945744dce`
- Case 12 started 2026-12-20T07:06:49-06:00, took 1188 ms, candidate `0c1f902899d7102fb0cdbd29dfaaa98945744dce`
- Case 13 started 2026-12-20T07:07:00-06:00, took 156 ms, candidate `0c1f902899d7102fb0cdbd29dfaaa98945744dce`

## Bugs / Follow-ups
None

## Document Status
complete

## Project
builder
