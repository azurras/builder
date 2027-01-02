# Spec: Survive FFXI Terrain Atmosphere

- **Status:** `complete`
- **Project:** `christopherbell-dev`
- **Approval:** `research-reviewer` (`f61dd026a3309f42aac32ab1f6c66525a1cf9d68002aa61538c2439d2185fb28`)
- **Revision:** `90edc102c1aaeff1207019055732bd9dfcfa7cde`
- **Last Updated:** `2027-01-01`
- **Source Repo:** `https://github.com/azurras/christopherbell.dev.git`
- **Implementation Plan:** Local working checklist (`.scratch/survive-ffxi-terrain-atmosphere/survive-ffxi-terrain-atmosphere-plan.md`)
- **Proof Mode:** `runtime`

## Problem / Motivation
The live `/survive` West Ronfaure 3D scene lacks PS2-era Final Fantasy XI ground detail, campfire fidelity, prop grounding, and atmospheric contrast.

- The two hills flanking the camp road (`x = +-8, z = -13`) look like smooth bare heightfield mounds with sparse grass silhouettes.
- The campfire uses two large blurred radial sprites over flat stones and uncharred logs. Night fireflies appear as oversized blurred circles near the camera.
- Camp barrels are bare smooth cylinders. Structures, pillars, boulders, workbench, barrels, and the campfire ring lack dark grounded contact ambient occlusion.
- Close-range `FogExp2` haze washes out foreground and midground contrast across day, dusk, and night lighting phases.

## Goals
- Fill the West Ronfaure hills, crests, road edges, and forest floor with dense instanced 3D flora and ground clutter mapped to `R-1`.
- Rebuild the campfire with layered flame cards, a glowing ember bed, charred logs, crisp rising sparks, wispy smoke, and refined fireflies mapped to `R-2`.
- Upgrade camp barrels and supply props and add grounded contact ambient occlusion discs under structures, pillars, boulders, and camp props mapped to `R-3`.
- Tune day, dusk, and night lighting, fog density, color grading, and horizon contrast for PS2-era West Ronfaure fidelity mapped to `R-4`.
- Preserve quality-tier density scaling, reduced-motion behavior, non-pickable VFX isolation, and unit test coverage mapped to `R-5`.

## Non-Goals
- Do not modify `/music`, Java backend code, or files outside the owned Survive terrain, atmosphere, renderer, horizon, flora asset, and JS test files.
- Do not change walkable terrain elevation (`terrainHeight`, `groundHeight`) or server-side world coordinates.
- Do not add Void or Survive image upload features.

## Requirements
| ID | Requirement |
|---|---|
| R-1 | Populate West Ronfaure hills, camp crests (`x = +-8, z = -13`), road borders, and forest floor with dense instanced 3D flora tufts. Add mossy pebbles, fallen roots or logs, and low rock outcrops using wind sway and terrain-matched shading. |
| R-2 | Replace the campfire radial blob with layered animated flame cards, a glowing cracked coal bed, charred crossed logs, crisp sparks, and wispy smoke. Shrink fireflies to small crisp warm-gold points drifting near foliage and creek banks. |
| R-3 | Replace bare cylinder barrels with banded wooden barrels featuring stave profiles, recessed lids, dark iron hoops, and weathered timber. Add a camp supply crate or firewood stack and grounded contact ambient occlusion discs under structures, pillars, boulders, and camp props. |
| R-4 | Push `FogExp2` haze back so camp, hills, gate, and waystation stay crisp. Tune day, dusk, and night directional, hemisphere, grading, and horizon ridge contrast. |
| R-5 | Scale ground clutter, fire particles, fireflies, and sunbeams across `HIGH`, `MEDIUM`, and `LOW` quality presets. Freeze animation under reduced motion, keep VFX non-pickable, and update JS unit tests. |

