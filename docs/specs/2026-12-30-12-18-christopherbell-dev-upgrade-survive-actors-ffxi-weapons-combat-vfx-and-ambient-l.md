# Spec: Upgrade Survive actors, FFXI weapons, combat VFX, and ambient life

- **Status:** `complete`
- **Project:** `christopherbell-dev`
- **Approval:** `e929b290-ec5c-4f21-84e1-e2cda5ce0721` (`81f68596bf004690ddc85985282223e2f326ceb0bddc2cbfb22e5f2c64794711`)
- **Revision:** `4419e99b412c5f5ea2d9d109950440656aa51ff1`
- **Last Updated:** `2026-12-30`
- **Source Repo:** `https://github.com/azurras/christopherbell.dev.git`
- **Implementation Plan:** Local working checklist (`C:\Users\Christopher\Developer\christopherbell.dev-worktrees\.scratch\survive-actors-combat-vfx\plan.md`)
- **Proof Mode:** `runtime`

## Problem / Motivation
Players in the Survive West Ronfaure 3D view see actors without grounded shadows, flat rim contrast, simple box weapons, minimal swing feedback, and empty skies.

- Actors, keepers, and wildlife lack soft radial contact shadow discs on `groundHeight(x, z) + 0.03`, so feet appear to float.
- Shared actor and wildlife materials lack Fresnel rim-lighting wrap, so silhouettes blend into forest shadows during `DUSK` and `NIGHT`.
- `buildWeaponMesh` builds primitive boxes inline and allocates three new `MeshStandardMaterial` objects per weapon swap, which risks leaks and flat silhouettes.
- Attack swings show only point sparks and a flash sprite, with no pooled slash arc ribbons, dirt trail puffs, or creek splash rings.
- Daytime clear skies and meadows lack circling forest birds and fluttering butterflies.

## Goals
- Add grounded radial contact shadow discs under every visible adventurer, keeper, and wildlife actor (`R-1`).
- Add shared Fresnel rim-lighting wrap with a unique `customProgramCacheKey` to actor and wildlife materials across `DAY`, `DUSK`, and `NIGHT` (`R-2`).
- Extract sculpted FFXI weapons and keeper lantern-staff/buckler styling into `survive-weapons.js` with cached shared materials and geometries (`R-3`).
- Add bounded pooled additive slash ribbons, impact flash, footstep dirt puffs, and creek splash rings in `survive-combat-vfx.js` (`R-4`).
- Add bounded pooled forest birds and daytime meadow butterflies in `survive-ambient-life.js` that react to phase, weather, and reduced motion (`R-5`).
- Keep all new non-interactive meshes non-pickable, avoid per-frame allocations, dispose owned WebGL resources cleanly, and preserve zero console/shader errors (`R-6`).

## Non-Goals
- Do not modify `survive-three-scenery.js` or `survive-three-renderer.js`.
- Do not change Java backend logic, REST contracts, or MongoDB data.
- Do not add Void or Survive image uploads.
- Do not run local `/music` checks because `-MusicMediaToolsRoot` is unavailable on this host.

## Requirements
| ID | Requirement |
|---|---|
| R-1 | Render soft radial contact shadow discs under every visible adventurer, keeper, combat enemy, defeated enemy, and wildlife actor. Place each disc at `groundHeight(x, z) + 0.03` with `depthWrite: false` and `userData.pickable = false`. Scale discs by actor kind and keep them flat when actors sleep or fall. |
| R-2 | Apply Fresnel rim-lighting wrap via `onBeforeCompile` on shared actor and wildlife materials in `createSharedActorMaterials`. Set a unique `customProgramCacheKey` and update shared phase uniforms for `DAY`, `DUSK`, and `NIGHT`. Exclude `mat_eye`, `mat_amber_eye`, `mat_timber`, `mat_bark`, and `mat_sail`. |
| R-3 | Extract `buildWeaponMesh` into `website/src/main/resources/static/js/survive-weapons.js` with sculpted FFXI silhouettes. Support sword, axe, spear, club, keeper lantern-staff, and buckler. Reuse cached materials and geometries through `createWeaponFactory()` with explicit `dispose()`. |
| R-4 | Create `website/src/main/resources/static/js/survive-combat-vfx.js` with fixed pools for slash ribbons (`4`), dirt puffs (`16`), and creek splash rings (`10`). Drive additive flash coordination, emit puffs on dirt trails off water and bridge, and emit splashes when wading in the creek. Hide animated VFX when `animate === false`. |
| R-5 | Create `website/src/main/resources/static/js/survive-ambient-life.js` with fixed pools for circling silhouette birds (`5`) and meadow butterflies (`12`). Show butterflies only during `CLEAR` `DAY`. Fade birds during `DUSK` and `MIST`, and hide both during `RAIN`, `NIGHT`, or `animate === false`. |
| R-6 | Tag every new non-interactive mesh `userData.pickable = false`. Keep all pools pre-allocated with zero per-frame geometry or material allocation. Exclude `matLib.roleOverrides` and `weaponFactory` resources from traversal disposal to prevent double-disposal. Preserve zero WebGL/shader warnings and zero console or page errors in real Chrome. |

