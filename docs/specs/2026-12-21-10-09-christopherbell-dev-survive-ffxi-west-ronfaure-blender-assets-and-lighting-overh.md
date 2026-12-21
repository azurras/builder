# Spec: Survive FFXI West Ronfaure Blender assets and lighting overhaul

- **Status:** `complete`
- **Project:** `christopherbell-dev`
- **Approval:** `ffxi-overhaul-spec-reviewer` (`bc549688cf7a3cc5fe9af0ba0c8c6e32e14e9983cd31597e8b37e44bd974e5bc`)
- **Revision:** `974c63260c80a44162dff1cf4fbb0e6f026cbd5d`
- **Last Updated:** `2026-12-21`
- **Source Repo:** `https://github.com/azurras/christopherbell.dev.git`
- **Implementation Plan:** Local working checklist (`scratch/survive-ffxi-overhaul-plan.md`)
- **Proof Mode:** `runtime`

## Problem / Motivation
The current Three.js Survive scene still looks dark, muddy, and primitive rather than like Final Fantasy XI's West Ronfaure.

- Backlit sun direction (`sunDir.z < 0`), 8-bit linear bloom clamping, and double-darkened vertex-by-texture multiplication crush foreground hills, stone, and characters into dark silhouettes.
- Solid geometric `ConeGeometry` pines, `DodecahedronGeometry` oaks, and stacked `BoxGeometry` ruins look like toy primitives instead of PS2-era hand-painted FFXI art.
- The renderer ignores existing painted assets (`island-materials.jpg`, `foliage-atlas.png`) and uses flat procedural canvas noise with no normal maps or multi-texture terrain splatting.
- Characters wear a flat rectangular plane cape and lack rim readability against dusk and night backgrounds.

## Goals
- Fix lighting direction, albedo reflectance, and HDR bloom so `DAY`, `DUSK`, and `NIGHT` are luminous, colorful, and readable like Vana'diel (`R-1`).
- Render 4-layer splatted terrain with painted textures, generated normal maps, non-stretched cliff rock, and dense wild ground flora (`R-2`).
- Vendor `GLTFLoader.js` and load Blender-sculpted, UV-mapped `.glb` trees (with alpha-cutout foliage cards), San d'Orian North Gate, Waystation, bridge, and boulders (`R-3`).
- Upgrade adventurer cloak, weapons, character readability, and prior non-blocking cleanup items (`R-4`).
- Upgrade distant misty West Ronfaure mountain layers while preserving performance, picking, and full GPU disposal (`R-5`).
- Verify `DAY`, `DUSK`, and `NIGHT` live desktop and mobile renders plus full JS and Java test suites (`R-6`).

## Non-Goals
- Add npm, `package.json`, bundlers, transpilers, or runtime CDN imports.
- Modify Java backend rules, `SecurityConfig.java`, MongoDB schemas, API routes, or keyboard/gamepad bindings.
- Import Three.js or `GLTFLoader.js` from `app.js` or increase the `app.js` static entry budget.
- Replace the baked JSON character/wildlife animation clips (`adventurer.json`, `boar.json`, `wolf.json`, `bear.json`).
- Delete legacy `survive-world-renderer.js` or break existing `survive-world.test.js` tests.

