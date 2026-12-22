# Run Music and Radio in the Linux website container: Test Report

## Story/Issue

[Approved Linux Music and Radio plan](https://github.com/azurras/builder/blob/d94c692ad8c68211b3045f41f588871dffb43620/docs/implementation-plans/2026-12-03-08-39-christopherbell-dev-run-music-and-radio-in-the-linux-website-container.md).

## Branch

`codex/linux-music-radio-20261203` at `0d1b4c9fc2008ef4bd040db8055827f210ba91fb`.

## Pass / Fail

> [!TIP]
> **4 of 4 passed** on candidate `0d1b4c9`.

| # | Test case | Result | Why |
|---|---|---|---|
| 1 | Linux image and feature flags | ✅ PASS | Both targets built. Disabled and backend-only startup passed. The enabled image refused a changed binary and missing manifest. |
| 2 | Signed-in Music and Radio | ✅ PASS | The scan indexed two valid tracks. Artwork, playback range, playlist and queue-driven Radio passed. A local external-reference fixture was absent. |
| 3 | Metadata edit and restored undo | ✅ PASS | The edit accepted JPEG artwork. A stale revision returned 409. Undo after a scoped fixture restore returned the original title and exact original bytes. |
| 4 | Windows compatibility | ✅ PASS | All 79 focused Java Music tests passed across the Windows suite and the six contract tests against disposable MongoDB. Checkstyle passed. |

## Test Cases

1. Build both image targets. Start the image with flags disabled, then with the backend enabled. Start disposable variants with a substituted FFmpeg executable and missing manifest.
2. Sign in and inspect the catalog, seek by HTTP range, fetch artwork, save a playlist and queue a track. Wait until Radio selects that queued track.
3. Edit title and embed JPEG artwork. Submit an edit against the old revision. Restore only generated Music records after a fresh test boot. Perform undo and inspect the playlist, Radio queue and history.
4. Run the focused website Music tests and Checkstyle on Windows. Run all six MongoDB contract tests against a separate disposable loopback database.

## App / Environment

| Setting | Value |
|---|---|
| Linux | Ubuntu 24.04.5 Hyper-V guest. Temurin 25 image uses Ubuntu 26.04 and its signed FFmpeg 8.0.1 package. |
| Files | Generated MP3 and FLAC, JPEG cover, and FFconcat negative fixture on one ext4 bind mount. |
| Database | Fresh, disposable MongoDB instances on a private loopback port. The website used the exact test profile. |
| Browser | Edge via Playwright over a temporary loopback SSH relay. |

## Local Run Details

- **Local command:** `docker build --target music --build-arg SOURCE_REVISION=0d1b4c9fc2008ef4bd040db8055827f210ba91fb .`
- **Default build:** Same commit and build argument with the default Docker target.
- **Windows command:** `gradlew.bat :website:test --tests dev.christopherbell.music.* :website:checkstyleMain`
- **Working directory:** Exact committed archive in the rehearsal guest and isolated Windows worktree.
- **Cleanup:** Removed the temporary relay, test containers, network and generated fixture storage.

## Data Sent

```text
Generated First Fixture (MP3 with JPEG), Second Fixture (FLAC) and external.mp3 (FFconcat).
GET /api/music/2026-07-28/catalog
GET /api/music/2026-07-28/tracks/{fixture-id}/stream with Range: bytes=0-63
POST /api/music/2026-07-28/library/playlists
POST /api/music/2026-07-28/queue
PATCH /api/music/2026-07-28/tracks/{fixture-id}/metadata with Edited Fixture and JPEG
Repeat edit with the original observed revision.
POST /api/music/2026-07-28/metadata-edits/{fixture-id}/undo
```

## Response Received

```text
Readiness UP
version=0.0.0-dev.0d1b4c9fc2008ef4bd040db8055827f210ba91fb
catalogCount=2 streamStatus=206 radioSource=QUEUE staleStatus=409 editedTitle=Edited Fixture
undoTitle=First Fixture playlistRetained=True
restoredQueueVersion=3 queueHistoryRetained=True
Undo restored the exact original track bytes
Disabled site starts without Music tools
Backend-only site starts with verified Music tools
Disabled Music page and access endpoint returned 404.
Backend-only Music page returned 404 and access endpoint returned 200.
Music image tools failed identity verification.
Music image tool manifest is unavailable or unsafe.
Windows Music suite: 73 passed, 6 skipped, 0 failures.
Disposable MongoDB rerun: all 6 contract tests passed.
BUILD SUCCESSFUL
```

## Evidence

- Independent review returned ready with zero code blockers for the committed candidate.
- The initial fixture scan used a delay below the configured minimum. A fresh rehearsal used the supported 10-second delay. An initial browser metadata request omitted the required boolean, and the rerun sent the same shape as the UI.
- The exact test profile refused an in-place restart with application records. A new app on a fresh database passed readiness first. The rehearsal then restored only the original generated test.music records, preserved the same fixture files and backup, and repeated signed-in checks. No migration or lease rows were restored or changed.

## Bugs / Follow-ups

A normal restart with the same persisted database and files remains in the parent production-profile rehearsal. Windows-to-Linux file revision reconciliation remains a separate parent task.

## Document Status

complete

## Project

christopherbell-dev
