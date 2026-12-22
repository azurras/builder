# Replay feature checks in the dev loop: Test Report

## Story/Issue
Verify the shared Builder loop and its report decision.

## Branch
`main` at candidate `e47730a`

## Pass / Fail

> [!TIP]
> 9 of 9 cases passed on candidate `e47730a`.

| # | Test case | Result | Why |
|---|---|---|---|
| 1 | List reusable features [AC-2] | ✅ PASS | Expected exit code 0 |
| 2 | Replay first [AC-2, AC-3] | ✅ PASS | Expected exit code 0 |
| 3 | Replay repeat [AC-2, AC-3] | ✅ PASS | Expected exit code 0 |
| 4 | Replay alternate [AC-2, AC-3] | ✅ PASS | Expected exit code 0 |
| 5 | Replay mismatch [AC-2, AC-3] | ✅ PASS | Expected exit code 1 |
| 6 | Replay invalid [AC-2, AC-3] | ✅ PASS | Expected exit code 2 |
| 7 | Render unknown candidate fixture [AC-4] | ✅ PASS | Expected exit code 0 |
| 8 | Render mixed candidate fixture [AC-4] | ✅ PASS | Expected exit code 0 |
| 9 | Render same candidate fixture [AC-4] | ✅ PASS | Expected exit code 0 |

## Test Cases
1. **List reusable features** [AC-2]: command `python .agents/skills/verify-local-app/scripts/verify_features.py list --map .agents/skills/verify-local-app/references/builder.json`
2. **Replay first** [AC-2, AC-3]: command `python .agents/skills/verify-local-app/scripts/verify_features.py run --map .agents/skills/verify-local-app/references/builder.json --seed 42 --checkout . --ac AC-2 --evidence <scratch>/first.jsonl -- python .agents/skills/deliver-change/scripts/manage_spoke_repositories.py`
3. **Replay repeat** [AC-2, AC-3]: command `python .agents/skills/verify-local-app/scripts/verify_features.py run --map .agents/skills/verify-local-app/references/builder.json --seed 42 --checkout . --ac AC-2 --evidence <scratch>/repeat.jsonl -- python .agents/skills/deliver-change/scripts/manage_spoke_repositories.py`
4. **Replay alternate** [AC-2, AC-3]: command `python .agents/skills/verify-local-app/scripts/verify_features.py run --map .agents/skills/verify-local-app/references/builder.json --seed 17 --checkout . --ac AC-2 --evidence <scratch>/alternate.jsonl -- python .agents/skills/deliver-change/scripts/manage_spoke_repositories.py`
5. **Replay mismatch** [AC-2, AC-3]: command `python .agents/skills/verify-local-app/scripts/verify_features.py run --map <scratch>/mismatch.json --seed 42 --checkout . --ac AC-2 --evidence <scratch>/mismatch.jsonl -- python .agents/skills/deliver-change/scripts/manage_spoke_repositories.py`
6. **Replay invalid** [AC-2, AC-3]: command `python .agents/skills/verify-local-app/scripts/verify_features.py run --map <scratch>/invalid.json --seed 42 --checkout . --ac AC-2 --evidence <scratch>/invalid.jsonl -- python .agents/skills/deliver-change/scripts/manage_spoke_repositories.py`
7. **Render unknown candidate fixture** [AC-4]: command `python .agents/skills/write-test-report/scripts/record_run.py render --evidence <scratch>/unknown.jsonl --title Identity --story Fixture --branch main --project builder --cleanup "Read-only fixture"`
8. **Render mixed candidate fixture** [AC-4]: command `python .agents/skills/write-test-report/scripts/record_run.py render --evidence <scratch>/mixed.jsonl --title Identity --story Fixture --branch main --project builder --cleanup "Read-only fixture"`
9. **Render same candidate fixture** [AC-4]: command `python .agents/skills/write-test-report/scripts/record_run.py render --evidence <scratch>/same.jsonl --title Identity --story Fixture --branch main --project builder --cleanup "Read-only fixture"`

## App / Environment

| Setting | Value |
|---|---|
| Runtime | Python 3.12.6 on Windows |
| Storage | Scratch JSON and JSONL only. No database or service. |

