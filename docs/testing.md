# Testing and acceptance

English | [简体中文](testing.zh-CN.md)

For exported .NET targets, run the actual executable with matching assemblies and runtime. Observe from initialization: record the first process/physics updates and explicit early-time checkpoints before steady state. Do not sleep past startup before sampling. Check spawn transforms, grounded/contact state, input readiness and initialization errors against independent expectations. A later stable pose cannot establish correct startup. Separate ordinary startup from instrumented entry points; use off-screen images and headless logic checks. An incorrect spawn transform or missing required startup resource must fail the check.

## Off-screen-first validation

Prefer off-screen rendering for automated image comparisons and headless execution for logic checks. Do not open a visible editor or game window, bring it to the foreground, or take input focus during routine verification. Inspect helper and build scripts too: an embedded graphical startup check is still a graphical operation.

Record whether the rendering path creates a native window and whether it remains invisible throughout initialization, capture and shutdown. Moving a window outside the desktop does not establish that it cannot flash on screen. Use a verified non-displaying path; otherwise leave the image check pending and continue independent headless checks. Visible interactive checks are separate and run only when requested.

Headless success is not image evidence. Image acceptance requires real viewport pixels, a nonblank positive control, an intentional visual-error negative control, and the declared source/target comparison. Record simulation/input coverage separately: a frozen static preview does not validate gameplay or actual keyboard delivery.

Standard Godot is supported through project scripts, command-line runs and logs. Godot Agent Engine is an optional automation enhancement: persistent scene sessions, state queries, input injection, exact stepping and offscreen capture reduce repeated setup and per-case verification scripts. Measure efficiency for the actual workload; the custom engine is not a migration prerequisite.

