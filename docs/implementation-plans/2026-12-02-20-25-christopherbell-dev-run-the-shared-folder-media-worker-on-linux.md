# Run the Shared Folder media worker on Linux

## Status of Change

complete

## Overview

> [!IMPORTANT]
> The Linux deployment can process a Shared Folder media request with the same playback and status contracts as Windows. The worker runs separately from the site and has read-only access to originals.

## Problem

The current worker is a Windows service. It polls a file queue and invokes a pinned Windows FFmpeg tool set. The Linux app can publish media descriptors, but the rehearsal stack has no Linux worker to consume them.

## Goals

- Process video and audio jobs through the existing descriptor, status and playback API (AC-1).
- Preserve cancellation, deadlines, resource checks and restart recovery (AC-2 and AC-3).
- Keep the worker permissions narrow and prove actual Linux runtime behavior before publication (AC-4 and AC-5).

## Non Goals

Music catalog indexing, metadata editing and Radio compatibility are separate migration slices. The Windows worker stays supported. Production feature activation and cutover remain under the parent migration plan.

## Requirements

- AC-1. A permitted fixture account starts both playback profiles and receives progressive and finished output from the Linux worker. Compare codecs, container fragmentation and byte-range behavior.
- AC-2. Invalid or unsupported descriptors, missing dependencies, source changes, deadline, cancellation, output limits and low disk space produce the existing terminal or recoverable outcomes. Partial output never appears as ready.
- AC-3. Worker restart and duplicate ready markers produce at most one published output. Recovery preserves the job identity and does not discard another worker's state.
- AC-4. The running image verifies its tools and lacks network access and write access to originals. It writes only approved job directories. Neither a descriptor nor a media input can start an arbitrary command or read unrelated files.
- AC-5. Run and record Windows compatibility checks and the committed Linux worker with real app integration. Publish the candidate report before opening a PR. Keep production wiring and flags outside this slice.

## Design

Port the existing file-based handoff. Read only the next claimed ready descriptor, validate its bounded schema, exact file names and relative source identity, and use the existing profiles and status records. Keep identical app and worker path names inside their namespaces. Give the worker a separate numeric identity and a single instance lock. Preserve cancellation checks and bounded diagnostics. Read original files through a retained approved path and bind processing to that file identity. Use only the configured input formats and the two fixed output profiles. Isolate FFmpeg from unrelated private state and network resources. Include a negative fixture which attempts to refer to a second file through a media container. Reject it before publishing output.

Build from a pinned Ubuntu base and verified package sources. Pin the tested FFmpeg and ffprobe versions and binary hashes. Verify the binaries, codecs and libraries in the release image before admitting work. Use a read-only image and only the writable cache, partial, status, lock and handoff locations required by the protocol. Verify filesystem identity and bounds again before atomically publishing a result. Preserve the status and files needed to recover when the worker exits between file publication and writing final status.

## Decisions

- Use the full dev loop because the change affects file permissions, a processing service and durable job history.
- Keep the file protocol. The site already writes a validated descriptor and separate ready marker. The separate worker can preserve the tested queue contract.
- Qualify the Ubuntu 24.04 package in rehearsal. The probe produced both required fragmented profiles as UID 10002 with networking disabled. Use a trusted immutable package source or verify the installed package and binaries during build. Fail the build if the pinned versions change.

## Open Questions

- Task 1 checks the effective job directory ownership and path mappings in a disposable stack. Rehearsal configuration may change if ext4 ownership or cross-mount checks require a different layout.

## Verification

- AC-1. Start one video and one audio job through normal site entry points. Require valid FFprobe codec output, fragmented containers, initial-buffer playback and 206 byte-range behavior when available.
- AC-2. Rehearse invalid schema, missing/modified tool, source changed, low space, output cap, deadline and cancellation cases. Check exact status and that no partial output is published.
- AC-3. Interrupt before output publication and after publication but before terminal status. Restart with duplicated ready marker. Check original identity, one cache artifact and consistent status.
- AC-4. Probe the container as its runtime UID. An originals write and a network request fail. An embedded reference to a second file cannot read that file. Compare the verified tool hashes at startup.
- AC-5. Run existing Windows worker Pester and application Java tests. Test the exact Linux app and worker revisions with a disposable database, generated media and a published candidate report.

## Implementation Notes

### 2026-12-02 - Record independent review of Linux media worker plan

- **Change:** Independent reviewer /root/review returned ready with zero blockers on plan blob d8ea9a3f3ae61323bfe7910a24f2ae880c4b976d against site main 215a431. The reviewer reran the validator.
- **Reason:** The plan covers the existing queue contract, restart recovery, pinned tools, process isolation and live fixture output.
- **Impact:** The plan is ready for explicit implementation approval. During implementation, test the app and worker identities separately and verify that FFmpeg cannot read other originals or unrelated private files.

### 2026-12-02 - Record media worker implementation approval

- **Change:** Christopher explicitly approved published media worker plan revision 84e015cbb45b8109422c9440b366cf56b1e14394 in this chat on December 2, 2026.
- **Reason:** Approval followed independent review and publication.
- **Impact:** Begin implementing the Linux worker against disposable jobs and media fixtures. The production wiring and feature activation remain separate.

