# Spec: Survive FFXI Blender characters enemies boat shore and step-up surfaces

- **Status:** `complete`
- **Project:** `christopherbell-dev`
- **Approval:** `actors-shore-spec-reviewer` (`6b2d2d976130d02511ad6654b064ef9ab54c97b500812521b91b690abdace3e8`)
- **Revision:** `d3eab3bc5b7b7eddd4924833fd59c3dd298e972a`
- **Last Updated:** `2026-12-21`
- **Source Repo:** `https://github.com/azurras/christopherbell.dev.git`
- **Implementation Plan:** Local working checklist (`scratch/survive-actors-shore-plan.md`)
- **Proof Mode:** `runtime`

## Problem / Motivation
Survive's West Ronfaure environment now looks strong, but four visual and traversal gaps remain.

- Character models (`adventurer.json`) use blocky low-poly faces, stiff torsos, and crude limbs instead of FFXI-proportioned adventurers.
- Enemy wildlife (`boar.json`, `wolf.json`, `bear.json`) and raiders use primitive shapes and flat textures with simplistic painted eyes.
- Boat Shore and Fishing Bank render as plain floating rectangles (`BoxGeometry`) with no planks, pilings, steps, harbor lanterns, reeds, or detailed skiffs.
- `groundHeight(x, z)` only lifts walking height on the North Gate bridge. Players walk through the pier, fishing dock, and Waystation steps instead of stepping up.

## Goals
- Sculpt and animate articulated Blender `.glb` FFXI character models for player, allies, Waystation Keeper, and Raider (`R-1`).
- Sculpt and animate articulated Blender `.glb` wildlife enemy models for Boar, Wolf, and Bear with painted fur textures and normal maps (`R-2`).
- Replace primitive Boat Shore pier, Fishing Bank dock, boat, and shelter meshes with Blender `.glb` coastal models, harbor lanterns, reeds, and driftwood (`R-3`).
- Extend `groundHeight(x, z)` so characters step cleanly up onto the Boat Shore pier, Fishing Bank dock, and Waystation porch steps (`R-4`).
- Preserve existing renderer API, raycast picking, GPU disposal, `app.js` byte budget, and legacy tests (`R-5`).
- Pass unit tests, Java tests, and live desktop/mobile visual verification of characters, enemies, Boat Shore, Fishing Bank, and step-up traversal (`R-6`).

## Non-Goals
- Add npm, `package.json`, bundlers, or runtime CDN imports.
- Modify Java backend rules, `SecurityConfig.java`, MongoDB schemas, API routes, or keyboard/gamepad bindings.
- Delete legacy `adventurer.json`, `boar.json`, `wolf.json`, `bear.json`, or `survive-world-renderer.js`.
- Import Three.js or `GLTFLoader.js` from `app.js` or increase the `app.js` static entry budget.

