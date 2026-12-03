# Preserve Music when files move between filesystems

## Status of Change

complete

## Overview

> [!IMPORTANT]
> Preserve Music playback, queued Radio and valid metadata undo when the migration copies files to a new filesystem. Verify the move in both directions with generated fixtures.

## Problem

MusicFileRevision hashes the filesystem file key, size and modified time. A copy can keep every byte but obtain a new file key. Existing catalog rows, queue entries and pending undo records can then refer to a revision that the new volume cannot serve.

## Goals

- Prove the identity and revision of unchanged files on each side of the transfer (AC-1).
- Preserve valid playback and undo. Preserve pre-existing conflicts and retention (AC-2).
- Recover safely after a partial reconciliation and support both transfer directions (AC-3, AC-4).

## Non Goals

This change does not move live traffic, read production Music, or write a production database. The parent plan owns writer fencing, verified backups, storage transfer and activation. The existing Music revision format stays in place.

## Requirements

- AC-1. On both filesystems, capture stable file hashes and native Music revisions under the parent writer fence. Reject ambiguous paths, linked or replaced files, missing eligible backups and unexpected changed content. A preview identifies all proposed changes without writing to the database or files.
- AC-2. Update only Music references that matched the observed source revision before transfer. Keep track IDs, playlist ordering, Radio position and sequence, audit history, edit status, backup bytes and expiry. An Undo action opened before transfer still works during its original eligibility period. Stale, missing, expired and undone records keep their conflict or terminal behavior.
- AC-3. Apply the reviewed mapping only with a matching transfer identifier and stopped destination writers. Resume safely after an interruption. Stop on a changed database row, file or manifest. A repeated completed apply has no additional effect.
- AC-4. Rehearse forward transfer, reverse transfer and empty-target recovery with the committed tools. Prove playback, queued and current Radio state, artwork and eligible undo. Publish the report before opening the PR and verify the merged release. The real transfer requires separate authorization.

## Design

Reuse MusicFileRevision with a retained file handle and the existing rooted filesystem boundary. Build source and destination inventories with the native Java runtime on each side. Pair entries by durable track ID and exact relative path. Record size, complete SHA-256, revision and stable identity observations. Check before and after hashing. Windows may return a null BasicFileAttributes file key. Preserve that value when calculating the existing application token. Establish the independent transfer identity from the file ID and volume identity on a held Windows handle. Reuse the Windows native boundary. On Linux, use the stable filesystem key. Reject missing transfer identities or aliases. Record the protected Music backup and artwork files needed for existing references. Validate the recorded backup checksum and read access before accepting eligible undo.

Make reconciliation an offline operations command. Bind the preview to the database identity, source and destination inventories and parent transfer fence. Require an independent digest and approved transfer ID for apply. Store the inventory and journal under the protected C drive backup root or inside the disposable guest. Report counts and digest values. Keep the same logical Mongo schema and domain envelopes.

Inspect current and pending catalog tokens separately. Update a token only when it matched the source file under the fence. Preserve catalog index status and failure data. Verify existing artwork bytes and retain the prior cache key when it still names those bytes. Update playable queue entries and current station state only if their references were eligible at source. Preserve current Radio timestamps, duration, position and sequence. Keep historical events and original edit tokens as evidence. For a still-eligible applied edit, verify the checksum-bound backup and change the replacement token. Keep its prior replacement token in an optional, bounded list on that same edit. Only the offline reconciliation can add a value. Preserve prior verified entries through a return transfer. Stop before exceeding the list limit. Leave older edits, stale references and expiry unchanged. An unresolved PREPARED edit blocks transfer. Before the final fence, wait for normal expiry cleanup or use a separately reviewed recovery of the source. Take a new inventory after resolution.

The existing Undo endpoint accepts the current token or a verified prior replacement token on the same eligible edit. Resolve the request token again under the edit lock. Compare the current replacement token, catalog token, disk token and backup checksum before writing. An alias permits only Undo for its original edit. Changes to title, artwork or other records retain exact-token checks. Deploy and verify this compatible application behavior on both sides before a transfer. Absence of prior tokens preserves behavior for existing records.

Plan conditional writes against the exact before images of the affected domain documents. Preserve schema metadata and optimistic versions according to the existing domain repository contract. Record expected before and after values in the journal before applying writes. On retry accept only a known before or after value. Keep writer admission fenced until the entire mapping and unaffected state have been verified. Perform reverse transfer using a fresh source inventory of the active side so new writes and pre-existing conflicts remain valid.

## Decisions

- Use the existing file revision formula. Changing it would alter normal stale-file detection across both runtimes.
- Match complete content hashes. Files with equal sizes or timestamps can have different contents.
- Preserve historical Radio and metadata records. Those records describe prior activity and do not authorize playback or undo.
- Use a scoped offline journal and conditional writes. A long multi-document transaction is not required while destination writers are fenced.
- Use fixture databases and generated files for all development checks. Production cutover owns the real backup and write authority.

## Open Questions

None.

## Verification

