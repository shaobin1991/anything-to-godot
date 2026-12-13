# Non-displaying rendering recipes

English | [简体中文](offscreen-validation.zh-CN.md)

Use these recipes before launching the source or target for automated validation. They specify how to obtain real pixels without displaying a game/editor. Keep the source read-only, build/import in disposable copies, and store evidence outside the tool checkout. Headless logic and rendered-image checks are separate layers.

## Select a path

| Runtime | Path | Boundary |
|---|---|---|
| Cocos2d-x 3.17.2 Windows desktop / GLFW | Invisible window from creation, read the Director-rendered framebuffer before buffer swap | Still creates a native window and needs a working OpenGL driver; not a surfaceless renderer |
| Godot Agent Engine Windows full editor with `agent_offscreen` | Existing scene collector with `capture: true` | Checks startup-safe capability before rendering; requires its matching external API and OpenGL support |
| Standard Godot 4.6 | `--headless` for import/logic; a headless browser for an independently exported Web image check | Headless engine startup does not establish valid viewport pixels; Web checks do not establish native-export fidelity |
| Standard Godot 4.6 Windows exported player | [Instrumented copy on a dedicated desktop](#native-windows-player-capture) with a real rendering driver | Windows-only; requires a working GPU/driver on the isolated desktop; not surfaceless and not a hardware-keyboard check |

These are scoped paths, not automatic support for all platforms or custom engine builds. If the path cannot satisfy the [non-displaying gate](testing.md#off-screen-first-validation), leave the affected check pending. Do not fall back to a visible, minimized, tiny or off-desktop window. A build tool permission refusal remains a permission blocker; changing command wrappers is not an offscreen solution.

## Native Windows player capture

### Complete task and manual handoff

Import and export use task-local `editor-user-data/` directories through child-process `APPDATA` and `LOCALAPPDATA`. This isolates editor settings and help caches between tasks without changing system environment variables or deleting shared caches. The exported player has separate user-data isolation. These directories are task artifacts, not security sandboxes, and follow the task cleanup policy.

The final source check records `source_preserved=true` only when the current inventory matches. A mismatch records false; an unreadable or invalid inventory records null and `source_verification_error`. Both prevent success. The result retains any earlier stage failure and records completion even when source verification cannot finish, provided its output directory remains writable.

When source frames are supplied, preparation rejects empty frame indexes, malformed ZIPs and ambiguous frame names before copying the project. Input identity is rechecked before execution. Index validation does not decode PNG pixels or establish source/target alignment.

For repeatable offscreen checks, use `python scripts/validate_player.py check --project TARGET --editor EDITOR --workspace FIXED_SCRATCH --evidence NEW_EVIDENCE` with the same preset, dimensions and frame options as prepare. Use a dedicated owned scratch directory. This runs prepare, execute and successful-result inspection before discarding the instrumented project, isolated caches and player. Keep the summary, stage receipts, frames and logs outside scratch. The result file records the execution stage. The summary records cleanup. A missing summary means the cycle did not finish. A compact receipt cannot be used for live re-inspection. Use the manual flow below when the runnable package must survive.

Prefer `validate_player.py` over assembling the individual commands below. It creates a fixed external task workspace, an instrumented copy, a reviewed `task.json`, a `run.ps1` entry and `result.json`:

```powershell
python scripts/validate_player.py prepare --project F:/port/target --editor F:/tools/Godot.exe --workspace F:/port/scratch/player-check --width 960 --height 640 --frames 1
python scripts/validate_player.py run --workspace F:/port/scratch/player-check
python scripts/validate_player.py inspect --workspace F:/port/scratch/player-check
```

Preparation does not start engines. Select `--preset NAME` for an existing Windows preset, and `--template MATCHING_RELEASE_EXE` when its release template needs an explicit path. With no export-presets file, preparation creates a minimal Windows preset in scratch. Existing presets and rendering settings are preserved; relative template/dependency paths may need a reviewed explicit selection. `--warmup` counts rendered frames; `--timeout` bounds each stage. Add `--source-frames DIRECTORY_OR_ZIP` only for independently obtained, already-aligned source evidence. The task does not invent input/dt/random alignment.

`run` executes headless import, headless export, isolated desktop capture, PNG preflight and optional exact comparison, stopping on the first error. Even exit 0 plus an error log fails. No stage automatically retries, changes wrappers or starts visible rendering. It fingerprints the tools, editor/template, original project and optional source frames; changed inputs invalidate the task. `inspect` executes no engine and rechecks completed pixels, runtime metadata/logs and EXE/PCK identity rather than trusting a status flag. Do not edit receipts to turn a failed task green. Capture preflight and exact sampled-frame equality remain separate from game behavior acceptance; no migration ledger is silently completed.

For official Windows `_console.exe` or `.console.exe` launchers, the task fingerprints both the launcher and its sibling main executable. Reference-frame identity is checked again after comparison, and editor identity before success. A mid-run replacement fails while preserving comparison evidence.

If the agent's client cannot execute an otherwise authorized task, it can prepare the package and hand the user **one** command: `& 'F:/port/scratch/player-check/run.ps1'`. This script uses the same Python tool and task, writes raw engine logs without PowerShell redirection encoding changes, and does not change execution/security policy or request elevation. After user execution, run `inspect` and reference the reports in the existing ledger. This is an explicit manual handoff, never an alternative wrapper to retry a denied command. An interrupted `running` task or failed task stays incomplete; preserve its evidence and diagnose the cause before preparing a corrected task. All work is in the selected external workspace; retire old disposable copies through the owned-workspace lifecycle, without accumulating numbered attempts.

### Individual helpers

Use this path for native export images when Agent Engine scene capture does not cover the exported executable. Windows creates the child on a dedicated desktop through `CreateProcessW(lpDesktop=...)`; the launcher never switches to that desktop. Windows can exist on the isolated desktop, but are not displayed on the interactive desktop. This is different from moving/hiding a window after startup. The launcher uses an owned job, timeout, foreground probes, process log and UTC timestamps. Failure to create/assign the job or desktop stops execution; there is no visible fallback. This is an isolation mechanism, not a way to evade an endpoint security refusal.

From the tool checkout, with Python 3.11+, Godot 4.6 editor and matching native export templates:

```powershell
python scripts/prepare_player_capture.py --project F:/port/target --output F:/port/scratch/player-project
& 'F:/tools/Godot.exe' --headless --path F:/port/scratch/player-project --editor --import --quit
& 'F:/tools/Godot.exe' --headless --path F:/port/scratch/player-project --export-release 'Windows Desktop' F:/port/scratch/player-export/Game.exe
python scripts/run_offscreen_windows.py --exe F:/port/scratch/player-export/Game.exe --cwd F:/port/scratch/player-export --output F:/port/evidence/player-launch --timeout 60 -- --rendering-method gl_compatibility --audio-driver Dummy -- --atg-capture-dir F:/port/evidence/player-frames --atg-capture-frames 1 --atg-capture-warmup 3
python scripts/check_player_capture.py --capture F:/port/evidence/player-frames --launch F:/port/evidence/player-launch/launch.json --width 960 --height 640 --frames 1 --output F:/port/evidence/player-preflight.json
```

Replace all paths, preset, dimensions and rendering method with the selected project values. Create the external export parent directory first. Check the scratch export preset: matching templates, included probe script/autoload, and any relocated relative dependencies. The explicit export destination must stay in scratch. Do not change the delivery project or fetch a different engine version merely because a template is missing. Headless **import/export** is valid; the rendered **player** command must not use `--headless`/Dummy rendering. Dummy audio is independent of the graphics renderer.

Preparation rejects existing/nested/tool-checkout outputs and project redirects, omits `.git`/`.godot`, and writes `capture-preparation.json` with source hashes and the added/changed files. Other settings, including plugins and application behavior, are preserved: inspect trusted projects before import. The probe does nothing unless `--atg-capture-dir` appears after Godot's `--` user-argument separator. Enabled, it waits for `RenderingServer.frame_post_draw`, skips the requested warmup frames, saves 1..600 PNGs and `capture.json`, then exits. Warmup counts rendered frames, not fixed simulation ticks; gameplay, input, random seed, physics and wall time are **not** controlled by this probe. A project-specific alignment driver is still required for parity. Do not infer uninstrumented-package equivalence or physical keyboard coverage from it.

The launcher redirects only child `APPDATA`/`LOCALAPPDATA` to its external evidence directory to separate ordinary Godot saves. It does not sandbox arbitrary game file/network access or change global environment variables. It records arguments; do not put secrets on the command line. Both launch output and capture directory must be new. It closes its own handles/job, retains evidence and isolated user data, and never deletes engine workers or old captures. Retire reviewed disposable copies using the existing owned-workspace cleanup process, not repeated runs under new numbered directories. A cleanup/security refusal is recorded separately and is not permission to evade it.

The preflight checker requires Pillow. It rejects failed launches/cleanup, foreground violations, headless metadata, runtime errors, missing/extra frames, wrong dimensions and uniform images. Uniform content can be legitimate but is inconclusive for this generic preflight; use an independently defined content check rather than claiming a blank frame proves rendering. Compare a known asymmetric marker against expected pixels before adopting this route on a new runtime. Include a deliberately changed-pixel negative control using the offline comparator. Exact comparison, accepted visual residuals, logic and operational cleanup remain separate results. `preflight passed` is not migration acceptance.

Definitions: [headless rendering limits and frame_post_draw](https://docs.godotengine.org/en/4.6/classes/class_renderingserver.html), [command-line arguments and exports](https://docs.godotengine.org/en/4.6/tutorials/editor/command_line_tutorial.html).

## Windows build environment conflicts

If MSBuild reports MSB6001 with `ProcessStartInfo.get_EnvironmentVariables` and duplicate names such as `HTTPS_PROXY`/`https_proxy`, inspect the inner error before treating CMake's compiler-not-found summary as a missing compiler. Windows environment names are case-insensitive; a raw inherited environment block can contain conflicting case variants.

For an authorized native build, use [run_windows_build.py](../scripts/run_windows_build.py) to pass an explicit environment block with uppercase keys. It preserves captured values, collapses case variants, forwards the command's exit code and changes no global settings. It uses no shell and does not print environment values. Python and the helper must run on Windows; invoke the native executable directly, not through another shell that could reconstruct the conflicting environment.

```powershell
python scripts/run_windows_build.py -- C:/tools/cmake/bin/cmake.exe -S C:/checks/cocos-host -B C:/checks/cocos-host/build -G "Visual Studio 18 2026" -A Win32 "-DCMAKE_POLICY_VERSION_MINIMUM=3.5"
python scripts/run_windows_build.py -- C:/tools/cmake/bin/cmake.exe --build C:/checks/cocos-host/build --config Release --target CocosOffscreen
```

Substitute actual executable and external workspace paths. Inspect an existing failed build cache before reuse: empty `CMAKE_C_FLAGS_*`/`CMAKE_CXX_FLAGS_*` can leave MSVC using its default runtime and cause LNK2038 against prebuilt SDK libraries. In an owned disposable host, reset only confirmed invalid flag entries with CMake `-U CMAKE_C_FLAGS* -U CMAKE_CXX_FLAGS*` during configure, or use a fresh build directory. Preserve deliberate custom flags and verify the regenerated Debug/Release runtime options against the SDK libraries. This is environment normalization for an allowed operation, not a way around a permission refusal. A successful configure does not prove the application built or rendered; continue the separate build and non-displaying capture checks. Include the original error and corrected result in the validation report.

## Cocos2d-x hidden context and scene pixels

The bounded native reference uses Cocos2d-x 3.17.2 on Windows. Its [desktop GL view implementation](https://github.com/cocos2d/cocos2d-x/blob/cocos2d-x-3.17.2/cocos/platform/desktop/CCGLViewImpl-desktop.cpp) creates a GLFW window. The [GLFW visibility hint](https://www.glfw.org/docs/3.3/window_guide.html#window_hints_wnd) must be set **before** that creation. The maintained host reads the actual framebuffer on `Director::EVENT_AFTER_DRAW`, before buffer swap, preserving camera filtering and stencil clipping; it does not capture the desktop. See the [native reference's evidence scope](validation/cocos2dx-blockgame.md#controlled-native-and-target-checks).

In a disposable native host, link the original game classes against the real Cocos engine and its own GLFW library. Do not replace `Node`, `Director`, the event dispatcher or renderer with shims and call the result an engine run. Do not link a separate GLFW copy: its hints may not control the instance creating the engine window. Existing SDK/build prerequisites and permissions still apply.

Use the maintained [host generator](../scripts/prepare_cocos_offscreen.py), [capture helper](../scripts/native/cocos2dx_offscreen/capture.h) and [CMake template](../scripts/native/cocos2dx_offscreen/CMakeLists.txt.in), rather than copying code from prose. Preparation is offline and creates a fresh external project; it installs no SDK and executes no build or application. First exercise the built-in asymmetric marker:

```powershell
python scripts/prepare_cocos_offscreen.py --engine-root /tools/cocos2d-x-3.17.2 --output /checks/cocos-host
$migrationCmake = python scripts/prepare_cmake.py --cache /checks/build-tools | ConvertFrom-Json
if ($LASTEXITCODE -ne 0) { throw "CMake preparation failed" }
& $migrationCmake.executable -S /checks/cocos-host -B /checks/cocos-host/build -G "Visual Studio 18 2026" -A Win32 "-DCMAKE_POLICY_VERSION_MINIMUM=3.5"
if ($LASTEXITCODE -ne 0) { throw "CMake configure failed" }
& $migrationCmake.executable --build /checks/cocos-host/build --config Release --target CocosOffscreen
if ($LASTEXITCODE -ne 0) { throw "Native build failed" }
& $migrationCmake.executable --build /checks/cocos-host/build --config Release --target capture
```

Use actual Windows PowerShell paths and select the generator matching the installed Visual Studio; the example targets VS 2026. Compatible MSVC/Windows SDK and full Cocos SDK dependencies are required. The `CocosOffscreen` target only builds; `capture` explicitly runs. Keep host permission refusals blocked rather than switching wrappers. Outputs are `preparation.json`, sources/notices, `bin/CocosOffscreen.exe` after building, and `results/{initial.png,final.png,preflight.json}` after capture. Both preparation and capture refuse existing results. Before a rerun, move prior evidence into an owned archive; never clean user projects or manually edited hosts.

Preparation records `build_profile=modern` for the newer CMake modules or `legacy-3.16` for the explicitly identified 3.16 root build. The legacy profile isolates dialogs in `cocos2dInternal`; other unknown legacy versions remain rejected. Profile selection and successful configuration do not prove compilation, hidden capture or game compatibility. Validate the asymmetric marker before adding game classes.

A missing PATH entry does not require a system installation. The [portable preparation script](../scripts/prepare_cmake.py) acquires the SHA-256-pinned CMake 4.2.1 Windows x64 Python distribution, unpacks it into an external cache and returns the native executable. It runs no installer and changes no global PATH. The publisher is scikit-build; the distribution contains Kitware CMake and its notices. Preserve source/file hashes and full licenses; modified or unmanaged caches are not overwritten. `--offline` only reuses a verified cache. Network acquisition remains subject to host permissions, with no denial bypass.

The [VS 2026 generator](https://cmake.org/cmake/help/v4.2/generator/Visual%20Studio%2018%202026.html) was added in CMake 4.2, so requiring 3.x generically is incorrect. The [external policy floor](https://cmake.org/cmake/help/v4.2/variable/CMAKE_POLICY_VERSION_MINIMUM.html) in the example attempts compatibility with legacy SDK subprojects without modifying their declarations; it does not guarantee those dependencies build. Retain actual SDK/compiler failures.

For a game's original scene `createScene()` factory:

```sh
python scripts/prepare_cocos_offscreen.py --engine-root /tools/cocos2d-x-3.17.2 --classes /sources/game/src/Classes --scene-header GameScene.h --scene-class GameScene --license-file /sources/game/LICENSE --output /checks/game-capture-host --width 960 --height 640 --frames 30
```

Optionally add `--resources /sources/game/Resources`. Preparation copies selected C++/header files and resources byte-for-byte, rejects nested redirects, and retains hashes and both licenses. It explicitly excludes `AppDelegate.cpp` and supplies a replacement application bootstrap. This is a **scene-level real-engine host**, not validation of the original AppDelegate lifecycle, fixed clock, physical keyboard or arbitrary application entry. `--frames` counts extra real main-loop iterations after initialization, spaced approximately 16 ms; deltas use the actual wall clock, not deterministic fixed stepping. `status=prepared` establishes scaffold generation only; `status=captured` does not establish pixel equivalence. Extra libraries or special initialization still require explicit integration, not no-op replacements. For full-application verification, reuse the header in the disposable original bootstrap.



In the disposable original `AppDelegate` or other bootstrap, replace the existing GL-view creation call with `migration_capture::create_view(W, H)`, after the original `initGLContextAttrs()` and before any window creation. Do not preinstall a view before context attributes are initialized. Preserve the `getOpenGLView()` check and other initialization branches without changing gameplay. If the project later recreates or shows a window, adapt only the disposable bootstrap and retain that difference. Keep the original GL context attributes, logical design resolution, resolution policy, viewport and camera settings. `W` and `H` are the declared reference render size, not an arbitrary small desktop window size.

The generated isolated CMake target replaces the SDK's Windows modal-message wrapper with `no_dialogs.cpp`: a GL error or engine `MessageBox` becomes a failed capture and diagnostic, not a foreground dialog. It does not edit SDK files. Unknown SDK source layouts fail configuration. Direct Win32 dialogs or extra windows opened by game/native plugins still require launch-path inspection; this wrapper is not a sandbox.

Run the original entry/scene initialization through the real engine. Ensure the scene has entered the tree and its render state is ready before calling `migration_capture::capture` on the same engine/render thread. Write to a new absolute PNG path in the evidence directory. `newImage(true)` uses the API's image flip for file output; verify orientation with an asymmetric marker, not another unexamined flip. Flushing render commands is required before reading pixels. Do not add a simulation step solely to obtain a screenshot; capture hooks/visits can still have side effects, so compare observed state before and after.

Choose the clock explicitly. Ordinary-loop smoke checks and a controlled harness are different evidence. If original scheduled updates are disabled and original callbacks are supplied fixed deltas, record that fact; avoid also running the automatic update in the same sample. Engine-dispatched key events can exercise listeners without desktop focus, but do not validate physical keyboard delivery. No `SetForegroundWindow`, `glfwShowWindow`, forced focus or desktop cursor movement is needed for this path.

Record actual engine/build identity, framebuffer/logical dimensions, visibility/focus checks and launcher audit. Check for later show/focus calls and extra windows through shutdown; a single post-launch `visible=false` reading alone does not prove startup was flash-free. On an unexpected visible window, stop the owned test and correct the startup path rather than hiding it and continuing. Release capture images/resources and close the owned host at the end.

Use the maintained synthetic regression scene for camera masks, clipping and scene replacement. Replace the first host-preparation command with the command below. Use `/checks/cocos-regression` in place of `/checks/cocos-host` in all configure/build/capture commands above, then run the pixel checker. CMake 3.18 or newer is required; the selected Visual Studio generator may require a later version.

```sh
python scripts/prepare_cocos_offscreen.py --engine-root /tools/cocos2d-x-3.16 --output /checks/cocos-regression --classes tests/fixtures/cocos-offscreen-regression --scene-header RegressionScene.h --scene-class RegressionScene --license-file tests/fixtures/cocos-offscreen-regression/LICENSE.txt --width 320 --height 240 --frames 3
python scripts/check_cocos_capture_fixture.py --results /checks/cocos-regression/results
```

Both images must exclude the zero-camera-mask blue block and clip green content to 20×20. After three extra iterations, the red block must become the replacement scene's yellow block. The checker requires exact full-image pixels and exits nonzero on failure; this does not establish whole-game parity.


## Godot Agent Engine collection

Use the maintained [scene collector](gameplay-traces.md#optional-agent-engine-collection), rather than inventing another launch command. It requires a trusted external engine checkout and a full native editor executable, not its `.console.exe` launcher or a stripped build selected by filename alone. Source projects are copied and imported privately.

When the engine checkout is being developed concurrently, freeze the supplied editor and API before collection:

```sh
python scripts/prepare_agent_snapshot.py --engine-root /tools/godot-agent-engine --editor /tools/godot-agent-engine/bin/godot.windows.editor.x86_64.agent_editor.exe --output /checks/agent-runtime
python scripts/prepare_agent_snapshot.py --check /checks/agent-runtime
python scripts/collect_agent_trace.py --engine-root /checks/agent-runtime --editor /checks/agent-runtime/bin/godot.windows.editor.x86_64.agent_editor.exe --project tests/fixtures/offscreen-marker --plan tests/fixtures/offscreen-marker/capture-plan.json --workspace /checks/frozen-marker
python scripts/check_offscreen_marker.py --workspace /checks/frozen-marker
```

The [snapshot helper](../scripts/prepare_agent_snapshot.py) copies the native editor, selected `agent/tools`, `agent/workers`, `agent/api` code/data and engine notices into a fresh external directory. Hashes must match before/after copying; changes during preparation fail without publishing a partial snapshot. Reuse that verified snapshot across captures instead of creating one per case. It does not clone Git, lock the developer checkout, change its files or turn off integrity checks. Runtime artifacts remain in the snapshot's owned artifact area and the collector workspace; they are not frozen API inputs.

Use **both** the returned engine root and copied editor. With `agent-snapshot.json` present, the collector verifies declared API data, code, notices and editor before/after the run and rejects a mixed live editor. Later changes to the original checkout do not invalidate a run using unchanged frozen bytes. Record the snapshot-manifest hash alongside the existing editor/API hashes. A consistent copy does not prove editor/API compatibility: run the marker before a game. GPU drivers, external environment configuration, engine source/build recipes, plugins and exported players are not captured by this bundle. Do not modify the snapshot's code to suppress a failed check.

First exercise the maintained [marker project](../tests/fixtures/offscreen-marker/project.godot) and [plan](../tests/fixtures/offscreen-marker/capture-plan.json):

```sh
python scripts/collect_agent_trace.py --engine-root /tools/godot-agent-engine --editor /tools/godot-agent-engine/bin/godot.windows.editor.x86_64.agent_editor.exe --project tests/fixtures/offscreen-marker --plan tests/fixtures/offscreen-marker/capture-plan.json --workspace /checks/marker
python scripts/check_offscreen_marker.py --workspace /checks/marker
```

The pixel checker requires optional Pillow. It checks two 960×640 images for marker position/orientation, a 30-pixel move over 30 frames, matching runtime observations and a blank negative control. It applies only to this fixture, not arbitrary-game acceptance. Once rendering capability passes, substitute a game plan rather than implementing another positive fixture.

Create an external `offscreen-plan.json`, replacing the scene and observation path/property with actual project values:

```json
{
  "schema_version": 1,
  "scene": "res://Main.tscn",
  "physics_hz": 60,
  "width": 960,
  "height": 640,
  "observations": {
    "position": {"path": "Player", "property": "position"}
  },
  "samples": [
    {"steps": 0, "capture": true},
    {"steps": 30, "capture": true}
  ]
}
```

From the Anything to Godot checkout, substitute real absolute paths:

```sh
python scripts/collect_agent_trace.py --engine-root /tools/godot-agent-engine --editor /tools/godot-agent-engine/bin/godot.windows.editor.x86_64.agent_editor.exe --project /ports/game --plan /checks/offscreen-plan.json --workspace /checks/agent-trace
```

The external scene API's `EngineWorkspace` sets `GODOT_AGENT_OFFSCREEN=1` in the owned worker environment. Its capability probe runs headlessly and requires `offscreen_windows=true` (native `agent_offscreen` feature), `AgentSceneTree` and the required full-editor classes before starting the rendering session. That custom native window policy prevents engine drawables from showing or activating. Rendering then uses `gl_compatibility` / `opengl3` with `--disable-render-loop`; the session draws only on capture. **Those rendering flags or the environment variable alone do not turn an ordinary Godot binary into a startup-safe offscreen engine.** Do not bypass a failed capability check.

The plan's `capture: true` selects this rendering path; without captures the collector uses headless execution. The helper checks capture metadata/hash, observed properties and frame counters before/after capture. Require exit 0, `report.json` with `status=collected`, `source_preserved=true`, clean `runtime.log`, successful session shutdown and `scratch_cleanup=completed`, and the requested images in `captures.zip`. Inspect real foreground content as well: these structural checks cannot prove that the intended game state is visible. Retain the reported editor/API/plan hashes. No visible fallback runs on failure.

The plan above has no input and does not prove controls. Add declared InputMap actions or viewport pointer events using the [trace contract](gameplay-traces.md); raw-key-only games need a separately scoped input route. Fixed native stepping, capture and physical device input remain separate claims. Compare independently collected source observations and images; `status=collected` is not a parity pass. Actual export acceptance is also separate from an editor scene session.

## Standard Godot and Web

For standard Godot, import and logic smoke commands on a disposable project copy are:

```sh
godot --headless --path /checks/project-copy --editor --import
godot --headless --path /checks/project-copy --quit-after 2
```

Use the selected engine's [command-line reference](https://docs.godotengine.org/en/4.6/tutorials/editor/command_line_tutorial.html). Keep both commands headless; a console launcher or `--disable-render-loop` does not hide a normal graphical startup. A headless script returning PNG bytes, a successful viewport read or exit 0 is insufficient image evidence without a real rendering path and controls.

For projects that support Web, export a fresh Web build using matching templates, serve it on loopback and open it in a browser automation session with `headless=True` (for example Playwright). Match the canvas's internal resolution, wait for explicit game readiness and the desired state, then capture the canvas element rather than the entire desktop. Drive browser keys/pointer through that page when input checks are required. Pin browser/runtime/template versions and record export differences. Do not open a desktop browser tab or use headful fallback. The [reference rendering checks](validation/cocos2dx-blockgame.md#rendering-and-ordinary-play) establish this bounded Web path; they do not establish ordinary native Godot image parity. If no applicable Agent, isolated Windows player or supported Web path is available, keep target image acceptance pending while continuing headless logic.

## Evidence and controls

### Reuse captures before restarting engines

Check existing `report.json`, `trace.json` and `captures.zip` before concluding that a command that did not return produced no evidence. Separate process exit, collection, comparison and cleanup. A failed cleanup does not establish that PNGs are invalid, but surviving files alone do not prove a complete collection: verify plan/runtime/input hashes, expected frame identities/counts, archive integrity and observation alignment first. Never delete failed-run scratch merely to make offline comparison possible.

The source helper below compares every same-named PNG in flat directories or ZIP archives without opening an engine, extracting files or changing either input. It requires Pillow:

```sh
python -B scripts/compare_frame_sequences.py --source /work/source-frames --target /work/capture/captures.zip --output /work/evidence/frame-comparison.json
```

Exit 0 means decoded RGBA pixels match exactly; 1 means a comparison difference; 2 means invalid input or output. The report includes missing/extra frame names, dimensions, PNG hashes, mismatch counts, bounding boxes and up to eight actual/expected pixel examples per frame. RGB and RGBA are normalized without discarding alpha differences; different PNG encodings may have the same pixels. It rejects empty inputs, ambiguous archive names and an existing report. Write evidence outside product/input directories. This establishes neither gameplay/input equivalence nor successful session cleanup.

For a sparse difference, inspect its first frame, location, colors and neighboring geometry before changing code. Recheck source definitions, draw-command batching, line width, viewport transforms and primitive/corner coverage. Do not reuse an earlier fix merely because both symptoms involve one pixel. Keep logic/event checks separate from the exact image result. A previously authorized residual visual policy may be applied only after assessing the affected behavior; retain the failed exact comparison and the explicit acceptance rationale. Do not increase a threshold or edit pixels to make the report pass.

If unrelated trivial execution/file operations fail with the same host status, stop repeating commands and record a client/channel failure with unknown root cause. Preserve the handoff and continue independent offline analysis in a functioning authorized environment, or resume in a refreshed client session. This does not authorize retrying a separately denied build/delete operation through another wrapper. Update only the affected task status; a tool-channel failure is not evidence of a gameplay defect or a missing renderer capability.

For either engine, retain executable/source/test hashes, exact startup/build commands, backend, logical size, camera, state/input/random/time setup, output hashes and cleanup result. Inspect helper/post-build steps as well as the top-level command. Record whether an invisible native window exists; do not describe it as having no native window.

Before comparison, require a nonblank positive control with known asymmetric content and a deliberate visual change that the image check rejects. Align final screen coordinates, clipping, color/alpha, font coverage and state on both sides; matching pre-conversion drawing commands does not establish matching pixels. Keep normal startup/gameplay, source shims, controlled clocks, source/target rendering and export checks separately labeled. Report accepted residual differences without changing the original diagnostic result. See [testing and acceptance](testing.md#report-and-reproduce).

## Cleanup and acceptance

`session_cleanup` reports engine-session closure; `scratch_cleanup` separately reports outer workspace file cleanup. On cleanup errors or retained scratch, collection fails overall while preserving `collection_status` and existing observations. If the host cancels or intercepts work outside the command, an earlier report does not establish final cleanup; inspect actual paths and denial evidence. Never retry a user-denied delete, switch wrappers or change directories to evade the denial. Resume only with authorization covering the declared owned paths; do not promise the host will suppress its approval UI.

A blocked recapture does not justify retaining a known configuration defect. Make an already authorized fix, keep old evidence and mark affected checks stale/pending. Ledger completion covers declared tasks only. If the request requires source/target images, an unperformed comparison stays incomplete rather than becoming optional. Only an explicit current scope reduction permits separately documented partial delivery.

Completed observations are saved as `trace.json`, `captures.zip` and `runtime.log` in the workspace root before session shutdown or scratch cleanup. The pre-shutdown `report.json` uses `status: cleanup_pending`, `collection_status: collected` and pending finalization/cleanup fields. If the host terminates the process, retain that checkpoint: it is evidence of collected observations, not proof of successful shutdown, final integrity checks or a completed run. A cleanup exception still fails the command while keeping the collected files. Later integrity failures invalidate the claim even when files remain available.

Do not make deletion of old workers a prerequisite for an unrelated task. Session output redirection alone does not establish where the external engine stores worker files; inspect that engine version's worker locations before starting. Report an unsupported external-worker-root capability as a specific integration gap. After a denied cleanup, preserve the existing directories: do not retry foreground/background deletion, reduce the batch, switch wrappers or copy the engine to evade the denial. SIGTERM alone does not establish protected-directory policy or a failed confirmation dialog; retain the exact signal/error and leave the cause unknown without evidence. Ask the user only for an actual host approval step or missing decision, not to choose implementation paths or waive a required image check.

The collector writes `phase: opening_session` before opening the engine session and `phase: collecting` before advancing it. A shutdown checkpoint records `phase: closing_session`. Caught interruptions retain `error_type` and are re-raised. These fields identify the last reached stage; missing captures or an import-complete log alone do not prove an RPC deadlock or a missing compiler environment. External process termination can still prevent later fields from being written.
