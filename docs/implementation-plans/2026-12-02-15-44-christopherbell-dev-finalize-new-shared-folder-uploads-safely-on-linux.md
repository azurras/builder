# Finalize new Shared Folder uploads safely on Linux

## Status of Change

in-progress

## Overview

> [!IMPORTANT]
> A Shared Folder user can publish a completed new-file upload on Linux. The operation preserves any existing destination and can recover if the app exits before it records completion.

## Problem

The Linux browser rehearsal downloaded a seeded file. Upload creation returned 201, the chunk returned 200, and completion returned 503. SharedFolderUploadService.complete requires a retained mutation provider. Its current production provider is Windows-specific. The portable path-move seam is limited to tests.

## Goals

- Finalize new uploads without weakening file confinement or conflict handling (AC-1 and AC-2).
- Reuse the existing upload journal and verify interrupted completion on Linux (AC-3 and AC-4).

## Non Goals

Replacement, recycle, rename and media workers need separate parity work. This slice does not authorize switching traffic or enabling Shared Folder in production.

## Requirements

- AC-1. A permitted fixture user can complete a new upload on the approved Linux ext4 layout and download identical bytes.
- AC-2. An occupied name returns the existing conflict response and preserves the destination. Incompatible mounts, unsafe entries, unavailable provider and unsupported mutations fail closed. Windows retains its current provider and behavior.
- AC-3. After interruption before publication or after publication but before MongoDB completion, a retry either completes the same upload exactly once or preserves its staged file with an actionable conflict. It does not misidentify a different file as the upload.
- AC-4. Linux native checks and a real isolated browser upload pass on the committed image. Publish the candidate report before PR creation. Production cutover remains under the parent plan.

## Design

Add a Linux-specific provider for new-file publication. Open and retain the approved root and parent directories. Resolve each relative component beneath the approved root without following links or crossing nested mounts. Check stable identities through retained descriptors. Publish with Linux renameat2 and RENAME_NOREPLACE using those directory descriptors. Reject unsupported filesystems, kernel or library capabilities. Preserve the approved filename contract and audit/error categories.

Keep staging and visible directories on one Linux filesystem under a provisioned mount. The application account owns mutation access. The media worker and any externally mounted view of originals have read-only access. A directory descriptor can survive a rename, so scope all visible writers to the owner and serialize overlapping application mutations with the upload protection. Confirm this ownership at startup before enabling the provider. The deployment rehearsal must exercise actual container mounts and restrictions.

Integrate only the new-file path. Persist the existing finalization lease and staged identity before publication. Sync the affected directories before reporting durable completion. Add a Linux new-file branch to reconcilePending. Resolve staging and destination through the same retained-directory boundary used for publication. Compare both leaf identities with the journal. If the journaled file is published, sync both verified directories before recording completion. If identity verification or either sync fails, retain the pending journal and do not acknowledge completion. If the journaled file remains staged, use the existing retry state without changing an occupied destination. Never infer identity from the name. Leave unsupported operations gated during rehearsal.

## Decisions

- Use the full Builder dev loop because this changes persistent files and a path confinement boundary.
- Add a narrow provider rather than enable the portable test seam. The guest proved no-overwrite publication and directory synchronization on ext4 using a scratch fixture.
- Keep host storage on C: and perform all platform tests on disposable Linux state.

## Open Questions

- The host owner must confirm whether any external writer requires access to originals before production enables the new provider. Task 1 uses an application-owned fixture to prove the boundary independently.

## Verification

- AC-1. Run a browser fixture upload in the committed Linux app and download it. Compare the bytes and expected terminal status.
- AC-2. Use existing occupied-name, filesystem identity and unsupported-provider tests. Repeat no-overwrite and disallowed storage checks with the real Linux provider. Run existing Windows upload tests.
- AC-3. Inject interruption on both sides of publication and restart the app. Assert the source/destination identities, lease result and single completed record. Substitute a different file under the same name and verify it never completes the journal. Force repeated directory-sync failure and verify the journal stays pending until both syncs succeed.
- AC-4. Build the committed Linux image. Verify SHA and run the real app with temporary roots and the exact test-profile loopback MongoDB. Publish proof and keep the production feature flags unchanged.

## Implementation Notes

### 2026-12-02 - Record independent upload plan review

- **Change:** Independent reviewer /root/review returned ready with zero blockers on blob 336094bc4f8866a200e83928154ad95ede67d916 against site main 215a431. The reviewer also ran the plan validator.
- **Reason:** The revised recovery contract verifies journal identity through retained directories and requires both directory syncs. The negative checks cover same-name substitution and repeated sync failures.
- **Impact:** The plan is ready for publication and explicit implementation approval. The non-root Docker ext4 probe passed no-overwrite publication and both directory syncs under the normal container security settings.

