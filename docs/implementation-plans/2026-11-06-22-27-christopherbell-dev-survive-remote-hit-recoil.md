# Show nearby fighters reacting to damage

## Document Status
complete

## Objective
Show a nearby adventurer recoiling after confirmed combat damage, completing the shared fight's visible exchange.

## Background
Main 012bb295 sends weapon and strike appearance but no health. The observer renders strikes and stance while incoming hits affect only the owner's pose.

## Goals
- Show one brief recoil per observed combat health loss (AC-1).
- Preserve reduced motion and compatibility with older payloads (AC-2).

## Non-Goals
| Area | Reason |
|---|---|
| Remote enemy lunges and player collapse | Separate motion work; this slice owns the receiving player's hit reaction. |

## Acceptance Criteria
| ID | Done when |
|---|---|
| AC-1 | An independent observer sees a nearby fighter recoil after damage. Duplicate updates, healing, first appearance and noncombat loss cause no recoil. |
| AC-2 | Missing health fields are safe; reduced motion suppresses recoil; strike and stance still render. |
| AC-3 | Native checks, isolated candidate Chrome proof, report, CI and live readback are recorded. |

## Inputs
- Parent: 2026-11-05-14-54-christopherbell-dev-survive-final-fantasy-xi-parity.md, ART-03.
- Inspected: SurvivePresence.Appearance, SurviveService.describePlayers, pulse reconciliation, renderer and motion tests on 012bb295.

## Branch
codex/survive-remote-hit-recoil from origin/main 012bb295.

## Assumptions
Movement requests are serialized. Health compares consecutive confirmed nearby appearances. Reconnect establishes a new baseline rather than replaying absent combat.

## Open Questions
None for this bounded motion slice.

## Design
Add confirmed health to nearby appearance only. Detect a decrease between the same survivor's consecutive combat appearances, retain its local receipt time and overlay a bounded torso recoil on strike or stance. Use the existing animation preference to suppress it. No persistent effect or new timer is needed.

| Alternative | Why not |
|---|---|
| Infer damage from another player's strike | Does not prove who took damage. |
| Add a durable hit-event collection | Unnecessary storage for a transient visual; long-hidden damage is not replayed. |

## Expected Changes
| Area | Change |
|---|---|
| Presence/service | Include current health in the existing nearby appearance. |
| Action poses/world/renderer | Validate health delta, retain receipt time and apply a bounded recoil. |
| Tests/docs | Server source-of-truth test, duplicate and invalid-payload cases, mounted-world wiring and Chrome observer proof. |

## Task Breakdown
### Task 1 - Confirm and render observed damage
Required skill: write-chris-street-style-code
| Contract | Detail |
|---|---|
| Dependencies | Current main shared strikes and local recoil |
| Files | SurvivePresence.java; SurviveService.java; survive-action-pose.js; survive-world.js; survive-world-renderer.js; associated tests and READMEs |
| Symbols | Appearance.health; receivedCombatDamage; hitRecoil |
| Inspection | Main 012bb295 source and callers described above |
| Behavior | Health loss between consecutive combat appearances starts one recoil |
| Invariants | No invented damage, rewards, save writes or repeated cue on an unchanged health update |
| Boundary/API | Additive health number in appearance, old browser ignores it and new browser tolerates absence |
| Effects and failures | Existing pulse lifecycle owns transient receipt time; disconnect drops observed players |
| Tests and evidence | Observe failing regression, then passing server and browser tests; two-context Chrome runtime |
| Verification | Java movement/service tests, all JS tests, touched JS syntax, bootJar and isolated test runtime |

## Test Plan
| AC | Check |
|---|---|
| AC-1 | Source-of-truth Java test, delta edge cases, mounted-world pulse test, normal Chrome observer capture |
| AC-2 | Missing/invalid health, noncombat/heal/duplicate cases and reduced-motion Chrome check |
| AC-3 | Published report naming exact committed build; PR and production build identity |

## Rollback or Recovery
Revert the slice. No saved schema changes.

## Risks
Observed health deltas coalesce damage between polls and omit a hit offset by healing in the same interval. This presentation slice does not claim full event playback. Sustained multiplayer performance and complete shared encounter motion remain parent-plan work.

