# Spec: Upgrade Survive actors to rigged FFXI SkinnedMesh models

- **Status:** `complete`
- **Project:** `christopherbell-dev`
- **Approval:** `independent-research-reviewer` (`3e753f6c2f6b8f7fb10426c179d1f13255bab5cc30ea6e49badbcf4adb5031a5`)
- **Revision:** `404424e8bba4d1649ae2f486d2caaac5971ebbc1`
- **Last Updated:** `2027-01-01`
- **Source Repo:** `https://github.com/azurras/christopherbell.dev.git`
- **Implementation Plan:** Local working checklist (`C:\Users\Christopher\Developer\christopherbell.dev-worktrees\.scratch\survive-ffxi-rigged-actors\upgrade-survive-actors-to-rigged-ffxi-skinnedmesh-models-plan.md`)
- **Proof Mode:** `runtime`

## Problem / Motivation
Players in `/survive` see rigid mannequin primitives instead of PS2-era Final Fantasy XI characters and wildlife. Live screenshots and `.glb` inspections confirm four concrete defects.

- `ffxi-adventurer.glb`, `ffxi-boar.glb`, `ffxi-wolf.glb`, and `ffxi-bear.glb` export with `skins=0`, `animations=0`, and disconnected rigid sub-meshes.
- The adventurer uses a tiny head, flat triangular cape, and stiff joint pivots driven only by manual rotation math.
- `RIM_PRESETS.NIGHT.strength` equals `0.48` and patches hair, face, skin, and cloth materials, creating harsh silver tin-foil outlines.
- `survive-three-actors.js` clones templates with `Object3D.clone(true)` and lacks `THREE.AnimationMixer` clip playback and skeletal bone rebinding.

## Goals
- Replace `ffxi-adventurer.glb` with a rigged PS2-era FFXI Hume/Elvaan `SkinnedMesh` character containing eight embedded animation clips (`R-1`).
- Replace `ffxi-boar.glb`, `ffxi-wolf.glb`, and `ffxi-bear.glb` with rigged quadruped `SkinnedMesh` models containing four embedded animation clips each (`R-2`).
- Upgrade painterly diffuse/normal actor textures with baked crevice AO and record exact SHA-256 hashes in `ART-CREDITS.md` (`R-3`).
- Drive skeletal animation in `survive-three-actors.js` with independent skeleton cloning, `THREE.AnimationMixer` crossfading, and `HandR`/`ArmL` bone attachment (`R-4`).
- Eliminate tin-foil Fresnel glare by reducing `RIM_PRESETS`, excluding hair/face/skin/cloth from rim shading, and calibrating PBR roughness and metalness (`R-5`).
- Expand `survive-three-actors.test.js` to verify skinned cloning, clip crossfading, bone attachment, disposal, and calibrated rim/material values (`R-6`).

## Non-Goals
- Do not modify `/music` or require `-MusicMediaToolsRoot` locally.
- Do not add Void or Survive image uploads.
- Do not edit scenery `.glb` models, terrain shaders, camera rigs, or files outside the assigned actor ownership set.
- Do not use low-poly Quaternius character packs or unrigged primitive assemblies.

## Requirements
| ID | Requirement |
|---|---|
| R-1 | Author `ffxi-adventurer.glb` in Blender `5.3.1` as a rigged `SkinnedMesh` (`skins=1`, smooth shading, 2,500–5,500 triangles, `< 400 KB`) with ~7.5-head FFXI proportions. Include sculpted body, layered hair, natural face, San d'Orian tunic, pauldrons, belt, gauntlets, greaves, multi-bone cloak, and `HandR`/`ArmL` bones. Embed `KeeperHood`, `RaiderHelm`, `Cloak`, and clips `Idle`, `Walk`, `Run`, `Attack`, `Skill`, `Hit`, `Fish`, and `Rest`. |
| R-2 | Author `ffxi-boar.glb`, `ffxi-wolf.glb`, and `ffxi-bear.glb` in Blender `5.3.1` as smooth organic quadruped `SkinnedMesh` assets (`skins=1`, `< 400 KB` each) with clean fur/hide UVs, baked crevice AO, and embedded clips `Idle`, `Walk`, `Attack`, and `Fall`. |
| R-3 | Upgrade `face-diffuse.png` and actor/creature diffuse/normal textures as needed with painterly FFXI-style detail and baked crevice AO, and update `website/src/main/resources/static/images/survive/ART-CREDITS.md` with new SHA-256 hashes. |
| R-4 | Update `website/src/main/resources/static/js/survive-three-actors.js` to clone `SkinnedMesh` hierarchies with independent `THREE.Skeleton` bindings and play embedded clips via `THREE.AnimationMixer` with crossfading. Attach weapons to `HandR` and bucklers to `ArmL`, preserve reduced-motion and fallback behavior, and uncache mixers on `dispose()`. |
| R-5 | Reduce `RIM_PRESETS` strength to warm subtle values (`DAY: 0.06`, `DUSK: 0.10`, `NIGHT: 0.09`) and exclude `mat_hair`, `mat_face`, `mat_skin`, `mat_tunic`, `mat_cloak`, and `mat_keeper`. Calibrate PBR roughness and metalness (`cloth >= 0.85`, `leather = 0.65`, `armor metalness = 0.55`, `armor roughness = 0.42`). |
| R-6 | Update `website/src/test/js/survive-three-actors.test.js` to verify skinned cloning, `AnimationMixer` clip crossfading, bone attachment, disposal, reduced-motion handling, and updated Fresnel rim and PBR material settings. |