## Acceptance Criteria
| ID | Requirement | Acceptance Criterion |
|---|---|---|
| AC-1 | R-1 | Dense instanced 3D flora tufts, mossy pebbles, fallen logs, and rock outcrops cover the camp hills (`x = +-8, z = -13`), road borders, and forest floor. Screenshots and JS tests confirm crest silhouettes and wind sway. |
| AC-2 | R-2 | The campfire renders layered flame cards, a glowing cracked coal bed, charred logs, small crisp sparks, and wispy smoke. Night fireflies render at one-third prior point size near foliage and creek banks away from the camera. |
| AC-3 | R-3 | Camp barrels render stave ridges, recessed lids, and dark iron hoops alongside a camp supply crate or firewood stack. Non-pickable contact ambient occlusion discs sit beneath the gate, waystation, pillars, boulders, barrels, workbench, and fire pit. |
| AC-4 | R-4 | `PHASE_LIGHTING` lowers `fogDensity` while keeping `NIGHT > DUSK > DAY`, `sunDir[2] > 0`, and `hemiIntensity >= 1.0`. Live `/survive` renders crisp sunlit day, amber dusk, and moonlit indigo night contrast with matched horizon ridges. |
| AC-5 | R-5 | `setQuality` scales foliage, clutter, fire, and firefly pools across `HIGH`, `MEDIUM`, and `LOW`. Reduced motion freezes animation, VFX stay excluded from occluders, and JS tests, Gradle checks, and Playwright candidate checks pass. |

## Verification
Run targeted JS unit tests, full Gradle checks, and local candidate runtime verification with Playwright desktop dark/light and `390x844` mobile screenshots.

| Criterion | Strategy | Status | Observed Evidence |
|---|---|---|---|
| AC-1 | Run `node --test` on Survive scenery tests and visually inspect live `/survive` desktop and mobile screenshots of the flanking camp hills and road edges. | PASS | `node --test` passed (163/163); live `/survive` screenshots confirm dense ferns, wildflowers, and ground clutter cresting both flanking hills. |
| AC-2 | Run `node --test` on campfire, ember, smoke, and firefly shader/pool tests and visually inspect live `/survive` campfire and night firefly screenshots. | PASS | `node --test` passed; live `/survive` confirms sculpted flame cards, cracked glowing coal bed, charred logs, tiny sparks, and subtle warm-gold fireflies. |
| AC-3 | Run `node --test` on barrel, prop, and contact AO non-pickable assertions and visually inspect live `/survive` camp props and structure bases. | PASS | `node --test` passed; live `/survive` confirms banded barrels with iron hoops, supply crate, firewood stack, and grounded dark contact AO discs. |
| AC-4 | Run `node --test` on `PHASE_LIGHTING`, `PHASE_GRADING`, and `createRonfaureHorizon` assertions and visually inspect `/survive` lighting and haze clarity. | PASS | `node --test` passed; live `/survive` confirms crisp midground hills, gate, and waystation with balanced day/dusk/night contrast and ridge blending. |
| AC-5 | Run `node --test` quality-tier and reduced-motion tests, run all 10 non-Music candidate feature groups via `Start-Candidate.ps1`, and run `:website:check :website:bootBuildInfo :website:bootJar --rerun-tasks`. | PASS | Gradle `:website:check :website:bootBuildInfo :website:bootJar --rerun-tasks` passed; all 9 map feature groups and Playwright visual capture passed with 0 errors and 0 leftover listeners. |

## Architecture

### Current Architecture
- `survive-three-scenery.js` builds a 4-layer splat terrain, 650 golden-spiral grass clumps, two radial-glow campfire sprites, bare cylinder barrels, and async `.glb` landmarks.
- `survive-atmosphere.js` builds 10 forest sunbeams and 24 night fireflies with large point sizes (`3..26 px`) including meadow points close to camp.
- `survive-three-renderer.js` sets `FogExp2` densities (`0.0068` day, `0.0085` dusk, `0.0098` night), `PHASE_LIGHTING`, and `PHASE_GRADING`.
- `survive-horizon.js` renders two distant ridge rings and the northern San d'Oria skyline with static ridge tints.

```mermaid
flowchart TD
    Renderer["survive-three-renderer.js"] --> Scenery["survive-three-scenery.js"]
    Scenery --> Atmosphere["survive-atmosphere.js"]
    Scenery --> Horizon["survive-horizon.js"]
    Scenery --> SparseFlora["Sparse Spiral Grass + Radial Fire + Bare Barrels"]
```

