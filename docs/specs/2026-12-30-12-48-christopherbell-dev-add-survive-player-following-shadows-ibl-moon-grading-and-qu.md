# Spec: Add Survive player-following shadows, IBL moon, grading, and quality presets

- **Status:** `complete`
- **Project:** `christopherbell-dev`
- **Approval:** `010d4457-a1fe-49d2-83ba-df225214f796` (`9c823f4e4aaa807ccdb6e0fb69079f20871d8cbef71c6f067ede65e3e7e6f3ee`)
- **Revision:** `ce0d1b59d57a3c5402414e293769c4dc4e5c4ae5`
- **Last Updated:** `2026-12-30`
- **Source Repo:** `https://github.com/azurras/christopherbell.dev.git`
- **Implementation Plan:** Local working checklist (`survive-renderer-quality/plan.md` in the worker scratch folder)
- **Proof Mode:** `runtime`

## Problem / Motivation
Players exploring the Survive 3D island hit four visual and performance limits on base `e6bbf4ec3419bd1ae7763e4eadc62ca8fb491937`.

- The directional `sunLight` shadow frustum follows raw continuous player coordinates, which causes shadow edge swimming and shimmering during movement.
- Metallic armor, weapons, and wet stone lack procedural environment reflections, and the `NIGHT` sky dome has no visible moon disc or halo.
- The ACES Filmic composite pass lacks phase-matched FFXI color balance and edge vignetting across `DAY`, `DUSK`, and `NIGHT`.
- Players cannot lower pixel ratio, shadow map size, bloom, or particle density live when running on slower hardware.
- On `390x844` mobile viewports, `#surviveClock` sits at `top: 3.35rem`, leaving tight clearance beneath `Main Menu`.

## Goals
- Eliminate directional shadow swimming while following the player across the island (`R-1`).
- Add guarded procedural `PMREMGenerator` sky/ground IBL reflections and a `NIGHT` Vana'diel moon disc with lunar halo (`R-2`).
- Add subtle FFXI phase color grading and edge vignetting inside the ACES Filmic composite shader (`R-3`).
- Add a persisted `High` / `Medium` / `Low` graphics quality preset control inside `#surviveMainMenu` that updates live (`R-4`).
- Preserve `PHASE_LIGHTING`, light-theme isolation, clean resource disposal, unique shader cache keys, and zero WebGL errors (`R-5`).
- Improve mobile `#surviveClock` vertical clearance at `390x844` (`R-6`).

## Non-Goals
- Do not modify `PHASE_LIGHTING` values or weaken `hemiIntensity >= 1.0` assertions.
- Do not add Void or Survive image upload features.
- Do not edit files outside the assigned Survive renderer, scenery, actor, ambient-life, world, menu, template, stylesheet, and test files.
- Do not enable `/music` local verification because `-MusicMediaToolsRoot` is absent on this host.
- Do not introduce npm packages, bundlers, transpilers, or frontend frameworks.

## Requirements
| ID | Requirement |
|---|---|
| R-1 | Move `sunLight` and `sunLight.target` with the player each frame. Snap the target in the light-space `(right, up)` basis to exact multiples of `(2 * shadowSpan) / shadowMapSize`. |
| R-2 | Generate a guarded procedural sky/ground `PMREMGenerator` environment map for `scene.environment`. Render a Vana'diel moon disc and halo above the northern horizon in the `NIGHT` sky shader. |
| R-3 | Apply subtle `DAY`, `DUSK`, and `NIGHT` color grading plus soft edge vignette inside the existing ACES Filmic composite shader without crushing shadows. |
| R-4 | Add pure module `survive-graphics-quality.js` with `HIGH`, `MEDIUM`, and `LOW` presets, safe `localStorage` persistence, and a live keyboard-accessible control in `#surviveMainMenu`. |
| R-5 | Guard `PMREMGenerator` for unsupported mocks, dispose all created GPU resources, set unique `customProgramCacheKey` values, and emit zero WebGL or shader errors. |
| R-6 | Set mobile `#surviveClock` `top` to `3.65rem` inside the `max-width: 600px` media query for clean clearance under `Main Menu`. |

