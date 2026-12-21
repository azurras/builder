# Spec: Survive Three.js West Ronfaure graphics rework

- **Status:** `complete`
- **Project:** `christopherbell-dev`
- **Approval:** `threejs-spec-reviewer` (`b0383e30c9f76c0b08f3d5586c025cd50156996c975384a0518215e9a9745aab`)
- **Revision:** `2023e2bf78cbbdd686eb34b8c6f3d26ce7f06ed0`
- **Last Updated:** `2026-12-21`
- **Source Repo:** `https://github.com/azurras/christopherbell.dev.git`
- **Implementation Plan:** Local working checklist (`scratch/survive-threejs-plan.md`)
- **Proof Mode:** `runtime`

## Problem / Motivation
Survive's custom WebGL renderer lacks real shadow maps, directional surface normals, instanced vegetation, and layered scenery depth.

- The terrain, trees, buildings, and actors render with flat vertex tinting instead of shaded normal-lit surfaces and soft cast shadows.
- Steep terrain slopes show stretched grass instead of mossy rocky cliff faces.
- Sparse procedural trees and blades lack the towering pine forests, swaying wild grass, and distant misty ridge lines of West Ronfaure.
- Custom post-free rendering lacks ACES Filmic tone mapping and soft PS2-era atmospheric bloom.
- Migrating to a vendored Three.js module delivers real lighting, shadows, instancing, raycast picking, and bloom without npm or CDN dependencies.

## Goals
- Vendor self-hosted Three.js `0.169.0` and its MIT license under `/js/vendor/` with zero npm or CDN dependency (`R-1`).
- Render West Ronfaure atmosphere with soft shadows, hemisphere bounce, tone mapping, painterly sky, mist, distant mountains, and soft bloom (`R-2`).
- Build West Ronfaure terrain (`terrainHeight`), cliffs, swaying grass, towering pines, San d'Orian ruins, waystation, bridge, and animated water (`R-3`).
- Render normal-lit Three.js actors, gear, wildlife, shelters, boats, target ring/chevron, ambient motes, and strike flashes (`R-4`).
- Preserve the existing renderer API, `{ project }` return, raycast picking, WebGL fallback, and GPU cleanup (`R-5`).
- Pass unit tests, syntax checks, Java tests, and live desktop and mobile browser visual verification (`R-6`).

## Non-Goals
- Add npm, `package.json`, bundlers, transpilers, or runtime CDN imports.
- Install Blender or replace the baked JSON animation clips (`adventurer.json`, `boar.json`, `wolf.json`, `bear.json`).
- Delete legacy `survive-world-renderer.js`, `survive-world-art.js`, `survive-world-materials.js`, or `survive-world-actors.js` files.
- Modify Java backend rules, `SecurityConfig.java`, MongoDB schemas, API routes, or keyboard/gamepad bindings.
- Import Three.js from `app.js` or increase the `app.js` static entry budget.

