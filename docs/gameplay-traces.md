# Compare gameplay observations

English | [简体中文](gameplay-traces.zh-CN.md)

Asset import and context inspection do not prove gameplay equivalence. Record the original engine and the Godot port independently under the same input sequence, timestep, initial state and controlled random decisions. Use the source-distribution helper to compare those observations:

```sh
python scripts/compare_gameplay_trace.py --source /checks/native.json --target /checks/godot.json --output /checks/comparison.json --approximate position --tolerance 0.00002
```

Each input is a JSON object containing a nonempty ordered `frames` array of observation objects. An observation can represent a simulation tick or a callback checkpoint; the recorder must state which. Both traces must use the same observation keys and nesting. For example:

```json
{"frames":[{"tick":0,"event":"started","score":0,"position":[0.5,0.5]}]}
```

The default comparison is exact. Repeat `--approximate` to opt a top-level observation field and its nested numeric values into an absolute tolerance. Unknown approximate fields, negative/nonfinite tolerances, malformed/empty traces and nonfinite numbers fail. Differences in record count, keys, list length, order, strings, nulls and booleans fail. Integer and floating-point JSON representations of the same number compare equally; booleans remain distinct from numbers. Unselected numbers remain exact even when a tolerance is supplied. Never mark score, winner, contact identity, callback order, reset count or other discrete events as approximate merely to obtain a pass.

The output must be new; the CLI also rejects comparing a source file to itself. Exit 0 means the supplied observations match; a mismatch returns 1 and a report containing the difference count and first 20 differences. Invalid inputs fail before a result is published. Reports record both file SHA-256 values, frame counts, approximate fields, tolerance and worst approximate numeric error. Metadata outside `frames` is not compared. Keep recorder hashes, engine identities, source revision, preparation changes, input tapes and recorder scope alongside the result; a data comparator cannot establish their authenticity.

## Optional Agent engine collection

On Windows, a trusted, separately supplied Godot Agent Engine checkout with the scene-session API and a matching full editor can collect target observations. This optional backend is not provided by the package; the helper neither downloads it nor changes the migration's declared Godot baseline. Use ordinary Godot checks when this backend is unavailable.

```sh
python scripts/collect_agent_trace.py --engine-root /tools/godot-agent-engine --editor /tools/godot-agent-engine/bin/godot.windows.editor.x86_64.agent_editor.exe --project /ports/game --plan /checks/plan.json --workspace /checks/agent-trace
```

For a concurrently edited engine checkout, first use the [frozen runtime recipe](offscreen-validation.md#godot-agent-engine-collection) and pass its copied API/editor to this command. Integrity checks still apply to the actual frozen inputs; Git dirtiness or timestamps alone do not define a failure.

Example plan:

```json
{
  "schema_version": 1,
  "scene": "res://Main.tscn",
  "physics_hz": 60,
  "observations": {
    "position": {"path": "Player", "property": "position"}
  },
  "samples": [
    {"steps": 0},
    {"steps": 30, "inputs": [{"action": "move_right", "pressed": true}]},
    {"steps": 30},
    {"steps": 1, "inputs": [{"action": "move_right", "pressed": false}], "capture": true}
  ]
}
```

The action must exist in the project's InputMap. It stays pressed across samples until released. This does not inject physical key codes or replace OS/device input checks. Select actual node properties; object/resource handles are session-specific and unsuitable for cross-run equality. Preserve vector/color type tags or normalize both independent recorders explicitly before comparing.

For event-driven mouse input, use entries such as `{"x":400,"y":445,"pressed":true}` and a corresponding release. Use `{"x":450,"y":445}` without `pressed` or `button` for motion. Check press, hold, drag cancellation and release separately; a complete click can hide an incorrect activation phase. Events use viewport coordinates without moving the desktop cursor. Initial `initial` and per-sample `assignments` accept explicit `{path, property, value}` entries. Expose a read-only node getter for model state that has no scene/resource handle. Declare any clock control, callback driver or state setup separately, and retain a normal-clock input check without those controls.

The fixed owned workspace retains only the latest `report.json`, `trace.json`, `runtime.log` and optional `captures.zip`. Temporary project copies are cleaned. Default execution is headless; a requested capture requires the external engine's startup-safe invisible-window capability and checks that observation state and frame counters remain unchanged. A capture failure does not open a visible fallback. Trusted project scripts and native extensions execute on the host machine.

`session_cleanup` describes engine shutdown, while `scratch_cleanup` describes outer owned-directory cleanup. A cleanup error or retained scratch makes the overall result fail and preserves `collection_status` separately; collected observations may still be inspected within their original scope. A host-side denial must not be retried through another wrapper.

`status=collected` establishes successful observation collection, with `behavior_verified=false`. Compare `trace.json` against independent source observations and include a failing control. A valid PNG alone does not prove nonblank content or visual parity. The report records editor, API and plan hashes; retain build provenance separately. See [contract 0042](../specs/0042-agent-scene-traces.md).

See the [non-displaying rendering recipes](offscreen-validation.md#godot-agent-engine-collection) for a capture-enabled plan, startup capability gate and source-side Cocos capture setup.

## Capture and acceptance

Combine recording, comparison and failing controls with a [repeatable validation plan](validation-workflows.md). Its checkpoints preserve successful declared checks; they do not resume agent reasoning or replace the migration record.

1. Pin the source revision and retain applicable source/asset notices. Run editors/builds in disposable copies. Record any engine-version preparation separately from gameplay changes.
2. Run the original executable or native engine code and collect observations from actual methods, callbacks and state. A rewritten implementation is not a source oracle. State whether callbacks were driven by the ordinary loop or invoked through a bounded native harness.
3. Drive the port with the same controls. For random behavior, record decision results and consume the same tape at the same logical call sites; check consumption separately. A recorded tape validates the resulting behavior, not equivalence of unrelated random-number generators.
4. Compare discrete outcomes exactly. Choose numeric tolerances from units and practical consequences, and retain the observed error. Similar final scores alone do not establish equivalent contact timing or intermediate state.
5. Add a deliberate gameplay mutation or altered observation that must fail. Independently check ordinary startup, input wiring, cancellation/reset and required end states. A screenshot or asset receipt cannot substitute for those checks.
6. Compare rendering separately at matched logical resolution, camera, UI layout and state. Reject empty/black captures as missing evidence. A headless screen capture can be empty despite gameplay callbacks running; an explicitly scoped native offscreen render is a separate capture method. Godot rasterization/font differences require their own recorded visual scope.

Do not copy source snapshots into the target or replay entire recorded output states as a migration. Only declared inputs, random decisions and initial conditions may be replayed. Target observations must come from its running implementation. Passing a bounded trace does not establish arbitrary input, variable-framerate, platform or whole-game equivalence. See [external engine workflows](external-engine-assets.md), [testing](testing.md) and [specification 0030](../specs/0030-gameplay-traces.md).
