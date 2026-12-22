# Deploy the Linux website from a verified image

## Status of Change

complete

## Overview

> [!IMPORTANT]
> One Windows shortcut releases the tested public image to the Linux guest. Enable scheduled updates only after a recovery rehearsal and a successful controlled release.

## Problem

CI discards its image. The last release needed a manual backup, owner change and restart. Windows forwards traffic through a changing guest address. The portable definition differs from the live installation.

## Goals

Publish one tested build (AC-1), protect writes and recovery (AC-2), reuse one stack (AC-3), and verify one-click and automatic delivery (AC-4).

## Non Goals

Do not change application behavior, activate disabled features, retire historical backups, or move the database to another host. Do not publish untested CPU variants.

## Requirements

| ID | Done when |
|---|---|
| AC-1 | Successful main CI publishes the checked linux/amd64 image to public GHCR. The launcher reads an immutable digest from that run. PRs cannot publish. |
| AC-2 | Before replacement, one operator holds all writers and verifies a coordinated encrypted backup on Windows. Restore tests detect corruption. Interrupted work fails closed. Retain the prior image and support explicit compatible rollback. |
| AC-3 | One Compose definition preserves the live MongoDB and file paths, secrets, feature settings, ownership and health checks. The container tunnel serves both names without Windows forwarding. |
| AC-4 | A shortcut and periodic launcher share the same release path. They check green main, prevent overlap, skip an installed release and verify both public builds. Monitoring detects lag. |

## Design

Extend the existing Linux job. Publish only on trusted main after the build job passes. Record the registry digest as a CI artifact. Use the authenticated GitHub CLI on Windows and pinned SSH to the local guest. Resolve the address from the current forward or verified network information. Keep host credentials outside Git. Use the existing Compose project and bind directories through configurable volume sources. Preserve the binary federation key through a protected conversion. Keep MongoDB private. Use the existing tunnel token with a connector sharing the loopback origin namespace if the remote configuration permits it.

Hold an exclusive lock across backup and activation. Stop writers and prevent reboot admission before capture. Include a logical dump, inventory, persistent files, settings and release controls. Check restoration in an isolated empty MongoDB with no public ports. Verify Windows DPAPI decryption and hashes before activation. Never undo data automatically. Stage image and marker under the hold. Record failure after admission and block automatic retries until inspected.

## Decisions

The requester approved public distribution without secrets. Use one release change because the publisher, digest reader, backup protocol and Compose switch must agree. Use Windows Task Scheduler and Docker restart policies. Avoid a standing CI runner. Keep Windows forwarding available until independent ingress and restart tests pass.

## Open Questions

None. Missing administrative access or tunnel settings block only the affected activation.

## Verification

- AC-1. Inspect workflow permissions and artifact identity. Build the committed image and check its label, non-root UID and release file. Confirm anonymous pull by digest after publication.
- AC-2. Exercise a synthetic backup and restore, corruption, wrong owner, contention, interrupted admission and incompatible rollback refusal. Verify decrypted bytes and restored inventory.
- AC-3. Render both Compose layouts. Exercise the isolated stack with test settings and a fresh test database. Check held startup, readiness, restart, storage and tunnel routing. Compare live mounts and settings before cutover.
- AC-4. Run PowerShell and shell checks and negative release fixtures. Build with ops/local/Invoke-Gradle.ps1 and run ops/local/Start-Candidate.ps1 on loopback with profile test. Record readiness and homepage before the PR. Verify merged SHA on both public names, repeat invocation and scheduled execution.

## Implementation Notes

### 2026-12-18 - Review the release plan

- **Change:** Independent plan review returned ready with zero blockers at acbeaa0e.
- **Reason:** The queue waits for live readback.
- **Impact:** Start the queue in the background and verify independent guest discovery before retiring forwarding.

### 2026-12-18 - Verify rollback and isolated startup

- **Change:** The implementation reviewer found that failed admission prevented compatible rollback. Explicit rollback now checks the pending image, previous record, owner and MongoDB health. Normal retries remain blocked. The reviewer cleared tree f8498fdf with zero blockers.
- **Reason:** An unhealthy candidate cannot answer a readiness probe. A separate rehearsal also exposed the test profile port guard. The final fixture starts the real application with an isolated test database on port 37171.
- **Impact:** Commit e1576ed passed the local Compose and Windows checks. The installed commands remain inactive until the registry release. The live override preserves bind paths. The host launcher limits compressed transfers to 256 MiB.

### 2026-12-18 - Run the recovery test on the hosted runner

- **Change:** Commit b484407 selects MongoDB 8.3.18 for the disposable test on Linux 6.19 and 7.x. The production image stays pinned. Independent review cleared tree 8d59339a with zero blockers.
- **Reason:** The Ubuntu 26.04 job stopped while starting MongoDB 8.3.2. The vendor documents an incompatibility with these kernels. Capture container logs on subsequent fixture failures.
- **Impact:** The local guest passed the isolated test with the patched fixture selected. Repeat application verification and PR preflight before updating the branch.

### 2026-12-18 - Remove the forwarding dependency

- **Change:** Installed the reviewed launcher and desktop shortcut, the five-minute task and guest release tools. Started the container connector with the existing protected tunnel setting. Verified four connections after restart.
- **Reason:** The elevated host command was blocked by automatic approval review. The ordinary service command lacked access. The requester stopped Windows Cloudflared and ran the Windows disable and forwarding removal commands.
- **Impact:** Windows Cloudflared is stopped and disabled. Both forwards are gone. The protected recovery task denied independent status access. The guest relay and timer are disabled. The relay exited on the requested termination signal. Verified zero relay listeners, a healthy site and correct public builds after removal.

## References