## Implementation Log

### 2026-11-07 - Verify normal and reduced motion

- **Change:** Implemented appearance health, local receipt timing and bounded remote recoil; integrated timed fishing main 125bd326.
- **Reason:** Render only a confirmed health decrease and preserve old-server and reduced-motion behavior.
- **Impact:** AC-1 and AC-2 have local evidence on 6cebcc6b. AC-3 awaits CI and production readback. [Runtime report](../test-reports/2026-11-07-12-19-christopherbell-dev-survive-remote-hit-recoil.md)

### 2026-11-07 - Verify nearby ally damage alongside confirmed strikes

- **Change:** Integrated nearby adventurer hit feedback with confirmed local strike ownership.
- **Reason:** Shared combat must distinguish the attacking survivor from the ally who receives damage.
- **Impact:** Candidate 2eddf372 repeated confirmed ally damage and two completed patrols. The shared capture did not clearly show the fighters, so shared pose readability stays open. [Runtime report](../test-reports/2026-11-07-12-19-christopherbell-dev-survive-remote-hit-recoil.md)

### 2026-12-13 - Independent plan review

- **Change:** The independent reviewer returned ready with zero blockers for plan revision 463834f1 against main 5562cfac and [PR #1597](https://github.com/azurras/christopherbell.dev/pull/1597) at 373405a8. The current service method is describeVisiblePlayers.
- **Reason:** The last observer capture showed quarry rock in front of the fighters. AC-1 still needs an unobstructed view of the ally during a confirmed health decrease.
- **Impact:** Health changes between pulses can still combine. Verify the integrated candidate in two Chrome sessions with normal and reduced motion. Human approval remains pending.

### 2026-12-13 - Resume the shared fight

- **Change:** The requester approved published plan fd8f344 in this conversation. Merged current main 5562cfac into the PR candidate. Reviewer game_review reproduced stale damage after a hidden tab returned at e1a54ec4.
- **Reason:** The first pulse after an absence must establish a baseline. The regression recorded a false hit at 33 seconds.
- **Impact:** 54dffa41 clears nearby history and invalidates outstanding responses on hide. The returning pulse now establishes health and the next loss triggers a hit at 34 seconds. Reviewer game_review cleared 5562cfac..54dffa41 with zero blockers. Labels can persist until the next pulse. Survive Java, 494 JavaScript tests, Checkstyle and bootJar passed. The requester prefers one change at a time in the primary checkout. The temporary checkout was removed after the first patrol.

### 2026-12-13 - Production delivery

- **Change:** [PR #1597](https://github.com/azurras/christopherbell.dev/pull/1597) merged head 54dffa41 as acbeaa0e after all seven checks passed. Main image CI passed on retry after dependency resolution failed.
- **Reason:** The requester authorized controlled Linux release with backup. Windows remains disabled.
- **Impact:** Two release commands were denied before cutover. Restored the unchanged service, finished [origin recovery](2026-12-13-19-18-christopherbell-dev-recover-hyper-v-origin.md) and captured a new backup. Updated only the image and owner with writes stopped. See [delivery evidence](https://github.com/azurras/builder/blob/1759e857ff1e0879d7b62338c0e732e441ef6ac5/docs/session-memory/2026-12-13.md).

## Outcome
- AC-1 passed. Two Chrome clients completed the same patrol. A clear frame showed recoil 182 ms after the ally dropped from 6 to 3 HP.
- AC-2 passed. The reduced-motion observer retained the stance. Hidden-tab baseline and invalid-payload cases passed. See the [runtime report](../test-reports/2026-11-07-12-19-christopherbell-dev-survive-remote-hit-recoil.md).
- AC-3 passed. Native checks and [main CI](https://github.com/azurras/christopherbell.dev/actions/runs/49188428930) passed. Production served acbeaa0ed8d5708638adcd387bd9204573dc99c2. Both public hostnames returned readiness UP and HTTP 200 on /survive after redirects. The broader parent plan remains open.

## Project
christopherbell-dev

## Plan Format
task-contract-v2