## Local Run Details
- **Local command:** `python .agents/skills/verify-local-app/scripts/verify_features.py list --map .agents/skills/verify-local-app/references/builder.json` in `<Builder>`
- **Local command:** `python .agents/skills/verify-local-app/scripts/verify_features.py run --map .agents/skills/verify-local-app/references/builder.json --seed 42 --checkout . --ac AC-2 --evidence <scratch>/first.jsonl -- python .agents/skills/deliver-change/scripts/manage_spoke_repositories.py` in `<Builder>`
- **Local command:** `python .agents/skills/verify-local-app/scripts/verify_features.py run --map .agents/skills/verify-local-app/references/builder.json --seed 42 --checkout . --ac AC-2 --evidence <scratch>/repeat.jsonl -- python .agents/skills/deliver-change/scripts/manage_spoke_repositories.py` in `<Builder>`
- **Local command:** `python .agents/skills/verify-local-app/scripts/verify_features.py run --map .agents/skills/verify-local-app/references/builder.json --seed 17 --checkout . --ac AC-2 --evidence <scratch>/alternate.jsonl -- python .agents/skills/deliver-change/scripts/manage_spoke_repositories.py` in `<Builder>`
- **Local command:** `python .agents/skills/verify-local-app/scripts/verify_features.py run --map <scratch>/mismatch.json --seed 42 --checkout . --ac AC-2 --evidence <scratch>/mismatch.jsonl -- python .agents/skills/deliver-change/scripts/manage_spoke_repositories.py` in `<Builder>`
- **Local command:** `python .agents/skills/verify-local-app/scripts/verify_features.py run --map <scratch>/invalid.json --seed 42 --checkout . --ac AC-2 --evidence <scratch>/invalid.jsonl -- python .agents/skills/deliver-change/scripts/manage_spoke_repositories.py` in `<Builder>`
- **Local command:** `python .agents/skills/write-test-report/scripts/record_run.py render --evidence <scratch>/unknown.jsonl --title Identity --story Fixture --branch main --project builder --cleanup "Read-only fixture"` in `<Builder>`
- **Local command:** `python .agents/skills/write-test-report/scripts/record_run.py render --evidence <scratch>/mixed.jsonl --title Identity --story Fixture --branch main --project builder --cleanup "Read-only fixture"` in `<Builder>`
- **Local command:** `python .agents/skills/write-test-report/scripts/record_run.py render --evidence <scratch>/same.jsonl --title Identity --story Fixture --branch main --project builder --cleanup "Read-only fixture"` in `<Builder>`
- **Candidate identity:** `e47730a`
- **Cleanup:** All CLI processes exited. No application fixtures or listeners. Scratch evidence retained for review.

## Data Sent

### 1. List reusable features

```text
python .agents/skills/verify-local-app/scripts/verify_features.py list --map .agents/skills/verify-local-app/references/builder.json
```

### 2. Replay first

```text
python .agents/skills/verify-local-app/scripts/verify_features.py run --map .agents/skills/verify-local-app/references/builder.json --seed 42 --checkout . --ac AC-2 --evidence <scratch>/first.jsonl -- python .agents/skills/deliver-change/scripts/manage_spoke_repositories.py
```

### 3. Replay repeat

```text
python .agents/skills/verify-local-app/scripts/verify_features.py run --map .agents/skills/verify-local-app/references/builder.json --seed 42 --checkout . --ac AC-2 --evidence <scratch>/repeat.jsonl -- python .agents/skills/deliver-change/scripts/manage_spoke_repositories.py
```

### 4. Replay alternate

```text
python .agents/skills/verify-local-app/scripts/verify_features.py run --map .agents/skills/verify-local-app/references/builder.json --seed 17 --checkout . --ac AC-2 --evidence <scratch>/alternate.jsonl -- python .agents/skills/deliver-change/scripts/manage_spoke_repositories.py
```

### 5. Replay mismatch

```text
python .agents/skills/verify-local-app/scripts/verify_features.py run --map <scratch>/mismatch.json --seed 42 --checkout . --ac AC-2 --evidence <scratch>/mismatch.jsonl -- python .agents/skills/deliver-change/scripts/manage_spoke_repositories.py
```

### 6. Replay invalid

```text
python .agents/skills/verify-local-app/scripts/verify_features.py run --map <scratch>/invalid.json --seed 42 --checkout . --ac AC-2 --evidence <scratch>/invalid.jsonl -- python .agents/skills/deliver-change/scripts/manage_spoke_repositories.py
```

