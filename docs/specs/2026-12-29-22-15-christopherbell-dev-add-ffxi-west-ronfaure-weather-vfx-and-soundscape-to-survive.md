# Spec: Add FFXI West Ronfaure weather, VFX, and soundscape to Survive

- **Status:** `complete`
- **Project:** `christopherbell-dev`
- **Approval:** `ba1c12e1-a6fd-4fb4-94c2-0098508b489b` (`9cb9505a348123aaa1705956fb02195d4da40deb635ac82b4afad9c9f04201e9`)
- **Revision:** `028e0c2aae0d1667cd333dfdd01a0855b9a01936`
- **Last Updated:** `2026-12-29`
- **Source Repo:** `https://github.com/azurras/christopherbell.dev.git`
- **Implementation Plan:** Local working checklist (`scratch/survive-ffxi-ronfaure-ffxi-atmosphere-plan.md`)
- **Proof Mode:** `runtime`

## Problem / Motivation
Players exploring the 3D West Ronfaure scene in Survive see static clear weather, basic hit flashes, minimal fire effects, and noise-only ambience.

- The Three.js renderer blends `DAY`, `DUSK`, and `NIGHT` lighting, but it has no weather cycle, rain streaks, mist tint, or wet surface sheen.
- `survive.html` shows the world clock inside `#surviveClock` without a compact weather indicator beside the date and phase badge.
- Combat impacts show one expanding glow sprite without directional hit sparks, and the campfire and gate braziers lack pooled embers and smoke wisps.
- The North Gate creek shader flows linearly without raindrop ripple rings or enhanced sunlit sparkle crests.
- `survive-audio.js` plays one lowpass brown-noise bed without a weather-reactive rain layer or Vana'diel-inspired acoustic harp and flute motifs.

## Goals
- Add a deterministic West Ronfaure weather system (`CLEAR`, `MIST`, `RAIN`) with smooth transitions, visual effects, and a compact HUD indicator (`R-1`, `R-2`).
- Upgrade FFXI-style target chevron visuals, pooled directional hit sparks, campfire and brazier embers and smoke wisps, and creek water shimmer (`R-3`, `R-4`).
- Extend `survive-audio.js` with weather-reactive ambience layers and gentle procedural harp and flute forest motifs that honor mute and visibility controls (`R-5`).
- Keep particle buffers bounded and pre-allocated, respect `prefers-reduced-motion`, and cover new state logic with Node unit tests (`R-6`).

## Non-Goals
- Do not change Java server endpoints, MongoDB schemas, or any file outside Survive frontend templates, stylesheets, scripts, and JS tests.
- Do not replace existing Blender `.glb` West Ronfaure models, low-poly fallback geometry, or 3/4 cross-lighting phase presets.
- Do not add external audio files, third-party npm packages, or image uploads to Void or Survive.
- Do not verify `/music` locally because `-MusicMediaToolsRoot` is unavailable on this host.

## Requirements
| ID | Requirement |
|---|---|
| R-1 | Add `survive-weather.js` with deterministic `CLEAR`, `MIST`, and `RAIN` cycling, normalized blend weights, lighting tint overrides, and wet sheen strength. |
| R-2 | Render pooled diagonal rain streaks, cool mist fog tinting, wet surface roughness modulation, and sunlit pollen suppression in `survive-three-renderer.js` and `survive-three-scenery.js`. Display a compact FFXI-style `#surviveWeather` indicator beside `#surviveClock` in `survive.html` and `survive.css`. |
| R-3 | Upgrade the FFXI target chevron in `survive-three-actors.js` with a layered non-pickable halo and bounded pre-allocated directional hit spark segments on combat impact. |
| R-4 | Add bounded pre-allocated campfire and North Gate brazier rising embers and smoke wisps plus raindrop ripple rings and shimmer in `survive-three-scenery.js`. |
| R-5 | Extend `survive-audio.js` with `setWeather`, weather-reactive rain and forest ambience buses, and gentle procedural harp and flute motifs that obey `setMuted`, `visibilitychange`, and `dispose`. |
| R-6 | Add Node unit tests in `website/src/test/js/survive*.test.js` covering weather cycle math, lighting blending, VFX pool bounds, pickable exclusions, and audio weather, mute, visibility, and disposal controls. |

