# Run Music and Radio in the Linux website container

## Status of Change

complete

## Overview

> [!IMPORTANT]
> Keep Music browsing, playback, Radio and metadata editing available in the Linux website container. Use generated files and a disposable database to verify parity.

## Problem

The current Linux website image lacks the Music media tools. The enabled Music resolver uses a pinned Windows-style installation by default. An absolute tool path checks file safety but does not check the tool hash. The separate Linux Shared Folder worker does not provide tools to the Music process runner.

## Goals

- Start Music with verified Linux tools and retain the Windows behavior (AC-1).
- Exercise the existing Music and Radio journeys on Linux (AC-2).
- Verify metadata edit and undo on Linux fixtures (AC-3).
- Verify the committed candidate and deliver through the existing release gates (AC-4).

## Non Goals

Windows-to-Linux revision reconciliation and production cutover remain in the parent migration. This change uses tracks that already reside on the rehearsal filesystem. Production continues to use its existing feature settings.

## Requirements

- AC-1. The committed Linux image verifies FFmpeg, ffprobe and loaded libraries before enabling Music. A missing or changed tool fails closed. With Music disabled, the website starts without Music tools. Windows retains its current resolver behavior and checks.
- AC-2. A signed-in fixture user can scan, browse, read artwork, use playlists, stream and seek. Radio queues and plays an eligible fixture. Disabled flags produce the existing backend and frontend outcomes.
- AC-3. An authorized edit keeps the generated track playable. Undo restores the prior metadata and audio. A stale revision or unsupported format preserves the original and any valid undo backup.
- AC-4. Review and test the committed candidate on Linux and Windows. Publish the candidate report before creating the PR. Verify the merged website revision through release readback. Live data and traffic transfer require the parent plan.

## Design

Use a verified Linux Music image target based on the current website image. Use the package version and executable hashes qualified by the Linux media worker. Keep the current image target or keep tools inactive when Music is disabled. Verify dependency identities in the release image. Check encoders and fixture processing before publishing the image.

Configure Music to use these verified tools through the existing process runner. Keep the application argument builders, command timeouts, output bounds and existing source validation. Inspect the current argument sets for external resource access. Add Linux process or input restrictions where the inspection or fixture tests demonstrate a gap. Reject a fixture that refers to a second file or network destination. Verify app-owned storage on ext4, including private edit backups and output staging.

Use writable directories only for the existing Music destinations. Generate all media and seed users in a disposable environment. Use seek, queue and metadata endpoints through the existing website. Restart the fixture app and verify durable queue and undo state.

## Decisions

- Keep Music commands in the website container because the current runner and metadata service expect synchronous results. The Shared Folder worker uses a different queue.
- Share package pinning conventions with the Linux worker. Keep Music and Shared Folder tool execution under their existing application boundaries.
- Keep the Windows resolver and flags. Use explicit Linux configuration and reject an incomplete configuration before serving enabled Music.
- Rehearse current-filesystem behavior first. A separate transfer plan defines the mapping of persisted Music revisions across filesystems.

## Open Questions

None.

## Verification

- AC-1. Build Music and ordinary images. Start with enabled and disabled settings. Substitute a tool in a disposable test and require a controlled startup failure. Run resolver tests on Windows.
- AC-2. Generate fixture tracks, with and without artwork. Run catalog, playlist, stream and Radio checks through signed-in site entry points. Verify codec, content, range status and the flag matrix.
- AC-3. Edit fixture metadata, verify the backup, restart and undo. Compare restored bytes where the existing contract requires exact restoration. Require a conflict for a stale edit and verify that unsafe input creates no published output.
- AC-4. Run the native tests, build the reviewed commit, check actuator identity, publish the test report, monitor CI and verify the merged release. Use only isolated MongoDB and generated files.

## Implementation Notes

### 2026-12-03 - Record independent Music and Radio plan review