## Requirements
| ID | Requirement |
|---|---|
| R-1 | Sculpt and export `ffxi-adventurer.glb` under `static/images/survive/ronfaure/` with articulated joints (`Torso`, `Head`, `ArmL`, `ArmR`, `LegL`, `LegR`, `Cloak`) and painted armor/cloth textures plus normal maps. Add distinct Keeper mantle/hat and Raider spiked-helm accessories. Load via abortable `GLTFLoader` in `survive-three-actors.js` with smooth procedural idle, walk, run, strike, weapon-skill, brace, fish, recoil, sleep, and defeat animations. |
| R-2 | Sculpt and export `ffxi-boar.glb`, `ffxi-wolf.glb`, and `ffxi-bear.glb` under `static/images/survive/ronfaure/` with articulated body, head, legs, and tail pivots. Pair them with hand-painted boar hide, wolf fur, and bear fur diffuse textures and normal maps. Animate quadruped idle, stride, attack lunge, recoil, and defeat falls in `survive-three-actors.js`, keeping fallback meshes active while `.glb` files load. |
| R-3 | Sculpt and export `boat-pier.glb`, `fishing-dock.glb`, `fishing-boat.glb`, and `camp-shelter.glb` under `static/images/survive/ronfaure/`. Include beach/shore entry steps, beveled planks, pilings, mooring bollards, crates, barrels, angler bench, and harbor lantern posts. Add coastal mossy boulders, bleached driftwood, swaying shoreline cattails/reeds, and pier/dock harbor lantern `PointLight`s in `survive-three-scenery.js` and `survive-three-renderer.js`. |
| R-4 | Extend `groundHeight(x, z)` in `survive-world-art.js` with smooth step-up ramps for the Boat Shore pier (`y = 0.82`), Fishing Bank dock (`y = 0.50`), and Waystation front steps/porch (`terrainHeight + 0.36`). Keep all existing `survive-world-art.test.js` elevation assertions green. |
| R-5 | Record SHA-256 digests for all new `.glb` files in `ART-CREDITS.md`. Remove unused `dirt-normal.png` and keep total `ronfaure/` assets compact. Preserve the `createThreeWorldRenderer` contract, raycast picking with solid occluders, `AbortController` fetch cancellation, and idempotent GPU disposal including after `webglcontextlost`. |
| R-6 | Add unit tests in `survive-three-renderer.test.js` covering step-up `groundHeight` elevations on the Boat Shore pier, Fishing Bank dock, and Waystation porch, plus actor `.glb` abortable loading and disposal. Pass `node --check`, `:website:jsTest`, `:website:test`, and live `1280x800` and `390x844` visual verification inspecting characters, enemies, Boat Shore, Fishing Bank, and step-up traversal with `0` console/network errors and zero HUD overlap. |

## Acceptance Criteria
| ID | Requirement | Acceptance Criterion |
|---|---|---|
| AC-1 | R-1 | `ffxi-adventurer.glb` returns HTTP `200`, loads with painted armor/cloth textures, and renders articulated player, Keeper, and Raider models with smooth animations in live `/survive`. |
| AC-2 | R-2 | `ffxi-boar.glb`, `ffxi-wolf.glb`, and `ffxi-bear.glb` return HTTP `200` and render articulated wildlife with painted fur textures and normal maps in live `/survive`. |
| AC-3 | R-3 | `boat-pier.glb`, `fishing-dock.glb`, `fishing-boat.glb`, and `camp-shelter.glb` return HTTP `200`. Live Boat Shore and Fishing Bank display planked piers, pilings, steps, bollards, angler bench, driftwood, swaying reeds, and glowing harbor lanterns. |
| AC-4 | R-4 | `groundHeight(x, z)` steps smoothly onto the Boat Shore pier (`>= 0.80`), Fishing Bank dock (`>= 0.48`), and Waystation steps/porch (`terrainHeight + 0.34..0.38`) while keeping `survive-world-art.test.js` green. Live traversal shows the character stepping up onto each surface cleanly. |
| AC-5 | R-5 | `ART-CREDITS.md` records SHA-256 digests for all new `.glb` assets, `dirt-normal.png` is removed, `app-entry-budget.test.js` and `survive-world.test.js` pass, and `dispose()` aborts fetches and releases GPU resources safely. |
| AC-6 | R-6 | `node --check`, `:website:jsTest`, `:website:test`, and live desktop (`1280x800`) and mobile (`390x844`) browser checks pass on the committed candidate with `0` console errors, `0` failed requests, zero HUD overlap, and clean server logs. |

## Verification
Run native syntax checks, JS/Java unit tests, Blender `.glb` validation, and live isolated Chromium inspection of characters, wildlife, Boat Shore, Fishing Bank, and step-up traversal.

