# Particle assets and platform adapters

English | [简体中文](standalone-tools.zh-CN.md)

These source-checkout helpers can be used independently of whole-game migration. Python 3.11+ is required. They do not translate gameplay calls automatically. Inputs remain read-only; use a separate Godot output project.

## Cocos2d-x particle plists

Prepare the referenced external textures inside an existing target project, then run from the anything-to-godot checkout:

```sh
python scripts/convert_cocos_particles.py --source /source/effects --project /target/Godot --textures /target/Godot/assets/effects
```

Outputs are `data/particles.json`, generated baselines in `effects/source/`, editable `effects/<source-name>.tres` and `.tscn`, and the `cocos_particles/` runtime. Instantiate the scene, or call `CocosParticles.from_preset(resource)`. The Inspector exposes lifetime, emission, size, color, spin, gravity and editor preview. Resources shared by several instances share edits; use Make Unique for per-instance changes.

Rerunning updates descriptors and baselines, leaving existing editable scenes and resources untouched. Add `--check` to compare descriptors/baselines without rewriting them. Runtime files with local modifications cause conversion to fail instead of being replaced. Compare a new baseline and merge desired changes into the editable resource manually.

Supported gravity-mode runtime scope covers the following Cocos2d-x 3.13.1 behavior: emission timing, independent variances, signed speed, source random batching and coordinate/blend conversion. Only GL blend pairs `(ONE, ONE_MINUS_SRC_ALPHA)` and `(SRC_ALPHA, ONE)` are accepted. Basic radius mode is also supported, with Cocos2d-x 3.16 controlled numerical checks for radius interpolation, the -1 end-radius sentinel, angular motion, variances, Y-axis inversion and continuous emission. Named Particle Designer configName schemas remain uncovered. Radius presets expose editable start/end radii and clockwise orbit speed; independent rendered-pixel equivalence is not established by the numerical checks. Supply external textures under their source basename. When absent, base64 gzip/zlib embedded PNG data is decoded into `_embedded/<effect>.png` beneath the target texture directory. Decoding is limited to 64 MiB per image; malformed, truncated or trailing data is invalid input, while non-PNG formats are currently uncovered. Changed existing decoded textures are not overwritten. This is a custom editable Node2D simulation, not a GPUParticles2D conversion or a general Creator particle importer. Other engine versions need separate runtime verification. Preserve `PARTICLE-NOTICE.txt` with the runtime.

### Plist position and parameter rules

