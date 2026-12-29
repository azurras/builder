# Spec: Fix Tools feature workflow modal check and stylesheet test count

- **Status:** `complete`
- **Project:** `christopherbell-dev`
- **Approval:** `28ac2cfa-c749-43ae-8ba0-18d5d861df6e` (`c1c9ff858930d70356b7b5995322d9897be5b648a63a19c8579fa41d26a4e925`)
- **Revision:** `9a816e36185cf87c7cc92848e75efb2016581365`
- **Last Updated:** `2026-12-29`
- **Source Repo:** `https://github.com/azurras/christopherbell.dev.git`
- **Implementation Plan:** Local working checklist (`.scratch/fix-tools-driver/plan.md`)
- **Proof Mode:** `runtime`

## Problem / Motivation
Two post-delivery test and driver mismatches remain on `christopherbell.dev` `origin/main` commit `fc9bc4c900a6f855eebc9899433ef3ecfefe393a`.

- PR #1713 (`87452899`) moved `#canesZipInput` inside the hidden `#canesZipModal` dialog on `/canes-box-tracker/`. `ops/local/features/workflows.py` line 30 still expects `#canesZipInput` to be visible immediately on page load, so the `Tools` feature map fails.
- PR #1708 (`808a0c8e`) retired `templates/void/explore.html` and removed it from `extendedTemplates` in `website/src/test/js/feature-stylesheets.test.js`. Line 133 still labels the test as `all 17 extended templates`, though the array has 16 entries.

## Goals
- Update the `tools` browser workflow to open and close the Check ZIP modal cleanly before asserting `#canesZipInput` visibility (`R-1`).
- Correct the stale stylesheet test label from 17 to 16 extended templates (`R-2`).
- Verify the committed candidate locally through Gradle tests, Python workflow tests, and the full 9-group feature map (`R-3`).

## Non-Goals
- Do not modify application templates, JavaScript modules, CSS, Java code, `prod-tools`, `DomainCollectionManifest.java`, or `V001..V015`.
- Do not change the primary spoke checkout `C:\Users\Christopher\Developer\christopherbell.dev`.
- Do not add or change feature map cases beyond the `tools` modal interaction in `ops/local/features/workflows.py`.
- Do not merge the PR or remove the worker worktree.

## Requirements
| ID | Requirement |
|---|---|
| R-1 | Update `tools(session, page)` in `ops/local/features/workflows.py` to test the modal flow. Verify `#canesZipModal` starts hidden, click `#canesBoxOpenZipBtn`, and assert `#canesZipInput` is visible. Press `Escape` and verify `#canesZipModal` is hidden again. Keep the 404 checks and `canes-box-tracker` screenshot. |
| R-2 | In `website/src/test/js/feature-stylesheets.test.js`, rename the test description from `all 17 extended templates` to `all 16 extended templates` to match the 16 entries in `extendedTemplates`. |
| R-3 | Run targeted JavaScript tests, Python feature tests, and Gradle `bootJar` on the committed candidate. Pass all 9 feature maps (12 cases) against an isolated MongoDB `test` instance. Clean teardown leaves 0 listeners. |

## Acceptance Criteria
| ID | Requirement | Acceptance Criterion |
|---|---|---|
| AC-1 | R-1 | `tools(session, page)` checks `#canesZipModal` starts hidden and opens it via `#canesBoxOpenZipBtn`. It asserts `#canesZipInput` is visible, presses `Escape`, and checks `#canesZipModal` is hidden. It verifies removed routes return 404 and saves `canes-box-tracker`. |
| AC-2 | R-2 | `website/src/test/js/feature-stylesheets.test.js` reports `all 16 extended templates load quiet.css after main.css with quiet-page and survive stays isolated` and passes under `:website:jsTest`, with 16 entries in `extendedTemplates`. |
| AC-3 | R-3 | On the committed candidate SHA, `:website:jsTest :website:bootBuildInfo :website:bootJar` and `ops/local/features` unit tests pass. `verify_features.py --seed 42` passes 9/9 feature maps (12/12 cases). The `canes-box-tracker` screenshot shows no UI regression. `Stop-Candidate.ps1` reports 0 leftover listeners. |

## Verification
Run targeted unit tests, Gradle build, and the isolated local feature map suite on the committed candidate SHA.

| Criterion | Strategy | Status | Observed Evidence |
|---|---|---|---|
| AC-1 | Inspect the diff of `ops/local/features/workflows.py`, run `ops/local/features/test_features.py` with the shared `.venv`, and execute `Tools` through `verify_features.py --seed 42` against the isolated candidate. | PASS | Diff adds modal hidden/open/visible/Escape/hidden assertions around line 30. Python unit tests passed (6/6 in 0.053s). `Tools` passed on candidate `9a816e36185cf87c7cc92848e75efb2016581365` (1329 ms). |
| AC-2 | Inspect `website/src/test/js/feature-stylesheets.test.js` to confirm the array length is 16 and the label says 16, then run `node --test` and `.\ops\local\Invoke-Gradle.ps1 :website:jsTest :website:bootBuildInfo :website:bootJar`. | PASS | Array has 16 entries and title says 16. `node --test` passed (6/6 in 83 ms). Gradle `:website:jsTest :website:bootBuildInfo :website:bootJar` exited 0 (17483 ms). |
| AC-3 | Run `Start-Candidate.ps1 -WithTestAdministrator`, run `verify_features.py --seed 42` for all 9 groups (12 cases), inspect the `canes-box-tracker` screenshot with `read_file`, check candidate logs for unexpected errors, and run `Stop-Candidate.ps1` confirming 0 listeners. | PASS | `verify_features.py --seed 42` passed 9/9 groups and 12/12 cases (36118 ms). Screenshot shows clean dark UI with modal closed and no regression. `Stop-Candidate.ps1` reported 0 listeners on ports 63038 and 63037. |