## Requirements
| ID | Requirement |
|---|---|
| R-1 | Update `PHASE_LIGHTING` in `survive-three-renderer.js` to use a 3/4 cross-lighting sun angle (`sunDir[2] > 0`) and luminous `DAY`, `DUSK`, and `NIGHT` ambient/hemisphere fill so hills, ruins, and characters are clearly lit. Use `HalfFloatType` (with `UnsignedByteType` fallback) for `sceneTarget` in `createBloomPipeline`. Fix terrain and material base colors so sRGB textures are not double-darkened. |
| R-2 | Replace procedural terrain, stone, and bark canvas noise with painted textures from `/images/survive/island-materials.jpg`. Add seamless cliff rock, timber, roof, banner, and flora textures plus normal maps under `/images/survive/ronfaure/`. Splice a 4-layer terrain splat shader (grass, dirt road, steep cliff rock where `normal.y < 0.85`, sandy shore) into `MeshStandardMaterial`. Scatter dense alpha-cutout ferns, wildflowers, and grass tufts. |
| R-3 | Vendor Three.js `0.169.0` `GLTFLoader.js` under `static/js/vendor/GLTFLoader.js` pointing to `./three.module.min.js`. Export 7 Blender `.glb` assets under `static/images/survive/ronfaure/`: `ronfaure-pine.glb`, `ronfaure-oak.glb`, `north-gate.glb`, `waystation.glb`, `creek-bridge.glb`, `mossy-boulder.glb`, and `ruined-pillar.glb`. Map pine and oak foliage cards to `foliage-atlas.png`. Keep fallback meshes active while `.glb` files load and record digests in `ART-CREDITS.md`. |
| R-4 | Upgrade `survive-three-actors.js` with a sculpted curved San d'Orian cloak, upgraded weapons, and character rim readability. Export `trailDistance` from `survive-world-art.js` and reuse it in `survive-three-scenery.js`. Clear `img.onload = null` on dispose and remove the unreachable `actorPool` loop. Reset `waystation.banner.rotation.x = 0` under reduced motion and add tree trunks to `scenery.occluders`. |
| R-5 | Upgrade the distant horizon with layered misty West Ronfaure mountain silhouettes and painterly clouds matched to `FogExp2`. Instance `.glb` foliage and props for smooth frame rates. Preserve the `createThreeWorldRenderer` contract, abort in-flight loads on `dispose()`, and release GPU resources safely after `webglcontextlost`. |
| R-6 | Extend `survive-three-renderer.test.js` for `GLTFLoader.js`, front-side `sunDir`, terrain splat weights, reduced-motion banner reset, and tree-trunk occlusion. Pass `node --check`, `:website:jsTest`, and `:website:test`. Verify live desktop (`1280x800`) and mobile (`390x844`) renders across `DAY`, `DUSK`, and `NIGHT` with `0` console or network errors, zero HUD overlap, and clean logs. |

## Acceptance Criteria
| ID | Requirement | Acceptance Criterion |
|---|---|---|
| AC-1 | R-1 | `PHASE_LIGHTING` uses 3/4 cross-lighting (`sunDir[2] > 0`) and lifted fill; `createBloomPipeline` prefers `HalfFloatType` with `UnsignedByteType` fallback. Live `DAY`, `DUSK`, and `NIGHT` screenshots show bright, colorful, readable terrain, ruins, and characters with zero crushed-black silhouettes. |
| AC-2 | R-2 | Terrain uses 4-layer splatted painted textures (`island-materials.jpg` and `/images/survive/ronfaure/*`) with normal maps and non-stretched cliff strata on steep slopes. Dense alpha-cutout ferns, wildflowers, and grass tufts render without polka-dot artifacts. |
| AC-3 | R-3 | `js/vendor/GLTFLoader.js` and all 7 Blender `.glb` assets under `/images/survive/ronfaure/` return HTTP `200`, `app-entry-budget.test.js` passes, and `ART-CREDITS.md` records digests. Live `/survive` renders branching alpha-card pines and oaks, carved San d'Orian North Gate with braziers/banners, half-timbered Waystation, arched timber-stone bridge, and sculpted mossy boulders. |
| AC-4 | R-4 | Player wears a sculpted curved cloak with trim and readable armor/weapon detail. `trailDistance` is shared from `survive-world-art.js`, `img.onload` cleans up on dispose, `waystation.banner.rotation.x` resets to `0` under reduced motion, and tree trunks occlude raycast picking. |
| AC-5 | R-5 | Layered misty mountains and painted sky blend smoothly into `FogExp2`. `survive-world.test.js` stays green, and `dispose()` safely releases `.glb` meshes, textures, and targets including after `webglcontextlost`. |
| AC-6 | R-6 | `node --check`, `:website:jsTest`, `:website:test`, and live desktop (`1280x800`) and mobile (`390x844`) browser checks pass on the committed candidate with `0` console errors, `0` failed requests, zero HUD overlap, and clean server logs. |

## Verification
Run native syntax checks, JS/Java unit tests, Blender `.glb` export validation, and live isolated Chromium visual inspection across `DAY`, `DUSK`, and `NIGHT`.