ID: `cocos2dx.particle.plist-position`. The [3.13.1 loader](https://github.com/cocos2d/cocos2d-x/blob/cocos2d-x-3.13.1/cocos/2d/CCParticleSystem.cpp) applies plist `sourcePositionx/y` to the emitter node. New scenes and `CocosParticles.from_preset` initialize that position as `(x,-y)`. Existing editable scenes keep their authored position on rerun; update them manually if they predate this conversion. Later preset changes do not overwrite node placement. Creator and Cocos2d-x 3.17.2 nondefault `sourcePositionCompatible=false` behavior are outside this rule.

ID: `cocos2dx.particle.plist-parameters`. Preserve signed variances, size/duration inputs and positive lifetime/capacity beyond Inspector hint ranges. Sample source size variance before bounding the resulting particle size; only end size -1 is the keep-size sentinel, and only duration -1 is continuous emission. A range hint must not silently change imported behavior. Omitted spin fields use zero, matching [Cocos Value numeric defaults](https://github.com/cocos2d/cocos2d-x/blob/cocos2d-x-3.17.2/cocos/base/CCValue.cpp). Embedded-texture fallback follows the [official loader](https://github.com/cocos2d/cocos2d-x/blob/cocos2d-x-3.17.2/cocos/2d/CCParticleSystem.cpp), restricted to PNG here.

These rules have official-source definitions and native asset/configuration checks, including Cocos2d-x 3.17.2 cpp-tests plists. That evidence does not establish 3.17.2 motion, random streams, blending or rendered-image equivalence.

### Fixed validation workspace

```sh
python scripts/validate_cocos_particle_assets.py --source /source/Particles --textures /source/Images --godot /tools/godot --workspace /work/checks/cocos-particles
```

This headless check copies inputs, converts supported effects, imports them in Godot, checks scene/constructor positions and resource parameters, then advances particles for finite-state and capacity checks. Uncovered effects and invalid inputs are reported separately. Uncovered means the converter has no implementation for that feature; it does not claim Godot lacks the capability. Unexpected converter failures fail the run. It is an asset/configuration check, not a source-trajectory or image comparator.

Use one fixed external workspace. The helper claims only an empty directory or one bearing its ownership marker, rejects overlap with source/texture/product directories, and locks against concurrent use. `work/` contains generated projects and import caches and is removed on success or failure; the next run also removes owned scratch left by an interrupted run. Only latest `report.json`, `engine.json` when produced, and `stdout.log`/`stderr.log` are retained. Do not store manual work inside this scratch directory. Existing user projects are never cleanup targets. The standalone converter continues to preserve editable output and does not delete it.

### Review disposable copies

Plan reports and receipts must use new paths outside protected inputs and deletion targets. Initial writes never replace existing files. Later receipt updates require the content hash to match the preceding write; temporary writes use unique files instead of a shared `.tmp` name.

Older helpers may have retained disposable project copies. Declare exact directories, review the inventory, then apply it with writers stopped:

```sh
python scripts/cleanup_workspace.py plan --root /work/migration --disposable evidence/old-run/project --protect /source/game --protect /target/game --report /work/cleanup-plan.json
python scripts/cleanup_workspace.py apply --plan /work/cleanup-plan.json --receipt /work/cleanup-receipt.json
```

Planning only records paths, file hashes and logical bytes. Applying checks the entire inventory before deleting anything, rejects changed contents, protected-path overlap and symbolic links/junctions, and records partial failures. Keep plans and receipts outside deletion targets. Operators decide what is disposable; the tool cannot detect manual edits or unused dependencies. Stop writers; this trusted local tool does not defend against hostile concurrent filesystem changes. Compressed files may reclaim fewer bytes than their logical size.

New helpers should use `validation_workspace()` for generated projects and import caches, cleaning on success and failure. Reuse one scratch directory per check; retain latest successful evidence and useful failure diagnostics separately. Keep source inputs, manual work, screenshots and reports outside disposable directories. Do not accumulate timestamped full project copies as evidence.

## AdMob Mediation and Game Center

```sh
python scripts/prepare_platform_services.py --project /target/Godot
python scripts/install_platform_sdks.py --project /target/Godot --cache /external/sdk-cache
```

The first command copies owned adapters and editable settings to `services/`; a changed existing file is rejected. The second downloads pinned upstream releases, validates SHA-256 and installs plugins. SDK source, binaries and caches are not vendored in anything-to-godot. It requires network access and an external cache. Versions and local compatibility annotations are recorded in `services/dependencies.lock.json`. Native templates are pinned to Godot 4.7.2; other export versions remain unverified.

Enable the installed AdMob editor plugin and, for iOS, Game Center Export plugin. Set the per-platform AdMob **App ID** in Project Settings (contains `~`). Configure ad-unit IDs (contain `/`) and leaderboard ID in `services/service_settings.tres`. Test ads default to enabled. Windows desktop mock is opt-in; it does not produce real requests. On macOS rerun the installer to install/activate the Game Center native extension; non-macOS installs defer that extension.

Attach `services/platform_services.gd` to an application-owned persistent Node. Preserve that owner while callbacks are pending. Route original calls through:

| Source responsibility | Target adapter |
| --- | --- |
| Initialize advertising | Service `_ready()` performs consent/initialization and preloading |
| Interstitial before continuation | `try_interstitial(callback)`; if false, continue immediately |
| Rewarded advertisement | `try_rewarded()` and `reward_earned`; award only on the reward signal |
| Banner layout | `banner_pixels_changed` |
| Save/submit best score | Save locally first, then `submit_best(score)` |
| Native leaderboard | `show_leaderboard()` |

AdMob Mediation needs a configured mediation group and installed network adapters; one AdMob ID does not configure other networks. Keep provider-specific logic inside an adapter extending `GameAdsBackend`. Do not replace game scoring or progression with SDK callbacks. Reward callbacks are deduplicated; closing alone is not a reward. UMP consent handling does not establish ATT or store privacy compliance.

Android requires JDK, Android SDK, matching Godot export templates and Gradle export. iOS requires macOS/Xcode, signing, Game Center entitlement and an App Store Connect leaderboard. Validate consent, real test advertisements, callbacks, banner geometry and GameKit on devices before release.

## Dependencies and validation boundaries

- Poing Studios [AdMob v5.1.0](https://github.com/poingstudios/godot-admob-plugin/releases/tag/v5.1.0), MIT. Installer preserves its license and adds `@static_unload` to two editor helper scripts, recorded in the lock.
- [GameCenterKit v1.0.1](https://github.com/keremvatandas/godot-ios-gamecenter/releases/tag/v1.0.1), MIT. Installer preserves its license. Google, Apple and mediation SDK terms apply separately.
- Particle runtime source provenance and MIT notice are included beside its code; game textures are not included.

Use these tools through the source helper scripts. Run offline tests and inspect generated assets in Godot; validate particle numerics, rendering and service callbacks separately. Desktop mocks do not establish mobile-build, real mediation, GameKit or native privacy-form support; those integrations still require device validation.
