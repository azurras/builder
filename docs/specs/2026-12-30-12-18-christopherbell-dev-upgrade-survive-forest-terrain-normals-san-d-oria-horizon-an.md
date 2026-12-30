# Spec: Upgrade Survive forest, terrain normals, San d'Oria horizon, and atmosphere

- **Status:** `complete`
- **Project:** `christopherbell-dev`
- **Approval:** `c8e08a17-aa22-4f5c-b4ea-4b14aedace6e` (`f6d1a6f8f2c2424e10b5edba1f3446966f730a0a95b6217e57046a5bd8f0b73e`)
- **Revision:** `68be8b8debd9d03f7bf6a06b9b5f8f805b9bf53b`
- **Last Updated:** `2026-12-30`
- **Source Repo:** `https://github.com/azurras/christopherbell.dev.git`
- **Implementation Plan:** Local working checklist (`C:\Users\Christopher\Developer\christopherbell.dev-worktrees\.scratch\survive-forest-terrain-sky\implementation-plan.md`)
- **Proof Mode:** `runtime`

## Problem / Motivation
The Survive West Ronfaure Three.js scene renders static canopies, a flat diffuse-only terrain shader, bare ridge rings, and rigid banners and lanterns. Players lack atmospheric depth, foliage motion, wet ground sheen, and the iconic San d'Oria silhouette north of the gate.

- Tree canopies (`pineFoliageMat`, `oakFoliageMat`, and fallbacks) stay static without wind sway or sunlit backlit translucency.
- The northern horizon shows only two untextured ridge cylinders with no San d'Oria spires or cathedral silhouette.
- Terrain splatting ignores `cliff-normal.png` and `stone-normal.png`, lacks macro tonal breakup, lacks drifting cloud shadows, and omits rain puddles.
- Clear daylight lacks dappled pine-glade sunbeams, and night lacks pulsing fireflies near the creek and meadow.
- North Gate banners, the Waystation banner, and hanging lanterns do not ripple or sway with wind strength.

## Goals
- Add vertex-shader wind sway and backlit leaf translucency to tree canopies mapped to `R-1`.
- Add a distant misty San d'Oria skyline beside the Ronfaure ridges mapped to `R-2`.
- Upgrade terrain splatting with per-layer normal blending, macro breakup, cloud shadows, and wet puddles mapped to `R-3`.
- Add bounded pine-glade sunbeams, night fireflies, and drifting cloud-shadow phase mapped to `R-4`.
- Add vertex-wave banner ripples and pendulum-swaying hanging lanterns with warm halos mapped to `R-5`.
- Preserve existing renderer contracts, disposal cleanup, `userData.pickable = false` tags, and reduced-motion behavior mapped to `R-6`.

## Non-Goals
- Do not modify `survive-three-actors.js`, `survive-three-renderer.js`, or `survive-three-renderer.test.js`.
- Do not add npm dependencies, build steps, or new binary `.glb` or image textures.
- Do not change server-side Survive rules, API endpoints, database models, or `/music` behavior.
- Do not add Void or Survive image uploads.

## Requirements
| ID | Requirement |
|---|---|
| R-1 | Patch pine, oak, and fallback foliage materials with wind sway scaling with rain and overcast. Add golden-green backlit translucency with unique `customProgramCacheKey` values. |
| R-2 | Create `survive-horizon.js` holding both Ronfaure ridge rings plus a misty San d'Oria castle, cathedral spire, and curtain wall skyline north behind the North Gate. |
| R-3 | Upgrade `terrainMat` with a unique `customProgramCacheKey`. Blend three normal maps, add macro breakup, apply cloud shadows, and render glossy wet rain puddles. |
| R-4 | Create `survive-atmosphere.js` with 10 bounded additive forest sunbeam cards (day and dusk clear only). Include 24 pooled night fireflies and shared cloud-shadow offset math. |
| R-5 | Apply UV-pinned vertex cloth ripple to North Gate and Waystation banners. Add wind-scaled pendulum sway to Waystation and harbor hanging lanterns with warm halos. |
| R-6 | Tag new non-interactive meshes `userData.pickable = false` and set unique `customProgramCacheKey` values. Freeze motion when `animate` is false, dispose resources, and emit zero WebGL errors. |

## Acceptance Criteria
| ID | Requirement | Acceptance Criterion |
|---|---|---|
| AC-1 | R-1 | Foliage materials expose `foliageUniforms` (`uTime`, `uWind`, `uSunDir`, `uSunColor`), unique `customProgramCacheKey` values, rain-scaled `uWind`, and zero motion when `animate` is false. |
| AC-2 | R-2 | `createRonfaureHorizon()` places non-pickable San d'Oria spires and walls north at radius 138 to 158 m, blends via `FogExp2`, toggles night beacon glow, and disposes cleanly. |
| AC-3 | R-3 | `terrainMat` uses unique `customProgramCacheKey`, updates `uWetSheen`, `uRain`, `uOvercast`, `uTime`, and `uCloudPhase`, blends three normal maps, and creates glossy wet puddles during rain. |
| AC-4 | R-4 | `createRonfaureAtmosphere()` bounds sunbeams to 10 (hidden at night and full overcast). It bounds fireflies to 24 (night only, static under reduced motion) and drives cloud-shadow phase. |
| AC-5 | R-5 | `createBannerMaterial()` pins the top edge matching `north-gate.glb` and `PlaneGeometry` UVs, scales ripple with wind, resets under reduced motion, and hanging lanterns sway as pivots with warm halos. |
| AC-6 | R-6 | Real-Chrome Playwright `/survive` checks (desktop, light mode, and 390x844 mobile) render visibly with zero WebGL, shader, console, or page errors, and unit tests pass. |

