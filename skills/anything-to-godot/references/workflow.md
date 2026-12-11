# Migration execution and correction

For imported characters, derive expected clips from the source inventory, save the target and run `scripts/check_character_assets.gd` in a fresh process; see `docs/character-validation.md`. Resolve missing clips, bone tracks and Skin bindings before visual acceptance. Property/event gaps need separate checks. A structural pass is not deformation or controller equivalence. For exported applications, observe initial process/physics boundaries before steady-state checkpoints as specified in `docs/testing.md`.

Read `docs/offscreen-validation.md` for the Cocos2d-x pre-creation GLFW/RenderTexture sequence, Godot Agent collector command and plan, and standard Godot/Web limits. Use those recipes before writing another launcher. Follow `docs/testing.md#off-screen-first-validation` for automated execution: prefer off-screen image capture and headless logic checks, and inspect helper/build scripts for hidden graphical startup steps. Do not open visible windows or take focus during routine verification. An off-desktop window is not proof of flash-free startup; keep image checks pending until a non-displaying path is established. Interactive viewing is a separate, explicitly requested check.

When the user supplies Godot Agent Engine with real scene sessions, read `docs/gameplay-traces.md#optional-agent-engine-collection` and spec 0042. Use `scripts/collect_agent_trace.py` to replay declared InputMap actions, step actual physics frames and sample node properties, with optional startup-safe offscreen captures. Require `status=collected`, preserved source and clean logs; compare observations independently before claiming behavior equivalence. Action injection does not test physical key codes, OS devices or exported players. Retain editor/API hashes and baseline-engine checks; do not replace the declared target version silently.

For runtime UI work, apply the acceptance matrix in `docs/testing.md`: enumerate source entry-to-destination routes, include localized and long-value states, hold-drag input and the bottom of scroll content, and inspect visible settled views. Trace custom components attached to examples and decorative-looking groups before treating their serialized text as final. Record each unchecked matrix cell explicitly; do not infer page fidelity from conversion success or model assertions.

For a source game or subsystem, use [source-project migration](project-migration.md); for serialized assets, use [the asset checklist](assets.md). The prepared-sample procedure below applies only to that specific task.

## Correction and verification

Use parsing/compilation failures and behavior differences to drive targeted edits. Re-run the affected checks after a change. If the same failure repeats without new evidence, inspect the missing dependency/version/contract rather than retrying unchanged work. End with an unresolved result if progress needs unavailable facts or tools; request the specific missing input instead of guessing.

Keep a migration record beside agent-authored output with source references/hashes, target version, source-to-target mapping, applied knowledge IDs, tool-generated versus agent-authored edits, unresolved diagnostics, unsupported items, differences, and commands/results. Mark checks not run explicitly. If correcting a generated sample, update `migration-report.json` with the intervention and current verification evidence so its prepared-template description is not misleading; preserve provenance and earlier evidence as history, not current proof.

When maintaining anything-to-godot itself, add reusable conclusions to `docs/migration/` and update affected specs/reports/checks. Keep sample-only decisions scoped. Promote recurring fixes into executable rules only after input boundaries and regression evidence exist. No token-saving claim follows merely from a shorter prompt.

## Diagnose the first divergence

Use these checks when a runtime result disagrees with the source. Read only the relevant recipe, then follow the linked repository documents for subsystem definitions.

### Identify the failing layer

Separate source prerequisites, target implementation, test instrumentation and engine build. Record the actual executable version/hash, rendering/physics backend and required modules; a source checkout revision or executable filename does not identify the running build. If a custom build lacks a feature, compare a minimal fixture on a matching stock build before concluding Godot cannot support it. Import errors, missing fonts and an event driver rejecting motion events require different fixes from gameplay errors. See `docs/offscreen-validation.md`.

### Check that the test can detect failure

