# Combine Back Office and Command Center

## Status of Change

blocked

## Overview

> [!IMPORTANT]
> Administrators can use site administration and live host controls in one workspace with the current site styling.

## Problem

The shared tools menu has separate links for Back Office and Command Center. Each route renders its own page. Back Office links to Command Center, which has a separate page background and heading.

## Goals

- Give administrators one page with direct access to each group of tools (AC-1).
- Apply the current site styling to the combined page (AC-2).
- Preserve administrative features, access controls and old links (AC-1, AC-3).
- Verify and publish the change (AC-4).

## Non Goals

- Changes to operations, APIs or storage are outside the interface request.
- New production data and host actions are outside the verification scope.

## Requirements

- AC-1. The admin tools menu has one workspace entry. That page contains Back Office and Command Center. The old Command Center URL opens its section.
- AC-2. The page uses the current shared site shell and CSS. At phone and desktop widths, users can navigate to and use each section.
- AC-3. Reports, users, activity, operation forms, optional disk tools, telemetry, logs and protected recovery retain their controls and access rules.
- AC-4. An independent reviewer checks the implementation. Builder contains the committed candidate runtime report. Required CI passes and production serves the merged commit.

## Design

Use the existing Back Office route for the workspace. Add a Command Center section inside its main content. Use section links in the shared page header. Redirect the old route to the section. Use the shared site background and existing site classes. Keep dedicated styles for charts, log controls and the recovery dialog.

Retain each module's exact role check and API calls. Keep the outer workspace hidden until Back Office verifies the role. Keep the Command Center section hidden until its own check succeeds. Back Office emits a readiness event after its initial dashboard refresh. Command Center checks the bookmark on that event and after revealing its section. Scroll only when both are ready and the fragment still points to Command Center. Keep the dialog outside the content layout. Back Office owns page-level denial. A Command Center denial hides its controls and shows a section status.

## Decisions

- Use Back Office as the workspace name and route. This preserves its existing bookmarks and keeps Command Center as a named section.
- Use section links on one page. This makes both groups accessible without replacing their controllers or adding state to the UI.
- Reuse the site styling in main.css. The repository identifies simple.css as legacy and main.css as the current stylesheet.

## Open Questions

None.

## Verification

- AC-1. Check the redirect and workspace shell with the existing view tests. Check the single admin menu item with the navigation tests. Open the old URL in a local admin browser session. Delay the disk-feature response and check that the browser still reaches the section.
- AC-2. Inspect the signed-in page at desktop and phone widths. Check section links, focus, the page width and the log layout.
- AC-3. Run the website Java and JavaScript tests. Check syntax for changed modules. Use a local test administrator to check queues, forms, activity, optional tools, telemetry and log controls. Check the recovery prompt through safe cancellation. Check signed-out and non-admin access. Return a console-only HTTP 403 in the admin browser. Check that Back Office remains usable and Command Center hides its controls.
- AC-4. Record observations with the candidate SHA. Publish the report before the PR. Wait for required checks and merge through the Builder deployment queue. Read the resulting SHA from production.

## Implementation Notes

### 2026-11-29 - Independent plan review

- **Change:** Reviewer review returned ready with zero blockers for draft 2cc8fb63a348a0b6612691af9488e3685d3cc782.
- **Reason:** The plan handles both readiness orders.
- **Impact:** Check a delayed disk-feature response and retain dashboard readiness state.

### 2026-11-29 - Isolate Command Center denial

- **Change:** The independent reviewer approved the revised plan at 4105f92a7301d44152d34e1d914438294791e3d1 with zero blockers.
- **Reason:** The initial implementation review found that a console-only denial redirected the entire workspace.
- **Impact:** Back Office owns page denial. Test a console-only HTTP 403 and check that Back Office remains usable.

### 2026-11-30 - Review the combined workspace and check initial runtime

- **Change:** Independent reviewer review returned ready with zero blockers on tree c078a1a84d72a4c114bf718e130057e7763503d4. Commit aefb816 contains that tree.
- **Reason:** The console-only denial correction preserved page access for administrators and retained the role checks.
- **Impact:** The committed application passed the native checks. The desktop browser passed. The 390px phone browser measured a 498px page.

### 2026-11-30 - Correct mobile workspace overflow

- **Change:** Made the date-filter tracks shrink and long build identifiers wrap. Independent reviewer review returned ready with zero blockers on tree ff053e243652c1f8adff6dc25cbe83d18fbc6783 at candidate f8efec5.
- **Reason:** Date inputs and the build identifier extended past the 390px viewport.
- **Impact:** Repeat the desktop and phone browser checks on the new commit. Check all Back Office tabs for horizontal overflow.

### 2026-11-30 - Record the protected deployment failure

- **Change:** PR #1643 merged as 8c810a8384c405d6caf70afcea55a31b66c51ca4. The main build and CodeQL passed. Production still serves 8273c35 and readiness returns UP.
- **Reason:** The production auto-status reports CHECK_FAILED with PROTECTED_PRECONDITION. The current Windows session cannot read the protected error log and cannot query the task state.
- **Impact:** A production administrator must inspect the poller error and correct the protected precondition. Then read back the merged revision and check the legacy route.