For a supplied Godot Agent Engine with scene sessions, use the optional [fixed-step trace collector](gameplay-traces.md#optional-agent-engine-collection). It reuses native action injection and offscreen capture in isolated project copies. Record its editor/API hashes and keep its results separate from the migration's baseline engine and exported-player checks.

For concrete launch/capture steps, use the [non-displaying rendering recipes](offscreen-validation.md): Cocos2d-x hidden context and rendered-framebuffer capture, Godot Agent scene capture, and standard Godot/Web boundaries.

## Effective project settings

Use `;` comments in Godot configuration files, following [ConfigFile syntax](https://docs.godotengine.org/en/4.6/classes/class_configfile.html). `#` is not a configuration comment. Depending on its contents, it can consume text into an unintended key or cause a parse failure; do not assume every later setting is always ignored. Keep generated `project.godot` version headers and verify values interpreted by the selected engine before diagnosing rendering.

The maintained [headless settings probe](../tests/engine/check_project_settings.gd) checks a disposable project's actual scalar/Color values, rather than searching file text. Create a nonempty `expected-settings.json`, for example:

```json
{
  "display/window/size/viewport_width": 960,
  "rendering/environment/defaults/default_clear_color": {
    "$type": "Color", "values": [0, 0, 0, 1]
  }
}
```

Run with the selected editor executable and a new report path:

```sh
godot --headless --path /checks/project-copy --script /tools/anything-to-godot/tests/engine/check_project_settings.gd -- /checks/expected-settings.json /checks/settings-report.json
```

Require exit 0, `passed=true`, nonzero checks and clean logs. The report retains engine identity, project/expectation hashes and actual/expected values. It refuses an existing report and does not edit the project. Unsupported expectation types fail; supported values are null, boolean, number, string and typed Color. Parsing/startup can fail before a report is written. This validates configuration, not pixels or gameplay. Opt-in native regression: set `ANYTHING_TO_GODOT_TEST_GODOT` and run `tests/test_project_settings_probe.py`; it includes valid semicolon comments, an invalid hash-comment case, later-setting behavior and report preservation.

## Release-build behavior

Exercise the clean exported Release build through its actual menu and input path: enter gameplay, change modes or scenes, and restart where supported. Direct scene instantiation and controlled traces can validate game state while missing a broken menu callback. Record Debug and Release results separately.

GDScript does not evaluate `assert` expressions in non-debug builds. Keep scene changes, saves, resource loading and other required operations outside assertions; handle failures in executable code. See the [Godot 4.6 assertion contract](https://docs.godotengine.org/en/4.6/tutorials/scripting/gdscript/gdscript_basics.html#assert-keyword). When fixing a Release-only failure, retain the failing case and verify the corrected Release interaction rather than relying on an editor rerun.

## Font coverage on export targets

A nonblank screen does not establish readable text. Inventory the strings and dynamic character ranges used by menus, gameplay, pause and result pages; verify their coverage in the fonts actually bundled for the export target. Include punctuation and all supported locales. Subset fonts must be rebuilt when that inventory changes.

Godot 4.6 implements [SystemFont](https://docs.godotengine.org/en/4.6/classes/class_systemfont.html) on iOS, Linux, macOS and Windows; other platforms fall back to the default theme font. For Web exports, bundle appropriately licensed fonts and apply them to explicit node font overrides as well as the default theme. A default-theme change cannot replace a node's existing font override. Verify actual target screenshots of each text-bearing state, and retain font attribution and license texts.

## Core checks

Run from the repository root:

```sh
python -m unittest discover -s tests -v
python scripts/dev.py engines --json
python scripts/check_repository.py
```

Offline tests cover CLI contracts, types/scopes, diagnostics, source mappings, deterministic generation and source/output isolation. Prepared-project tests require [external validation inputs](validation-inputs.md); otherwise they report skips. Keep generated outputs, caches and logs outside the product checkout.

An optional headless resource-lifetime check exercises retained/released reference controls and actual private WAV playback cleanup:

```sh
python tests/check_resource_release.py --godot /path/to/godot --workspace /work/checks/resource-release
```

It uses a synthetic clip, a bounded wall-clock wait and shutdown diagnostics. This checks cleanup, not sound or hardware latency. See [audio cleanup guidance](migration/cross-cutting.md#audio).

## Choose checks for the change

| Change | Required evidence |
|---|---|
| Documentation | Valid links, runnable examples and accurate support claims |
| CLI/report | Success/failure paths, JSON schema, exit codes and compatibility |
| Source reader | Versioned valid/damaged/unsupported inputs, references and read-only behavior |
| Conversion rule | Valid target output, correct mapping, explicit unsupported behavior and a meaningful regression |
| Runtime adapter | Actual source/target execution at the relevant lifecycle and frame phases |
| Performance | Equal environment/input, preserved behavior and measured cost |

Core tests do not call paid services or require credentials. Engine and model integrations run explicitly. Record versions, inputs, commands and results; unavailable checks remain unverified.

## Source/target comparisons

### Function and Cocos2d-x references

Use the documented [code-created UI profile](validation-inputs.md#cocos2dx-2048) or [native physics scene](validation-inputs.md#official-physics).

Compile actual source methods with declared shims where needed. Keep raw diagnostics, agent-prepared inputs and manual ports distinct. A logic reference is narrower than running the source engine.

### Exported reference acceptance

The prepared Cocos2d-x reference can use the same checks in an exported application. Copy `tests/engine/cocos2dx_2048_checks.gd` and `tests/engine/validate_2048_export.gd` into the target's `acceptance/` directory. Add the optional autoload to the target project before exporting:

```ini
[autoload]
MigrationAcceptance="*res://acceptance/validate_2048_export.gd"
```

The autoload does nothing during ordinary play. With the verification flag, it replaces the initial scene with an isolated test instance and exercises the same board/input/menu/save/restart assertions used by `validate_2048.gd`. Give it fresh, externally generated C++ reference cases:

```sh
EXPORTED_APPLICATION --headless --fixed-fps 60 --quit-after 600 -- --migration-check --cases /work/checks/cases.json
```

Require exit 0, a newly written `godot-validation.json`, no failed assertions and clean engine stderr. Corrupt one expected score in a separate case file and require exit 1; a timeout or merely reaching `--quit-after` is not success. Also launch the exported application without the verification flag to check ordinary startup. Godot 4.6.3 release templates do not expose the editor's external `--script` entry point; preserve verification resources inside the exported target when this optional check is needed.

Test saves are assigned before the scene enters the tree. Checks also write `godot-notices.json` from the actual engine's license/copyright APIs; preserve applicable notices alongside distributed binaries and retain the source license. Windows export/runtime evidence does not establish Linux, mobile, device input or visual parity.

Check the actual template's command-line options. Standard templates disable path overrides by default, so editor support for `--script` does not establish template support; unknown arguments can be silently ignored. Parse option columns in `--help`, not descriptions mentioning a flag. Use an explicit verification entry inside the export, and bind code, asset and build differences between instrumented and delivered variants to the report. See [command-line availability](https://docs.godotengine.org/en/4.6/tutorials/editor/command_line_tutorial.html).

Verify data opened through FileAccess in the actual package; use Keep File or non-resource export filters where needed. Deliberately exclude required data and require a clear startup failure. Editor success or exit 0 alone is insufficient. See [FileAccess and exported files](https://docs.godotengine.org/en/4.6/classes/class_fileaccess.html) for raw-file versus imported-resource access.

### Creator frame loops

```sh
python scripts/compare_creator_frame_loop.py --web /work/original-web --source /work/source --browser /path/to/browser --target /work/godot-port --godot /path/to/godot --output /work/new-frame-check
```

Require fresh repeated original traces and a matching prepared target. Select `--scenario opening`, `combat` or `progression` for the declared flows in [spec 0011](../specs/0011-creator-frame-loop.md). Compare ordered states, timers, input, score/life, actor membership and exact controlled-random consumption. Preserve numeric tolerances and exact discrete-state comparisons.

Negative controls must detect wrong state, types, counts and input/random tapes. Verify the actual source backend and update phases rather than inferring them from comments.

### Creator rendering

`scripts/compare_creator_scene_render.py` uses the same source/browser/target/output arguments. Select:

| Mode | Scope |
|---|---|
| `controlled` | Declared static poses, text fixture and settlement layout |
| `animation` | Automatic native/source clip clocks with particles disabled |
| `live` | Particle-enabled scenes; optional fixed particle inputs for repeatability |

See [scene-image requirements](../specs/0012-creator-scene-images.md), [font capture](../specs/0013-creator-label-fonts.md), [render settings](../specs/0014-creator-render-baseline.md) and [animation clocks](../specs/0016-creator-animation-clock.md).

Use identical internal resolution and explicit render settings. Test small text ink and sparse particle foregrounds independently of large region averages. Retain state guards, PNGs, metrics, hashes and errors. A deterministic screenshot does not establish source/target equality.

Some legacy image-comparison helpers create small unfocusable, non-topmost windows; this does not satisfy the non-displaying-path requirement above. Inspect the selected helper before invoking it. Internal render resolution is independent of window size. Browser tests run headlessly.

### Creator particles and resources

| Check | Entry point |
|---|---|
| Birth parameters and random draw consumption | `scripts/compare_creator_particle_births.py` / [spec 0017](../specs/0017-creator-particle-births.md) |
| Lifetime selector fingerprints and native bindings | `scripts/compare_creator_particle_lifetimes.py` / [spec 0018](../specs/0018-creator-particle-lifetime-selectors.md) |
| Burst boundaries and cohorts | `scripts/compare_creator_particle_bursts.py` / [spec 0022](../specs/0022-creator-particle-bursts.md) |
| Stretched geometry | `scripts/compare_creator_particle_stretch.py` / [spec 0024](../specs/0024-creator-stretched-particles.md) |
| Birth, pose, age and prewarm images | `scripts/compare_creator_particle_render.py` / [particle contract](../specs/0010-creator-native-particles.md) |
| Texture RGBA/import settings | `tests/engine/validate_creator_texture_pixels.gd` / [spec 0015](../specs/0015-creator-texture-pixels.md) |
| Depth, bounds and sorting controls | [spec 0019](../specs/0019-creator-particle-depth.md), [0020](../specs/0020-creator-particle-bounds.md), [0023](../specs/0023-creator-particle-sorting.md) |

Run parameter, scheduler and image checks independently. Incorrect fingerprints, draw order, transparent RGB and missing geometry must fail their respective controls. Keep failed gates in reports even when another check passes.

## Runtime UI acceptance

Exercise every visible source menu route and destination. Test actual button/pointer input, scrolling at top/middle/bottom, a held pointer before movement, cancellation, empty/funded/long-value states and localized text.

Verify that the intended view is visible, wait for transitions, then check text bounds, parent layout and scroll extents after runtime assignment. Inspect custom components that update otherwise static-looking nodes.

Model assertions, engine-injected input, OS pointer interaction and device acceptance establish different scopes. A converted prefab or hidden view is not visual acceptance.

## Whole-game acceptance

Compare entry, play, progression, failure, restart and exit. Include relevant frame rates, lifecycle transitions, save/reload, resource cleanup and dependency failures. Match resolution and source settings before diagnosing a difference.

Gameplay states, callback order and ownership require explicit comparison. Quantify numeric tolerances; record small visual differences separately. Do not silently relax existing gates or treat a failed logic check as a cosmetic issue.

## Report and reproduce

Classify each result as `passed`, `within-tolerance`, `unverified` or `failed`. Use `within-tolerance` only after the relevant versioned definitions, units/settings and reduced semantic checks have been resolved, and every declared numeric/image gate is met. Record the measured error, existing limit, scope and reproduction evidence; these accepted residual differences do not block that scope. Do not raise a limit after observing a failure. Discrete gameplay outcomes, event order and unresolved semantic differences remain failures; absent evidence remains unverified.

Keep diagnostic results separate from project acceptance. After semantic checks, a project owner may accept a scoped residual visual difference or unstable-physics variation. Record that decision, its reason, observed range, affected states/outcomes and any failed or unrun diagnostics. Preserve those raw results; an acceptance decision does not make an exact comparison pass. Define any revised outcome-based criteria before a new acceptance run. Without an assessment of gameplay impact, acceptance remains pending; logic errors are not waived this way.

Bind reports to source, target and test revisions/hashes. Preserve commands, environment, controls, actual results and unsupported items. Separate generation, import, execution and behavior comparison.

CI configuration is in [checks.yml](../.github/workflows/checks.yml). Local results do not establish remote CI execution. When packaging changes, also test installation and invocation outside the source checkout. See [reference-project acceptance](examples.md) and [contributing](../CONTRIBUTING.md).

## Inherited UI and legacy SDK regression checks

Run the synthetic inherited-Control fixture against a supplied Godot editor:

```powershell
$env:ANYTHING_TO_GODOT_TEST_GODOT = "C:/tools/godot.exe"
python -m unittest discover -s tests -p test_exported_ui_layout.py -v
$env:ANYTHING_TO_GODOT_TEST_CMAKE = "C:/tools/cmake.exe"
python -m unittest discover -s tests -p test_cocos_legacy_linking.py -v
```

The UI check imports a minimal base/derived scene, checks position, size and layout settings, exports a fresh PCK and repeats the check through `--main-pack`. A second pack with an intentionally wrong position must fail. All engine invocations use headless mode. The fixture checks serialized inherited layout; application-specific animation, input, rendering and other export platforms require separate checks.

The CMake checks exercise the maintained legacy adaptation against synthetic targets and library markers: both Bullet configurations must exist, incompatible old libraries are removed while the selected ABI and unrelated libraries remain, and the modern branch receives no legacy audio options. These are configure checks, not SDK compilation or physics acceptance. CMake is selected from the explicit environment variable or PATH; absent optional tools skip their tests. Temporary projects are external and cleaned.
