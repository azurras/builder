# Spec: Survive FFXI lofted character model over-water docks and ocean wading

- **Status:** `complete`
- **Project:** `christopherbell-dev`
- **Approval:** `char-water-spec-reviewer` (`096f0e840e0b444fda0cf5da7a0048f48ca9ffacce3c284c2259d31f1ca0ccc9`)
- **Revision:** `1e08666072bcbe96915c2a9a6c5cdfd424e61af1`
- **Last Updated:** `2026-12-21`
- **Source Repo:** `https://github.com/azurras/christopherbell.dev.git`
- **Implementation Plan:** Local working checklist (`scratch/survive-ffxi-char-water-plan.md`)
- **Proof Mode:** `runtime`

## Problem / Motivation
Three clear visual and traversal defects remain in Survive.

- `ffxi-adventurer.glb` uses bulky sphere-and-cone primitives with egg heads and dot eyes instead of slender FFXI Hume/Elvaan proportions and painted JRPG faces.
- `terrainHeight(x, z)` stops at `-0.52` for `radius >= 78`, above the `-0.66` ocean surface, so the Boat Shore pier and Fishing Bank dock sit on dry sand.
- Because the ocean only appears beyond the `82 m` terrain edge while movement clamps at `78 m`, players can never wade into the ocean water.

## Goals
- Slope `terrainHeight(x, z)` below the `-0.66` ocean plane starting at `radius = 72.5 m` so both piers extend over water and players can wade into the sea (`R-1`).
- Align ocean shore foam and beach sand splatting to the `72.5 m` shoreline (`R-2`).
- Rebuild `ffxi-adventurer.glb` in Blender with slender 7.5-head FFXI proportions, continuous lofted anatomy, split-front surcoat, layered spiky hair, and a painted face texture (`R-3`).
- Preserve existing `survive-world-art.test.js`, `app-entry-budget.test.js`, `survive-world.test.js`, and GPU disposal contracts (`R-4`).
- Pass unit tests, Java tests, and live desktop/mobile visual verification of the new FFXI character, over-water piers, and ocean wading (`R-5`).

## Non-Goals
- Add npm, `package.json`, bundlers, or runtime CDN imports.
- Modify Java backend rules, `SecurityConfig.java`, MongoDB schemas, API routes, or the `78 m` island boundary.
- Replace the wildlife `.glb` models (`ffxi-boar.glb`, `ffxi-wolf.glb`, `ffxi-bear.glb`).

## Requirements
| ID | Requirement |
|---|---|
| R-1 | Update `terrainHeight(x, z)` in `survive-world-art.js` to slope below `-0.66` at `radius = 72.5 m` down to `-1.5 m` at `80 m`. Keep both piers starting on dry shore and extending over water. Allow players to wade into knee-to-thigh-deep water (`r = 72.5..78 m`). |
| R-2 | Update `survive-three-scenery.js` so the ocean shore foam ring tracks `radius = 72.5 m` and `terrainSplatWeights` blends sandy beach across `59..69 m`. Position `fishing-boat.glb` in open water beside the Boat Shore pier head. |
| R-3 | Rebuild `ffxi-adventurer.glb` in Blender `5.3.1` using continuous lofted loops with slender 7.5-head FFXI proportions (`~1.84 m` tall). Include a split-front surcoat, cuffed boots, spiky multi-strand JRPG hair, and tapered cloak. Generate painterly `face-diffuse.png` (`256x256`) UV-mapped to the face and bind `mat_face` in `survive-three-actors.js`. |
| R-4 | Update `ART-CREDITS.md` with the exact SHA-256 digest of the rebuilt `ffxi-adventurer.glb`. Keep all existing `survive-world-art.test.js`, `survive-world.test.js`, and `app-entry-budget.test.js` assertions green. |
| R-5 | Add unit tests in `survive-three-renderer.test.js` verifying `terrainHeight < -0.66` under both piers and on the wading beach. Confirm `groundHeight` keeps piers above water. Pass `node --check`, `:website:jsTest`, and `:website:test`. Verify live `1280x800` and `390x844` views of the character, over-water docks, and ocean wading with `0` console or network errors. |