## Acceptance Criteria
| ID | Requirement | Acceptance Criterion |
|---|---|---|
| AC-1 | R-1 | Visible adventurers, keepers, and wildlife each display a contact shadow disc with `depthWrite === false`, `userData.pickable === false`, and `position.y === groundHeight(x, z) + 0.03`. Hidden or sleeping/falling actors keep discs flat on the ground or hidden cleanly. |
| AC-2 | R-2 | Shared actor and wildlife materials define `onBeforeCompile` and a non-empty unique `customProgramCacheKey`, while eye and structure materials remain unpatched. Rim uniforms update cleanly for `DAY`, `DUSK`, and `NIGHT`, and shaders compile in real Chrome with zero warnings or errors. |
| AC-3 | R-3 | `survive-weapons.js` builds sculpted meshes for sword, `STONE_AXE`/`AXE`, `SPEAR`, `CLUB`, `KEEPER_STAFF`, and buckler. Repeated builds reuse cached material and geometry instances, weapon swaps do not dispose shared resources, and `dispose()` disposes each owned resource once. |
| AC-4 | R-4 | `survive-combat-vfx.js` exposes fixed pools for slash ribbons (`4`), footstep puffs (`16`), and creek splash rings (`10`). Swings reveal ribbons, trail movement spawns puffs, and creek wading off the bridge spawns splashes. `animate === false` hides all animated VFX. |
| AC-5 | R-5 | `survive-ambient-life.js` keeps `5` bird rigs and `12` butterfly rigs inside fixed pools. Both appear during `CLEAR` `DAY` with `animate === true`. Butterflies fade or hide during `MIST` and hide during `DUSK`, `NIGHT`, and `RAIN`. Birds fade during `DUSK` and `MIST`, and hide during `NIGHT` and `RAIN`. Both hide when `animate === false`. |
| AC-6 | R-6 | Every new helper mesh sets `userData.pickable === false` and stays outside `actors.pickables`. JS tests, full Gradle checks including `automationPester`, and 10 non-Music feature groups pass. Real-Chrome dark/light desktop and `390x844` mobile `/survive` checks show zero console, page, or WebGL/shader errors. Teardown leaves zero listeners. |

## Verification
Run targeted checks covering both passing controls and negative counterexamples.