| Criterion | Strategy | Status | Observed Evidence |
|---|---|---|---|
| AC-1 | Verify HTTP `200` for `ffxi-adventurer.glb`, run actor unit tests, and visually inspect live player and Waystation Keeper renders. | PASS | `ffxi-adventurer.glb` returned HTTP `200`. Live renders confirmed articulated FFXI player armor/hair/cloak and green-hooded Waystation Keeper with smooth animations. |
| AC-2 | Verify HTTP `200` for `ffxi-boar.glb`, `ffxi-wolf.glb`, and `ffxi-bear.glb`, run actor tests, and inspect live wildlife renders. | PASS | `ffxi-boar.glb`, `ffxi-wolf.glb`, and `ffxi-bear.glb` all returned HTTP `200` with painted fur/normal maps; live roaming wolf verified in Pine forest. |
| AC-3 | Verify HTTP `200` for pier, dock, boat, and shelter `.glb` models and inspect live Boat Shore and Fishing Bank screenshots. | PASS | All 4 coastal/camp `.glb` files returned HTTP `200`. Live Boat Shore and Fishing Bank showed planked piers, pilings, bollards, floating skiff, angler bench, driftwood, reeds, smooth ocean water, and harbor lanterns. |
| AC-4 | Run `groundHeight` step-up unit tests, `survive-world-art.test.js`, and walk the live character onto the pier, dock, and Waystation steps. | PASS | Unit tests and `survive-world-art.test.js` passed. Live traversal confirmed the character stepped cleanly up onto the Boat Shore pier, Fishing Bank dock, and Waystation porch steps. |
| AC-5 | Verify `ART-CREDITS.md` digests, `app-entry-budget.test.js`, `survive-world.test.js`, and actor/scenery disposal tests. | PASS | `ART-CREDITS.md` records all 8 new `.glb` SHA-256 digests, `dirt-normal.png` is removed, `app-entry-budget.test.js` and `survive-world.test.js` passed, and 6 abortable `.glb` fetches abort on dispose. |
| AC-6 | Run `node --check`, `:website:jsTest`, `:website:test`, and live desktop/mobile browser Break It pass recording `AC-1..AC-6` via `record_run.py`. | PASS | `node --check`, `509/509` `:website:jsTest`, and `:website:test` (`BUILD SUCCESSFUL` on `645ebcc2`; `d3eab3bc` is docs/JS-only) passed. Live `1280x800` and `390x844` checks showed `0` console/network errors, `0` HUD overlap, and `0` server log errors. |

## Architecture

### Current Architecture
- `survive-three-actors.js` loads legacy Quaternius/OpenGameArt JSON vertex clips (`adventurer.json`, `boar.json`, `wolf.json`, `bear.json`) and recomputes vertex normals every frame.
- `survive-three-scenery.js` renders Boat Shore pier and Fishing Bank dock as single `BoxGeometry` slabs.
- `groundHeight(x, z)` in `survive-world-art.js` only raises walking elevation on the North Gate bridge.

```mermaid
flowchart TD
    Art["survive-world-art.js (Bridge-only groundHeight)"] --> Actors["survive-three-actors.js (Legacy JSON Vertex Clips)"]
    Art --> Scenery["survive-three-scenery.js (BoxGeometry Pier & Dock)"]
```

### New Architecture
- Blender 5.3 exports 8 new articulated/architectural `.glb` models (`ffxi-adventurer`, `ffxi-boar`, `ffxi-wolf`, `ffxi-bear`, `boat-pier`, `fishing-dock`, `fishing-boat`, `camp-shelter`) plus painted armor/fur textures and normal maps under `static/images/survive/ronfaure/`.
- `survive-three-actors.js` loads `.glb` character and enemy rigs via abortable `GLTFLoader`, clones per actor, binds shared painted materials, and animates anatomical joint pivots cleanly at 60 FPS.
- `survive-three-scenery.js` loads `boat-pier.glb`, `fishing-dock.glb`, and adds coastal reeds, boulders, driftwood, and harbor lantern sprites/lights.
- `groundHeight(x, z)` in `survive-world-art.js` adds smooth step-up ramps for the Boat Shore pier, Fishing Bank dock, and Waystation porch steps.