## Acceptance Criteria
| ID | Requirement | Acceptance Criterion |
|---|---|---|
| AC-1 | R-1 | `terrainHeight(0, 76) < -0.66`, `terrainHeight(-13, 75) < -0.66`, and `terrainHeight(8, 76) < -0.66`, while `groundHeight(0, 76) >= 0.80` and `groundHeight(-13, 75) >= 0.48`. Live traversal confirms both piers extend over ocean water and the player can wade into the water from the beach. |
| AC-2 | R-2 | Ocean foam laps along the `72.5 m` wet shoreline, sandy beach transitions smoothly inland, and `fishing-boat.glb` floats in open water beside the Boat Shore pier. |
| AC-3 | R-3 | Rebuilt `ffxi-adventurer.glb` and `face-diffuse.png` return HTTP `200` and render slender FFXI Hume/Elvaan proportions, painted anime-fantasy eyes/face, spiky multi-strand hair, split-front surcoat, and clean joint animations live. |
| AC-4 | R-4 | `ART-CREDITS.md` records the exact SHA-256 of `ffxi-adventurer.glb`, and `survive-world-art.test.js`, `survive-world.test.js`, and `app-entry-budget.test.js` pass. |
| AC-5 | R-5 | `node --check`, `:website:jsTest`, `:website:test`, and live desktop (`1280x800`) and mobile (`390x844`) browser checks pass on the committed candidate with `0` console errors, `0` failed requests, `0` HUD overlap, and clean server logs. |

## Verification
Run native syntax checks, JS/Java unit tests, and live isolated Chromium inspection of the rebuilt FFXI character, over-water piers, and ocean wading.

| Criterion | Strategy | Status | Observed Evidence |
|---|---|---|---|
| AC-1 | Run `survive-three-renderer.test.js` under-pier/wading elevation assertions and walk live onto both over-water docks and into the ocean. | PASS | Unit tests verified `terrainHeight < -0.66` under both piers and on the wading beach while `groundHeight` keeps piers above water. Live walkthrough confirmed over-water docks and waist-deep ocean wading. |
| AC-2 | Inspect live Boat Shore and Fishing Bank screenshots for shoreline foam alignment, sandy beach transition, and floating skiff. | PASS | Live screenshots confirmed ocean foam lapping at the `72.5 m` shoreline, sandy beach transition, and `fishing-boat.glb` floating in open ocean water beside the pier. |
| AC-3 | Verify HTTP `200` for `ffxi-adventurer.glb` and `face-diffuse.png`, and inspect close-up front and back character renders live. | PASS | Both files returned HTTP `200`. Live renders confirmed slender 7.5-head lofted FFXI proportions, painted face/eyes, split-front surcoat, cuffed boots, and cohesive layered hair. |
| AC-4 | Verify `ART-CREDITS.md` SHA-256 digest and run `survive-world-art.test.js`, `survive-world.test.js`, and `app-entry-budget.test.js`. | PASS | `ART-CREDITS.md` records the exact SHA-256 of `ffxi-adventurer.glb` (`0C9F4484...`), and `survive-world-art.test.js`, `survive-world.test.js`, and `app-entry-budget.test.js` all passed. |
| AC-5 | Run `node --check`, `:website:jsTest`, `:website:test`, and live desktop/mobile browser pass recording `AC-1..AC-5` via `record_run.py`. | PASS | `node --check`, `509/509` `:website:jsTest`, and `:website:test` (`BUILD SUCCESSFUL` on `06d91031`; `1e086660` is `.glb`/docs-only) passed. Live `1280x800` and `390x844` checks showed `0` console/network errors, `0` HUD overlap, and `0` server log errors. |

## Architecture