## Verification
Run JS unit tests, full Gradle build and tests, isolated local app checks, and real-Chrome Playwright WebGL verification.

| Criterion | Strategy | Status | Observed Evidence |
|---|---|---|---|
| AC-1 | Run `survive-scenery-atmosphere.test.js` asserting foliage cache keys, uniform updates, wind scaling with rain, and reduced-motion freeze. | PASS | Verified on `e51be4d4989807918c7082bcb3be2f6000aaad43`: 18/18 JS tests passed (unique foliage keys, rain wind > clear wind, reduced-motion freeze). |
| AC-2 | Run `survive-scenery-atmosphere.test.js` asserting north horizon radius, spire geometry count, `pickable === false`, dusk/night beacon emissive, and disposal. | PASS | Verified on `e51be4d4989807918c7082bcb3be2f6000aaad43`: 7 spires at `z=-146`, non-pickable, fog-blended, night beacons active, visible behind North Gate in Chrome screenshots. |
| AC-3 | Run `survive-scenery-atmosphere.test.js` asserting terrain cache key, normal-map uniforms, puddle/wetness uniforms, cloud phase sync, and inspect WebGL screenshots. | PASS | Verified on `e51be4d4989807918c7082bcb3be2f6000aaad43`: 3 normal uniforms, organic dirt trail normals (no brick lines), wet puddles visible catching campfire light in Chrome. |
| AC-4 | Run `survive-scenery-atmosphere.test.js` asserting sunbeam count (10) and phase visibility, firefly count (24) and night visibility, and reduced-motion freeze. | PASS | Verified on `e51be4d4989807918c7082bcb3be2f6000aaad43`: 10 sunbeams, 24 fireflies visible in live night screenshots, `fog: false` shader guard passes, static under reduced motion. |
| AC-5 | Run `survive-scenery-atmosphere.test.js` asserting banner UV-pinning, wind ripple uniforms, lantern pivot sway, and reduced-motion reset. | PASS | Verified on `e51be4d4989807918c7082bcb3be2f6000aaad43`: distinct North Gate (`uv.y=0`) and Waystation (`uv.y=1`) banner keys, 3 lantern pivots sway with rain and reset. |
| AC-6 | Run full `Invoke-Gradle.ps1 --no-daemon check :website:bootBuildInfo :website:bootJar`, isolated `Start-Candidate.ps1` feature map loop, and Playwright `/survive` desktop, light, and 390x844 checks with inspected screenshots. | PASS | Verified on `e51be4d4989807918c7082bcb3be2f6000aaad43`: Gradle/jsTest/Pester/bootJar PASS, 9/9 feature groups PASS, Chrome WebGL 0 errors/warnings across dark/light/390x844, 0 leftover listeners. |

## Architecture

### Current Architecture
- `survive-three-scenery.js` owns sky, terrain splatting, two ridge cylinders, foliage materials, grass, banners, lanterns, fire particles, water, and GLB loading.
- `terrainMat` blends diffuse maps only and uses `grass-normal.png` globally without `customProgramCacheKey`.
- `tuftMat`, `reedMat`, and `cattailMat` patch `onBeforeCompile` without `customProgramCacheKey`.
- `survive-three-renderer.js` calls `createThreeScenery(documentRoot)` and `scenery.update(timeSeconds, preset, animate, weatherState)`.

```mermaid
flowchart TD
    Renderer["survive-three-renderer.js"] --> Scenery["survive-three-scenery.js"]
    Scenery --> Terrain["terrainMat (diffuse splat only)"]
    Scenery --> Ridges["Inline ridge cylinders"]
    Scenery --> Foliage["Static pine and oak materials"]
    Scenery --> Banners["Rigid bannerMat and static lanterns"]
```

### New Architecture
- `survive-horizon.js` owns both Ronfaure ridge rings plus the misty northern San d'Oria citadel skyline and night beacon materials.
- `survive-atmosphere.js` owns `applyFoliageWindAndTranslucency`, `createBannerMaterial`, wind and cloud-shadow helpers, 10 pine-glade sunbeams, and 24 night fireflies.
- `survive-three-scenery.js` stays lean, delegates horizon and atmosphere creation, upgrades `terrainMat` normal/macro/cloud/puddle shaders, and wires lantern pivot groups.