## Acceptance Criteria
| ID | Requirement | Acceptance Criterion |
|---|---|---|
| AC-1 | R-1 | `snapShadowTargetPosition` snaps target coordinates in light-space `(right, up)` basis to integer multiples of `(2 * shadowSpan) / shadowMapSize`. `sunLight.position` preserves offset along `sunDir`, and `sunLight.target.updateMatrixWorld()` runs every frame. |
| AC-2 | R-2 | Procedural `PMREMGenerator` sets `scene.environment` and `scene.environmentIntensity` per phase and disposes cleanly. `NIGHT` sky renders moon above the horizon at `normalize(vec3(-uSunDir.x, max(0.35, abs(uSunDir.y) * 0.85), -uSunDir.z))` and fades the sun disc via `1.0 - smoothstep(0.25, 0.85, uStars)`. |
| AC-3 | R-3 | `PHASE_GRADING` and `blendPhaseGrading` interpolate `DAY`, `DUSK`, and `NIGHT` tint, non-negative shadow lift, saturation, and soft radial vignette into the ACES Filmic composite shader. |
| AC-4 | R-4 | `HIGH` uses `1.75`, `2048` shadows, bloom on, and `100%` density. `MEDIUM` uses `1.25`, `1024`, bloom on, and `70%`. `LOW` uses `1.0`, shadows off, bloom off, and `40%` (`35%` rain). |
| AC-5 | R-4 | `#surviveGraphicsQuality` sits on menu page 2, persists in `localStorage`, switches live, supports keyboard and click, and keeps 8 category panels. |
| AC-6 | R-5 | Missing or throwing `PMREMGenerator` fails silently. `dispose()` frees env targets, render targets, geometries, and materials once. `PHASE_LIGHTING` stays untouched with `hemiIntensity >= 1.0`. |
| AC-7 | R-6 | On `390x844` mobile layout, `#surviveClock` uses `top: 3.65rem` and shows zero visual overlap with `Main Menu` in Playwright screenshots. |
| AC-8 | R-5 | Real Chrome on `/survive` switches all 3 presets live and walks away from camp for shadows. Checks light-theme isolation and zero WebGL, shader, console, or page errors. |

## Verification
Run native Node/Gradle checks plus isolated `test`-profile runtime verification in real Chrome against the committed candidate SHA.

| Criterion | Strategy | Status | Observed Evidence |
|---|---|---|---|
| AC-1 | Unit tests in `survive-three-renderer.test.js` verify light-space `(right, up)` texel-grid snapping for `2048` and `1024` shadow maps across oblique `sunDir` angles plus constant light offset. | PASS | `survive-three-renderer.test.js` verified exact light-space texel alignment across `DAY`, `DUSK`, and `NIGHT` for `2048` and `1024`; live Chrome walked `8.0m` north with stable player shadow. |
| AC-2 | Unit tests verify `PMREMGenerator` fallback/disposal and `NIGHT` sky shader moon elevation above horizon, sun fade, and `uOvercast` modulation. Real Chrome inspects active sky rendering and reflections. | PASS | Unit tests verified guarded `PMREMGenerator` fallback, `NIGHT` moon elevation `>= 0.35` above northern horizon, and sun fade. Live Chrome rendered sky reflections on armor and zero WebGL errors. |
| AC-3 | Unit tests verify `PHASE_GRADING` non-negative lift bounds, `blendPhaseGrading` clamping, and composite shader uniform wiring; Playwright captures visual frames. | PASS | `PHASE_GRADING` and `blendPhaseGrading` unit tests passed with non-negative lift and subtle vignette; visual screenshots across `DAY`, `DUSK`, and `NIGHT` confirmed readable silhouettes. |
| AC-4 | Unit tests in `survive-graphics-quality.test.js` cover normalization, preset metrics, storage success, and throwing `localStorage` fallback; Playwright toggles all 3 presets live and checks persistence after reload. | PASS | Unit tests passed (3/3); Chrome DPR-2 run measured canvas widths `1853` (`HIGH`), `1600` (`MEDIUM`), `1280` (`LOW`), persisted `LOW` across reload, and restored `1853` (`HIGH`). |
| AC-5 | `survive-interface.test.js` and `survive-menus.test.js` verify 8 category panels and keyboard traversal across `#surviveGraphicsQuality` buttons in both `survive-main-menu.js` and `survive-world.js` fallback. | PASS | `survive-interface.test.js` kept 8 panels; Chrome `ArrowDown` moved focus `HIGH -> MEDIUM -> LOW` and screenshots showed crisp `#surviveGraphicsQuality` controls on menu page 2. |
| AC-6 | Full `:website:jsTest`, `:website:check`, `:website:bootBuildInfo`, and `:website:bootJar` via `Invoke-Gradle.ps1` confirm zero regressions, untouched `PHASE_LIGHTING`, and safe disposal. | PASS | `Invoke-Gradle.ps1 --no-daemon check :website:bootBuildInfo :website:bootJar` exited `0` in `74421ms` (`36` Pester passed, targeted JS `71/71` passed). |
| AC-7 | Real-Chrome Playwright captures `390x844` mobile screenshot and checks `#surviveClock` computed `top` and bounding-box clearance below `Main Menu`. | PASS | `mobile-390x844.png` showed `#surviveClock` at `3.65rem` (`58.4px`), `menuBottom: 100.6`, `clockTop: 107.4`, `clearancePx: 6.8`, `overlap: false`. |
| AC-8 | Real Chrome exercises live preset switching, reload persistence, walking past camp boundary for shadow tracking, and light-theme isolation. Checks console/WebGL errors and `Stop-Candidate.ps1` teardown. If the isolated clock is `DAY`, unit tests cover `NIGHT` moon rendering. | PASS | Isolated `test` candidate (`db=test`, port `55365`) passed all Chrome checks: light-theme bg `rgb(7, 11, 16)`, `0` console/WebGL/page/HTTP errors (4 benign SwiftShader `ReadPixels` notices), `0` leftover listeners. |

