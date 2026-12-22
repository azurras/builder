# Preserve Music when files move between filesystems: Test Report

## Story/Issue

[Approved Music revision transfer plan](https://github.com/azurras/builder/blob/d94c692ad8c68211b3045f41f588871dffb43620/docs/implementation-plans/2026-12-03-08-58-christopherbell-dev-preserve-music-when-files-move-between-filesystems.md).

## Branch

`codex/music-revision-transfer-20261203` at `e8a42a66e62dc5726a7e38c2bd9b53208d4b9abd`.

## Pass / Fail

> [!TIP]
> **4 of 4 passed** on candidate `e8a42a6`.

| # | Test case | Result | Why |
|---|---|---|---|
| 1 | Windows and ext4 transfer | ✅ PASS | Native capture and apply succeeded in both directions. The return transfer kept both verified Undo tokens. |
| 2 | Refusal and resume | ✅ PASS | A changed file was rejected before writes. The approved journal resumed from an already-applied row, and exact replay was a no-op. A stale return-token collision failed preview in Java. |
| 3 | Signed-in browser Undo | ✅ PASS | The original Undo control sent its pre-transfer token and restored exact original bytes. The destination served range playback and artwork. |
| 4 | Focused native checks | ✅ PASS | The offline tests, website architecture tests and offline Checkstyle passed. |

## Test Cases

1. Capture Windows and Linux native identities with the committed tool. Preview forward and reverse changes and compare valid and stale references.
2. Alter the copied file after preview and confirm no catalog token changes. Put one row into its reviewed after state and run the approved apply twice. Require two updates and then zero for the three-row fixture.
3. Sign into the exact website candidate. Use the normal metadata edit form and keep the Undo control open. Fence the source, copy generated files, capture and apply the mapping. Start an empty test candidate and restore its generated Music collection after readiness. Verify range playback and artwork. Click the original control and compare the restored bytes.
4. Run the focused Windows Music and transfer tests and Checkstyle.

## App / Environment

| Setting | Value |
|---|---|
| Source providers | Windows native NTFS capture and isolated Ubuntu ext4 |
| Runtime | Exact committed website JAR with an isolated, verified Linux FFmpeg image |
| Database | Generated documents only in disposable MongoDB bound to a private loopback port |
| Browser | Edge via Playwright and temporary loopback SSH relay |

## Local Run Details

- **Local command:** `gradlew.bat :website:bootJar :website:musicTransferJar -PreleaseVersion=0.0.0-dev.e8a42a66e62dc5726a7e38c2bd9b53208d4b9abd`
- **Transfer commands:** `java -jar music-transfer.jar source`, `destination`, `preview` and `apply` against the generated trees.
- **Native checks:** Isolated testMusicTransfer, checkstyleMusicTransfer and checkstyleMusicTransferTest. The website architecture tests LegacyMongoAccessBaselineTest and ModularMonolithArchitectureTest passed.
- **Cleanup:** Stopped fixture websites, databases and relays. Removed the generated playback files and test credentials.

## Data Sent

```text
Generated track, same-content copy, private backup and matching/stale revisions.
A copied file modified after preview.
A stored exact after image for one record to represent a partially applied journal.
Browser Music metadata title changed to Edited before transfer before the move.
Original signed-in Undo request with the pre-transfer token.
```

## Response Received

```text
Forward and reverse preview: Proposed changes: 3.
Partial apply replay: Newly updated records: 2. Exact repeat: Newly updated records: 0.
ext4 capture and Windows apply preserved the original revision and both verified Undo tokens.
Browser transfer: Source files: 5. Destination files: 5. Newly updated records: 4.
version=0.0.0-dev.e8a42a66e62dc5726a7e38c2bd9b53208d4b9abd
Destination 206 range and artwork passed.
Original Undo sent its source token and restored exact bytes.
```

## Evidence

- Independent review reported zero code blockers on the candidate after collision and journal durability fixes.
- Versioned queue records advanced once. The rewrite preserved the stale entry and track preferences.
- The browser recovery used a fresh test startup. Only the generated Music collection was restored after readiness. No migration or lease records were changed. The original UI Undo button was revealed after its display timer elapsed, without replacing its captured token or handler.
- First candidate 2840a22 failed three hosted architecture checks because the transfer CLI was in the website runtime. The reviewed revision split the CLI into its own JAR and Gradle tests without relaxing those checks. Both archives were inspected. The architecture suite, standalone tests, two-way rehearsal and browser Undo were rerun on the new candidate.
- The simulated partial apply used the exact reviewed after image for one row. It did not simulate physical power loss.

## Bugs / Follow-ups

The command only accepts disposable loopback test databases. The parent migration must connect it to the production writer fence and protected release procedure. A production-profile restart and an actual authority move remain outside this rehearsal.

## Document Status

complete

## Project

christopherbell-dev