## Requirements
| ID | Requirement |
|---|---|
| R-1 | Vendor Three.js `0.169.0` as `website/src/main/resources/static/js/vendor/three.module.min.js` and its license as `website/src/main/resources/static/js/vendor/three-MIT.txt`. Record the SHA-256 digest in `ART-CREDITS.md`. Load Three.js only from `survive-three-*.js` modules so `app.js` stays within its budget. |
| R-2 | `survive-three-renderer.js` must configure `PCFSoftShadowMap`, `ACESFilmicToneMapping`, `SRGBColorSpace`, and phase lighting (`DAY`, `DUSK`, `NIGHT`). Include hemisphere bounce, directional shadows following the player, and campfire/lantern point lights. Add `FogExp2`, sky dome shader, mountain ring, and a custom half-res `WebGLRenderTarget` bloom pass with direct-render fallback. |
| R-3 | Export `terrainHeight` and `streamCenter` from `survive-world-art.js`. `survive-three-scenery.js` must build a `128x128` terrain covering `-82..82` m using `terrainHeight(x, z)` so the stream passes under the bridge, while actors use `groundHeight(x, z)`. Blend rocky cliffs where `normal.y < 0.84`. Add Canvas textures, instanced Ronfaure pines, oaks, swaying grass frozen under reduced motion, beveled North Gate, Waystation, bridge, campfire, docks, rocks, and animated water. |
| R-4 | Export `paintAdventurerFace` and `paintAdventurerGear` from `survive-world-materials.js`. `survive-three-actors.js` must draw shadow-casting normal-lit actors from baked JSON clips and atlas with fallback meshes during loading. Include weapons, fishing line/bobber, stances, recoils, defeat falls, shelters, boats, target ring, and bobbing chevron. Color chevron cyan when locked, crimson engaged, and gold ready. Freeze motes, flashes, and chevron under reduced motion. |
| R-5 | `survive-world.js` must default to `createThreeWorldRenderer` while keeping `rendererFactory` injectable. Preserve 12-arg `draw(...)` returning `{ project(point) -> { x, y, visible } }` via `cameraMatrix` and `projectPoint` (`w > 0`). Raycast solid occluders and pickable actors while excluding VFX, chevron, ring, motes, sky, water, and flame. Abort fetches and release GPU resources safely on `dispose()`, including after `webglcontextlost`. |
| R-6 | Add `survive-three-renderer.test.js` covering lighting presets, terrain cliff slope coloring, chevron colors, pick exclusion, and vendor importability in Node. Pass `node --check`, `:website:jsTest`, `:website:test`, and live browser checks at `1280x800` and `390x844` with zero console or network errors. |

## Acceptance Criteria
| ID | Requirement | Acceptance Criterion |
|---|---|---|
| AC-1 | R-1 | `js/vendor/three.module.min.js` and `js/vendor/three-MIT.txt` exist locally, return HTTP `200`, and `ART-CREDITS.md` records the SHA-256. `node --check` and `app-entry-budget.test.js` pass. |
| AC-2 | R-2 | Live `/survive` renders directional shadows, hemisphere lighting, ACES tone mapping, sky dome with sun/moon and clouds, `FogExp2` mist, distant mountain ring, and custom half-res bloom. Direct-render fallback works if bloom render targets fail. |
| AC-3 | R-3 | Terrain uses `terrainHeight(x, z)` across `-82..82` m with the stream open beneath the bridge and rocky cliffs on steep slopes. Ronfaure pines, oaks, swaying grass, North Gate arch, Waystation, bridge, campfire, docks, and animated water render. Reduced motion freezes grass sway, water drift, and flame flicker. |
| AC-4 | R-4 | Adventurer (with painted face/gear), keeper, wildlife, weapons, shelters, and boats cast shadows and receive lighting. Target chevron turns cyan when locked, crimson when engaged, and gold when ready. Motes, chevron motion, and strike flashes pause under reduced motion. |
| AC-5 | R-5 | `survive-world.js` defaults to `createThreeWorldRenderer` and keeps all existing `survive-world.test.js` tests green. Raycast picking ignores VFX, chevrons, ring, motes, sky, water, and flame while honoring solid occlusion. `project()` guards behind-camera points (`w > 0`) and `dispose()` releases resources safely including after context loss. |
| AC-6 | R-6 | `survive-three-renderer.test.js`, `:website:jsTest`, and `:website:test` pass on the candidate. Live desktop (`1280x800`) and mobile (`390x844`) browser checks show `0` console errors, `0` failed requests, zero HUD overlap, and clean server logs. |

## Verification
Run native syntax checks, JS/Java unit tests, and live isolated Chromium verification with visual screenshot review.