| Criterion | Strategy | Status | Observed Evidence |
|---|---|---|---|
| AC-1 | Run `survive-three-renderer.test.js` lighting assertions and visually inspect live `DAY`, `DUSK`, and `NIGHT` screenshots for cross-lighting, bright albedo, and HDR bloom. | PASS | Unit tests verified `sunDir[2] > 0`, `hemiIntensity >= 1.0`, and `supportsHalfFloatBloom`. Live `DAY`, `DUSK`, and `NIGHT` renders showed luminous hills, warm braziers/lanterns, and zero crushed-black silhouettes. |
| AC-2 | Run terrain splat weight tests, verify HTTP `200` for textures and normal maps, and inspect live terrain slopes, roads, and ground flora. | PASS | `terrainSplatWeights` tests passed. Live `/survive` rendered 4-layer splatted mossy grass, pebbled dirt road, normal-mapped cliff rock, and naturally clumped alpha-cutout woodland ferns. |
| AC-3 | Verify `GLTFLoader.js` and all `.glb` files return HTTP `200`, run `app-entry-budget.test.js`, and visually confirm `.glb` trees, gate, waystation, bridge, and boulders live. | PASS | `GLTFLoader.js` and all 7 `.glb` files returned HTTP `200`, `app-entry-budget.test.js` passed, and `ART-CREDITS.md` records digests. Live renders confirmed branching foliage-card pines/oaks, carved North Gate with banners/braziers, Waystation, bridge, and boulders. |
| AC-4 | Run unit tests for shared `trailDistance`, reduced-motion banner reset, tree-trunk occlusion, and dispose cleanup; inspect adventurer cloak and gear live. | PASS | Unit tests confirmed shared `trailDistance`, reduced-motion banner reset, tree-trunk occluders, and dispose cleanup. Live shots confirmed cleanly draped crimson-and-gold cloak with zero torso clipping. |
| AC-5 | Run `survive-world.test.js` and `survive-three-renderer.test.js` disposal/context-loss tests; verify distant horizon mist and FPS live. | PASS | `509/509` `:website:jsTest` passed including `survive-world.test.js` and disposal checks. Live renders showed layered misty ridges, starry sky, and clean picking/interaction. |
| AC-6 | Run `node --check`, `:website:jsTest`, `:website:test`, and live desktop/mobile browser Break It pass recording `AC-1..AC-6` via `record_run.py`. | PASS | `node --check`, `509/509` `:website:jsTest`, and `:website:test` (`BUILD SUCCESSFUL`) passed on `974c63260c80a44162dff1cf4fbb0e6f026cbd5d`. Live `1280x800` and `390x844` checks showed `0` console/network errors, zero HUD overlap, and `0` server log errors. |

## Architecture

### Current Architecture
- `survive-three-scenery.js` generates procedural 2D canvas textures and builds `ConeGeometry` pines, `DodecahedronGeometry` oaks, and `BoxGeometry` structures.
- `survive-three-renderer.js` uses backlit `sunDir.z < 0`, 8-bit `UnsignedByteType` render targets, and double-darkened vertex-color terrain multiplication.

```mermaid
flowchart TD
    Renderer["survive-three-renderer.js (Backlit + 8-bit Bloom)"] --> Scenery["survive-three-scenery.js (Canvas Noise + Primitive Cones/Boxes)"]
    Renderer --> Actors["survive-three-actors.js (Flat Plane Cape)"]
```

### New Architecture
- Blender Python asset pipeline generates UV-mapped `.glb` models (`ronfaure-pine`, `ronfaure-oak`, `north-gate`, `waystation`, `creek-bridge`, `mossy-boulder`, `ruined-pillar`) stored under `static/images/survive/ronfaure/`.
- Painted textures (`island-materials.jpg`, `foliage-atlas.png`, and new seamless `/images/survive/ronfaure/*.png` + Sobel normal maps) drive a 4-layer splatted terrain shader and `.glb` materials.
- Vendored `GLTFLoader.js` loads and instances `.glb` scenery asynchronously over stylized fallback geometry.
- `survive-three-renderer.js` uses 3/4 cross-lighting, luminous FFXI phase palettes, and `HalfFloatType` HDR bloom.

