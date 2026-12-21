# Spec: Survive FFXI look and feel

- **Status:** `complete`
- **Project:** `christopherbell-dev`
- **Approval:** `spec-reviewer` (`5017773df7438e34ea13d3db55b34e20d4f8837239e8df6eed1b95d878c7829a`)
- **Revision:** `3b4abce7c3e91ba4a71a91166d95d347ec242fce`
- **Last Updated:** `2026-12-20`
- **Source Repo:** `https://github.com/azurras/christopherbell.dev.git`
- **Implementation Plan:** Local working checklist (`scratch/survive-ffxi-look-and-feel-plan.md`)
- **Proof Mode:** `runtime`

## Problem / Motivation
Survive already implements core Final Fantasy XI style mechanics, but its presentation and feedback feel flat.

- The WebGL shader uses flat scalar `daylight` and late uniform fog (`36` to `144` metres) without sky bloom, horizon mist, or water glints.
- Field targeting lacks a floating 3D target chevron above targeted entities, ambient drifting motes, and radial strike flashes.
- Field labels use opaque pill boxes instead of floating text-shadowed nameplates colored by entity type.
- The combat window uses a red alert box, vitals lack HP and TP gauge bars, and the chat log displays monochrome text.
- The game produces zero procedural audio feedback and snaps avatar headings instantly on turn.

## Goals
- Create a painterly Final Fantasy XI atmosphere in the WebGL island scene (`R-1`).
- Restyle Survive HUD windows, menus, nameplates, and target bar to match classic Final Fantasy XI chrome (`R-2`).
- Add live HP and TP gauge bars to self and party vitals (`R-3`).
- Color-code chat log messages by combat, healing, party, and system category (`R-4`).
- Add zero-install procedural Web Audio SFX, subtle phase ambience, and a persistent mute toggle (`R-5`).
- Smooth avatar heading transitions while preserving reduced-motion behavior, existing controls, and picking (`R-6`).

## Non-Goals
- Install Blender or replace authored character and wildlife mesh files (`adventurer.json`, `boar.json`, `wolf.json`, `bear.json`).
- Introduce npm packages, external assets, audio files, or frontend build steps.
- Change Java server rules, MongoDB schemas, API endpoints, or combat math.
- Change existing keyboard, mouse, or controller bindings or camera zoom/yaw test contracts.

## Requirements
| ID | Requirement |
|---|---|
| R-1 | The WebGL renderer (`survive-world-renderer.js`) must add sky sun/moon discs with horizon bloom and two-layer atmospheric mist (`22` to `116` metres). It must add low ground haze, warm/amber/cool phase lighting via a `dusk` uniform, water sun-glints, and aligned lantern/stream fog. It must render ambient motes, a bobbing 3D target chevron, and radial strike flashes with dedicated glow material `16.5` (`> 16.0`). Branched before `SKY_MATERIAL`, material `16.5` must stay outside shadow band `9.0..10.0` and be discarded when `pickCode > 0.0`. |
| R-2 | `survive.css` must restyle Survive windows into double-beveled translucent sapphire-indigo frames and animate focused menu pointer arrows. Pause cursor animation under `prefers-reduced-motion`. Replace opaque pill boxes on `.survive-world-label` and `.survive-world-enemy-marker` with text-shadow floating nameplates colored by role. Keep click hit targets and selected outlines visible. Restyle `#surviveWorldCombat` as an indigo Target Window with a coral HP meter. |
| R-3 | `survive.html` and `survive.js` must render slim HP and TP gauge bars inside `#surviveWorldVitals` and `#surviveHudPartner`. Map HP `data-level` to `low` (`<= 30%`), `mid` (`<= 70%`), and `high` (`> 70%`). Scale TP width to `min(100, tp)%` and set `data-ready` at `>= 100` TP. Clear partner bars when `partnerVitals` is absent. Keep existing text IDs intact and guard `bar?.style` and `bar?.dataset`. |
| R-4 | `survive-log.js` must export `classifySurviveLogLine(line)` returning `combat-out`, `combat-in`, `heal`, `party`, or `system`. Assign `item.dataset.kind` on each appended list item and style each kind in `survive.css`. |
| R-5 | A new `survive-audio.js` module must synthesize Web Audio SFX (`cursor`, `confirm`, `cancel`, `lock`, `attack`, `weaponSkill`, `hit`, `victory`, `gather`, `bite`) and phase ambience. Map triggers to target cycle, menu/command open, Escape/close, lock toggle, strikes, damage, victory, gather/craft/build, and fishing bite. Persist mute state in `localStorage` under `survive.audio.muted`. Place `#surviveAudioToggle` (`aria-pressed`) in `.survive-world-toolbar`, outside the 7 main-menu categories. Clean up on `dispose()` and no-op safely without `AudioContext`. |
| R-6 | `survive-world.js` must interpolate `drawHeading` smoothly toward `position.heading` for rendering while leaving `position.heading` intact for pulses and map markers. It must snap under `prefers-reduced-motion` or survivor reset. Keep `renderer.draw` trailing `fieldTargetId` parameter, `MESH_VERTEX_FLOATS`, and synchronous `yaw`/`cameraZoom` updates unchanged. All existing JS and Java tests must pass. |