### Current Architecture
- `terrainHeight(x, z)` clamps at `-0.52` above the `-0.66` ocean surface out to `radius = 82 m`, leaving piers on dry sand and water unreachable within `78 m`.
- `ffxi-adventurer.glb` assembles blocky sphere/cone primitives with solid-color eyes.

```mermaid
flowchart TD
    Terrain["terrainHeight (-0.52 floor > -0.66 ocean)"] --> DryPiers["Piers on Dry Sand + Unreachable Water"]
    Primitives["Sphere/Cone Adventurer"] --> ToyLook["Blocky Proportions + Dot Eyes"]
```

### New Architecture
- `terrainHeight(x, z)` slopes below `-0.66` at `radius = 72.5 m` down to `-1.5 m` at `80 m`, placing both piers over water and enabling beach wading up to `78 m`.
- `ffxi-adventurer.glb` uses continuous lofted Blender mesh loops (7.5-head FFXI Hume/Elvaan proportions), spiky layered hair, split-front surcoat, and UV-mapped `face-diffuse.png`.

```mermaid
flowchart TD
    Terrain["terrainHeight (Waterline at r=72.5m, Seabed to -1.5m)"] --> OverWater["Over-Water Piers + Wading to r=78m"]
    Lofted["Lofted FFXI Adventurer + face-diffuse.png"] --> FFXILook["Slender 7.5-Head JRPG Silhouette"]
```

#### Impact
- Fixes over-water pier/dock placement and allows natural ocean wading without changing Java's `78 m` boundary.
- Elevates the adventurer and Waystation Keeper from blocky primitives to slender, expressive FFXI JRPG characters.

## Assumptions
- `survive-world-art.test.js` only requires `groundHeight(78, 0) < groundHeight(62, 0)` on the shore, which remains true with a deeper seabed.
- `survive-three-actors.js` keeps all existing joint names (`Torso`, `Head`, `ArmL`, `ArmR`, `HandR`, `LegL`, `LegR`, `Cloak`, `KeeperHood`, `RaiderHelm`) intact.

## Risks
- Sloping `terrainHeight` inward changes beach elevation at `r = 68..72 m`; verify pier and dock landward ramps still meet dry sand cleanly without gaps.
- Front-projected face UVs on the lofted head must align cleanly to `face-diffuse.png` without stretching eyes onto cheeks; verify in a close-up front screenshot.

## Definition of Done
- [x] Spec reviewed and approved with matching fingerprint.
- [x] `terrainHeight(x, z)`, shoreline foam, and beach sand splat updated for `72.5 m` waterline and ocean wading.
- [x] Lofted `ffxi-adventurer.glb` and painterly `face-diffuse.png` built and wired in `survive-three-actors.js`.
- [x] `ART-CREDITS.md` and `survive-three-renderer.test.js` updated.
- [x] `node --check`, `:website:jsTest`, and `:website:test` pass on the committed candidate.
- [x] Live desktop (`1280x800`) and mobile (`390x844`) visual verification confirms the new FFXI character, over-water docks, and ocean wading with bound test report.
- [x] Independent combined review returns `ready` with zero blockers.
- [x] Pull request merged via CI queue, live production revision confirmed, and completed spec published in Builder.

## Open Questions
- None.

## Implementation Notes
- Initial authority: requester reported that character models still need an FFXI silhouette, piers are not over water, and players cannot wade into the sea.
- Offline STE rules were applied because this task did not fetch the upstream ASD-STE100 skill.
- Combined reviewer (`char-water-combined-reviewer`) returned `ready` with `0` blockers on `1e08666072bcbe96915c2a9a6c5cdfd424e61af1`.
- PR `#1666` passed CI and squash-merged `1e08666072bcbe96915c2a9a6c5cdfd424e61af1` as `042af219a72c9af88303203547bd46a69be841af`.
- Production readback confirmed the live server serves `042af219a72c9af88303203547bd46a69be841af`.
- External issue closure does not apply because no source issue existed.
- Non-blocking follow-up: split `loadTex` `clamp` and `flipY` options in `survive-three-actors.js` if another clamped non-glTF texture is added.