- AC-1. Generate and transfer files between Windows and the Ubuntu guest. Confirm a representative unchanged file has equal content and a changed native token. Exercise replaced, edited, linked, case-colliding and missing inputs. Check that preview performs no writes.
- AC-2. Seed valid and stale catalog, queue, current Radio and edit records through normal services. Include an eligible backup, an expired edit, an undone edit, a stale entry and an interrupted edit. Verify the exact accepted fields and check untouched fields separately. Keep an existing Undo control open across the transfer. Click it against the destination using its original token. Reject that token for another edit, after expiry or after a file change.
- AC-3. Interrupt after journal publication, after an individual update and before final verification. Restart, repeat and compare post-state digests. Change an input row or file after preview and require a fail-closed stop.
- AC-4. Exercise the committed tool and signed-in website on generated Windows and Linux fixtures. Rehearse return transfer and restore onto a clean target. Save an exact-candidate report, pass CI and verify release readback.

## Implementation Notes

### 2026-12-03 - Record independent review of Music revision preservation

- **Change:** Independent review found an open browser Undo action would send the pre-transfer token. The plan now preserves that action with a verified token scoped to the same edit. The reviewer returned ready with zero blockers on plan blob 57a525d57dcd157dab42e0f9697beb7723946e73 against 2bd0471.
- **Reason:** Undo must retain current catalog, disk, backup and expiry checks after a transfer. The review also confirmed explicit source resolution for interrupted edits.
- **Impact:** The plan is ready for implementation approval. Test the open Undo control across the transfer and keep the existing migration guard in place.

### 2026-12-03 - Record Windows and ext4 identity observations

- **Change:** A generated Windows file returned a null Java file key. The ext4 copy returned a key with the same 37 bytes and modification timestamp. The plan now separates the application revision from the native transfer identity.
- **Reason:** The existing token formula must remain compatible when Java returns null. A retained Windows handle can prove the native volume and file ID used to bind the hashed bytes.
- **Impact:** The independent reviewer returned ready with zero blockers on plan blob 2641b331d4c23b008ce6f872164b8f22eefc2c2e. Bind the native identity and bytes to the same handle in implementation.

### 2026-12-03 - Record Music transfer implementation approval

- **Change:** Christopher approved the published Music transfer plan at Builder revision eff371d.
- **Reason:** The independent review returned ready with zero blockers after the Windows file identity clarification.
- **Impact:** Begin isolated implementation and rehearsal with generated files. Production transfer remains separately authorized.

### 2026-12-03 - Record merged Music transfer and Windows release hold

- **Change:** PR #1651 merged as b89095146f7a6e2c97243ae5e18a7d9a06bff0dd after the separate CLI artifact passed CI. Post-merge CI passed.
- **Reason:** The initial hosted run rejected direct Mongo access in the website archive. The verified follow-up packaged the command separately and retained the architecture rules.
- **Impact:** The standard Windows status reports CHECK_FAILED and PROTECTED_PRECONDITION before release validation. The live website reports healthy on the prior release. Production readback remains pending. A read-only Windows elevation prompt was opened to identify the protected check.

### 2026-12-03 - Verify the deployed Music transfer revision

- **Change:** Restored the guarded Windows deployment root ACL to SYSTEM and Administrators. The extra entry belonged to the operator account. Confirmed the website runs as SYSTEM and verified the configured root, lock directory and TARGET_ACTIVE schema marker.
- **Reason:** The exact ACL admission check blocked the automatic rollout before release validation.
- **Impact:** The automatic deployer recovered. Production readback confirmed b89095146f7a6e2c97243ae5e18a7d9a06bff0dd. The Music transfer operations remain scoped to disposable fixture rehearsal.

## References

