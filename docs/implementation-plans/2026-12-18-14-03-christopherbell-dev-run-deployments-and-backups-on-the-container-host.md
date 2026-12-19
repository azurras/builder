# Run deployments and backups on the container host

## Status of Change

complete

## Overview

> [!IMPORTANT]
> Deploy the verified main image and verify an encrypted checkpoint without Windows sign-in. Keep the shared commands usable on Debian and adaptable to macOS.

## Problem

The Windows task runs only in an interactive session. Deploy.ps1 buffers the backup, rejects archives above 256 MiB and requires Windows DPAPI. The restore rehearsal uses a fixed RAM disk. The live Linux stack already runs without Windows ingress.

## Goals

Move release selection to the guest (AC-1). Remove the backup size ceiling and Windows key dependency (AC-2). Preserve admission, manual control and rollback (AC-3). Verify automatic delivery and document host portability (AC-4).

## Non Goals

Do not move production to another machine, convert historical DPAPI archives, turn on optional features, change hosted build platforms or delete prior recovery points. Do not add a separate periodic outage for backups. Preserve the current pre-release cadence.

## Requirements

| ID | Done when |
|---|---|
| AC-1 | The host selects the current main SHA and digest only from its latest successful trusted CI run. No GitHub token, Windows CLI or artifact download is required. |
| AC-2 | Restic encrypts a coordinated release checkpoint on Linux. Readback and an isolated database restore pass. A file larger than 256 MiB round trips without whole-file buffering. Failed verification prevents admission. |
| AC-3 | One writer lock, durable holds, stale main rejection, explicit compatibility confirmation for rollback, local checks and both public identities remain. The desktop shortcut may trigger the host command but has no required role. |
| AC-4 | A systemd timer runs every five minutes without a login. Verify the live merge and a second scheduled check. Disable the Windows task. Explain recovery and Debian and macOS requirements. |

## Design

Use curl and jq to read public GitHub metadata. Encode the registry digest and attempt in the artifact name so the release command can select it without downloading a private archive. Check the workflow path, repository, event, branch, run result, SHA and image identity. Skip unchanged builds. Recheck main before admission. Use a system service with a timer and a common Bash command for release, backup and compatible rollback.

Use the distribution Restic package, a protected local repository outside the site and a separate root-only password file. Keep the password out of the snapshots and logs. Retain the existing MongoDB dump and inventory comparison on a fresh disposable Docker volume. Include settings, site files, tunnel settings, release metadata, owner and Compose definitions. Require successful backup and encrypted data verification before admission. Use disk checks and available storage instead of a fixed payload limit. Document independent key custody and off-host recovery. Retain existing checkpoints.

## Decisions

Keep the current five-minute interval. Use a thin optional SSH shortcut. Avoid a custom daemon and hosted runner credentials. Separate the Linux timer from the shared commands. Use configurable paths and portable shell utilities or identify the required packages. The current guest has one disk with about 15 GiB free. This is a local recovery point. A second failure domain needs a separate destination.

## Open Questions

None. A future macOS cutover requires separate runtime qualification.

## Verification

- AC-1. Exercise fixture responses for failed, stale, wrong and ambiguous releases. Verify public metadata against the real workflow after merge.
- AC-2. Run a Restic backup and restore of more than 256 MiB of random data. Compare bytes and reject a damaged test repository. Run the isolated Compose recovery test on the local guest.
- AC-3. Exercise admission, pending, overlap, rollback and verification failures. Use ops/local/Invoke-Gradle.ps1 and ops/local/Start-Candidate.ps1 with the isolated test profile. Confirm database test, readiness and homepage. Publish the report before PR creation.
- AC-4. Check Bash syntax and systemd-analyze verify. Confirm timer enablement, encrypted production snapshot, both public SHA values and a scheduled no-op without the Windows task. Verify the shortcut separately.

## Implementation Notes

### 2026-12-18 - Review the host deployment plan

- **Change:** Corrected the draft input and validated the new plan. Independent review returned ready with zero blockers at e9e3033.
- **Reason:** The first save used the previous change's scratch input.
- **Impact:** Only the reviewed host plan enters publication.

### 2026-12-19 - Verify the host commands

- **Change:** Replaced the Windows protocol with public CI metadata, an optional SSH trigger and a Linux service and timer. Restic stores the coordinated files directly. An anonymous volume replaces the restore RAM disk.
- **Reason:** The user confirmed that a future host may be Debian or macOS. Separate the host scheduler from the commands. Avoid any sign-in or key dependency on Windows.
- **Impact:** Independent review cleared tree 15a53348 with zero blockers. The guest restored a 300 MiB random file byte for byte. Restic rejected an altered data pack. Full repository checks take longer as history grows. Monitor the maintenance interval.

## References