## Architecture

### Current Architecture
- `survive-three-renderer.js` creates the WebGL renderer, fixed `2048` shadow frustum moving continuously with `(position.x, position.z)`, bloom composite pass with ACES Filmic only, and fixed `RAIN_STREAK_POOL_COUNT` rain pool.
- `survive-three-scenery.js` renders the West Ronfaure sky dome with sun, clouds, and stars, plus grass tufts, embers, smoke sprites, sunbeams, and fireflies at fixed density.
- `survive-three-actors.js` renders articulated actors, contact shadows, motes, hit sparks, and ambient birds and butterflies at fixed density.
- `survive-world.js` mounts the renderer without any quality selector or persisted graphics preset.
- `survive-main-menu.js`, `survive.html`, and `survive.css` render 8 paged category windows in `#surviveMainMenu` and place `#surviveClock` at `top: 3.35rem` below `600px`.

```mermaid
flowchart TD
    World["survive-world.js"] --> Renderer["survive-three-renderer.js"]
    Renderer --> Scenery["survive-three-scenery.js"]
    Renderer --> Actors["survive-three-actors.js"]
    Renderer --> Rain["Rain Pool"]
    Renderer --> Bloom["Bloom + ACES Composite"]
    Menu["survive-main-menu.js + survive.html"] --> Clock["surviveClock (3.35rem mobile)"]
```

### New Architecture
- Pure `survive-graphics-quality.js` owns preset definitions, normalization, and guarded `localStorage` read/write helpers.
- `survive-three-renderer.js` adds `snapShadowTargetPosition`, procedural `PMREMGenerator` environment lifecycle, `PHASE_GRADING` with `blendPhaseGrading` inside `compositeMat`, dynamic `setQuality(preset)` switching, and `rainPool.setQuality(preset)`.
- `survive-three-scenery.js` adds a Vana'diel moon disc plus silver-blue lunar halo in `buildSkyDome` and `setQuality(preset)` scaling grass tufts, embers, smoke, sunbeams, and fireflies.
- `survive-three-actors.js` adds `setQuality(preset)` delegating ambient wildlife scaling to `setDensityScale(scale)` on `survive-ambient-life.js` without modifying gameplay actors or pickables.
- `survive-world.js` reads the saved preset, passes it to `renderer.setQuality`, aligns fallback `ArrowUp`/`ArrowDown` selector with `survive-main-menu.js`, and wires `#surviveGraphicsQuality`.
- `survive-main-menu.js`, `survive.html`, and `survive.css` expose the compact quality button group on menu page 2 with keyboard navigation and set mobile `#surviveClock` to `top: 3.65rem`.

```mermaid
flowchart TD
    Quality["survive-graphics-quality.js"] --> World["survive-world.js"]
    Menu["#surviveGraphicsQuality in #surviveMainMenu"] --> World
    World --> Renderer["survive-three-renderer.js"]
    Renderer --> Shadow["Texel-Snapped Shadow Frustum"]
    Renderer --> IBL["Guarded PMREM Environment"]
    Renderer --> Bloom["Bloom + ACES + Phase Grading + Vignette"]
    Renderer --> Scenery["survive-three-scenery.js (Moon + setQuality)"]
    Renderer --> Actors["survive-three-actors.js (setQuality)"]
    Renderer --> Rain["Rain Pool (drawRange)"]
```

