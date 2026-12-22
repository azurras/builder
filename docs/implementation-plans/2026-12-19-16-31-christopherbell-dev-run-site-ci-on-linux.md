# Run site CI on Linux

## Status of Change

complete

## Overview

Run the site build and release gates on Linux. Preserve tests for supported Windows tools separately.

## Problem

At 82d9f7f the Linux image publisher depends on a Windows build. The Dependabot helper uses a batch file. Windows PowerShell 5.1 tests cannot run on Linux.

## Goals

Use Ubuntu for CI Build and dependency metadata. Keep existing checks, reports and release selection.

## Non Goals

Do not migrate the VM, retire Windows support, modify branch protections or change production data.

## Requirements

| ID | Done when |
|---|---|
| AC-1 | CI Build runs the full Gradle build on Ubuntu with Java 25 and Node 24, summarizes tests and retains failure diagnostics. All jobs for the main release run on Linux. |
| AC-2 | The Dependabot helper uses the Unix wrapper on Ubuntu with unchanged review and read-only boundaries. |
| AC-3 | No workflow requires Windows. Keep portable GitHub script tests in Linux CI. Run Windows-only Java and all four existing Pester tasks locally and document local coverage. |
| AC-4 | Both build and image verification still gate publication. Linux deploys the exact successful main revision and both public names are healthy. |

## Design

Keep build and linux-image independent and preserve publish and the digest protocol. Run the portable GitHub script tests with pinned Pester on Ubuntu. Leave the local Windows build intact for supported legacy tools. Keep PowerShell Core for cross-platform scripts. Correct Linux failures at their source.

## Decisions

Use the full dev loop because this changes release checks. Retain Windows compatibility coverage outside the production workflow. Reuse the Gradle tasks and existing scripts.

## Open Questions

None.

## Verification

- AC-1. Compare the baseline and candidate on Debian, run workflow contract tests and inspect successful GitHub build results. Run the committed site locally with Start-Candidate on isolated loopback test MongoDB. Check homepage, readiness, a missing page, logs and teardown.
- AC-2. Verify actor, wrapper, permissions, artifact and no-write assertions. A genuine bot event is outside this PR.
- AC-3. Test runner selection, retries, portable script tests and report retention. Run the full Windows Gradle build locally and inspect the Java and Pester results.
- AC-4. Test workflow dependencies and publication restrictions. Use the deployment queue and check the public revisions and readiness after merge.

## Implementation Notes

### 2026-12-19 - Inspect CI

- **Change:** Inspected the workflows and Gradle task graph. Compared accidental WSL home extraction with the archive and moved only newly created identical paths into temporary storage.
- **Reason:** Shell expansion changed the first test directory. The export needs an explicit release version without Git.
- **Impact:** Repeat native checks in an isolated directory. No production changes.

### 2026-12-19 - Preserve Windows Java coverage

- **Change:** Keep the full Windows Gradle build on relevant PRs.
- **Reason:** Independent review found conditional Java tests that Linux skips.
- **Impact:** Windows compatibility includes native library and shared folder tests. The main release remains Linux only.

### 2026-12-19 - Remove Windows runners

- **Change:** Supersede the proposed compatibility workflow. Run Windows tests locally and keep portable GitHub tests in CI.
- **Reason:** The requester wants to remove unnecessary Windows code. Windows PowerShell 5.1 and native filesystem tests still serve existing features.
- **Impact:** Windows-only checks lose automatic hosted coverage. The Linux build remains required. Document the tradeoff. Independent review of the revised plan returned ready with zero blockers at 82d9f7f.

### 2026-12-19 - Verify Linux builds and local compatibility