### 7. Render unknown candidate fixture

```text
python .agents/skills/write-test-report/scripts/record_run.py render --evidence <scratch>/unknown.jsonl --title Identity --story Fixture --branch main --project builder --cleanup "Read-only fixture"
```

### 8. Render mixed candidate fixture

```text
python .agents/skills/write-test-report/scripts/record_run.py render --evidence <scratch>/mixed.jsonl --title Identity --story Fixture --branch main --project builder --cleanup "Read-only fixture"
```

### 9. Render same candidate fixture

```text
python .agents/skills/write-test-report/scripts/record_run.py render --evidence <scratch>/same.jsonl --title Identity --story Fixture --branch main --project builder --cleanup "Read-only fixture"
```

## Response Received

### 1. List reusable features

```text
exit code: 0
--- stdout ---
spoke-discovery / registered projects (happy)
spoke-discovery / unknown project (negative)
spoke-discovery / missing project (boundary)
```

### 2. Replay first

```text
exit code: 0
--- stdout ---
[pass] spoke-discovery / missing project (boundary, seed 42)
[pass] spoke-discovery / registered projects (happy, seed 42)
[pass] spoke-discovery / unknown project (negative, seed 42)
{"candidate": "e47730af69c7ec3b31cc9ece6bac94f3f7524967", "cases_by_kind": {"boundary": 1, "happy": 1, "negative": 1}, "elapsed_ms": 249, "failed": 0, "passed": 3, "seed": 42}
```

### 3. Replay repeat

```text
exit code: 0
--- stdout ---
[pass] spoke-discovery / missing project (boundary, seed 42)
[pass] spoke-discovery / registered projects (happy, seed 42)
[pass] spoke-discovery / unknown project (negative, seed 42)
{"candidate": "e47730af69c7ec3b31cc9ece6bac94f3f7524967", "cases_by_kind": {"boundary": 1, "happy": 1, "negative": 1}, "elapsed_ms": 234, "failed": 0, "passed": 3, "seed": 42}
```

### 4. Replay alternate

```text
exit code: 0
--- stdout ---
[pass] spoke-discovery / missing project (boundary, seed 17)
[pass] spoke-discovery / unknown project (negative, seed 17)
[pass] spoke-discovery / registered projects (happy, seed 17)
{"candidate": "e47730af69c7ec3b31cc9ece6bac94f3f7524967", "cases_by_kind": {"boundary": 1, "happy": 1, "negative": 1}, "elapsed_ms": 233, "failed": 0, "passed": 3, "seed": 17}
```

### 5. Replay mismatch

```text
exit code: 1
--- stdout ---
[pass] spoke-discovery / missing project (boundary, seed 42)
[FAIL] spoke-discovery / registered projects (happy, seed 42)
[pass] spoke-discovery / unknown project (negative, seed 42)
{"candidate": "e47730af69c7ec3b31cc9ece6bac94f3f7524967", "cases_by_kind": {"boundary": 1, "happy": 1, "negative": 1}, "elapsed_ms": 235, "failed": 1, "passed": 2, "seed": 42}
```

### 6. Replay invalid

```text
exit code: 2
--- stdout ---

--- stderr ---
cannot replay: spoke-discovery/registered projects needs an exit code from 0 to 255
```

### 7. Render unknown candidate fixture

<details><summary>92 lines</summary>

````text
exit code: 0
--- stdout ---
# Identity: Test Report

## Story/Issue
Fixture

## Branch
`main` at candidate `unknown`

## Pass / Fail

> [!WARNING]
> 3 of 3 cases passed on candidate `unknown`.

| # | Test case | Result | Why |
|---|---|---|---|
| 1 | identity fixture [AC-2] | ✅ PASS | Expected exit code 2 and output containing 'locate requires --spoke' |
| 2 | identity fixture [AC-2] | ✅ PASS | Expected exit code 0 and output containing 'christopherbell-dev' |
| 3 | identity fixture [AC-2] | ✅ PASS | Expected exit code 2 and output containing 'Unknown spoke' |

## Test Cases
1. **identity fixture** [AC-2]: command `fixture`
2. **identity fixture** [AC-2]: command `fixture`
3. **identity fixture** [AC-2]: command `fixture`

## App / Environment

| Setting | Value |
|---|---|
| Environment | Local machine |

