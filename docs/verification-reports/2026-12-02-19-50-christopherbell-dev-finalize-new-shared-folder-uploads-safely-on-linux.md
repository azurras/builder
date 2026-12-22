# Finalize new Shared Folder uploads safely on Linux: Test Report

## Story/Issue

[Approved Linux upload publication plan](https://github.com/azurras/builder/blob/d94c692ad8c68211b3045f41f588871dffb43620/docs/implementation-plans/2026-12-02-15-44-christopherbell-dev-finalize-new-shared-folder-uploads-safely-on-linux.md).

## Branch

`codex/linux-upload-publication-20261202` at `2914d6857e8637c2d8583e005ab9aed27d3f3c65`.

## Pass / Fail

> [!TIP]
> **4 of 4 passed** on candidate `2914d68`.

| # | Test case | Result | Why |
|---|---|---|---|
| 1 | Linux native filesystem publication | ✅ PASS | Occupied name preserved both files. Recovery rejected a same-name substitute and retried both directory syncs. |
| 2 | Linux upload journal recovery | ✅ PASS | PREPARED and SOURCE_MOVED interruptions recovered. Failed completion save returned a conflict and allowed retry. |
| 3 | Signed-in Linux browser round trip | ✅ PASS | The exact committed image uploaded and downloaded matching fixture bytes on ext4. |
| 4 | Windows shared upload tests | ✅ PASS | Existing focused upload and portable private-boundary tests passed. |

## Test Cases

1. Probe no-overwrite publication, interrupted directory sync and identity checks on ext4.
2. Interrupt the upload service at both finalization transitions and simulate completion persistence failure.
3. Build and run the committed image in the guest. Sign in, upload a new file, wait for confirmation, refresh the listing and download the file.
4. Run existing Windows tests for the upload service and portable private boundary.

## App / Environment

| Setting | Value |
|---|---|
| Guest | Ubuntu 24.04.5 LTS, x86-64, Docker Engine 29.10.1 |
| Storage | One guest ext4 bind mount with app-owned visible and private subdirectories |
| Database | Disposable MongoDB 8.3.2 and the exact test profile in a private loopback namespace |
| Browser | Edge via Playwright through a temporary loopback SSH relay |

## Local Run Details

- **Local command:** `bash ops/production/linux/build-image.sh cbelldev-upload-candidate:2914d6857e8637c2d8583e005ab9aed27d3f3c65`
- **Base URL:** http://127.0.0.1:8080 in the private namespace.
- **Native commands:** Linux Gradle website test task filtered to LinuxUploadPublicationTest and SharedFolderUploadServiceTest. Windows Gradle website test task filtered to SharedFolderUploadServiceTest and PortableSharedFolderPrivateBoundaryTest.
- **Working directory:** Rehearsal checkout for Linux and an isolated worktree for Windows.
- **Cleanup:** Removed the relay, disposable containers, private network, temporary credentials and test mount contents.

## Data Sent

```text
New upload: linux-upload-final.txt
Payload: linux upload and download fixture followed by LF
Occupied destination and different file under the old name
PREPARED and SOURCE_MOVED interruption
Repeated directory-sync failure and completion-save failure
```

## Response Received

```text
LinuxUploadPublicationTest > requiresSyncAgainBeforeCompletingRecovery() PASSED
LinuxUploadPublicationTest > preservesOccupiedFileAndRecoversTheExactPublishedLeaf() PASSED
SharedFolderUploadServiceTest > linuxPublicationReportsConflictWhenCompletionCannotBeSaved() PASSED
SharedFolderUploadServiceTest > linuxPublicationRecoversAcrossRestart > PREPARED PASSED
SharedFolderUploadServiceTest > linuxPublicationRecoversAcrossRestart > SOURCE_MOVED PASSED
{"status":"UP"}
version=0.0.0-dev.2914d6857e8637c2d8583e005ab9aed27d3f3c65
Shared Folder upload/download round trip matched file bytes
Windows focused Gradle tests and checkstyleTest: BUILD SUCCESSFUL
```

## Evidence

- Independent review returned ready with zero blockers after completion-save and real capability checks were added.
- The browser observed upload completion before the asynchronous listing refreshed. Refreshing the page displayed the uploaded file and download returned matching bytes.
- The first Linux unit attempt used a group-writable fixture directory. Changing that fixture directory to owner-only write access satisfied the provider's intended guard.

## Bugs / Follow-ups

Candidate e77b0bd failed hosted Checkstyle for two fully qualified test references. Independent review passed the import-only correction. Linux native recovery tests were run on e77b0bd. The unchanged runtime was rebuilt and the browser round trip passed on 2914d68. Windows style and focused tests also passed on 2914d68.

Replacement uploads, media workers and production cutover remain separate. The Linux provider is opt-in.

## Document Status

complete

## Project

christopherbell-dev