## Acceptance Criteria
| ID | Requirement | Acceptance Criterion |
|---|---|---|
| AC-1 | R-1 | The WebGL shader compiles cleanly. Rendered output shows sky sun/moon bloom, two-layer mist, dusk/day/night tint, water glint, motes, chevron, and strike flashes. The chevron turns cyan when locked and crimson or gold otherwise. Pick-buffer rendering discards material `16.5` for chevrons, motes, and strike flashes so click picking stays accurate. |
| AC-2 | R-2 | Active Survive windows render translucent sapphire-indigo frames with double bevels and bobbing cursors. Field labels and enemy markers display floating text-shadowed nameplates without opaque pill boxes and keep hit targets clickable. `#surviveWorldCombat` displays the indigo Target Window with exact existing text formats. |
| AC-3 | R-3 | `#surviveHudHealthBar`, `#surviveHudTpBar`, `#surviveHudPartnerHealthBar`, and `#surviveHudPartnerTpBar` update widths and `data-level`/`data-ready` attributes from snapshot HP/TP values. Missing `partnerVitals` clears partner bars. Minimal DOM test fixtures without `.style` or those nodes still pass `renderSurviveState`. |
| AC-4 | R-4 | `classifySurviveLogLine` classifies attack, damage-taken, healing/food/rest, party/trade/gift, and system lines accurately. `syncSurviveLog` and `appendSurviveLogMessage` apply `data-kind` styled distinctly in `survive.css`. |
| AC-5 | R-5 | `createSurviveAudio` synthesizes all 10 mapped SFX and ambience after user unlock and pauses ambience when hidden. `#surviveAudioToggle` toggles `aria-pressed` and persists mute state across reload while remaining outside the 7 main-menu categories. `dispose()` closes nodes and missing `AudioContext` produces a safe no-op. |
| AC-6 | R-6 | `drawHeading` interpolates along the shortest angle delta for rendering when motion is enabled. It snaps when reduced motion is active or the survivor changes. Server pulses and map markers keep `position.heading`. All `node --check`, `:website:jsTest`, `:website:test`, and browser checks pass without console or network errors. |

## Verification
Run native syntax, unit, and isolated live browser checks against the committed candidate.

