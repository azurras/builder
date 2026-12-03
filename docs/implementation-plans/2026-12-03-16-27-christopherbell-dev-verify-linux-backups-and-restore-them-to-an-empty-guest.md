# Verify Linux backups and restore them to an empty guest

## Status of Change

ready-for-execution

## Overview

> [!IMPORTANT]
> Give the operator a verified backup on C: and a repeatable restore into an empty Linux guest. Rehearse with generated data and keep the live website available.

## Problem

The Windows deployer makes a checked MongoDB archive and restores a candidate clone. The Linux rehearsal has demonstrated individual restore steps. It lacks one supported operation that binds the database, files and verified release to a protected backup outside the VM.

## Goals

- Capture a consistent database and file backup from a fenced fixture (AC-1).
- Encrypt and verify the backup on C: (AC-2).
- Restore to an empty isolated guest and prove the result (AC-3, AC-4).

## Non Goals

This change does not fence production writers, restore a live database, activate Linux, or change ingress. It defines and rehearses the backup and restore operations against stopped fixtures. Authority handoff and live key setup remain in the parent plan.

## Requirements

- AC-1. From a stopped-writer fixture, capture the full logical database and explicit durable file roots. Record the expected release, schema direction, file inventory and database inventory. Detect any change during capture. Preserve the prior verified backup on failure.
- AC-2. Store an encrypted bundle and separately protected receipt on C: outside the VM. Bind the receipt to the ciphertext digest, backup ID and verified recipient. Reject corruption, substitution and an unavailable recovery key.
- AC-3. Restore only to a newly created, empty, isolated target. Verify the archive, namespaces, BSON documents, index definitions, file content, metadata and required deployment identities before starting the app. Reject an occupied or unintended target.
- AC-4. Rehearse loss of the original guest state. Recover generated fixtures from only C: ciphertext and separate key custody. Check a unique database and file marker, startup identity and report evidence. Record elapsed time and measured storage. Keep production data out of the exercise.

## Design

Reuse the Windows contract for nonempty Mongo archives, SHA-256, restore dry run, exact namespace allowlists, isolated candidate checks and retained prior backups. Use the repository domain manifest to scope Mongo inventory. Compare exact collection names, document counts, typed content digest, index options and relevant collection options. Use a deterministic document order. Record Mongo server and feature compatibility versions and database tools identity. Use compatible versions for the restore.

Require proof from the fixture supervisor that the app, schedulers and worker are stopped. Do not infer a fence from idle requests. Record the fixture instance and backup ID. Compare source inventories before and after capture. Stop on an unexplained difference. Document the integration point for the parent production fence.

Create a versioned manifest for the generated visible and private file roots. Use no-follow paths and a bounded allowlist. Record bytes, SHA-256, timestamps, expected ownership and permissions. Keep archive staging private and bound its capacity. Exclude credentials from console output. Include required secret references and recovery instructions. Use generated secret material only for fixture coverage.

Encrypt to a pinned recipient in a dedicated GnuPG keyring. Keep the decryption key outside the source and restore containers. Transfer ciphertext over the existing protected SSH path into a unique staging file on C:. Validate the hash from an independent source and flush it before no-overwrite publication. Keep a separately protected receipt with the expected ID, release, ciphertext digest, signer or trusted transfer identity, and recipient fingerprint. Verify the receipt and ciphertext before unsealing. Reject archive paths outside the manifest, links, duplicate entries and unbounded expansion.

Create a new target Mongo instance and generate its restore database name. Check loopback address, non-production port, server identity, empty state and exact target allowlist. Scope both dry run and real restore to the expected namespace. Do not use automatic overwrite. Compare inventories before admitting a verified candidate. When using the exact test profile, start on pristine MongoDB. Restore only approved generated fixtures after readiness if needed for signed-in checks. Keep actual production-profile startup with genuine migration state in the parent rehearsal.

## Decisions

- Use a logical Mongo archive because the existing Windows deployer already uses this portable format.
- Store the selected backup on C: outside the VM, as approved. Use no A drive paths.
- Use GnuPG with a pinned recipient for confidentiality. Trust the separately protected receipt for authenticity and restore selection.
- Keep the first new command fixture-only. A later plan wires production fence authority and key custody into deployment.
- Retain the previous verified backup. Retention expiry and scheduling remain in the parent plan.

## Open Questions

None.

## Verification

- AC-1. Stop the fixture writer. Create both a database marker and file marker before the fence. Simulate changed and missing input. Require exact manifest and archive validation before publication.
- AC-2. Read the completed ciphertext back from C:. Compare SHA-256, recipient and receipt. Try changed ciphertext, a different valid encrypted envelope and an unavailable decryption key. Require each to stop before restore and keep the previous verified backup.
- AC-3. Start an isolated target with compatible Mongo version. Try an occupied target and a wrong namespace. Restore into the empty target and compare typed records, indexes, file bytes and ownership. Require deliberate removal of a record or index to fail comparison.
- AC-4. Remove the generated source services and staging files. Restore from C: with independently supplied fixture key custody. Run the exact website candidate on its permitted fixture startup path. Record time, peak staging bytes, marker comparisons, success and cleanup. Publish the candidate report before the PR.

## Implementation Notes

### 2026-12-03 - Record independent Linux backup plan review