## Local Run Details
- **Local command:** `fixture` in `<Builder>`
- **Local command:** `fixture` in `<Builder>`
- **Local command:** `fixture` in `<Builder>`
- **Candidate identity:** `unknown`
- **Cleanup:** Read-only fixture

## Data Sent

### 1. identity fixture

```text
fixture
```

### 2. identity fixture

```text
fixture
```

### 3. identity fixture

```text
fixture
```

## Response Received

### 1. identity fixture

```text
fixture output
```

### 2. identity fixture

```text
fixture output
```

### 3. identity fixture

```text
fixture output
```

## Evidence
- Case 1 started 2026-12-19T21:34:51-06:00, took 78 ms, candidate `unverified`
- Case 2 started 2026-12-19T21:34:51-06:00, took 93 ms, candidate `unverified`
- Case 3 started 2026-12-19T21:34:51-06:00, took 78 ms, candidate `unverified`

## Bugs / Follow-ups
Candidate identity is missing, invalid or mixed. Rerun each case on one committed checkout.

## Document Status
draft

## Project
builder
````

</details>

### 8. Render mixed candidate fixture

<details><summary>92 lines</summary>

````text
exit code: 0
--- stdout ---
# Identity: Test Report

## Story/Issue
Fixture

## Branch
`main` at candidate `mixed`

## Pass / Fail

> [!WARNING]
> 3 of 3 cases passed on candidate `mixed`.

| # | Test case | Result | Why |
|---|---|---|---|
| 1 | identity fixture [AC-2] | ✅ PASS | Expected exit code 2 and output containing 'locate requires --spoke' |
| 2 | identity fixture [AC-2] | ✅ PASS | Expected exit code 0 and output containing 'christopherbell-dev' |
| 3 | identity fixture [AC-2] | ✅ PASS | Expected exit code 2 and output containing 'Unknown spoke' |

## Test Cases
1. **identity fixture** [AC-2]: command `fixture`
2. **identity fixture** [AC-2]: command `fixture`
3. **identity fixture** [AC-2]: command `fixture`

## App / Environment

| Setting | Value |
|---|---|
| Environment | Local machine |

## Local Run Details
- **Local command:** `fixture` in `<Builder>`
- **Local command:** `fixture` in `<Builder>`
- **Local command:** `fixture` in `<Builder>`
- **Candidate identity:** `mixed`
- **Cleanup:** Read-only fixture

## Data Sent

### 1. identity fixture

```text
fixture
```

### 2. identity fixture

```text
fixture
```

### 3. identity fixture

```text
fixture
```

## Response Received

### 1. identity fixture

```text
fixture output
```

### 2. identity fixture

```text
fixture output
```

### 3. identity fixture

```text
fixture output
```

## Evidence
- Case 1 started 2026-12-19T21:34:51-06:00, took 78 ms, candidate `abc1234`
- Case 2 started 2026-12-19T21:34:51-06:00, took 93 ms, candidate `e47730af69c7ec3b31cc9ece6bac94f3f7524967`
- Case 3 started 2026-12-19T21:34:51-06:00, took 78 ms, candidate `e47730af69c7ec3b31cc9ece6bac94f3f7524967`

## Bugs / Follow-ups
Candidate identity is missing, invalid or mixed. Rerun each case on one committed checkout.

## Document Status
draft

## Project
builder
````

</details>

### 9. Render same candidate fixture

<details><summary>92 lines</summary>

````text
exit code: 0
--- stdout ---
# Identity: Test Report

## Story/Issue
Fixture

## Branch
`main` at candidate `e47730a`

## Pass / Fail

> [!TIP]
> 3 of 3 cases passed on candidate `e47730a`.

| # | Test case | Result | Why |
|---|---|---|---|
| 1 | identity fixture [AC-2] | ✅ PASS | Expected exit code 2 and output containing 'locate requires --spoke' |
| 2 | identity fixture [AC-2] | ✅ PASS | Expected exit code 0 and output containing 'christopherbell-dev' |
| 3 | identity fixture [AC-2] | ✅ PASS | Expected exit code 2 and output containing 'Unknown spoke' |

## Test Cases
1. **identity fixture** [AC-2]: command `fixture`
2. **identity fixture** [AC-2]: command `fixture`
3. **identity fixture** [AC-2]: command `fixture`

## App / Environment