### 2026-12-03 - Verify media worker merge and release readback

- **Change:** Merged candidate e5ee53a11cbe520472682d7a41f2ac4048ec510c through PR #1649 at 2bd04719a2f588b897cb1d30ec5066da5483df29.
- **Reason:** Independent review found zero code blockers. The signed-in rehearsal, worker fixture tests and Windows compatibility checks passed. Hosted build, Linux image, dependency review and CodeQL passed.
- **Impact:** Production readback confirmed the merged site revision. The Linux worker is ready for migration rehearsal under the parent plan.

## References

- [Parent migration](2026-11-30-09-41-christopherbell-dev-move-production-to-linux-containers.md)
- [FFmpeg fragmentation](https://ffmpeg.org/ffmpeg-formats.html#Fragmentation)
- Rehearsal probe on Ubuntu 24.04, package version 7:6.1.1-3ubuntu5. FFprobe reported H.264 and AAC for the video and AAC for audio. Both outputs contained movie fragments. The runtime user was 10002.

## Tasks Instructions

### Task 1 - Build and verify the Linux worker

Required skill: write-chris-street-style-code

| Field | Contract |
|---|---|
| Dependencies | Parent Linux guest, app image and private filesystem layout. Refresh the baseline and confirm the current file protocol. |
| Files | Add the Linux worker, image and fixture tests under ops/production/linux/. Inspect ops/production/windows/service/Start-SharedFolderMediaWorker.ps1, modules/Production.SharedFolderWorker.psm1 and website/src/main/java/dev/christopherbell/sharedfolder/media/. |
| Symbols | MediaWorkerJobDescriptor, MediaStorage, MediaOutputProfile, Read-ValidatedMediaJob, Invoke-ValidatedMediaJob and Write-MediaJobStatusAtomic. |
| Inspection | At site main 215a431, the app writes the descriptor before a ready marker and consumes status from the private directory. The Windows worker locks the queue and checks source, paths, metadata and deadlines. |
| Behavior | Consume one validated ready job and publish bounded audio or video outputs using fixed arguments. Signal active and terminal states through the existing protocol. |
| Invariants | Preserve source bytes, cache identity, job ownership, expiry, compatible HTTP status and safe path confinement. Disabled features keep worker work gated. |
| Boundary/API | Retain the file contract. Map the shared roots identically in both containers, restrict write access and keep the worker separate from the app JVM and database. |
| Effects and failures | Write only scoped job state and output files. Bound subprocesses, stop on cancellation and timeout, and reconcile interrupted publication. Retain evidence on ambiguous identity. |
| Tests and evidence | AC-1 through AC-5. Use real Linux-generated fixtures, worker restart, permissions, bad descriptors, failing codecs and representative output checks. |
| Verification | Verify committed image identity and tool hashes, exercise app playback and failure cases, run the Windows baseline and publish the sanitized candidate report before PR. |

## Branch

Spoke azurras/christopherbell.dev. Inspected main at 215a431086922366e0e816cb5468b07665992b69. Start an isolated codex/linux-media-worker branch from current main.

## Assumptions

The selected Linux package can produce the tested profiles and has a trusted patch path. Check its dependency and package availability on each release build. Worker and app can share their configured queue paths with separate identities.

## Expected Changes

Linux worker image and runtime, bounded descriptor validation and job status/recovery, example rehearsal wiring and tests. Add app adaptations only where needed for compatible path or job ownership behavior.

## Rollback or Recovery

Stop the Linux worker and preserve its queue, status and cache. Verify any partial outputs remain private before retry. Restore the prior rehearsal image or restart from the verified active descriptor. Keep existing Windows service and live traffic available.

## Risks

- Media or descriptors can reference paths outside their intended input. Scope the child runtime to the validated input and writer directories and reject unsupported formats or paths.
- Duplicate or interrupted jobs may claim the same output. Use a single worker lease and verify the published identity before recovery writes a terminal result.
- A package update can change codec or runtime support. Verify the committed binary and package identity and run the output checks at build time.

## Outcome

[PR #1649](https://github.com/azurras/christopherbell.dev/pull/1649) merged as `2bd04719a2f588b897cb1d30ec5066da5483df29`. Production serves the merged site revision.

- AC-1 passed. Signed-in audio and video produced fragmented outputs. Video streamed while buffering. Both profiles returned 206 byte-range responses and reused the cache.
- AC-2 passed. The Linux fixtures covered invalid inputs, modified tools, source changes, deadline, cancellation, output caps and low storage.
- AC-3 passed. Interruptions on both sides of the atomic rename preserved a single ready output and exact repeats preserved its identity.
- AC-4 passed. Separate UIDs exchanged job files. The worker had read-only originals, no network route and no app-private path. An external media reference was rejected.
- AC-5 passed. Hosted checks, 77 Windows Pester tests and focused Java checks passed. The [candidate report](../test-reports/2026-12-02-20-44-christopherbell-dev-run-the-shared-folder-media-worker-on-linux.md) records the exact Linux image evidence before the PR.

## Project

christopherbell-dev

## Plan Format

task-contract-v3