## Architecture

### Current Architecture
- `ops/local/features/workflows.py` drives `/canes-box-tracker/` in Playwright and expects `#canesZipInput` immediately on load.
- `website/src/main/resources/templates/canes-box-tracker.html` places `#canesZipInput` inside `#canesZipModal`, which starts with `hidden`.
- `website/src/main/resources/static/js/canes-box-tracker.js` opens `#canesZipModal` on `#canesBoxOpenZipBtn` click and closes it on `Escape`.
- `website/src/test/js/feature-stylesheets.test.js` checks 16 templates under a stale `all 17 extended templates` test title.

```mermaid
flowchart TD
    ToolsWorkflow["workflows.py: tools()"] --> ExpectZip["Assert #canesZipInput visible"]
    ExpectZip --> HiddenModal["#canesZipModal is hidden (FAIL)"]
    StylesTest["feature-stylesheets.test.js"] --> StaleLabel["Title says 17; array has 16"]
```

### New Architecture
- `tools(session, page)` checks that `#canesZipModal` starts hidden, clicks `#canesBoxOpenZipBtn`, asserts `#canesZipInput` is visible, presses `Escape`, and asserts `#canesZipModal` is hidden.
- `feature-stylesheets.test.js` labels the test `all 16 extended templates`, matching the array length.
- No production templates, scripts, stylesheets, or Java code change.

```mermaid
flowchart TD
    ToolsWorkflow["workflows.py: tools()"] --> CheckHidden["Assert #canesZipModal hidden"]
    CheckHidden --> ClickOpen["Click #canesBoxOpenZipBtn"]
    ClickOpen --> CheckInput["Assert #canesZipInput visible"]
    CheckInput --> PressEsc["Press Escape"]
    PressEsc --> CheckClosed["Assert #canesZipModal hidden"]
    CheckClosed --> Capture["Check 404s and capture screenshot"]
    StylesTest["feature-stylesheets.test.js"] --> AccurateLabel["Title says 16; array has 16"]
```

#### Impact
- Scope is strictly test and browser-driver maintenance in two files.
- Runtime production behavior does not change.
- Local feature map checks now catch modal open and close regressions on `/canes-box-tracker/`.

## Assumptions
- The shared Python virtual environment at `C:\Users\Christopher\Developer\christopherbell.dev-worktrees\.venv` has `playwright` and `psutil` matching `ops/local/features/requirements.txt`.
- `/canes-box-tracker/` itself has no UI regression on `origin/main` `fc9bc4c900a6f855eebc9899433ef3ecfefe393a`.
- `Start-Candidate.ps1` and `Stop-Candidate.ps1` isolate MongoDB to loopback database `test` and clean up all owned processes and temp roots.

## Risks
- If `#canesBoxOpenZipBtn` or `Escape` fails to open or close `#canesZipModal`, `Tools` fails and exposes a real UI regression; stop and report instead of weakening assertions.
- If any other feature map besides `Tools` fails under `verify_features.py --seed 42`, stop and report the failure instead of editing unowned code.
- If the test forgets to verify initial hidden state, an inline regression would pass silently; asserting `to_be_hidden()` before click prevents that gap.

## Definition of Done
- [x] All acceptance criteria pass verification on the committed candidate.
- [x] Independent combined review returns `ready` with zero blockers.
- [x] Verification report is saved and validated under `.git/builder-evidence/`.
- [x] Preflight passes with `preflight_spoke_pr.py --fetch`.
- [x] Branch `work/fix-tools-driver` is pushed and PR is opened against `main`.

## Open Questions
- None.

## Implementation Notes
- Initial authority: scaffolded on `2026-12-29` for project `christopherbell-dev`.
- Base revision: `origin/main` `fc9bc4c900a6f855eebc9899433ef3ecfefe393a`.
- Owned files: `ops/local/features/workflows.py` and `website/src/test/js/feature-stylesheets.test.js`.
- Step 2 spec review: `28ac2cfa-c749-43ae-8ba0-18d5d861df6e` (`ready`, 0 blockers).
- Step 5 combined review: `467ba3ae-c0da-4c24-9d4b-d35252402e1f` (`ready`, 0 blockers).
- Pull request: `https://github.com/azurras/christopherbell.dev/pull/1716` (head `9a816e36185cf87c7cc92848e75efb2016581365`).
- Outcome: PR #1716 (`https://github.com/azurras/christopherbell.dev/pull/1716`) passed CI and merged verified head `9a816e36185cf87c7cc92848e75efb2016581365` as `13e35c69cb9ecf74195745d2fe00d4b6cef5e49e`. Production readback confirmed revision `13e35c6`.