| Criterion | Strategy | Status | Observed Evidence |
|---|---|---|---|
| AC-1 | Verify `three.module.min.js` and `three-MIT.txt` exist, run `node --check`, `app-entry-budget.test.js`, and HTTP `200` check on live candidate. | PASS | Both files exist under `static/js/vendor/`, return HTTP `200`, `node --check` and `app-entry-budget.test.js` passed, and SHA-256 is recorded in `ART-CREDITS.md`. |
| AC-2 | Run `survive-three-renderer.test.js` lighting/fog preset checks and visually inspect live desktop/mobile screenshots for sky, shadows, mountains, mist, and bloom. | PASS | Preset tests passed. Live desktop/mobile renders show soft shadows, hemisphere bounce, ACES tone mapping, sky sun/clouds, mountain ring, mist, and half-res bloom. |
| AC-3 | Run `survive-three-renderer.test.js` terrain cliff slope check and visually inspect live `/survive` screenshots for Ronfaure pines, grass, gate, waystation, bridge, and water. | PASS | Stream/cliff tests passed. Live sunset render shows clear North Gate road, interlocking 15-voussoir arch, timber bridge, glowing Waystation, scalloped pines, and grass blades. |
| AC-4 | Run `survive-three-renderer.test.js` target chevron color and VFX assertions plus live `/survive` actor/shadow/target interaction checks. | PASS | Chevron color tests passed. Live run showed normal-lit shadow-casting adventurer with slate-navy cape, glowing lantern/fireflies, and cyan target diamond/ring on `Waystation Keeper`. |
| AC-5 | Run `survive-three-renderer.test.js` pick-exclusion and dispose checks, existing `survive-world.test.js`, and live browser click-picking, camera, and nameplate alignment checks. | PASS | `survive-three-renderer.test.js` verified `createThreeActors` and `createThreeScenery` pick/occluder exclusion, fetch abort, and idempotent `dispose()`. Existing `survive-world.test.js` and live picking/nameplates passed. |
| AC-6 | Run `node --check`, `:website:jsTest`, `:website:test`, and live desktop/mobile browser Break It pass recording `AC-1..AC-6` via `record_run.py`. | PASS | `node --check`, `508/508` `:website:jsTest`, and `:website:test` passed. Live desktop (`1280x800`) and mobile (`390x844`) checks showed `0` console/network errors, zero HUD overlap, and clean logs. |

## Architecture

### Current Architecture
- `survive-world.js` mounts `createWorldRenderer` (`survive-world-renderer.js`), a hand-written WebGL 1 shader with flat lighting and no shadow maps.
- Terrain, trees, structures, and actors share one untextured/atlas-tinted vertex buffer without real normals or instancing.
- Picking replays the entire WebGL scene into a 1x1 framebuffer on click.

```mermaid
flowchart TD
    World["survive-world.js"] --> Legacy["survive-world-renderer.js (Custom WebGL)"]
    Legacy --> Flat["Flat Vertex Lighting (No Shadow Maps)"]
    Legacy --> Pick1x1["1x1 Pick Framebuffer"]
```

### New Architecture
- `survive-world.js` defaults to `createThreeWorldRenderer` (`survive-three-renderer.js`), backed by self-hosted vendored Three.js `0.169.0`.
- `survive-three-scenery.js` builds normal-lit terrain, cliffs, sky dome, mountain ring, instanced pines/oaks/grass, San d'Orian ruins, waystation, bridge, and shimmering water.
- `survive-three-actors.js` drives shadow-casting Three.js actor meshes from baked JSON clips plus target chevron, motes, and strike VFX.
- `survive-three-renderer.js` owns lighting, soft shadows, half-res bloom pass (with direct fallback), camera sync with `cameraMatrix`, `THREE.Raycaster` picking, and full disposal.
- Legacy custom WebGL files remain intact for existing unit tests.

```mermaid
flowchart TD
    World["survive-world.js"] --> Three["survive-three-renderer.js (Vendored Three.js 0.169.0)"]
    Three --> Scenery["survive-three-scenery.js (Terrain, Cliffs, Pines, Ruins, Water)"]
    Three --> Actors["survive-three-actors.js (Shadow-Cast Actors, Chevron, Motes, VFX)"]
    Three --> Bloom["PCFSoftShadowMap + ACES + Half-Res Bloom"]
    Three --> Raycast["THREE.Raycaster (Occluded Pick, VFX Excluded)"]
```