```mermaid
flowchart TD
    Blender["Blender Python Pipeline"] --> GLB["static/images/survive/ronfaure/*.glb"]
    Textures["Painted Textures + Normal Maps"] --> Terrain["4-Layer Splatted Terrain Shader"]
    GLB --> Loader["Vendored GLTFLoader.js"]
    Loader --> Scenery["survive-three-scenery.js (Instanced Foliage Cards + Carved Ruins)"]
    Renderer["survive-three-renderer.js (3/4 Cross-Light + HalfFloat HDR Bloom)"] --> Scenery
    Renderer --> Terrain
    Renderer --> Actors["survive-three-actors.js (Sculpted Cloak + Rim Readability)"]
```

#### Impact
- Transforms Survive from dark geometric primitives into a luminous, hand-painted PS2/FFXI West Ronfaure world with real branching foliage cards and carved medieval stonework.
- Keeps zero npm packages, zero Java/security edits, and zero `app.js` entry budget increase.
- Preserves all server gameplay, HUD, controls, and existing unit tests.

## Assumptions
- Blender installs cleanly via `winget` on this Windows host (authorized by the requester as the single install exception) and runs headless Python scripts.
- Spring Boot serves `.glb` and `.png`/`.jpg` files under `/images/survive/ronfaure/` publicly with HTTP `200` under the existing CSP (`connect-src 'self'`, `img-src 'self' data: blob:`).
- WebGL2 / `HalfFloatType` is available in modern Chromium with safe fallback to `UnsignedByteType` on constrained devices.

## Risks
- Large `.glb` or texture files slow initial page load. Keep combined new assets under 4 MB using shared textures and PS2-era polygon budgets.
- Terrain splat shader injection can fail if Three.js shader chunks differ. Verify zero WebGL compilation warnings live in Chromium.
- Instancing multi-mesh `.glb` trees requires extracting child geometries cleanly and disposing all loaded resources on `dispose()`.
- Headless Node unit tests do not fetch `/images/survive/ronfaure/*.glb`. Keep fallback scenery synchronous so tests pass without a live server.

## Definition of Done
- [x] Spec reviewed and approved with matching fingerprint.
- [x] Blender installed and `.glb` + hand-painted texture/normal-map pipeline generated all West Ronfaure assets.
- [x] `GLTFLoader.js` vendored under `static/js/vendor/` with zero `app.js` import impact.
- [x] 3/4 cross-lighting, luminous `DAY`/`DUSK`/`NIGHT` presets, `HalfFloatType` HDR bloom, and 4-layer splatted terrain implemented.
- [x] `.glb` foliage-card trees, San d'Orian North Gate, Waystation, bridge, boulders, sculpted cloak, and review cleanups implemented.
- [x] `survive-three-renderer.test.js`, `node --check`, `:website:jsTest`, and `:website:test` pass on the committed candidate.
- [x] Live desktop (`1280x800`) and mobile (`390x844`) visual verification across `DAY`, `DUSK`, and `NIGHT` passes with bound test report.
- [x] Independent combined review returns `ready` with zero blockers.
- [x] Pull request merged via CI queue, live production revision confirmed, and completed spec published in Builder.

## Open Questions
- None.

## Implementation Notes
- Initial authority: requester rejected prior primitive graphics and explicitly directed a deep overhaul until Survive genuinely looks like FFXI (Blender install authorized).
- Offline STE rules were applied because this task did not fetch the upstream ASD-STE100 skill.
- Combined reviewer (`ffxi-overhaul-combined-reviewer`) returned `ready` with `0` blockers on `974c63260c80a44162dff1cf4fbb0e6f026cbd5d`.
- PR `#1664` passed CI and squash-merged `974c63260c80a44162dff1cf4fbb0e6f026cbd5d` as `f46664db9481c26ff98caf4f98092226ada958e6`.
- Production readback confirmed the live server serves `f46664db9481c26ff98caf4f98092226ada958e6`.
- External issue closure does not apply because no source issue existed.
- Non-blocking follow-ups: split `.glb` loader out of `survive-three-scenery.js`, remove or wire `dirt-normal.png`, and dispose swapped fallback `InstancedMesh` buffers immediately.