- **Change:** Independent review returned ready with zero blockers for plan blob 7399681bc3b562ce4b86c7abbc510144671e669d against site revision 2bd0471. The reviewer reran the native validator.
- **Reason:** The plan covers enabled and disabled startup, Music and Radio journeys, metadata edit and undo, Windows compatibility and candidate verification.
- **Impact:** The plan is ready for implementation approval. Qualify the pinned tools on the actual Linux JRE base. Keep edit staging, backups and tracks on one ext4 filesystem in rehearsal.

### 2026-12-03 - Record Music and Radio implementation approval

- **Change:** Christopher explicitly approved the published Music and Radio plan at Builder revision 7059fd4e01369c03ecbffe0b436701eded929cbf.
- **Reason:** Independent review reported zero blockers and Builder published the validated plan.
- **Impact:** Start the approved Music and Radio implementation and isolated rehearsal.

### 2026-12-03 - Qualify the native FFmpeg package for the website image

- **Change:** The verified website target uses Ubuntu 26.04's signed FFmpeg 8.0.1-3ubuntu2 package. It checks executable hashes and a dependency manifest when Music is enabled.
- **Reason:** The pinned Temurin runtime is Ubuntu 26.04. Its native package has the required ABI. The Ubuntu 24.04 worker package remains dedicated to Shared Folder.
- **Impact:** Independent implementation review found zero code blockers for 0880c9cca37d9bacfa88b8069329452c42d2d06e. Verify the tool identity, supported formats and browser journeys against this exact image before publication.

### 2026-12-03 - Verify Music and Radio merge and release readback

- **Change:** PR #1650 merged as 2e0a0d1229b5be6d017ff79a39f073bce916ad60. Production readback confirmed the release. The optional Linux Music target was exercised on generated media.
- **Reason:** Both tool configurations, catalog, playback, Radio, metadata edit, scoped fixture restore and undo passed. The isolated Mongo contract suite and Windows checks passed.
- **Impact:** Keep production flags and traffic under the existing Windows deployment. The next slice preserves native Music revisions across filesystems. The parent rehearsal still needs an in-place production-profile restart and full transfer.

## References