#### Impact
- Visual fidelity improves with rock-steady player-following shadows, subtle sky/sunset reflections on armor and weapons, a visible Vana'diel moon at night, and balanced FFXI phase grading.
- Low-end devices gain live `Medium` and `Low` toggles without reloading the page or losing session state.
- Mobile `390x844` layout gains clean vertical breathing room between `Main Menu` and `#surviveClock`.
- Existing mock renderers in `survive-world.test.js` remain compatible because `survive-world.js` calls `renderer.setQuality?.(preset)`.

## Assumptions
- The worktree sits at `e6bbf4ec3419bd1ae7763e4eadc62ca8fb491937` containing PR #1729 and PR #1730.
- Local verification runs on the isolated `test` profile via `ops\local\Start-Candidate.ps1` and `ops\local\Stop-Candidate.ps1`.
- Real Chrome with SwiftShader may emit benign `gpu stall due to readpixels` notices that are noted transparently if seen.
- On `LOW` quality, skipping the bloom composite pipeline bypasses `PHASE_GRADING` and vignette to maximize frame rate while keeping `PHASE_LIGHTING` and native `ACESFilmicToneMapping`.

## Risks
- Risk: Changing `sunLight.shadow.mapSize` at runtime can leak stale GPU shadow textures. Mitigation: dispose `sunLight.shadow.map` and reset it to `null` with `renderer.shadowMap.needsUpdate = true`.
- Risk: Regenerating `PMREMGenerator` maps per phase can leak `WebGLRenderTarget` instances or break in mock contexts. Mitigation: guard creation with try/catch and feature checks, dispose temporary scene resources immediately, and dispose the previous `envRenderTarget` before replacing it.
- Risk: Adding controls to `#surviveMainMenu` can break the 8-panel assertion in `survive-interface.test.js` or trap arrow-key navigation. Mitigation: place `#surviveGraphicsQuality` after `#surviveGameViewToggle` as a non-`<details>` group and update `rootRows()` in `survive-main-menu.js`.
- Risk: Shader uniforms in `compositeMat` or `buildSkyDome` can fail WebGL2 GLSL compilation. Mitigation: validate in real Chrome and assert zero WebGL or shader console warnings/errors.
- Risk: Excessive color grading or vignette can darken `NIGHT` silhouettes. Mitigation: keep non-negative `lift`, mild `0.12` to `0.20` corner-only vignette (`smoothstep(0.48, 0.95, dist)`), and inspect rendered screenshots visually.

## Definition of Done
- [x] Pure `survive-graphics-quality.js` and its unit tests pass all preset, normalization, and storage fallback checks.
- [x] Texel-snapped player-following shadow frustum, guarded `PMREMGenerator` IBL, `NIGHT` Vana'diel moon, and `PHASE_GRADING` composite shader pass unit and browser checks.
- [x] `#surviveGraphicsQuality` switches `High`, `Medium`, and `Low` live inside `#surviveMainMenu` with keyboard access and `localStorage` persistence.
- [x] Mobile `#surviveClock` renders at `top: 3.65rem` without overlapping `Main Menu` on `390x844`.
- [x] Full `Invoke-Gradle.ps1 --no-daemon check :website:bootBuildInfo :website:bootJar` and `survive` JS suites pass on the committed candidate SHA.
- [x] Real-Chrome Playwright verifies all 3 presets live, walking away from camp for shadows, light-theme isolation, screenshots visually inspected, and zero WebGL/shader/console/page errors.
- [x] Verification report is saved and validated with `Stop-Candidate.ps1` teardown confirming zero leftover listeners.
- [x] Independent combined review returns `ready` with zero blockers.

## Open Questions
- None.

## Implementation Notes
- Initial authority: scaffolded on `2026-12-30` for project `christopherbell-dev` on base `e6bbf4ec3419bd1ae7763e4eadc62ca8fb491937`.
- Depth-1 review pause required after Step 1 (`depth-1-review-by-chief-of-staff`) and after Step 4 (`depth-1-combined-review-by-chief-of-staff`).
- Outcome: PR #1731 merged verified head `ce0d1b59d57a3c5402414e293769c4dc4e5c4ae5` as `6bf8e59f9168b829e805c87380b7fa49bd193c25` (`6bf8e59`). Production readback confirmed live revision `6bf8e59`.
- Reviews: spec `010d4457-a1fe-49d2-83ba-df225214f796` (`ready`, 0 blockers); combined `23344b37-55b2-485d-b6d2-bf8055a9641f` (`ready`, 0 blockers).
- Durable local report: `.git/builder-evidence/2027-01-01-18-36-christopherbell-dev-survive-player-following-shadows-pmrem-ibl-moon-grading-and.md`.