## Acceptance Criteria
| ID | Requirement | Acceptance Criterion |
|---|---|---|
| AC-1 | R-1 | `survive-weather.js` exports `WEATHER_STATES`, `WEATHER_PRESETS`, `sampleWeatherState`, `applyWeatherToLighting`, and `worldClockSeconds`. For any finite clock value, `clear + mist + rain` weights sum to `1` within `0.001` and each weight stays in `[0, 1]`. |
| AC-2 | R-2 | `#surviveWeather` renders beside `#surviveCalendar` inside `#surviveClock` on desktop and `390x844` mobile without overlap or horizontal overflow. Weather updates drive rain streak visibility, overcast sky tint, fog density, and wet surface roughness while staying luminous. |
| AC-3 | R-3 | Target chevron and halo remain non-pickable (`userData.pickable === false`). Directional hit spark pool stays strictly bounded at `28` line segments (`56` vertices) with zero per-frame geometry allocation and scales cleanly for normal strikes and weapon skills. |
| AC-4 | R-4 | Campfire and brazier ember and smoke pools stay strictly bounded (`24` embers and `15` smoke sprites) with zero per-frame allocations and hide when `animate` is `false`. Creek and ocean shaders accept `uRain` for raindrop ripple rings and flow shimmer. |
| AC-5 | R-5 | `setWeather` accepts only `CLEAR`, `MIST`, or `RAIN` and ramps rain noise gain smoothly (`CLEAR < MIST < RAIN`). The harp and flute motif scheduler pauses when muted or hidden, clears timers on `dispose`, and leaves zero leaked listeners. |
| AC-6 | R-6 | All JS unit tests, Java checks, `:website:bootBuildInfo :website:bootJar`, and local `/survive` Playwright desktop and `390x844` mobile checks pass with zero console or page errors. |

## Verification
Run unit tests, the full Gradle build, and isolated local runtime checks on the committed candidate SHA.

| Criterion | Strategy | Status | Observed Evidence |
|---|---|---|---|
| AC-1 | Run `node --test` on new weather tests in `survive-weather.test.js` covering full cycle sweep, invalid inputs, weight normalization, and lighting blend monotonicity. | PASS | `node --test website/src/test/js/survive*.test.js` passed 143/143 tests (912 ms), and full Gradle `check :website:bootBuildInfo :website:bootJar` exited 0 on `028e0c2aae0d1667cd333dfdd01a0855b9a01936`. |
| AC-2 | Verify `#surviveWeather` markup and layout in Playwright desktop and `390x844` mobile screenshots under dark and light site isolation, plus weather renderer tests. | PASS | Playwright real Chrome passed with 0 console/page/request errors on `028e0c2aae0d1667cd333dfdd01a0855b9a01936`. Screenshots confirmed `Rain`, `Mist`, and `Clear` states, diagonal rain streaks, `#surviveWeather` beside `#surviveCalendar`, dark-shell isolation (`rgb(7, 11, 16)`), and zero overflow (`1440/1440`, `390/390`). |
| AC-3 | Run `survive-three-renderer.test.js` asserting chevron halo non-pickability, spark pool vertex cap (`56`), and burst decay bounds under reduced motion. | PASS | `survive-three-renderer.test.js` verified chevron halo `userData.pickable === false`, hit spark cap at `28` segments (`56` vertices), and reduced-motion hiding. Full Gradle `check` exited 0. |
| AC-4 | Run `survive-three-renderer.test.js` asserting ember (`24`) and smoke (`15`) pool caps, `uRain` uniform updates, and reduced-motion suppression. | PASS | `survive-three-renderer.test.js` verified ember (`24`), smoke (`15`), and rain (`220` streaks / `440` vertices) caps, `uRain`/`uOvercast` updates, and reduced-motion hiding. Real Chrome screenshots showed embers, smoke wisps, and rain streaks. |
| AC-5 | Run `survive-audio.test.js` verifying `setWeather` validation, gain ordering, motif scheduler pause while hidden or muted, and timer cleanup on `dispose`. | PASS | `survive-audio.test.js` verified `setWeather` validation, `CLEAR < MIST < RAIN` gain order, motif pause while muted/hidden, and interval/listener cleanup on `dispose`. Playwright toggled `Sound: On/Off` cleanly. |
| AC-6 | Run full `Invoke-Gradle.ps1 --no-daemon check :website:bootBuildInfo :website:bootJar`, isolated `Start-Candidate.ps1` with non-Music features, Playwright `/survive` checks, and `Stop-Candidate.ps1` teardown. | PASS | Full Gradle build exited 0 (2m16s). Isolated MongoDB `test` candidate passed all 9 `map.json` feature groups (12/12 cases, seed 42) and Playwright `/survive` checks. `Stop-Candidate.ps1` left 0 listeners on ports 63462 and 63461. |