Confirm application identity, fresh artifacts and a nonempty positive case. Use a controlled wrong value, missing resource or broken binding in a disposable target to show the relevant assertion fails; restore it before the acceptance run. Inspect logs and reports even when the process exits zero. A command-line option can be ignored, and an empty assertion set can pass. Verify that capture does not advance simulation and that the selected timestep/backend/control actually takes effect. See `docs/gameplay-traces.md` and `docs/validation-workflows.md`.

### Separate input delivery and observation phases

A direct callback call, engine action injection, pointer hit test and physical device exercise prove different layers. Check press, hold, move outside, return, release and cancel against the source event contract; a complete click can hide activation on the wrong edge. Offscreen event coordinates may be correct while global desktop mouse polling is unrelated. Compare states at matching process/physics/callback phases. Inspect serialized floating-point precision before changing a threshold: a test transport or stale snapshot error is not a reason to add gameplay epsilon. See `docs/testing.md` and `docs/migration/cross-cutting.md`.

### Exercise lifetime and composition

Test a second round, release/reload and pooled reuse. Check pending timers, signal connections, callbacks and shared mutable resources after teardown; first-spawn success misses these failures. Configure isolated save locations before the node enters the tree and reads storage. Assign one owner to motion/physics integration so native simulation and an adapter do not apply it twice.

For transforms, use asymmetric markers, nonuniform scale and rotations on all three axes. For rendering, test two overlapping instances and depth changes; source draw order is not necessarily scene sibling order. A single-axis rotation or symmetric texture cannot distinguish several incorrect mappings. Compare the combined effect after individual materials/particles pass. Keep a case-specific compensation scoped until official definitions and reduced counterexamples support a general rule. See `docs/migration/foundations.md` and `docs/migration-contributions.md`.

### Diagnose images without changing the game to fit them

Before recapturing, inspect existing reports/traces/archives: a command or cleanup failure can coexist with complete observations. Verify their identities and counts, then use `scripts/compare_frame_sequences.py` for an offline directory/ZIP comparison and exact pixel locations; see `docs/offscreen-validation.md`. Separate that strict image result from event/state agreement, project acceptance and cleanup. Recheck batching and primitive/corner coverage before reusing an earlier rendering fix. Apply an existing residual-visual policy only with an impact assessment; retain exact failures and never tune the image to fit them. If unrelated trivial commands fail too, preserve the handoff and treat the execution channel as unavailable, without inferring a renderer or gameplay defect or bypassing an earlier denied operation.

First align logical state, resolution, viewport/camera and source settings. Then inspect glyph coverage, imported pixels, color/alpha conventions, bounds, depth and sorting. A font file existing does not prove its exported glyph coverage. Report foreground/text regions as well as full-frame error: large blank regions can hide a missing small object. Preserve source behavior, including confirmed source defects, unless a behavior change was requested. See `docs/testing.md`.

For unexpected defaults, use `tests/engine/check_project_settings.gd` as documented in `docs/testing.md#effective-project-settings` to assert actual project settings. Godot configuration comments use `;`; do not generalize an individual malformed `#` line into a claim that every subsequent setting is always discarded.

### Separate simulation variance from semantic errors

Particles and physics can vary across runs. Check units, axes, timestep, forces, filters and event/outcome semantics first. Use repeat runs and outcome-based criteria where exact trajectories are unstable; retain the observed spread and reproduction conditions. Do not label a systematic bias or a changed hit/win/loss outcome as random noise. Record accepted residual differences separately from raw diagnostic failures; never relabel a failed exact comparator as passed. See `docs/testing.md#report-and-reproduce`.

### Verify the delivered package

Run the actual export after relocation to a clean directory, regenerating imports rather than depending on the editor cache. Check fonts, raw file reads, export resource filters and package-contained verification entry points. Test normal startup without the test bridge as well as instrumented routes. Editor execution and a passing extracted subsystem do not establish exported-game acceptance. See `docs/testing.md` and `docs/validation-workflows.md`.

## Permission and cleanup handoff

A blocked recheck does not block an independently justified code/configuration fix. Preserve prior evidence, make the authorized fix and mark its affected checks stale or pending instead of keeping a known defect solely to match an older capture. Do not claim it verified until the new check runs.