#### Impact
- Major visual upgrade matching West Ronfaure / San d'Oria mood with real shadows, rich vegetation, rocky cliffs, and soft bloom.
- Zero new npm packages, build steps, or CDN runtime dependencies; `app.js` stays within its byte budget.
- Existing server APIs, MongoDB records, HUD, audio, controls, and legacy unit tests remain intact.

## Assumptions
- Modern desktop and mobile browsers support ES modules, WebGL, and Three.js `0.169.0`.
- `cdn.jsdelivr.net` (or `unpkg.com` fallback) provides the official MIT-licensed `three@0.169.0` build during development only.
- Existing `terrainHeight(x, z)`, `groundHeight(x, z)`, `streamCenter(x)`, `LANDMARKS`, `WAYSTATION_LANTERN`, `paintAdventurerFace`, `paintAdventurerGear`, and baked actor JSON clips remain authoritative.

## Risks
- Half-res bloom render targets can fail on constrained GPUs; catch creation errors and fall back cleanly to direct `renderer.render(scene, camera)`.
- Per-frame `computeVertexNormals()` on actors can slow crowded scenes; cap detailed actor animation updates to nearby actors matching existing bounds.
- Three.js `PerspectiveCamera` FOV or up-vector mismatch can shift floating nameplates; match `cameraMatrix` math (`fov = 60`, `near = 0.2`, `far = 400`) and verify alignment live.
- Heavy shadow map size or dense grass instances can degrade mobile FPS; use `1024`–`2048` shadow map, capped pixel ratio (`<= 1.75`), and instanced geometry.
- Context loss during gameplay must still trigger `webglcontextlost` fallback to the SVG camp scene.

## Definition of Done
- [x] Spec reviewed and approved with matching fingerprint.
- [x] Vendored Three.js `0.169.0` and MIT license added with zero `app.js` import impact.
- [x] `survive-three-scenery.js`, `survive-three-actors.js`, `survive-three-renderer.js`, and `survive-world.js` default wired.
- [x] `survive-three-renderer.test.js` added and READMEs/ART-CREDITS updated.
- [x] `node --check`, `:website:jsTest`, and `:website:test` pass on the committed candidate.
- [x] Live isolated desktop (`1280x800`) and mobile (`390x844`) browser checks, visual screenshot review, and bound test report complete.
- [x] Independent combined review returns `ready` with zero blockers.
- [x] Pull request merged via CI queue and live production revision confirmed.
- [x] Completed spec published in Builder with remote readback confirmed.

## Open Questions
- None.

## Implementation Notes
- Initial authority: scaffolded on `2026-12-20` for project `christopherbell-dev`.
- Requester selected: Migrate to vendored Three.js + West Ronfaure / San d'Oria visual direction (zero npm).
- Offline STE rules were applied because this task did not fetch the upstream ASD-STE100 skill.
- Combined reviewer (`threejs-combined-reviewer`) returned `ready` with `0` blockers on `2023e2bf78cbbdd686eb34b8c6f3d26ce7f06ed0`.
- PR `#1662` passed CI and squash-merged `2023e2bf78cbbdd686eb34b8c6f3d26ce7f06ed0` as `b6ce37bf76a818d117888bf97b403128d3bc36b7`.
- Production readback confirmed the live server serves `b6ce37bf76a818d117888bf97b403128d3bc36b7`.
- External issue closure does not apply because no source issue existed.
- Local `:website:test` ran on `6a90e3bd` before JS, CSS, and test-only commits; PR CI ran the full suite on `2023e2bf`.
- Non-blocking follow-ups: HalfFloat bloom target, shared `trailDistance`, `img.onload` cleanup, reduced-motion banner reset, and tree trunk raycast occlusion.