| Criterion | Strategy | Status | Observed Evidence |
|---|---|---|---|
| AC-1 | Run `survive-world-art.test.js` assertions for target chevron, ambient motes, combat flash, and pick-buffer discard, plus live WebGL inspection in `/survive` browser run. | PASS | `survive-world-art.test.js` passed (`GLOW_MATERIAL = 16.5`). Live WebGL rendered dusk/night mist, fireflies, lantern glow, and target ring with `0` console errors. |
| AC-2 | Inspect live `/survive` HUD windows, floating nameplates, target bar, and reduced-motion CSS rules in a real browser across desktop and narrow viewports. | PASS | `/css/survive.css` served HTTP `200` with translucent indigo windows, text-shadowed nameplates, and mobile stack (`bottom: 7.8rem`). Zero overlap at `390x844` and `1280x800`. |
| AC-3 | Run `survive.test.js` gauge width, `data-level`, `data-ready`, and minimal-DOM assertions, plus live `/survive` vitals check. | PASS | `survive.test.js` passed gauge width, `data-level`, `data-ready`, clearing, and minimal-DOM assertions. Live HUD showed HP `high`/`mid` and TP `ready` bars accurately. |
| AC-4 | Run `survive.test.js` `classifySurviveLogLine` and `data-kind` DOM assertions across all five categories, plus live `/survive` chat log check. | PASS | `survive.test.js` passed all five log categories. Live `/survive` chat log applied `data-kind="system"` and `data-kind="combat-out"` with distinct colors. |
| AC-5 | Run `survive-audio.test.js` covering missing `AudioContext`, mute persistence, unlock/play/dispose lifecycle, and live browser reload persistence test on `#surviveAudioToggle`. | PASS | `survive-audio.test.js` passed missing `AudioContext`, all 10 SFX, hide pause, mute, and dispose. Live toggle persisted `Sound: Off` across reload outside the 7 menu categories. |
| AC-6 | Run `survive-world.test.js` `drawHeading` interpolation and reduced-motion tests, `node --check` on touched JS files, `:website:jsTest`, `:website:test`, and browser Break It pass checking console/network logs. | PASS | `node --check`, `500/500` `:website:jsTest`, and `:website:test` passed. Live desktop/mobile Break It pass had `0` console errors, `0` failed requests, and clean logs. |

## Architecture

### Current Architecture
- `survive-world-renderer.js` draws static island geometry and dynamic actors with flat scalar `daylight`, late fog (`36..144m`), and a ground target ring.
- `survive-world.js` sends raw `position.heading` directly to the renderer with zero audio output.
- `survive-log.js` appends plain `<li>` lines with no category metadata.
- `survive.js` and `survive.html` render plain text HP/TP strings without gauge bars or a mute toggle.
- `survive.css` applies opaque dark pill backgrounds to labels and a red alert card to `#surviveWorldCombat`.

```mermaid
flowchart TD
    Template["survive.html"] --> World["survive-world.js"]
    Template --> Page["survive.js"]
    Page --> Log["survive-log.js"]
    World --> Renderer["survive-world-renderer.js"]
    Renderer --> Shader["Flat Daylight & Late Fog"]
    World --> NoAudio["No Audio Module"]
```

### New Architecture
- `survive-world-renderer.js` adds layered atmosphere, sun/moon sky bloom, water glint, ambient motes, a bobbing 3D target chevron, and strike/WS radial flashes using a pick-excluded glow material.
- `survive-audio.js` encapsulates zero-install procedural Web Audio SFX and phase ambience with persisted mute state and clean disposal.
- `survive-world.js` owns audio unlock/triggers, smooth `drawHeading` interpolation, and passes optional `locked` and `combatEffect` fields inside `position`.
- `survive-log.js` tags every journal line with `data-kind`.
- `survive.html`, `survive.js`, and `survive.css` deliver double-beveled translucent FFXI windows, floating text-shadow nameplates, HP/TP bars, an indigo Target Window, color-coded log lines, and `#surviveAudioToggle`.