- [Previous deployment](2026-12-18-13-20-christopherbell-dev-deploy-the-linux-website-from-a-verified-image.md)
- [Host scripts](https://github.com/azurras/christopherbell.dev/tree/e9e303303d6ee2b20cb35829406b33149e802729/ops/production/linux)

## Tasks Instructions

### Task 1 - Replace the Windows release protocol with host commands

Required skill: write-chris-street-style-code

1. Publish the digest in public workflow metadata. Verify provenance and reject missing or malformed records.
2. Move selection, readback and checkpoint verification to the shared host script. Update tests, the optional shortcut, timer and runbooks.
3. Verify isolated backups and application behavior. Prepare the repository and password without displaying secrets. Keep the previous installation recoverable.
4. Disable the Windows trigger before replacing the host command. Install reviewed tools. Merge via the queue. Check the live release and automatic no-op. Preserve the previous image and checkpoints.

| Contract | Detail |
|---|---|
| **Dependencies** | None. |
| **Files** | Update .github/workflows/ci.yml, ops/production/linux/{release.sh,backup.sh,test-release.sh,Deploy.ps1,Test-Release.ps1}, README.md, docs/operations/linux-production.md and ops/production/portable/README.md. Add timer, service and helper files beside release.sh as needed. |
| **Symbols** | publish, linux-release, check_site, Save-Checkpoint, control/owner, control/pending, release.lock and the release timer. |
| **Inspection** | At e9e3033 the Windows controller reads a private artifact, uses DPAPI and sends two acknowledgements. Linux controls the writer and database restore. |
| **Behavior** | A timer or explicit command selects a verified release. Backup verification must complete before the owner changes. |
| **Invariants** | Keep the genuine migration ledger, live bind paths, pinned MongoDB, independent restore target, public checks and previous compatible image. |
| **Boundary/API** | GitHub exposes an immutable digest in scoped run metadata. The host owns Docker, the encrypted checkpoint and release decisions. Windows may invoke only the same command. |
| **Effects and failures** | Serialize all writers. Fail closed on unknown owner, incomplete backup or ambiguous activation. Restore the verified previous writer on safe pre-admission failures. No automatic database rollback. |
| **Tests and evidence** | Existing Windows-only acknowledgements and fixed size checks explain the failure. Record a large restore, invalid metadata tests, service readback and public revision. |
| **Verification** | Run bash -n, isolated test-release.sh, Restic recovery checks, systemd-analyze verify and the loopback candidate for AC-1 through AC-4. |

## Branch

codex/host-releases-20261218 from christopherbell-dev main e9e303303d6ee2b20cb35829406b33149e802729.

## Assumptions

The current target is Linux amd64 with systemd, Docker Compose, jq and curl. GitHub exposes public artifact metadata. Restic supports the host and encrypted local storage.

## Expected Changes

Replace the PowerShell checkpoint protocol with Restic, Linux scheduling, a small public metadata contract, platform guidance and regression tests.

## Rollback or Recovery

Stop the timer first. Check the installed image and ownership before resuming. Restore the prior tools as a matched set if needed. Preserve new snapshots and the separate password. Never restore over live data automatically. Require verified compatibility for image rollback. Confirm both public builds after recovery.

## Risks

Registry lag and rate limits can block updates. Fail before downtime and retry on the next timer. Disk exhaustion must block replacement. A lost guest can destroy both local data and backups. Document copying the repository and protecting a separate recovery key. Do not expose credentials in CI, logs or Git.

## Outcome

> [!TIP]
> Linux deployed 82d9f7f with the Windows task disabled. The verified public build uses the digest recorded by CI.

- AC-1 ✅ Met. [PR 1657](https://github.com/azurras/christopherbell.dev/pull/1657) merged 0841109 as 82d9f7f3a7684a7994d6e42a8899bc8e3f1f30f0 after seven applicable checks passed. The checks at 16:11 and 16:16 Central blocked the release while [main CI](https://github.com/azurras/christopherbell.dev/actions/runs/50546178463) was incomplete. The timer later read public metadata without a token. The running image matched sha256:09b73368c727c494773787c63468a472b8da4ec5eacb8cee9b432f0e4a2adad1.
- AC-2 ✅ Met. Restic restored and verified all 16 files from snapshot 4a29007c in a private temporary directory. The scheduled release made 54daf4aa. Full data verification passed for both. The synthetic 300 MiB recovery and damaged pack tests passed. See the [report](../test-reports/2026-12-19-16-04-christopherbell-dev-run-releases-on-the-container-host.md).
- AC-3 ✅ Met. The isolated test exercised ownership, failed admission, explicit rollback checks, locking and invalid release metadata. Both public names reported the expected build, readiness UP and homepage HTTP 200. The optional shortcut verified the guest command. No production rollback was necessary.
- AC-4 ✅ Met. The enabled system timer started the service at 16:21:21 Central on December 19. The service finished at 16:21:52. The installed commands are independent of Windows. The runbook covers Debian and macOS prerequisites. The installed Windows scheduled task remains disabled.
- At 16:27:01 Central the timer ran again. It verified both names in two seconds. The healthy website retained its 22:21:40 UTC start time and the repository still held two snapshots.
- Limits. The single guest disk holds the encrypted repository and the separate password file. Keep independent protected copies off that disk. Retention is manual. Full data checking during the maintenance interval scales with repository history. Pending main CI appears as a failed service invocation until the timer retries. The target tested was Linux amd64. No macOS or Debian host migration took place.

## Project

christopherbell-dev

## Plan Format

task-contract-v3