## References

- User request in this chat.
- Spoke base 8273c35eadc63c369d4a5e353ca8236b8d06a034.
- ContentViewController, SecurityConfig, both page templates, the page modules and the CSS README at that revision.

## Tasks Instructions

### Task 1 - Combine the page and navigation

Required skill: write-chris-street-style-code

| Field | Contract |
| --- | --- |
| Dependencies | Published independent plan review. |
| Files | website/src/main/resources/templates/back-office.html and command-center.html, website/src/main/resources/static/css/command-center.css, website/src/main/resources/static/js/command-center.js, back-office.js and components/nav.js, and website/src/main/java/dev/christopherbell/view/content/ContentViewController.java. |
| Symbols | commandCenterRoot, backOfficeContent, gateCommandCenter, gateBackOffice, toolsMenuItems and the Command Center page mapping. |
| Inspection | At base 8273c35e, each template loads shared CSS and a dedicated page module. Command Center adds its own main element and background. The navigation contains both routes. |
| Behavior | Render both groups in one page. Redirect the old URL to the Command Center section. Apply the current site shell to both groups. |
| Invariants | Preserve DOM control IDs, existing API calls, role gates, capability conditions and protected action confirmation. |
| Boundary/API | Keep both incoming page URLs valid. Load each module once. The protected APIs retain their existing contracts. |
| Effects and failures | Keep sensitive data hidden before role verification. Preserve retry behavior and fail-closed Command Center denial. Keep Back Office available after a console-only denial. |
| Tests and evidence | Update ViewControllerTest, nav-messages-link.test.js, a11y-markup.test.js and feature-stylesheets.test.js for the workspace and redirect. |
| Verification | Run the website tests and JavaScript syntax checks for AC-1 and AC-3. Inspect the layout for AC-2. |

### Task 2 - Verify and deliver the workspace

| Field | Contract |
| --- | --- |
| Dependencies | Task 1 diff and native test results. |
| Files | Spoke frontend JS, CSS, view and configuration READMEs, Builder plan and test report. |
| Symbols | Workspace routes, verification record and delivery readback. |
| Inspection | The spoke uses Start-Candidate.ps1 and Stop-Candidate.ps1 for isolated verification. The Builder registry declares automatic deployment. |
| Behavior | Record local browser results for the committed candidate. Merge the verified PR and read the production revision. |
| Invariants | Use isolated test MongoDB. Keep host actions out of runtime verification and preserve production data. |
| Boundary/API | Use local browser routes, required CI and the registered readback endpoint. |
| Effects and failures | Stop the local candidate after testing. Repair failures and repeat affected checks before publication. |
| Tests and evidence | Link review results, native checks, browser observations, PR and deployed revision. |
| Verification | Apply all checks in Verification for AC-1 through AC-4. |

## Branch

Use codex/unified-admin-workspace-20261129 in an isolated spoke worktree from 8273c35eadc63c369d4a5e353ca8236b8d06a034.

## Assumptions

The shared main.css is the current site styling. Its owning README confirms that selection.

## Expected Changes

- Workspace template, Command Center presentation and section links.
- Legacy page redirect and one admin navigation item.
- View and navigation regression tests. Frontend ownership documentation.
- Builder runtime and delivery evidence.

## Rollback or Recovery

Revert through the normal spoke PR process if a regression requires rollback. Check both original routes and deployment readback. This change uses no data migration.

## Risks

- A hidden section can prevent the browser from reaching an old bookmark. Check the old URL in a signed-in browser.
- Shared CSS can affect layout or dialog readability. Check desktop and phone widths.
- Moving markup can break selectors. Check both sets of browser controls and retain stable IDs.

## Outcome

> [!WARNING]
> The verified change merged. Production still serves the prior release because its deployment check fails before release validation.

- AC-1. The desktop and phone checks passed. The admin tools menu has one entry. The old route opens the Command Center section in either loading order.
- AC-2. The shared site shell displays both sections. All four administration tabs and Command Center fit the 390px viewport. The desktop check used 1440px.
- AC-3. The browser checks passed for queues, operation controls, disk tools, telemetry, log controls and recovery challenge cancellation. A console-only HTTP 403 leaves Back Office available. The signed-out case and the USER role fixture reach /404.
- AC-4. The independent review found zero blockers. The [candidate report](../test-reports/2026-11-30-09-01-christopherbell-dev-combined-back-office-and-command-center.md) names f8efec5. [PR #1643](https://github.com/azurras/christopherbell.dev/pull/1643) merged as 8c810a8 after required checks passed. The [main build](https://github.com/azurras/christopherbell.dev/actions/runs/46447467328) passed. Production readback remains pending.

## Project

christopherbell-dev

## Plan Format

task-contract-v3