- **Change:** Independent review returned ready with zero blockers on plan blob 767d205362bd4ace304eefc994374f34f61cd7a6.
- **Reason:** The plan binds encrypted C: storage to the verified source and constrains restore to a disposable new target.
- **Impact:** Publish the protected receipt only after ciphertext readback. Treat an interrupted ciphertext-only copy as incomplete. Record the empty-target restore separately from the guarded fixture application startup.

## References

- [Parent Linux migration plan](2026-11-30-09-41-christopherbell-dev-move-production-to-linux-containers.md).
- [Current Windows backup procedure](https://github.com/azurras/christopherbell.dev/blob/2e0a0d1229b5be6d017ff79a39f073bce916ad60/docs/operations/mongodb-backup-restore.md).
- [MongoDB restore reference](https://www.mongodb.com/docs/database-tools/mongorestore/).
- [GnuPG operational commands](https://www.gnupg.org/documentation/manuals/gnupg/Operational-GPG-Commands.html).

## Tasks Instructions

### Task 1 - Capture a fenced fixture

Required skill: write-chris-street-style-code

| Field | Contract |
|---|---|
| Dependencies | Disposable compatible MongoDB, generated files and a controlled fixture supervisor. |
| Files | ops/production/linux and docs/operations/mongodb-backup-restore.md. Use Windows Production.Common.psm1 and Production.Operations.psm1 as references. |
| Symbols | New-ProductionBackup, Get-ProductionMongoCollectionInventory, DomainCollectionManifest and new Linux backup manifest. |
| Inspection | At 2e0a0d1 Windows creates a logical archive and checksum. Linux has no joined backup command. |
| Behavior | Capture an exact dry-run verified archive and file manifest after the fixture fence. |
| Invariants | Preserve source, prior backup, indexes, timestamps and expected ownership. |
| Boundary/API | Fixture supervisor fence, explicit roots, exact Mongo scope and protected staging. |
| Effects and failures | Read fixture inputs. Write only the private staging area. Stop on changed input or insufficient space. |
| Tests and evidence | Verify positive capture and watched writer, hash, namespace and missing file failures. |
| Verification | Prove AC-1 with generated data, exact hashes and pre/post comparison. |

### Task 2 - Publish the encrypted backup on C

Required skill: write-chris-street-style-code

| Field | Contract |
|---|---|
| Dependencies | Task 1 supplies checked archive and manifest. |
| Files | ops/production/linux, the protected Windows transport helper and the backup runbook. |
| Symbols | Backup ID, recipient fingerprint, ciphertext digest, completion receipt and no-overwrite publication. |
| Inspection | The parent records the C: backup choice. The isolated guest has GnuPG and an existing pinned SSH connection. |
| Behavior | Encrypt in private staging. Transfer and verify ciphertext. Commit receipt and archive without overwriting an earlier backup. |
| Invariants | Keep recovery key outside the source guest. Publish no plaintext or credential content. |
| Boundary/API | Checked ciphertext, trusted digest delivery and separately protected C: custody receipt. |
| Effects and failures | Write new encrypted artifacts only. Preserve old evidence on interruption. |
| Tests and evidence | Test corruption, replacement, duplicate backup ID and missing key. |
| Verification | Record readback and negative cases for AC-2. |

### Task 3 - Restore and verify from a clean target

Required skill: write-chris-street-style-code

| Field | Contract |
|---|---|
| Dependencies | Tasks 1 and 2 pass. |
| Files | ops/production/linux, MongoDB restore runbook, Builder report and parent migration plan. |
| Symbols | mongorestore, candidate namespace allowlist, V015, image revision and fixture marker. |
| Inspection | At 2e0a0d1 Windows restores isolated candidates and validates deployment SHA. The exact test profile requires a pristine database at startup. |
| Behavior | Use only C: ciphertext and independent recovery credentials to restore a blank Linux target. Verify the full restored boundary before service checks. |
| Invariants | Keep production fenced from the fixture environment. Never fabricate migration history or overwrite an occupied target. |
| Boundary/API | Generated instance identity, authenticated backup manifest, isolated restore and guarded candidate startup. |
| Effects and failures | Create only a disposable target. On failure leave it unadmitted and preserve evidence. |
| Tests and evidence | Check restored documents, indexes, files, identities, a signed-in fixture check, real elapsed time and cleanup. |
| Verification | Run AC-3 and AC-4. Publish exact committed runtime evidence before PR and verify delivery. |

## Branch

Spoke azurras/christopherbell.dev at inspected revision 2e0a0d1229b5be6d017ff79a39f073bce916ad60. Use an isolated branch from current main after approval.

## Assumptions

The rehearsal guest has enough capacity for a bounded synthetic dataset. Check before capture. Protected C: storage and recovery credentials are available independently of a disposable source guest. Prove both in Task 2.

## Expected Changes

Fixture backup, encrypted transfer and restore commands, failure fixtures and a backup and restore runbook. Keep production writer controls and automation outside this change.

## Rollback or Recovery

Keep the source authority and earlier verified backup available. Stop the fixture attempt on any mismatch. Remove only the exact generated target when authorized. Verify the prior backup and repeat with a fresh target. A production restore still requires the parent procedure.

## Risks

- Mutation during capture can make a consistent-looking but mixed backup. Require the supervisor fence and compare the full inventories again.
- An accessible decryption key defeats protection. Keep private key custody outside source guest storage and command logs.
- An incorrect restore target can damage data. Require an empty instance, exact namespace and independent instance identity before writing.

## Outcome

Pending.

## Project

christopherbell-dev

## Plan Format

task-contract-v3