## Acceptance Criteria
| ID | Requirement | Acceptance Criterion |
|---|---|---|
| AC-1 | R-1 | Binary inspection of `ffxi-adventurer.glb` confirms `skins >= 1`, `animations == 8` (`Idle`, `Walk`, `Run`, `Attack`, `Skill`, `Hit`, `Fish`, `Rest`), triangle count in `2500..5500`, file size `< 409600` bytes, and named `HandR` and `ArmL` bones. |
| AC-2 | R-2 | Binary inspection of `ffxi-boar.glb`, `ffxi-wolf.glb`, and `ffxi-bear.glb` confirms `skins >= 1`, `animations == 4` (`Idle`, `Walk`, `Attack`, `Fall`), valid UV attributes, and file size `< 409600` bytes for each file. |
| AC-3 | R-3 | Every modified `.glb` and texture file exists under `static/images/survive/ronfaure/`, renders cleanly without missing textures, and matches its SHA-256 hash in `ART-CREDITS.md`. |
| AC-4 | R-4 | `survive-three-actors.js` binds independent skeletons for cloned actors, crossfades `AnimationMixer` clips across movement/combat/fishing/rest/fall states, attaches weapons to `HandR` and bucklers to `ArmL`, respects `animate === false`, and stops/uncaches mixers on `dispose()`. |
| AC-5 | R-5 | `RIM_PRESETS` uses `DAY: 0.06`, `DUSK: 0.10`, `NIGHT: 0.09`, excludes hair/face/skin/cloth from Fresnel rim shading, and sets matte cloth (`roughness >= 0.85`), semi-matte leather (`roughness == 0.65`), and realistic steel (`metalness == 0.55`, `roughness == 0.42`). |
| AC-6 | R-6 | Node JS unit tests (`survive-three-actors.test.js` and full JS suite) and Gradle `:website:check` pass. Isolated local runtime verification passes all 10 non-Music features, and Playwright desktop/mobile `/survive` screenshots pass with zero console errors. |

## Verification
Run targeted binary inspections, Node JS unit tests, full Gradle checks, isolated local runtime verification, and visual Playwright inspection on the committed candidate SHA.

| Criterion | Strategy | Status | Observed Evidence |
|---|---|---|---|
| AC-1 | Run Python glTF binary inspector on `ffxi-adventurer.glb` to assert skin count, animation names, triangle count, byte size, and bone names. | PASS | `inspect_glbs.py` confirmed `skins=1`, 8 clips (`Idle`, `Walk`, `Run`, `Attack`, `Skill`, `Hit`, `Fish`, `Rest`), 2908 tris, 340180 bytes, and `HandR`/`ArmL` bones. |
| AC-2 | Run Python glTF binary inspector on `ffxi-boar.glb`, `ffxi-wolf.glb`, and `ffxi-bear.glb` to assert skin count, animation names, UV attributes, and byte sizes. | PASS | `inspect_glbs.py` confirmed `skins=1`, 4 clips (`Idle`, `Walk`, `Attack`, `Fall`), UVs, `COLOR_0` AO, and sizes 126904, 114872, and 113852 bytes. |
| AC-3 | Compute SHA-256 hashes of all updated `.glb` assets and compare directly against `ART-CREDITS.md`. | PASS | `ART-CREDITS.md` records exact SHA-256 hashes for all four `.glb` models and `face-diffuse.png` (`63508` bytes), and all returned HTTP `200` on `/survive`. |
| AC-4 | Run `node --test website/src/test/js/survive-three-actors.test.js` testing skinned clone independence, `AnimationMixer` crossfade state transitions, `HandR`/`ArmL` bone attachment, reduced motion, and disposal. | PASS | `node --test` passed all 26 actor and renderer tests, verifying independent skeletons, clip crossfading, `HandR`/`ArmL` bone sockets, reduced motion, and disposal. |
| AC-5 | Run `node --test website/src/test/js/survive-three-actors.test.js` asserting `RIM_PRESETS` strengths, excluded materials, and PBR roughness/metalness values, plus visual screenshot review in `/survive` across day and night. | PASS | Unit tests verified `DAY: 0.06`, `DUSK: 0.10`, `NIGHT: 0.09`, excluded hair/face/skin/cloth, and PBR calibration; nighttime screenshots confirmed zero tin-foil glare. |
| AC-6 | Run full `:website:check :website:bootBuildInfo :website:bootJar --rerun-tasks`, isolated candidate 10-feature verification, and Playwright desktop (`1440x900` dark/light) and mobile (`390x844`) `/survive` screenshots inspected via `read_file`. | PASS | Full Gradle check/build, isolated feature suite, and Chrome Playwright desktop/mobile `/survive` checks passed with zero console errors and zero leftover listeners. |