```mermaid
flowchart TD
    Renderer["survive-three-renderer.js"] --> Scenery["survive-three-scenery.js"]
    Scenery --> Horizon["survive-horizon.js (ridges + San d'Oria)"]
    Scenery --> Atmosphere["survive-atmosphere.js (beams, fireflies, wind)"]
    Scenery --> Terrain["terrainMat (3 normals, macro, clouds, puddles)"]
    Scenery --> Banners["UV-pinned banners + lantern pivots"]
```

#### Impact
- Players see richer West Ronfaure forests, distant San d'Oria spires, wet terrain sheen, daylight sunbeams, night fireflies, and animated banners and lanterns.
- No backend, API, database, or renderer caller contracts change.
- All new particle and mesh pools are bounded and pre-allocated with zero per-frame allocations.

## Assumptions
- `grass-normal.png`, `cliff-normal.png`, and `stone-normal.png` remain present under `/images/survive/ronfaure/`.
- `north-gate.glb` keeps `NorthGateBanners` top rod pinned at `uv.y = 0.0`, while `PlaneGeometry` keeps top at `uv.y = 1.0`.
- Existing `survive-three-renderer.test.js` expects `scenery.waystationBanner.rotation.x` to change when `animate` is true and reset to `0` when false.
- Base `5ea70481d116de9d58c2d278c22be991652f5df2` provides 9 non-Music feature groups in `ops/local/features/map.json` (no `Shared folder` option in `Start-Candidate.ps1`).
- `/music` is excluded locally because `-MusicMediaToolsRoot` is unavailable on this host.

## Risks
- A GLSL compile error in `onBeforeCompile` blanks terrain or foliage; mitigate by matching Three.js 169 shader chunks exactly and asserting zero WebGL warnings in real Chrome.
- Shared `bannerMat` between `north-gate.glb` and `PlaneGeometry` pins the wrong edge; mitigate with distinct `pinUvTop` uniform and unique `customProgramCacheKey` values.
- Missing `customProgramCacheKey` causes Three.js to reuse wrong compiled shader programs; mitigate by setting unique keys on every patched `MeshStandardMaterial` and unit-testing them.
- `terrainMat` tangent-space normal sampling requires `normalMap` to be set when `hasPainted` is true; mitigate by guarding with `#if defined( USE_NORMALMAP_TANGENTSPACE )`.
- Horizon spires interfere with raycast picking if left unflagged; mitigate by tagging every mesh `userData.pickable = false` and excluding from `occluders`.

## Definition of Done
- [x] All acceptance criteria pass verification on the committed candidate.
- [x] Only owned files are modified (`survive-three-scenery.js`, `survive-horizon.js`, `survive-atmosphere.js`, `survive-scenery-atmosphere.test.js`).
- [x] Real-Chrome Playwright `/survive` checks capture dark desktop, light desktop, and 390x844 mobile screenshots with zero WebGL, shader, console, or page errors.
- [x] Full Gradle check, bootBuildInfo, bootJar, JS tests, and isolated local feature checks pass with zero leftover listeners.
- [x] Independent combined review returns `ready` with zero blockers.

## Open Questions
- None.

## Implementation Notes
- Initial authority: scaffolded on `2026-12-30` for project `christopherbell-dev` wave 1 PR B (`mgr-survive-forest-terrain-sky`).
- Base revision: `5ea70481d116de9d58c2d278c22be991652f5df2`.
- Worktree path: `C:\Users\Christopher\Developer\christopherbell.dev-worktrees\survive-forest-terrain-sky`.
- Combined review verdict: `ready` with zero blockers by `a76237bd-a90d-49db-9c9e-08285ff9be95` on candidate `e51be4d4989807918c7082bcb3be2f6000aaad43`.
- Branch updated cleanly onto `main` (`ce4c32d9`, PR #1729 — Survive PR A) at `68be8b8debd9d03f7bf6a06b9b5f8f805b9bf53b`. Delta matches `5ea70481..ce4c32d9` exactly (zero file overlap). Verified on merged HEAD with JS unit tests, full Gradle check/bootBuildInfo/bootJar, isolated `Survive` features, and real-Chrome Playwright `/survive` `07:04 Clear` day + `07:26 Mist` mobile checks.
- Outcome: PR #1730 merged verified head `68be8b8debd9d03f7bf6a06b9b5f8f805b9bf53b` (prior `e51be4d4989807918c7082bcb3be2f6000aaad43`) as `e6bbf4ec3419bd1ae7763e4eadc62ca8fb491937` (`e6bbf4e`). Production readback confirmed live revision `e6bbf4e`.
- Reviews: spec `c8e08a17-aa22-4f5c-b4ea-4b14aedace6e` (`ready`, 0 blockers); combined `a76237bd-a90d-49db-9c9e-08285ff9be95` (`ready`, 0 blockers); merge delta `392212e5-d6c6-48ce-a9d4-a01dee68aff3` (`ready`, 0 blockers).
- Durable local report: `.git/builder-evidence/2026-12-30-12-37-christopherbell-dev-survive-pr-a-pr-b-merged-verification.md`.
