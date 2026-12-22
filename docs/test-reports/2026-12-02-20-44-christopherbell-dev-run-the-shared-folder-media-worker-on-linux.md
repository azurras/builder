# Run the Shared Folder media worker on Linux: Test Report

## Story/Issue

[Approved Linux Shared Folder media worker plan](https://github.com/azurras/builder/blob/d94c692ad8c68211b3045f41f588871dffb43620/docs/implementation-plans/2026-12-02-20-25-christopherbell-dev-run-the-shared-folder-media-worker-on-linux.md).

## Branch

`codex/linux-media-worker-20261202` at `e5ee53a11cbe520472682d7a41f2ac4048ec510c`.

## Pass / Fail

> [!TIP]
> **4 of 4 passed** on candidate `e5ee53a`.

| # | Test case | Result | Why |
|---|---|---|---|
| 1 | Signed-in browser playback | ✅ PASS | Both profiles produced valid MP4 derivatives, returned 206 by range, and reused the cache. Video streamed while BUFFERING. |
| 2 | Linux worker fixtures and restart | ✅ PASS | Eleven cases covered codecs, fragmentation, resource limits, invalid input, cancellation, and repeat work across an interruption. |
| 3 | Worker permissions and dependencies | ✅ PASS | Distinct identities exchanged job files. The worker had no network route, no writable originals or cancellation mount, and no app-private path. Modified FFmpeg prevented startup. |
| 4 | Windows compatibility | ✅ PASS | 77 existing Pester tests passed. Focused Java tests and Checkstyle passed. |

## Test Cases

1. Sign into the candidate, submit one audio and one video fallback job, read the first 64 bytes by range, and request each source again. Stream a longer video once the website reports BUFFERING.
2. Test both codecs, fragmented output, cancellation, timeout, changed source, low space, output limit, invalid entries, duplicate admission and interruption before and after publication.
3. Check worker mount flags, app and worker identities and network isolation. Reject an embedded second-file reference and a substitute FFmpeg binary. Verify the release library manifest and codec availability.
4. Run the existing Windows media-worker Pester suite, focused Java media tests and Checkstyle.

## App / Environment

| Setting | Value |
|---|---|
| Guest | Ubuntu 24.04.5 LTS, AMD64, guest ext4 and Docker |
| Website | Exact committed OCI image, UID 10001, disposable test MongoDB over loopback |
| Worker | UID 10002, shared GID 10001, fixed pinned tools, read-only root filesystem and no network |
| Browser | Edge via Playwright and a temporary loopback SSH relay |
| Rehearsal disk limits | Worker reserve 0 and application reservation 16 MiB for generated fixtures on the 64 GiB guest disk. Production defaults are 100 GiB reserve and 50 GiB maximum output. |

## Local Run Details

- **Local command:** `docker build --build-arg SOURCE_REVISION=e5ee53a11cbe520472682d7a41f2ac4048ec510c -t cbelldev-media-candidate:e5ee53a11cbe520472682d7a41f2ac4048ec510c .`
- **Worker command:** `docker build -t cbell-media-candidate:local ops/production/linux/media`, followed by the included verification suite in a restricted container.
- **Native checks:** `Invoke-Pester -Path ops/production/windows/tests/Production.SharedFolderWorker.Tests.ps1 -CI` and the Gradle website test task filtered to MediaStorageTest, MediaPlaybackServiceTest and ProgressiveMediaStreamerTest, with checkstyleMain.
- **Working directory:** Isolated website worktree on Windows and committed archive on the rehearsal guest.
- **Cleanup:** Removed the temporary relay, three disposable containers, private test network, generated credentials, and test mount contents.

## Data Sent

```text
POST /api/shared-folder/2026-07-17/media/fallback
{"path":"audio.wav","profile":"AUDIO_M4A"}
{"path":"video.mkv","profile":"VIDEO_MP4"}
{"path":"progressive.mkv","profile":"VIDEO_MP4"}
Range: bytes=0-63
Generated sine and test-pattern fixtures.
```

## Response Received

```text
{"status":"UP"}
version=0.0.0-dev.e5ee53a11cbe520472682d7a41f2ac4048ec510c
AUDIO_M4A READY 206 bytes 0-63/19214 cached READY
VIDEO_MP4 READY 206 bytes 0-63/62582 cached READY
VIDEO_MP4 BUFFERING 200 firstChunk=146176
Ran 11 tests ... OK
Modified FFmpeg rejected at startup
Worker UID/GID, two read-only mounts, and absent private path verified
Tests Passed: 77, Failed: 0, Skipped: 0, Inconclusive: 0, NotRun: 0
BUILD SUCCESSFUL
```

## Evidence

- The independent reviewer reported zero code blockers for the candidate.
- Both final outputs contained MP4 fragments. FFprobe identified AAC audio and H.264 video in the generated derivatives.
- The exact worker build used image ID `sha256:439d4e7d1a2ff583e6be462f897fef8a784043489a4cfd1c52d272662db8a010`. The guest validated the Compose configuration.
- The first browser attempt lacked Playwright. The second lacked the JSON content type. The successful rerun used the same application and worker images.

## Bugs / Follow-ups

Production wiring, full-capacity storage validation and traffic cutover remain in the migration plan.

## Document Status

complete

## Project

christopherbell-dev