## Architecture

### Current Architecture
- `survive-world.js` owns the animation loop, presence polling, input handlers, HUD updates, `createThreeWorldRenderer`, and `createSurviveAudio`.
- `survive-three-renderer.js` blends `DAY`, `DUSK`, and `NIGHT` lighting presets and coordinates `createThreeScenery` and `createThreeActors`.
- `survive-three-scenery.js` manages terrain splatting, Blender `.glb` hero structures, sky dome, ocean and creek shaders, and campfire and brazier glow sprites.
- `survive-three-actors.js` pools articulated actors, renders a target chevron and ring, drifts `56` ambient motes, and shows one additive impact flash sprite.
- `survive-audio.js` provides procedural SFX recipes and one phase-driven brown-noise ambience loop.

```mermaid
flowchart TD
    World["survive-world.js"] --> Renderer["survive-three-renderer.js"]
    World --> Audio["survive-audio.js"]
    Renderer --> Scenery["survive-three-scenery.js"]
    Renderer --> Actors["survive-three-actors.js"]
    Clock["#surviveClock (survive.html)"] --> Calendar["#surviveCalendar + #surviveStatus"]
```

### New Architecture
- `survive-weather.js` computes deterministic weather state (`CLEAR`, `MIST`, `RAIN`), normalized blend weights, overcast and wet-sheen scalars, and weather-tinted lighting presets.
- `survive-world.js` computes world weather from the server clock, updates `#surviveWeather`, passes weather state to the renderer and audio engine, and exposes read-only `data-weather` state on the HUD.
- `survive-three-renderer.js` applies weather tinting to the blended phase lighting preset and renders a pre-allocated diagonal rain streak `THREE.LineSegments` pool around the camera.
- `survive-three-scenery.js` updates sky overcast, creek and ocean `uRain` ripples, wet material roughness, and pooled ember and smoke wisp particles for campfire and braziers.
- `survive-three-actors.js` enhances the target chevron with a soft halo sprite and modulates pollen motes by rain weight. It also renders a pooled `28`-segment directional hit spark burst on combat impact.
- `survive-audio.js` layers gentle rain noise, phase-aware ambience modulation, and scheduled acoustic harp and flute West Ronfaure motifs respecting mute and visibility rules.

```mermaid
flowchart TD
    Weather["survive-weather.js"] --> World["survive-world.js"]
    World --> HUD["#surviveClock + #surviveWeather"]
    World --> Renderer["survive-three-renderer.js"]
    World --> Audio["survive-audio.js"]
    Renderer --> Rain["Pooled Rain Streaks (220)"]
    Renderer --> Scenery["survive-three-scenery.js (Embers, Smoke, uRain)"]
    Renderer --> Actors["survive-three-actors.js (Halo Chevron, Hit Sparks)"]
```