| Setting | Value |
|---|---|
| Environment | Local machine |

## Local Run Details
- **Local command:** `fixture` in `<Builder>`
- **Local command:** `fixture` in `<Builder>`
- **Local command:** `fixture` in `<Builder>`
- **Candidate identity:** `e47730a`
- **Cleanup:** Read-only fixture

## Data Sent

### 1. identity fixture

```text
fixture
```

### 2. identity fixture

```text
fixture
```

### 3. identity fixture

```text
fixture
```

## Response Received

### 1. identity fixture

```text
fixture output
```

### 2. identity fixture

```text
fixture output
```

### 3. identity fixture

```text
fixture output
```

## Evidence
- Case 1 started 2026-12-19T21:34:51-06:00, took 78 ms, candidate `e47730af69c7ec3b31cc9ece6bac94f3f7524967`
- Case 2 started 2026-12-19T21:34:51-06:00, took 93 ms, candidate `e47730af69c7ec3b31cc9ece6bac94f3f7524967`
- Case 3 started 2026-12-19T21:34:51-06:00, took 78 ms, candidate `e47730af69c7ec3b31cc9ece6bac94f3f7524967`

## Bugs / Follow-ups
None

## Document Status
complete

## Project
builder
````

</details>

## Evidence

- [Plan](https://github.com/azurras/builder/blob/d94c692ad8c68211b3045f41f588871dffb43620/docs/implementation-plans/2026-12-19-21-28-builder-enforce-replayable-verification-in-the-dev-loop.md). The CLI reads the committed Builder map and invokes the local spoke manager. The list returned christopherbell-dev and x-spam-sieve. An absent slug and a missing argument both returned 2 with different diagnostics.
- For case 5 the scratch map replaced the expected christopherbell-dev fragment with absent-control. The list still returned exit 0. Only its output assertion failed. Case 6 used true for the first expected exit. No evidence file appeared for the rejected map.
- For cases 7 through 9 the input was a copy of the first run with neutral fixture text. The first revision was null, abc1234 or the unchanged candidate respectively. The other two retained the candidate. I inspected Document Status in each output. The first two were draft and the last was complete. Exit 0 indicates successful rendering.
- Seed 42 repeated the boundary, happy and negative order in 249 and 234 ms of driver time. Seed 17 ran boundary, negative and happy in 233 ms. I inspected stdout, stderr and the JSONL assertions. Git status remained clean. No browser or persistent service applies to these CLI changes.
- Case 1 started 2026-12-19T21:34:51-06:00, took 109 ms, candidate `e47730af69c7ec3b31cc9ece6bac94f3f7524967`
- Case 2 started 2026-12-19T21:34:51-06:00, took 640 ms, candidate `e47730af69c7ec3b31cc9ece6bac94f3f7524967`
- Case 3 started 2026-12-19T21:34:52-06:00, took 578 ms, candidate `e47730af69c7ec3b31cc9ece6bac94f3f7524967`
- Case 4 started 2026-12-19T21:34:52-06:00, took 577 ms, candidate `e47730af69c7ec3b31cc9ece6bac94f3f7524967`
- Case 5 started 2026-12-19T21:34:53-06:00, took 578 ms, candidate `e47730af69c7ec3b31cc9ece6bac94f3f7524967`
- Case 6 started 2026-12-19T21:34:54-06:00, took 109 ms, candidate `e47730af69c7ec3b31cc9ece6bac94f3f7524967`
- Case 7 started 2026-12-19T21:34:58-06:00, took 110 ms, candidate `e47730af69c7ec3b31cc9ece6bac94f3f7524967`
- Case 8 started 2026-12-19T21:34:58-06:00, took 94 ms, candidate `e47730af69c7ec3b31cc9ece6bac94f3f7524967`
- Case 9 started 2026-12-19T21:34:58-06:00, took 94 ms, candidate `e47730af69c7ec3b31cc9ece6bac94f3f7524967`

## Bugs / Follow-ups
- AC-1 and AC-5 use native checks and delivery readback. Both tracks share the prevention steps. Review includes the counterexample and a valid control. All 208 tests across 17 files passed, including the live map regression and 584 bounded identity traces. The hub check passed. See the plan for publication evidence.
- The driver author must verify the identity of any running service. A Git revision identifies the checkout only.

## Document Status
complete

## Project
builder