### 2026-12-02 - Record owner approval for Linux upload implementation

- **Change:** Christopher explicitly approved implementing published revision 19f140a6c8cead21a96b33ca3213239a7617b1c5 in this chat on December 2, 2026.
- **Reason:** Approval follows independent review and publication of the new-file upload plan.
- **Impact:** Begin the Linux provider and journal integration in an isolated branch. Existing production settings stay in effect.

### 2026-12-02 - Record reviewed Linux upload implementation proof

- **Change:** The independent reviewer returned ready with zero blockers after checking the native provider, service integration, tests and documentation. Candidate e77b0bd6b27fc74a5a5d6df061bf0475faa7e19c passed focused Linux and Windows tests and the exact committed Linux browser round trip.
- **Reason:** The provider checks ext4 and the guarded no-overwrite operation before activation. Interrupted finalization preserves identity and requires directory sync before completion. An unsuccessful finalization save cannot report success.
- **Impact:** The [candidate report](../test-reports/2026-12-02-19-50-christopherbell-dev-finalize-new-shared-folder-uploads-safely-on-linux.md) covers new-file publication. Full Linux parity and cutover remain pending.

## References

- [Parent Linux migration](2026-11-30-09-41-christopherbell-dev-move-production-to-linux-containers.md)
- [Linux no-overwrite rename contract](https://man7.org/linux/man-pages/man2/renameat2.2.html) and [rooted relative path lookup](https://www.man7.org/linux/man-pages/man2/openat2.2.html)
- Linux rehearsal tested ext4 on x86_64. The kernel refused an occupied name, preserved both file contents, published to an absent name and synced both directories.

## Tasks Instructions

### Task 1 - Add and verify the Linux new-file publication provider

Required skill: write-chris-street-style-code

| Field | Contract |
|---|---|
| Dependencies | Parent Linux rehearsal and reviewed migration plan. Use a Linux ext4 fixture with app-owned staging and originals on one mount. |
| Files | website/src/main/java/dev/christopherbell/sharedfolder/fs/ and upload/SharedFolderUploadService.java in that feature. Add Linux provider tests beside PortableSharedFolderPrivateBoundaryTest and extend SharedFolderUploadServiceTest. |
| Symbols | PortableSharedFolderPrivateBoundary, SharedFolderPathResolver, SharedFolderUploadService.complete, beginFinalizing, moveStagingToVisible and reconcilePending. |
| Inspection | At inspected main 215a431, complete rejects production portable mutation. moveOut also rejects the test-only path move outside fixtures. Windows uses retained native handles. Existing upload state stores a finalization token and file identity. |
| Behavior | On a supported Linux deployment, publish a new staged file under the verified target parent and complete the existing upload session. Check capabilities before recording finalization. |
| Invariants | Preserve owner checks, offsets, digests, quota, no overwrite, Windows routing and rollback evidence. Never fall back to an unchecked move. |
| Boundary/API | Preserve existing upload endpoints, status values and resource ownership. Route Linux new-file completion through the retained provider only. |
| Effects and failures | Sync affected directories, preserve staged data on recoverable conflict, keep ambiguous journal entries for retained Linux reconciliation. Release handles on all exits. |
| Tests and evidence | AC-1 through AC-4. Use real Linux storage and disposable identities. Capture occupied-name results, restart recovery and exact browser bytes without retaining credentials or production data. |
| Verification | Run native tests and the committed image on the rehearsal VM. Verify candidate SHA, upload/download, conflict and both restart boundaries. Publish report before PR. |

## Branch

Spoke azurras/christopherbell.dev. Inspected main at 215a431086922366e0e816cb5468b07665992b69. Start an isolated codex/linux-upload-publication branch from a refreshed baseline.

## Assumptions

Linux ext4 and libc expose verified relative no-overwrite rename. Check the exact guest image, mounted filesystem, directory identity and container permission model before admitting writes.

## Expected Changes

Linux provider, narrow upload integration, operations layout requirements and tests. Keep other mutation callers on their existing paths.

## Rollback or Recovery

Disable this provider and retain the existing Windows runtime. Preserve staged and visible files and upload journal records. On the test guest, interrupt finalization and prove exact recovery before removing fixture state. No production writes or path transfer occur in this slice.

## Risks

- Directory references can outlive a rename. Keep external actors read-only and verify mount and directory identities before publication.
- A failure after the file move can precede MongoDB completion. Keep the recorded identity and recover without overwriting an existing file.
- Different Docker mounts can produce cross-device errors even on the same backing disk. Rehearse the exact mount layout.

## Outcome

Pending.

## Project

christopherbell-dev

## Plan Format

task-contract-v3