- **Change:** Switched both jobs to Ubuntu. The Debian version task needed the real Git directory for HEAD resolution. Supplied it read-only and reran successfully. Independent code review cleared tree 9e0e2ec9. Independent verification review cleared ac80dfdb with zero blockers.
- **Reason:** Preserve portable script tests and the full Linux build. Keep the existing native Windows tests local.
- **Impact:** Both local builds and the isolated metadata command passed. See the [test report](../test-reports/2026-12-19-16-39-christopherbell-dev-run-site-ci-on-linux.md). The WSL test copies were removed. Automatic approval denied cleanup of a temporary Windows fixture containing only synthetic files.

## References

- [Current deployment](https://github.com/azurras/builder/blob/1759e857ff1e0879d7b62338c0e732e441ef6ac5/docs/session-memory/2026-12-19.md)
- [Workflow](https://github.com/azurras/christopherbell.dev/blob/82d9f7f/.github/workflows/ci.yml)

## Tasks Instructions

### Task 1 - Separate the Linux release checks from Windows tool validation

Required skill: write-chris-street-style-code

1. Update workflow tests and confirm that the baseline violates the new assertions.
2. Move build and metadata checks to Linux. Run portable script checks on Ubuntu and Windows-specific checks locally. Fix platform assumptions and update the guide.
3. Verify locally and independently review. Publish the report, open a PR, check all results, merge through the queue and verify production.

| Contract | Detail |
|---|---|
| **Dependencies** | None. |
| **Files** | .github/workflows/{ci,dependency-verification}.yml, README.md and website/src/test/java/dev/christopherbell/configuration/GitHubAutomationConfigurationTest.java. |
| **Symbols** | build, linux-image, publish, regenerate-verification-metadata, automationPester and shared folder Pester tasks. |
| **Inspection** | The wrapper is executable. Gradle attaches Pester only on Windows. The published digest controls host selection. |
| **Behavior** | Linux builds the site for PRs and main. Legacy platform checks run locally. |
| **Invariants** | Keep pinned actions, required check names, all test suites and main-only publishing. |
| **Boundary/API** | Preserve CI Build, the metadata artifact, digest and public health endpoints. |
| **Effects and failures** | Build failures block publishing. Resolve local compatibility failures before publication. No new secrets. |
| **Tests and evidence** | Workflow tests, Gradle build logs, isolated local runtime and GitHub checks. |
| **Verification** | Run ./gradlew build, inspect CI, check both public names for AC-1 through AC-4. |

## Branch

codex/linux-site-ci-20261219 from christopherbell-dev main 82d9f7f3a7684a7994d6e42a8899bc8e3f1f30f0.

## Assumptions

The runner provides PowerShell Core and the pinned actions install the toolchains.

## Expected Changes

Update CI and metadata workflows, revise tests and README. Record additional platform fixes here.

## Rollback or Recovery

Revert the scoped change through a reviewed PR if needed. Keep the existing image running when CI fails.

## Risks

Case-sensitive paths and host-specific tests can fail on Linux. Test the full build and preserve Windows coverage for supported tooling.

## Outcome

- AC-1 met. [PR 1658](https://github.com/azurras/christopherbell.dev/pull/1658) passed seven applicable checks. The merge 05cd803ac74716b07b9593f69ba8d0907a209150 matches the reviewed tree. [Main CI](https://github.com/azurras/christopherbell.dev/actions/runs/50549546089) completed build, linux-image and publish on ubuntu-latest.
- AC-2 met. The isolated metadata regeneration passed with identical checksums. Actor restrictions, read-only permissions and artifact conditions passed contract tests. No real Dependabot event was triggered.
- AC-3 met. The GitHub script step passed on Ubuntu. No Windows runner remains. Windows-only tests run locally for the legacy features.
- AC-4 met. At 22:47 UTC Linux refused the unfinished CI run. At 22:53 UTC it completed the release with snapshot c5ea5dd1 and the exact CI digest sha256:329ccf80fd27f76162a71dcc2d12c71fcabed46b82aaee0ef88259114895a593. Both names resolved to the merged revision with readiness UP and homepage 200 after the apex redirect. The checkout is clean on main. No issue needs external closure.

## Project

christopherbell-dev

## Plan Format

task-contract-v3