## Architecture

### Current Architecture
- Blender export scripts produced four unrigged `.glb` actor meshes with `skins=0` and `animations=0`.
- `survive-three-actors.js` clones `gltf.scene` with `clone(true)` and rotates named rigid nodes (`ArmL`, `ArmR`, `LegL`, `LegR`, `Cloak`) manually per frame.
- `createSharedActorMaterials` applies high-strength Fresnel rim lighting (`0.26`–`0.48`) to all actor materials except eyes and wood/sail structures.

```mermaid
flowchart TD
    RigidGLB["Unrigged GLB (skins=0, anims=0)"] --> ShallowClone["scene.clone(true)"]
    ShallowClone --> ManualPivot["animateHumanoidRig / animateQuadrupedRig"]
    HighRim["RIM_PRESETS (0.26 - 0.48)"] --> AllActorMats["Cloth, Hair, Face, Armor"]
```

### New Architecture
- A reproducible Blender `5.3.1` Python script builds rigged `SkinnedMesh` hierarchies with smooth vertex weights, clean UVs, and baked crevice AO. Each exported asset embeds glTF `Action` clips for the adventurer and three wildlife species.
- `survive-three-actors.js` clones `SkinnedMesh` templates through a self-contained `cloneSkinnedHierarchy` helper that rebinds every `SkinnedMesh` to its own cloned `THREE.Skeleton`.
- Each pooled rigged actor owns a `THREE.AnimationMixer` that crossfades clips (`Idle`, `Walk`, `Run`, `Attack`, `Skill`, `Hit`, `Fish`, `Rest`, `Fall`) and attaches weapons directly to the `HandR` bone.
- `createSharedActorMaterials` restricts subtle warm Fresnel rim shading (`0.06`–`0.10`) to armor, leather, and creature hides while keeping hair, face, skin, and cloth matte and natural.

```mermaid
flowchart TD
    RiggedGLB["Rigged GLB (SkinnedMesh + Clips)"] --> SkinnedClone["cloneSkinnedHierarchy (Independent Skeleton)"]
    SkinnedClone --> Mixer["THREE.AnimationMixer (Crossfade Clips)"]
    SkinnedClone --> BoneSocket["HandR / ArmL Bone Attachment"]
    SubtleRim["RIM_PRESETS (0.06 - 0.10)"] --> ArmorLeather["Armor, Leather, Creature Hides Only"]
    MattePBR["Matte PBR (Cloth >= 0.85)"] --> HairFaceCloth["Hair, Face, Skin, Cloth (No Rim)"]
```

#### Impact
- Players see smooth-skinned PS2-era FFXI characters and wildlife with flowing animations and natural non-metallic shading.
- Existing fallback primitives and manual pivot paths remain intact if a `.glb` fails to load or contains no skin.
- Shared `BufferGeometry` and shared PBR materials remain pooled across actors with zero per-frame allocations or disposal leaks.

## Assumptions
- Blender `5.3.1` is installed at `C:\Program Files\Blender Foundation\Blender 5.3\blender.exe` on this host.
- Three.js `0.169.0` (`three.module.min.js` and `GLTFLoader.js`) supports `SkinnedMesh`, `THREE.Skeleton`, and `THREE.AnimationMixer` without extra vendored files.
- `/music` remains excluded from local candidate verification because `-MusicMediaToolsRoot` is unavailable on this host.

## Risks
- `Object3D.clone(true)` leaves cloned `SkinnedMesh` instances bound to the template skeleton; a dedicated `cloneSkinnedHierarchy` helper and unit test mitigate shared-pose corruption.
- Embedded textures inside `.glb` files can bloat file size past `400 KB`; pairing compact external diffuse/normal textures with clean UVs keeps each `.glb` well under `400 KB`.
- Changing Fresnel exclusions updates `survive-three-actors.test.js`; updating assertions and running the full JS test suite confirms no regressions.

## Definition of Done
- [x] All acceptance criteria pass verification on the committed candidate.
- [x] All four actor `.glb` files pass binary skin, animation, triangle, and size checks.
- [x] `ART-CREDITS.md` records updated SHA-256 hashes for all modified `.glb` assets.
- [x] Full Gradle `:website:check :website:bootBuildInfo :website:bootJar --rerun-tasks` passes cleanly.
- [x] Isolated local runtime verification passes all 10 non-Music features and tears down with zero listeners.
- [x] Playwright desktop (dark/light) and mobile (`390x844`) `/survive` screenshots are visually inspected via `read_file`.
- [x] Independent combined review returns `ready` with zero blockers.

## Open Questions
- None.

## Implementation Notes
- Initial authority: scaffolded on `2027-01-01` for project `christopherbell-dev` at base commit `6bf8e59f9168b829e805c87380b7fa49bd193c25`.
- Delivery outcome: PR `#1734` merged into `main` as `3f5d594869d776dccd8413b0d5283aacf9d8eb46` and verified live on `https://www.christopherbell.dev/actuator/info`.
