# Prepare the original runtime

Use this route when only game code and an engine version were supplied, or when the original environment is missing. A missing engine checkout is a prerequisite to investigate, not immediate permission to skip original execution. Asset inspection alone does not run the game.

## Find what the project requires

Inspect version manifests, project files, lockfiles, submodules, headers, build scripts, editor metadata, plugins and native dependencies. Separate engine version, physics/backend choice, editor/runtime, compiler, export target and project-specific engine patches. Check existing local installations and reusable external caches before downloading. Record a version mismatch instead of silently using the newest release.

Locate the original entry point, resource directories and an existing playable build. If resources, scenes or custom engine files referenced by source are missing, list them explicitly. Code-only input does not establish the appearance of absent assets. Preserve an existing source build unchanged; execute a disposable project copy when tools may import or write project data.

## Acquire missing prerequisites proactively

For freely available components within the user's authorized task, find the official versioned distribution or source, download the required component into an external cache, retain the URL/version/hash/license information and follow its version-matched build or startup instructions. Prefer a supplied matching executable or release over rebuilding an entire engine. Fetch engine source when required to build the game or resolve an ambiguous engine behavior; do not download every engine merely for context.

| Source family | Preparation route |
|---|---|
| Cocos2d-x | Resolve the project's engine tag/commit, required third-party dependencies and platform toolchain. Use its existing build configuration; distinguish a compiled isolated gameplay oracle from the full source application. |
| Cocos Creator | Match project/editor version and backend. Reuse a known matching original Web/native build where supplied. Source inspection can use versioned engine definitions; engine source alone is not the Creator editor or a compiled game. |
| Unity / Unreal | Discover a matching installed licensed editor first. If missing, use the official acquisition route permitted by the user's account and permissions; record installation/login/license requirements. A publicly accessible source repository or converter does not replace the required editor. |
| LayaAir / browser frameworks | Resolve IDE/runtime/package versions and lockfiles. Use the project's documented build and local serving route; retain dependency and build failures. A downloaded JavaScript runtime alone does not establish a successful application build. |

Do not bypass access controls, accept account/license terms on the user's behalf, install a system editor without authorization, or run unknown downloaded build scripts blindly. If the remaining step needs account access, unavailable installers, missing project assets, a device or permission, save the concrete requirement and request only that input. Continue independent source/target work while original-runtime verification stays pending. Do not repeat a generic “provide the engine” question before checking the project and official acquisition options.

A missing PATH entry is not a final environment blocker. Check known supplied installations and the compiler suite's bundled tools, then use a compatible pinned portable distribution when acquisition is permitted. For Windows x64 CMake, use `scripts/prepare_cmake.py --cache /external/build-tools`; it returns an explicit executable path without changing global PATH. VS 2026 needs the CMake 4.2 generator; follow `docs/offscreen-validation.md` for the legacy SDK policy flag. Missing software is different from a denied execution permission: downloading another wrapper does not override a refusal.

The skill instructs the host to acquire prerequisites using available tools; it is not an automatic SDK installer. Use the repository's pinned managed tool helper only for its documented converter scope. Never claim a downloaded converter supplies a complete source engine.

Before implementing a native image harness, read `docs/offscreen-validation.md` in the selected tool checkout. It provides the Cocos2d-x hidden-view/capture sequence and Godot collector setup, including backend and evidence limits.

## Establish an original baseline

1. Record source/build hashes, actual engine/backend, startup command and selected viewport/input route. Capture commands, exit codes and raw errors in the external session.
2. Before any build/import/run, apply the [non-displaying execution gate](../SKILL.md#non-displaying-execution-gate), including child processes and post-build launch checks. If invisibility is not established, do not start the graphical path; leave that check pending. Build/import/run the original using its normal entry point through the verified non-displaying path. Verify application identity and a meaningful state change; a process exit of zero, a blank window or an unrelated localhost server is insufficient.
3. Capture the requested route and boundary states independently of the target. Include input timing, simulation time and random controls where appropriate. Start with one small route, then cover the route inventory.
4. Prefer headless logic and verified offscreen rendering. Inspect launcher/helper scripts for hidden graphical steps. If no non-displaying graphics path exists, retain visual checks as pending or arrange explicitly requested interactive acceptance; do not force a foreground window.
5. Compare small semantic examples when a rule is uncertain. Read official definitions for both engines before changing units, axes, defaults, timing or physics settings. A source-code oracle can validate its extracted logic, but cannot certify the complete original application's UI, assets, callbacks or physics integration.

Record the environment as available, failed or blocked with its next concrete action. Preserve the difference between “downloaded,” “built,” “started” and “observed the requested behavior.” Baselines from other projects or source versions do not fill missing evidence for this port.

Use `scripts/prepare_cocos_offscreen.py` and its maintained native templates for a fresh Cocos Windows scene host; do not recreate that bootstrap. Start Godot image checks with `tests/fixtures/offscreen-marker/capture-plan.json`, `scripts/collect_agent_trace.py` and `scripts/check_offscreen_marker.py`. Their commands, prerequisites and scene-only limits are in `docs/offscreen-validation.md`.

For an actively edited Godot Agent checkout, use `scripts/prepare_agent_snapshot.py` and the frozen-runtime recipe in `docs/offscreen-validation.md`. Reuse the verified copied API and editor together; do not wait for a clean Git tree or disable integrity checks. Preparation needs only a consistent copy window, and fails if inputs change during copying. A denied compiler operation does not invalidate an independently verified existing source build or baseline: reuse only evidence with matching hashes, configuration, state and scope, without executing the refused build through another wrapper.

For MSBuild duplicate-environment errors, read the Windows build environment recipe in `docs/offscreen-validation.md#windows-build-environment-conflicts`. Use `scripts/run_windows_build.py` only for an allowed native build; environment normalization does not override a permission refusal. Preserve the original inner error and distinguish configure, compile and runtime results.