- [Current production record](https://github.com/azurras/builder/blob/1759e857ff1e0879d7b62338c0e732e441ef6ac5/docs/session-memory/2026-12-13.md)
- [Linux runbook](https://github.com/azurras/christopherbell.dev/blob/acbeaa0ed8d5708638adcd387bd9204573dc99c2/docs/operations/linux-production.md)

## Tasks Instructions

### Task 1 - Publish and install the verified release

Required skill: write-chris-street-style-code

1. Gate registry writes on trusted main and passing tests. Publish the verified image and digest. Restrict package permission to the publishing job.
2. Adapt the portable stack for existing mounts and secrets. Add a guarded Linux release command, a Windows launcher and isolated tests.
3. Verify the target, running identity, disk space and backup before switching. Reject stale main, invalid digests, damaged checkpoints and unrecognized state. Verify the new revision locally and publicly.
4. Test the candidate and publish the report. Merge through the Builder queue. Verify the registry and run a controlled release. Switch ingress only after private checks. Retire obsolete forwarding after confirmed cutover. Enable the schedule last. Update operator and monitoring instructions.

| Contract | Detail |
|---|---|
| **Dependencies** | None. |
| **Files** | Edit .github/workflows/ci.yml, .github/scripts/Test-ProductionSite.ps1, ops/production/portable/compose.yaml and README.md, docs/operations/linux-production.md and README.md. Add release scripts and tests beside ops/production/linux/build-image.sh. Follow ops/local/Start-Candidate.ps1 for PowerShell. |
| **Symbols** | linux-image, CBELL_WEBSITE_IMAGE, writer-control, website, cloudflared, Test-DeploymentLag and the new deployment command. |
| **Inspection** | At acbeaa0e CI verifies a disposable image. The guest uses bind mounts and a binary key. The portable stack uses named volumes and an environment secret. |
| **Behavior** | A click or scheduled check promotes only a verified green main digest. A compatible previous digest needs explicit operator selection. |
| **Invariants** | Preserve one writer, the genuine migration ledger, secrets, user files, MongoDB pin and enabled features. No automatic data restore. |
| **Boundary/API** | CI supplies SHA and digest. Windows verifies GitHub and SSH identity. Linux owns Compose and the admission marker. Windows owns protected recovery copies. |
| **Effects and failures** | Serialize changes. Keep the prior configuration and image. On pre-admission failure recover the verified old writer only if safe. Hold ambiguous states for inspection. Never log secret values. |
| **Tests and evidence** | The last manual release required separate backup and switch steps. Record synthetic recovery, failure handling, isolated candidate HTTP results and production readback. |
| **Verification** | Run bash -n, docker compose config --quiet, PowerShell tests, candidate readiness, CI and public revision checks for AC-1 through AC-4. |

## Branch

codex/linux-release-20261218 on christopherbell-dev main at acbeaa0ed8d5708638adcd387bd9204573dc99c2.

## Assumptions

The local Hyper-V guest runs Docker Compose 5.8.1. Windows owns the existing pinned identity. Package visibility and service changes can require the account owner.

## Expected Changes

One CI publisher, Compose configuration, small release and backup commands, tests, launcher, monitoring and runbooks. Install protected host settings and schedule outside Git.

## Rollback or Recovery

Keep the previous deployment disabled during transition. If no new writer ran, restore the prior configuration and owner together and check the prior SHA. After admission, verify data compatibility before explicit image rollback. Require separate approval for any restore that loses writes. Return ingress to the healthy prior route if tunnel verification fails.

## Risks

Stale addresses can select a wrong host. Require pinned SSH. A reboot can revive a writer. Test durable holds. Backup errors can leave an unusable checkpoint. Restore and compare before proceeding. Treat Docker access as administrative. Keep secrets outside artifacts and logs.

## Outcome

> [!TIP]
> The launcher deployed e9e3033. Both hostnames served this build through the container connector with Windows Cloudflared stopped.

- AC-1 ✅ Met. [PR 1655](https://github.com/azurras/christopherbell.dev/pull/1655) merged b484407 as e9e303303d6ee2b20cb35829406b33149e802729. Seven applicable checks passed. The first push created a public package but the registry denied the final manifest. A retry of the publisher in [main CI](https://github.com/azurras/christopherbell.dev/actions/runs/50374679396) succeeded with the same tested artifact. The guest pulled ghcr.io/azurras/christopherbell.dev@sha256:ab32d21feee56f5bebcbc563734efe5fc60300cde5c33a4fbf3add03009a1283 without a registry credential.
- AC-2 ✅ Met. The launcher compared the dump with an isolated restore and checked the encrypted copy before activation. A second in-memory decryption verified the checkpoint SHA-256 c06a4f37f17880481bda2fefb864e58c4c77c343daab5c0e4c77b7b664fcec7c. Recovery tests covered corruption, writer holds, concurrent attempts and failed admission. The previous local image remains available for manual recovery. Production did not need a rollback.
- AC-3 ✅ Met. Compose retained the existing MongoDB and file directories. The container connector registered four connections after restart. The public site passed through Linux with the Windows connector stopped. The old systemd website unit is disabled.
- AC-4 ✅ Met. The desktop shortcut and ChristopherBellLinuxRelease task use the same launcher. Repeated invocation verified both public revisions without a second backup. The task returned 0. It runs every five minutes when the Windows user is signed in. The merge queue confirmed the live SHA. See the [test report](../test-reports/2026-12-18-13-33-christopherbell-dev-verified-linux-releases.md).
- Limits. Keep a separate off-host recovery copy. The local checkpoint requires the Windows user and is limited to 256 MiB compressed. The verified target is Linux amd64. This release did not test a physical Windows reboot, an ARM host or a live database rollback.

## Project

christopherbell-dev

## Plan Format

task-contract-v3