- [Parent Linux migration plan](2026-11-30-09-41-christopherbell-dev-move-production-to-linux-containers.md).
- [Music and Radio Linux rehearsal](../test-reports/2026-12-03-08-56-christopherbell-dev-run-music-and-radio-in-the-linux-website-container.md).
- [Inspected website revision](https://github.com/azurras/christopherbell.dev/tree/2bd04719a2f588b897cb1d30ec5066da5483df29).

## Tasks Instructions

### Task 1 - Capture provable file revisions

Required skill: write-chris-street-style-code

| Field | Contract |
|---|---|
| Dependencies | Approved migration scope and fixed native replay fixtures. |
| Files | website/src/main/java/dev/christopherbell/music/catalog/MusicFileRevision.java, music/playback/MusicPlaybackService.java, sharedfolder/fs and neighboring operation entry points. |
| Symbols | MusicFileRevision.observe, playback held-handle validation, MusicTrack.path and metadata backup checksum. |
| Inspection | At 2bd0471 the token includes JVM fileKey text and millisecond modification time. A generated file returned a null Java key on Windows and a non-null key on ext4. Windows native file IDs remain a separate identity requirement. |
| Behavior | Generate bounded, durable revision inventories without starting the website. Hash complete source and destination files. |
| Invariants | Do not follow links, cross unexpected mounts, or accept incomplete inventory evidence. Use no A drive paths. |
| Boundary/API | Consume approved roots and track paths. Return a protected versioned manifest and redacted result. |
| Effects and failures | Only the protected inventory output is written. An unsafe or changing file stops verification. |
| Tests and evidence | Compare true Windows and ext4 observations on generated files. Include copied, altered, renamed and linked inputs. |
| Verification | Run native boundary tests and a real two-filesystem capture for AC-1. |

### Task 2 - Reconcile eligible domain references

Required skill: write-chris-street-style-code

| Field | Contract |
|---|---|
| Dependencies | Task 1 supplies verified inventories and a reproducible token comparison. |
| Files | MusicTrack.java, MusicQueueState.java, MusicRuntimeStateDocument.java, MusicRadioService.java, MusicMetadataEdit.java, MusicMetadataService.java and existing domain envelope helpers. Use the domain migration scripts and tests for evidence patterns. |
| Symbols | observedToken, pendingObservedToken, queue and radio payloads, replacementObservedToken, prior verified replacement tokens and backupSha256. |
| Inspection | At 2bd0471 the music collection holds distinct catalog, playlist, runtime, metadata edit and audit kinds. Live playback compares tokens. History stores tokens for evidence. |
| Behavior | Preview exact conditional changes. Apply with a scoped recovery journal only after matching the protected preview and writer fence. |
| Invariants | Preserve stale checks, edit expiry, backup checksum, stable IDs and unrelated payload data. Resolve PREPARED edits before reconciliation. Accept a verified prior token only for Undo on the edit that owns it. |
| Boundary/API | Offline operations command with explicit fixture or transfer scope. Use read-only preview and gated apply modes. Retain the existing signed-in Undo route and request shape. |
| Effects and failures | Write permitted token fields and durable journal progress only. Reject unknown current state and retain recovery evidence. |
| Tests and evidence | Compare before and after documents. Interrupt each write boundary and replay. Include stale rows, altered files, expiry and unrelated kinds. |
| Verification | Use disposable MongoDB and exact changed-field assertions for AC-2 and AC-3. |

### Task 3 - Verify both directions through the website

| Field | Contract |
|---|---|
| Dependencies | Tasks 1 and 2 pass. |
| Files | Generated library, scoped restore artifacts, Builder report and parent migration plan. |
| Symbols | Music stream, catalog, queue, Radio snapshot and metadata undo endpoints. |
| Inspection | At 2bd0471 the website checks stream and undo revisions against current files. The exact test profile requires empty MongoDB at startup. |
| Behavior | Start verified Windows and Linux candidates with isolated fixture state. Move forward, reverse and restore to an empty target. |
| Invariants | Keep V015 protections. Use a scoped generated fixture restore after guarded test startup, or a supported isolated profile with genuine migration state. Keep live writers stopped outside the fixture. |
| Boundary/API | Signed-in site and exact worker tools. Retain the parent authorization boundary. |
| Effects and failures | Only generated files and disposable databases change. Keep evidence if a run fails. |
| Tests and evidence | Check stream bytes, artwork, stable IDs, queue order, current Radio and valid and stale undo after each path. |
| Verification | Publish the exact-candidate report and verify CI and release readback for AC-4. |

## Branch

Spoke azurras/christopherbell.dev. Inspected revision 2bd04719a2f588b897cb1d30ec5066da5483df29. Start an isolated worktree from current origin main after approval.

## Assumptions

The parent plan can stop every writer before the final capture. Use the fixture fence in development. Require the real fence evidence before transfer. The filesystem providers expose stable native identities even when Java BasicFileAttributes has no file key. Verify the held-handle identity and the separate application token on each platform in Task 1.

## Expected Changes

A native Music inventory operation, fenced reconciliation preview and apply operations, recovery tests and a documented rehearsal. The website accepts existing records without the optional prior-token field. No automatic database migration is required.

## Rollback or Recovery

Keep the destination fenced if reconciliation stops. Compare the journal and actual before or after state. Resume only when all evidence matches. If verification cannot finish, restore the last verified database and file pair using the parent procedure. If destination authority was committed, use the parent post-transfer recovery path and a fresh reverse inventory.

## Risks

- Reusing a stale inventory can authorize the wrong revision. Bind it to the fence, files and reviewed database state.
- Updating historical or stale references can hide conflicts. Compare current references independently and keep audit payloads intact.
- Publishing a partially reconciled destination can skip tracks or invalidate undo. Keep writers fenced until all records verify.

## Outcome

[PR #1651](https://github.com/azurras/christopherbell.dev/pull/1651) merged as b89095146f7a6e2c97243ae5e18a7d9a06bff0dd. The automatic Windows release passed production readback.

- AC-1 passed. Windows and ext4 captured matching content and distinct native identities. The modified copy was refused before writes.
- AC-2 passed. The rehearsal preserved stale references and kept an already-open Undo action usable. Undo restored the exact original bytes.
- AC-3 passed. The journal resumed from an exact after image. A second apply updated zero records. Return-volume token collisions failed preview.
- AC-4 passed. Forward, reverse and isolated restore checks passed with the separately packaged command. The [runtime report](../test-reports/2026-12-03-16-25-christopherbell-dev-preserve-music-when-files-move-between-filesystems.md) records committed evidence and remaining production integration.

## Project

christopherbell-dev

## Plan Format

task-contract-v3