| Criterion | Strategy | Status | Observed Evidence |
|---|---|---|---|
| AC-1 | Run `survive-three-actors.test.js` asserting disc placement at `groundHeight(x, z) + 0.03`, `depthWrite === false`, `pickable === false`, flat rotation when fallen, and visibility under active/hidden actors. Confirm visually in `/survive` desktop and mobile screenshots. | PASS | Passed in `survive-three-actors.test.js` (18/18 JS tests pass) and inspected in real-Chrome dark/light desktop and `390x844` mobile screenshots (`desktop-dark-survive.png`, `desktop-dark-waystation.png`, `desktop-light-survive.png`, `mobile-390x844-survive.png`). |
| AC-2 | Run `survive-three-actors.test.js` checking `onBeforeCompile`, `customProgramCacheKey`, exclusion of `mat_eye`, `mat_amber_eye`, `mat_timber`, `mat_bark`, and `mat_sail`, and uniform shifts across `DAY`/`DUSK`/`NIGHT`. Assert zero WebGL/shader warnings or console errors in real Chrome. | PASS | Passed in `survive-three-actors.test.js` (`ffxi-actor-fresnel-rim-v1`, shader chunks verified against Three.js 0.169.0). Real-Chrome `/survive` compiled with `0` shader/WebGL/console/page errors and visible rim-lighting on actors across dusk/rain/clear screenshots. |
| AC-3 | Run `survive-three-actors.test.js` building all weapon kinds and buckler twice, asserting identical material and geometry references, no disposal on swap, and exact once-only disposal of `weaponFactory` and `matLib.roleOverrides` on `dispose()`. Inspect keeper staff and equipped weapon in `/survive`. | PASS | Passed in `survive-three-actors.test.js` (cached geometry/material identity confirmed, exact once-only dispose count `1` on `weaponFactory` and `matLib.roleOverrides` after weapon swaps). Waystation Keeper visibly holds sculpted `KEEPER_STAFF` in `desktop-dark-waystation.png`. |
| AC-4 | Run `survive-three-actors.test.js` verifying pool sizes, `isOnDirtTrail`/`isWadingInCreek` positive and bridge negative controls, slash ribbons on `ATTACK`/`WEAPON_SKILL`, puff emission on dirt trails, splash emission in creek, and hiding under `animate === false`. Exercise walk/attack flow in real Chrome. | PASS | Passed in `survive-three-actors.test.js` (`4` ribbons, `16` puffs, `10` splashes, bridge excluded, reduced motion hides all). Dirt trail footstep puff confirmed visually in `desktop-dark-waystation.png` at `Camp · 4 m`. |
| AC-5 | Run `survive-three-actors.test.js` verifying `5` birds and `12` butterflies across `DAY`/`DUSK`/`NIGHT` and `CLEAR`/`MIST`/`RAIN`. Assert `MIST` butterfly fading/hiding, `DUSK`/`MIST` bird fading, and hidden state under `NIGHT`, `RAIN`, or `animate === false`. Confirm visually in daytime `/survive` screenshot. | PASS | Passed in `survive-three-actors.test.js` (`5` birds, `12` butterflies, butterflies strictly hidden in `MIST`, `DUSK`, `NIGHT`, `RAIN`, and `animate === false`; birds faded in `DUSK`/`MIST` and hidden in `NIGHT`/`RAIN`/`animate === false`). |
| AC-6 | Run `node --check` on touched JS files and run `survive-three-actors.test.js` and `survive-three-renderer.test.js`. Run full `./ops/local/Invoke-Gradle.ps1 --no-daemon check :website:bootBuildInfo :website:bootJar` including `automationPester` via `record_run.py`, plus 10 non-Music `verify_features.py` groups on MongoDB `test`. Run real-Chrome Playwright checks with dark/light desktop and `390x844` mobile screenshots, then verify `Stop-Candidate.ps1` leaves zero listeners. | PASS | `node --check`, 18/18 JS tests, full Gradle check including `automationPester` + `bootBuildInfo` + `bootJar`, `/actuator/info` (`200` matching SHA), `/actuator/health` (`403`), all 9 present `map.json` feature groups (`Shared folder` absent on base), and real-Chrome Playwright (`0` console/WebGL/page/HTTP errors) passed. `Stop-Candidate.ps1` left `0` listeners. |

## Architecture

### Current Architecture
- `survive-three-renderer.js` owns WebGL setup, lighting, bloom, rain pool, and calls `actors.sync(...)` and `actors.dispose()`.
- `survive-three-actors.js` builds shared actor materials, loads six `.glb` templates, builds box weapons inline with fresh materials per swap, and renders hit sparks, chevron, ring, and motes.
- No contact shadow discs, actor Fresnel rim shader, slash arc ribbons, dirt puffs, creek splashes, birds, or butterflies exist.

```mermaid
flowchart TD
    Renderer["survive-three-renderer.js"] --> Actors["survive-three-actors.js"]
    Actors --> InlineWeapons["Inline buildWeaponMesh (leaks materials)"]
    Actors --> BaseVfx["Target chevron, ring, sparks, motes"]
    Actors --> BaseMats["Standard PBR materials (no rim shader)"]
```

### New Architecture
- `survive-three-actors.js` keeps its existing public `{ group, pickables, chevronHalo, sparkPool, sync, dispose }` contract and adds Fresnel rim-lighting and contact shadow discs.
- `survive-weapons.js` owns sculpted FFXI weapon and buckler meshes with shared cached geometries and materials inside `createWeaponFactory()`.
- `survive-combat-vfx.js` owns fixed-size pools for additive slash arc ribbons, footstep dirt puffs, and creek splash rings.
- `survive-ambient-life.js` owns fixed-size pools for circling forest birds and daytime meadow butterflies.