- [Parent Linux migration plan](2026-11-30-09-41-christopherbell-dev-move-production-to-linux-containers.md).
- [Linux media rehearsal](../test-reports/2026-12-02-20-44-christopherbell-dev-run-the-shared-folder-media-worker-on-linux.md).
- [Inspected website revision](https://github.com/azurras/christopherbell.dev/tree/2bd04719a2f588b897cb1d30ec5066da5483df29).

## Tasks Instructions

### Task 1 - Qualify the Linux tools

Required skill: write-chris-street-style-code

| Field | Contract |
|---|---|
| Dependencies | None. |
| Files | Dockerfile, ops/production/linux/media/Dockerfile, website/src/main/java/dev/christopherbell/music/catalog/MusicExecutableResolver.java and adjacent tests. |
| Symbols | MusicExecutableResolver, MusicMediaToolProperties, MusicCatalogConfiguration, app.music.media-tools. |
| Inspection | At 2bd0471 the site image contains a JRE. The bare resolver uses .exe names and the absolute-path resolver checks ordinary files. |
| Behavior | Build a Linux Music image with fixed tool identities. Require verified dependencies at enabled startup. Preserve the existing disabled and Windows paths. |
| Invariants | Keep the current flags, run UID and trust checks. Preserve existing public routes and request formats. |
| Boundary/API | Website startup and the Music process runner use only the configured tool set. |
| Effects and failures | The image build installs packages. Enabled startup fails before admitting Music work if verification fails. |
| Tests and evidence | Build both targets. Run good, missing and modified tools in an isolated container. Check package and codec output. |
| Verification | Run MusicExecutableResolverTest and JdkMusicProcessRunnerTest. Record Linux startup evidence for AC-1. |

### Task 2 - Rehearse enabled Music and Radio

Required skill: write-chris-street-style-code

| Field | Contract |
|---|---|
| Dependencies | Task 1 supplies the verified image. |
| Files | website/src/main/java/dev/christopherbell/music/catalog, playback, radio, metadata and web. |
| Symbols | JdkMusicProcessRunner, MusicCatalogReconciler, MusicRadioService, MusicMetadataService and MusicMetadataFileStore. |
| Inspection | At 2bd0471 Music tools use ProcessBuilder. Catalog, playback and metadata use filesystem revision checks. |
| Behavior | Exercise catalog, artwork, playlists, stream, Radio queue, metadata edit and undo on ext4. Correct platform failures found within these journeys. |
| Invariants | Preserve track IDs, authorization, stale revision conflicts and undo retention. Do not connect to production. |
| Boundary/API | Use the current Music controllers and scheduled Radio behavior. Files are generated and app-owned. |
| Effects and failures | Writes stay in the disposable library, private cache, edit backup and test database. An interrupted or unsafe operation preserves the valid state. |
| Tests and evidence | Use generated media, a fixture administrator, restart and a negative external-resource fixture. Capture exact outcomes. |
| Verification | Run MusicRadioServiceTest, MusicMetadataServiceTest and applicable catalog tests. Exercise AC-2 and AC-3 in the browser and verify the flag matrix. |

### Task 3 - Verify and deliver the candidate

| Field | Contract |
|---|---|
| Dependencies | Tasks 1 and 2 pass. |
| Files | Builder test report and this implementation plan. Use the Linux media report as the pattern. |
| Symbols | Branch, Test Cases, Evidence and Outcome. |
| Inspection | At 2bd0471 the website has a Linux CI image check. Builder requires a published exact-candidate report before the PR. |
| Behavior | Build the reviewed commit. Exercise Linux and Windows checks. Publish the report, open the PR and verify the merged release. |
| Invariants | Keep production Music flags unchanged. Use no A drive paths. |
| Boundary/API | Builder publish-spoke preflight, GitHub checks and actuator release readback. |
| Effects and failures | Allow the ordinary website release after CI. Stop on failed checks and resolve them before merge. |
| Tests and evidence | Record commit, image identity, fixtures, results, cleanup and deployed revision. |
| Verification | Confirm a passing report and a merged release containing the verified change for AC-4. |

## Branch

Spoke azurras/christopherbell.dev at 2bd04719a2f588b897cb1d30ec5066da5483df29. Start an isolated Music worktree from trusted current main.

## Assumptions

The Ubuntu FFmpeg package remains available with the recorded hashes. Check it during the build. The rehearsal guest has enough space for generated fixture media. Check free space before creating fixtures.

## Expected Changes

Linux website image target and tool checks, optional Music configuration, focused platform compatibility fixes, and verification evidence.

## Rollback or Recovery

Stop the disposable Music candidate and preserve the fixture database and file evidence until diagnosis ends. Restore the previous image and verify disabled startup. Revert the merged change through the usual release if required. Keep the current Windows service available during rehearsal.

## Risks

- A media file can refer to another resource. Check process and input boundaries with a generated negative fixture.
- Image dependency drift can change results. Verify the executable and library identities and both native commands.
- A metadata edit can leave an incomplete backup. Test interruption and preserve an eligible undo record.

## Outcome

[PR #1650](https://github.com/azurras/christopherbell.dev/pull/1650) merged as 2e0a0d1229b5be6d017ff79a39f073bce916ad60. Production release readback passed.

- AC-1 passed. Both targets built. The enabled Linux image rejects changed or missing tools. Disabled and Windows behavior passed.
- AC-2 passed. Signed-in catalog, artwork, playlists, byte ranges and Radio queue passed. The flag matrix preserved the existing routes.
- AC-3 passed. Metadata edit accepted JPEG artwork. A stale edit returned 409. Undo in a fresh process with the restored fixture records returned the original bytes.
- AC-4 passed. The independently reviewed candidate passed 79 focused tests and CI. The [published test report](../test-reports/2026-12-03-08-56-christopherbell-dev-run-music-and-radio-in-the-linux-website-container.md) names the candidate and records the rehearsal. The parent covers actual storage transfer and an in-place production-profile restart.

## Project

christopherbell-dev

## Plan Format

task-contract-v3