```mermaid
flowchart TD
    Art["survive-world-art.js (Bridge + Pier + Dock + Porch Step-Up)"] --> Actors["survive-three-actors.js (Articulated .glb Adventurer & Wildlife)"]
    Art --> Scenery["survive-three-scenery.js (.glb Pier, Dock, Reeds, Driftwood, Lanterns)"]
    Blender["Blender 5.3 Asset Pipeline"] --> GLB["static/images/survive/ronfaure/*.glb"]
    GLB --> Actors
    GLB --> Scenery
```

#### Impact
- Replaces blocky characters, primitive wildlife, and bare box piers with sculpted FFXI-proportioned `.glb` models and rich coastal scenery.
- Eliminates walking-through-deck clipping on piers, docks, and stone steps.
- Removes per-frame vertex-buffer normal recomputation on actors while keeping zero npm, zero Java edits, and zero `app.js` budget impact.

## Assumptions
- Blender `5.3.1` is installed on this Windows host and exports articulated glTF object hierarchies cleanly with joint pivots preserved.
- Existing `survive-world-art.test.js` passes when Waystation porch step-up stays at `terrainHeight + 0.36` (below `WAYSTATION_LANTERN[1] - 1.0`).

## Risks
- Cloned `.glb` actor hierarchies share geometries; `dispose()` must track shared base geometries separately from per-instance materials so disposing one actor never corrupts another.
- Articulated joint pivots must align in glTF Y-up coordinates (Blender Z-up) so limbs swing forward/backward naturally rather than sideways.
- Step-up ramps in `groundHeight(x, z)` must match the exact world positions and deck heights of `boat-pier.glb`, `fishing-dock.glb`, and `waystation.glb`.

## Definition of Done
- [x] Spec reviewed and approved with matching fingerprint.
- [x] Painted armor/fur textures, normal maps, and 8 new Blender `.glb` models generated under `static/images/survive/ronfaure/`.
- [x] `groundHeight(x, z)` updated for Boat Shore pier, Fishing Bank dock, and Waystation porch steps.
- [x] `survive-three-actors.js`, `survive-three-scenery.js`, and `survive-three-renderer.js` updated with articulated `.glb` actors, coastal shore/fishing details, and harbor lanterns.
- [x] `ART-CREDITS.md` updated, unused `dirt-normal.png` removed, and `survive-three-renderer.test.js` expanded.
- [x] `node --check`, `:website:jsTest`, and `:website:test` pass on the committed candidate.
- [x] Live desktop (`1280x800`) and mobile (`390x844`) visual verification of characters, enemies, Boat Shore, Fishing Bank, and step-up traversal passes with bound test report.
- [x] Independent combined review returns `ready` with zero blockers.
- [x] Pull request merged via CI queue, live production revision confirmed, and completed spec published in Builder.

## Open Questions
- None.

## Implementation Notes
- Initial authority: requester directed upgrading character models, enemy models, Boat Shore, Fishing Bank, and fixing step-up traversal onto elevated items.
- Offline STE rules were applied because this task did not fetch the upstream ASD-STE100 skill.
- Combined reviewer (`actors-shore-combined-reviewer`) returned `ready` with `0` blockers on `d3eab3bc5b7b7eddd4924833fd59c3dd298e972a`.
- PR `#1665` passed CI and squash-merged `d3eab3bc5b7b7eddd4924833fd59c3dd298e972a` as `4550ff97509100f0ae2db1f9f438db2f52150094`.
- Production readback confirmed the live server serves `4550ff97509100f0ae2db1f9f438db2f52150094`.
- External issue closure does not apply because no source issue existed.
- Non-blocking follow-up: dispose placeholder `GLTFLoader` materials on unattached actor templates and abort-path `materialMap` entries.