```mermaid
flowchart TD
    Template["survive.html (Bars + Mute Toggle)"] --> World["survive-world.js (drawHeading + Triggers)"]
    Template --> Page["survive.js (Gauge Sync)"]
    Page --> Log["survive-log.js (data-kind Tags)"]
    World --> Audio["survive-audio.js (Web Audio SFX + Ambience)"]
    World --> Renderer["survive-world-renderer.js (Mist, Sky, Chevron, VFX)"]
    Renderer --> Pick["Pick Buffer (Glow Discarded)"]
```

#### Impact
- Visual presentation, audio immersion, and turning feel move closer to classic Final Fantasy XI with zero new dependencies or installs.
- Existing server APIs, saved MongoDB documents, keyboard/gamepad bindings, and `renderer.draw` parameter order remain fully compatible.
- Users can disable sound with `#surviveAudioToggle` and keep reduced-motion preferences respected.

## Assumptions
- Modern browsers support WebGL 1 and Web Audio API; missing `AudioContext` degrades silently.
- Existing `survive-world.test.js`, `survive-world-art.test.js`, and `survive-world-feedback.test.js` contracts remain authoritative.
- No Blender installation is required for this phase; existing authored actor JSON/atlas assets stay unchanged.

## Risks
- Over-bright fog or sky bloom can obscure distant landmarks; keep mist range bounded (`22..116m`) and verify in a real browser across desktop and narrow viewports.
- Floating glow, ambient motes, strike flashes, and target chevron triangles can intercept click picking; tag them with non-overlapping glow material `16.5` (`> 16.0`) and discard them when `pickCode > 0.0`.
- Autoplay restrictions can reject `AudioContext.resume()`; swallow autoplay rejections quietly and unlock only on user gesture.
- Additional optional DOM nodes can break minimal unit-test fixtures that omit `.style` or `.dataset`; guard `bar?.style` and `bar?.dataset`.
- Dense particle quads or shader branches can hurt frame rate; cap ambient motes at `24` quads and skip them under `prefers-reduced-motion`.

## Definition of Done
- [x] Spec reviewed and approved with matching fingerprint.
- [x] `survive-audio.js` and updates to renderer, world, log, template, page script, CSS, and READMEs implemented.
- [x] Unit tests cover audio, log classification, HP/TP gauges, 3D chevron/motes/flash pick exclusion, and `drawHeading` smoothing.
- [x] `node --check`, `:website:jsTest`, and `:website:test` pass on the committed candidate.
- [x] Local isolated candidate runtime check and Break It pass complete with test report covering `AC-1` through `AC-6`.
- [x] Independent combined review returns `ready` with zero blockers.
- [x] Pull request merged via CI queue and live revision readback confirmed.
- [x] Completed spec published in Builder with remote readback confirmed.

## Open Questions
- None.

## Implementation Notes
- Initial authority: scaffolded on `2026-12-20` for project `christopherbell-dev`.
- Blender is explicitly allowed as an install exception. This pass delivers shader, HUD, audio, and turning feel upgrades without installing anything.
- Offline STE rules were applied because this task did not fetch the upstream ASD-STE100 skill.
- Combined reviewer (`combined-reviewer`) returned `ready` with `0` blockers on `3b4abce7c3e91ba4a71a91166d95d347ec242fce`.
- PR `#1661` passed CI and squash-merged `3b4abce7c3e91ba4a71a91166d95d347ec242fce` as `be8ce53c91f7ae9e32fbd406dcb7a61072af11ee`.
- Production readback confirmed live server serves `be8ce53c91f7ae9e32fbd406dcb7a61072af11ee`.
- External issue closure does not apply because no source issue existed.
- Local `:website:test` ran on `1f2f732f` prior to the 3-line CSS mobile fix in `3b4abce7`. PR CI ran the full suite on `3b4abce7`.
- Non-blocking follow-ups: gate duplicate Escape `cancel` SFX, skip queued SFX on suspended `AudioContext`, and align `syncHealthGauge` with `Number.isFinite`.
- Non-blocking follow-ups: match `.survive-main-menu-panel` desktop bevel shadow and add a shader pick-discard unit test.