```mermaid
flowchart TD
    Renderer["survive-three-renderer.js"] --> Actors["survive-three-actors.js"]
    Actors --> Shadows["Contact shadow pool (groundHeight + 0.03)"]
    Actors --> RimMats["Shared PBR materials + Fresnel rim cache key"]
    Actors --> Weapons["survive-weapons.js (cached factory)"]
    Actors --> CombatVfx["survive-combat-vfx.js (ribbons, puffs, splashes)"]
    Actors --> AmbientLife["survive-ambient-life.js (birds, butterflies)"]
```

#### Impact
- Only five files change or are added: `survive-three-actors.js`, `survive-weapons.js`, `survive-combat-vfx.js`, `survive-ambient-life.js`, and `survive-three-actors.test.js`.
- All existing exports of `survive-three-actors.js` and `survive-three-renderer.js` remain backward compatible.
- Memory stays strictly bounded with zero per-frame allocations and zero weapon-swap leaks.

## Assumptions
- Base commit is `5ea70481d116de9d58c2d278c22be991652f5df2` on `christopherbell-dev` `origin/main`.
- Only non-Music local verification groups run because `-MusicMediaToolsRoot` is unavailable on this host.
- `THREE.ShaderLib.standard.fragmentShader` in vendored Three.js `0.169.0` defines `#include <common>`, `#include <lights_fragment_end>`, `geometryNormal`, `geometryViewDir`, and `totalEmissiveRadiance`.
- `trailDistance`, `streamCenter`, and `groundHeight` from `survive-world-art.js` remain authoritative display coordinates.

## Risks
- WebGL shader compile failure if the `onBeforeCompile` anchor or variable names mismatch Three.js `0.169.0`. Mitigation: verified exact chunk names against vendored `three.module.min.js` and assert zero shader/console warnings in real Chrome.
- Double-disposal or leaked materials when swapping weapons or calling `actors.dispose()`. Mitigation: centralize ownership in `createWeaponFactory()`, tag shared resources, and assert dispose counts in unit tests.
- Contact shadow discs flipping vertically when actors sleep or fall. Mitigation: keep shadow discs in a separate flat `contactShadowGroup` updated in world space rather than inside rotated `entry.root`.
- Unintended picking hits on new VFX meshes. Mitigation: set `userData.pickable = false` on every helper mesh and verify exclusion from `actors.pickables`.
- Per-frame allocation stalls or stale animations under reduced motion. Mitigation: pre-allocate every pool at creation, reuse vector/color scratch state, and hide animated effects when `animate === false`.

## Definition of Done
- [x] All acceptance criteria pass verification on the committed candidate.
- [x] `survive-three-actors.test.js` and `survive-three-renderer.test.js` pass with zero failures.
- [x] Full `:website:check :website:bootBuildInfo :website:bootJar` including `automationPester` succeeds on the committed candidate.
- [x] All 10 non-Music `verify_features.py` groups pass against the isolated MongoDB `test` candidate.
- [x] Real-Chrome Playwright `/survive` checks pass with dark/light desktop and `390x844` mobile screenshots inspected and zero WebGL/shader/console/page errors.
- [x] `Stop-Candidate.ps1` completes cleanly with zero leftover listeners.
- [x] Durable verification report is rendered, saved, and validated against this spec.
- [x] Independent combined review returns `ready` with zero blockers.

## Open Questions
- None.

## Implementation Notes
- Initial authority: staged on `2026-12-30` for project `christopherbell-dev` wave `survive-actors-combat-vfx` (`mgr-survive-actors-combat-vfx`).
- Strict file ownership excludes `survive-three-scenery.js` and `survive-three-renderer.js`.
- Independent spec review pending Chief of Staff dispatch due to depth-1 nested-subagent limit.
- Outcome: PR #1729 merged verified head `4419e99b412c5f5ea2d9d109950440656aa51ff1` as `ce4c32d96ad06922b567656d81d284eee86b597d` (`ce4c32d`). Live production now runs `e6bbf4e` (includes `ce4c32d`).
- Reviews: spec `e929b290-ec5c-4f21-84e1-e2cda5ce0721` (`ready`, 0 blockers); combined `85b31d74-8efa-401c-8de6-2b315494d071` (`ready`, 0 blockers).
- Durable local report: `.git/builder-evidence/2026-12-30-christopherbell-dev-survive-actors-combat-vfx.md`.