### New Architecture
- `survive-three-scenery.js` adds dense hill-crest, flank, road-border, and meadow instanced 3D flora cards (`flora-alpha.png`), mossy pebbles, fallen roots or logs, and rock outcrops.
- `survive-three-scenery.js` rebuilds the campfire with layered animated flame cards, an emissive cracked coal bed, charred logs, and crisp sparks.
- `survive-three-scenery.js` upgrades camp barrels with iron hoops, adds a supply crate or firewood stack, and adds procedural contact ambient occlusion discs.
- `survive-atmosphere.js` shrinks night fireflies to crisp small warm-gold points (`1.8..9.0 px`) positioned near creek banks and woodland foliage away from the camp camera.
- `survive-three-renderer.js` reduces close-range `FogExp2` density and refines day, dusk, and night lighting and grading contrast.
- `survive-horizon.js` tunes ridge and citadel base contrast for clearer midrange visibility across day, dusk, and night.

```mermaid
flowchart TD
    Renderer["survive-three-renderer.js (Crisp Fog + Lighting)"] --> Scenery["survive-three-scenery.js"]
    Scenery --> Flora["Dense 3D Flora + Clutter InstancedMeshes"]
    Scenery --> Campfire["Layered Flame Cards + Coal Bed + Crisp Sparks"]
    Scenery --> PropsAO["Banded Barrels + Crate/Wood + Contact AO Discs"]
    Scenery --> Atmosphere["survive-atmosphere.js (Crisp Small Fireflies)"]
    Scenery --> Horizon["survive-horizon.js (Balanced Ridges)"]
```

#### Impact
- Visual quality in `/survive` improves immediately on desktop and mobile with zero server API, database, or gameplay coordinate changes.
- All added geometry uses instancing and shared procedural textures, keeping draw calls bounded and scaling down on `MEDIUM` and `LOW` quality presets.
- All new VFX, foliage, clutter, and contact AO meshes set `userData.pickable = false`, preventing raycast picking regressions.

## Assumptions
- Local candidate verification runs on the isolated MongoDB `test` database via `ops\local\Start-Candidate.ps1 -WithTestAdministrator -EnableSharedFolder` on assigned port `18004`.
- `/music` remains excluded locally because `-MusicMediaToolsRoot` is unavailable on this host.
- Existing `flora-alpha.png` provides high-contrast alpha-cutout fern, grass, and wildflower foliage for instanced 3D cards. Visual inspection determines if edge touchups are needed.

## Risks
- Excess grass or clutter instances on `HIGH` risk GPU fragment overdraw; keep alpha-tested instanced pools bounded and scale `count` across `HIGH`, `MEDIUM`, and `LOW`.
- Lowering `fogDensity` too far risks exposing distant ridge seams; verify horizon blending in live `/survive` screenshots and keep `FogExp2` enabled on horizon materials.
- Contact AO discs placed flush with terrain risk z-fighting; lift discs slightly above terrain and apply `polygonOffset` with `depthWrite: false`.
- Duplicate `customProgramCacheKey` values on patched `MeshStandardMaterial` instances fail existing unit tests; assign a unique cache key to every patched material.

## Definition of Done
- [x] All acceptance criteria pass verification on the committed candidate.
- [x] Targeted JS unit tests and full Gradle `:website:check :website:bootBuildInfo :website:bootJar --rerun-tasks` pass.
- [x] Isolated local candidate passes all 10 non-Music feature groups and Playwright dark/light desktop plus `390x844` mobile visual inspections.
- [x] Independent combined review returns `ready` with zero blockers.
- [x] Spoke PR preflight passes and PR is created without merging.

## Open Questions
- None.

## Implementation Notes
- Initial authority: scaffolded on `2027-01-01` for project `christopherbell-dev` at base commit `6bf8e59f9168b829e805c87380b7fa49bd193c25`.
- Delivered via PR `#1733` (`https://github.com/azurras/christopherbell.dev/pull/1733`), squash-merged as `7b827e7169922a36da783ec891e94b59ad7479db`, and verified live in production via `/actuator/info`.