#### Impact
- Zero backend, API, database, or Blender asset changes; full compatibility with existing saved worlds and guests.
- Fixed GPU buffer sizes keep draw calls flat and avoid per-frame JavaScript garbage collection spikes.
- `#surviveWeather` uses an inline SVG glyph and short text label inside `#surviveClock`, preserving accessibility and dark-shell isolation.

## Assumptions
- The primary spoke checkout remains untouched; all edits stay in the isolated worktree `survive-ffxi-ronfaure`.
- All players share the server clock (`day`, `phase`, `secondsToNextPhase`), so deterministic weather keeps clients aligned without new network traffic.
- Playwright visual verification exercises `/survive` on the isolated `test` candidate running on slot port `18008`.
- Local `/music` checks remain excluded because `-MusicMediaToolsRoot` is not installed on this host.

## Risks
- Risk: Rain streaks or fog darken West Ronfaure into flat grey instead of luminous PS2-era painterly atmosphere. Mitigation: Cap rain fog density and keep cool slate-blue hemisphere fill luminous above `0.95`.
- Risk: Extra particles increase GC churn or hurt frame rate on integrated GPUs. Mitigation: Pre-allocate every `Float32Array`, `BufferGeometry`, and sprite pool once at startup and mutate in place.
- Risk: `#surviveWeather` overlaps `#surviveMinimap` or `#surviveMainMenu` on `390x844` mobile viewports. Mitigation: Compact pill layout inside `#surviveClock`, verified by Playwright screenshot inspection.
- Risk: Procedural harp or flute scheduler keeps firing after mute, tab hide, or dispose. Mitigation: Check `muted`, `documentRoot.hidden`, and `disposed` inside every tick, clear the interval in `dispose`, and cover with unit tests.
- Risk: Canvas `pickTarget` raycasting hits chevron halos, sparks, rain streaks, embers, or smoke. Mitigation: Tag every VFX object `userData.pickable = false` and assert exclusions in `survive-three-renderer.test.js`.

## Definition of Done
- [x] All acceptance criteria pass verification on the committed candidate.
- [x] All Survive JS files pass `node --check` and `:website:jsTest`.
- [x] Full Gradle `check :website:bootBuildInfo :website:bootJar` passes on the committed candidate.
- [x] Isolated local runtime suite (10 non-Music features) and Playwright `/survive` desktop and `390x844` mobile screenshots pass with zero console or page errors.
- [x] `Stop-Candidate.ps1` teardown leaves zero background listeners.
- [x] Independent combined review returns `ready` with zero blockers.

## Open Questions
- None.

## Implementation Notes
- Initial authority: scaffolded on `2026-12-29` for project `christopherbell-dev` at base `57c1bbb66af059f689ca0be1a0f7a62d04801546`.
- Depth-1 review rule: Chief of Staff dispatches independent `research` reviewers for both Step 2 (spec review) and Step 5 (combined review).
- Base `57c1bbb6` defines 9 non-Music feature groups in `ops/local/features/map.json`; `Shared folder` is not present on this base commit.
- On `390x844` mobile, `#surviveClock` top ridge sits close to the bottom edge of `Main Menu` (`top: 3.35rem`); readable with zero horizontal overflow.
- Outcome: PR #1725 merged verified head `028e0c2aae0d1667cd333dfdd01a0855b9a01936` as `4861e8ae9d88fd68d8d6ec65c50d6c34c3aa329c` (`4861e8a`). Live production now runs `5ea7048` (includes `4861e8a`).
- Reviews: spec `ba1c12e1-a6fd-4fb4-94c2-0098508b489b` (`ready`, 0 blockers); combined `ac2c4130-f5af-4029-b395-a70fb1b067b5` (`ready`, 0 blockers).
- Durable local report: `.git/builder-evidence/2026-12-30-03-43-christopherbell-dev-ffxi-west-ronfaure-weather-vfx-and-soundscape-in-survive.md`.