Distinguish session shutdown from filesystem cleanup. `session_cleanup` reports engine-session close; `scratch_cleanup` reports the outer owned scratch lifecycle. Retained scratch or a host-side denied cleanup is an operational blocker, not proof the collected pixels are invalid and not a reason to call the whole request complete. Keep valid evidence with its original scope. After an explicit denial, do not retry deletion, use another wrapper or switch directories to evade that denial. Explain the exact owned paths and operation when permission is needed; respect existing authorization without asking again when it still covers the same operation. Do not promise that a host will suppress its approval UI.

## Prepared 2048 sample

Establish that the requested input is the pinned sample, then read its knowledge entry and spec 0002 from the selected repository. Use the [sample command](tools.md) with a new output. Inspect its report and distinguish this prepared port from translation of arbitrary input. A changed source requires separately scoped migration work; it is not compatible merely because the project is named 2048.

For a play request, open the generated `project.godot` using the available matching Godot version. The root scene is intentionally sparse because `game.gd` builds the UI at runtime. Preserve the original Chinese game text; repository instruction language is not a reason to translate gameplay.

For automated behavior comparison, follow the repository sample instructions to compile the extracted C++ oracle and generate case data, or use existing cases only with known source provenance. Reference cases must correspond to the pinned source. Put a copy of cases in a fresh validation-artifact directory: the Godot check writes `test-best.cfg` and `godot-validation.json` beside that cases file.

Run the following from the repository, substituting real absolute paths:

```sh
godot --headless --path /absolute/new-output --script /absolute/repository/tests/engine/validate_2048.gd -- --validation --cases /absolute/new-validation-artifacts/cases.json
```

Use the actual executable path if `godot` is not on PATH. Pass `--validation`: it prevents loading the player's real high score; the test then directs writes into its validation directory. Check exit code and the new JSON, including `failures`, `checks`, `parity_cases` and actual engine version. Existing expected results are 4028 parity cases plus 21 runtime checks; this number is not proof a new run passed. Missing engine/compiler/cases means that layer is unverified. Headless flow checks do not establish full visual equality or real-device input parity.

Use `scripts/prepare_cocos_offscreen.py` and its maintained native templates for a fresh Cocos Windows scene host; do not recreate that bootstrap. Start Godot image checks with `tests/fixtures/offscreen-marker/capture-plan.json`, `scripts/collect_agent_trace.py` and `scripts/check_offscreen_marker.py`. Their commands, prerequisites and scene-only limits are in `docs/offscreen-validation.md`.

For an actively edited Godot Agent checkout, use `scripts/prepare_agent_snapshot.py` and the frozen-runtime recipe in `docs/offscreen-validation.md`. Reuse the verified copied API and editor together; do not wait for a clean Git tree or disable integrity checks. Preparation needs only a consistent copy window, and fails if inputs change during copying. A denied compiler operation does not invalidate an independently verified existing source build or baseline: reuse only evidence with matching hashes, configuration, state and scope, without executing the refused build through another wrapper.

Replay drivers must deliver recorded inputs without feedback from target state. A correction such as `expected_timer - target.timer` changes the experiment's timestep and can conceal a runtime precision defect. Preserve dtype conversion and source arithmetic in the delivered implementation or its shipped adapter, not only in a test driver. Log actual applied inputs, require the log to stay unchanged under target-implementation negative controls, and separate image-derived fixture choices from independently observed source inputs. See `docs/migration/cross-cutting.md#reproducible-behavior-and-validation`.

The collector persists completed observations before session cleanup; `cleanup_pending` is an interrupted checkpoint, not a successful run or final evidence validation. Read the cleanup recipe in `docs/offscreen-validation.md` before interpreting it. A termination signal alone does not identify a protected directory. Do not turn a denied delete into foreground/background, smaller-batch or copied-engine retries. Inspect session and engine-worker paths separately, retain existing directories, and record missing external-worker-root support as a capability gap. Do not ask the user to waive verification merely because cleanup failed.
