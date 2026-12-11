# Repeatable validation workflows

English | [简体中文](validation-workflows.zh-CN.md)

Use `scripts/run_validation_plan.py` to combine trusted project checks into one command and resume unchanged successful stages. The agent still selects the migration unit, adapts gameplay and investigates failures. This helper executes the declared checks and records their evidence.

## Prepare a plan

First prepare an independent native trace, an Agent [collection plan](gameplay-traces.md#optional-agent-engine-collection), the Godot port and the external Agent engine. Example paths below must be replaced with your actual inputs. Both recorders must use the same observation fields, coordinate conventions and numeric encoding.

```json
{
  "schema_version": 1,
  "sources": [
    "/checks/native.json",
    "/checks/collection.json",
    "/ports/game",
    "/tools/anything-to-godot/scripts",
    "/tools/anything-to-godot/src",
    "/tools/godot-agent-engine/agent/tools",
    "/tools/godot-agent-engine/agent/workers",
    "/tools/godot-agent-engine/bin/godot.windows.editor.x86_64.agent_editor.exe"
  ],
  "stages": [
    {
      "id": "target",
      "command": ["{python}", "/tools/anything-to-godot/scripts/collect_agent_trace.py", "--engine-root", "/tools/godot-agent-engine", "--editor", "/tools/godot-agent-engine/bin/godot.windows.editor.x86_64.agent_editor.exe", "--project", "/ports/game", "--plan", "/checks/collection.json", "--workspace", "{artifacts}/capture"],
      "outputs": ["capture/trace.json", "capture/report.json"],
      "checks": [{"file": "capture/report.json", "field": "status", "equals": "collected"}]
    },
    {
      "id": "compare",
      "command": ["{python}", "/tools/anything-to-godot/scripts/compare_gameplay_trace.py", "--source", "/checks/native.json", "--target", "{stage:target}/capture/trace.json", "--output", "{artifacts}/comparison.json"],
      "outputs": ["comparison.json"],
      "checks": [{"file": "comparison.json", "field": "passed", "equals": true}]
    }
  ]
}
```

Add stages for your existing source recorder, asset checks, ordinary gameplay smoke and failing controls as needed. Invoke the original runtime for source observations; do not manufacture expected states from the port. Keep game-specific adapters and local plans outside the product. Declare scripts, imported helper dependencies, source data and runtime binaries in `sources`; undeclared changes cannot invalidate cached evidence.

## Run and resume

```sh
python scripts/run_validation_plan.py --plan /checks/workflow.json --workspace /checks/validation-run
python scripts/run_validation_plan.py --plan /checks/workflow.json --workspace /checks/validation-run --resume
```

The workspace is tool-owned: put no manual work there. Commands run without a shell, with stage results under fixed `results/ID/` paths. The helper stops at a failed command, missing result or failed JSON check and preserves its logs. Temporary work is cleaned. After fixing the cause, resume; matching successful stages are reused only when their declared inputs, dependencies and outputs still match their hashes. Rerunning a stage replaces that stage's owned results.

`workflow-report.json` records stage status, elapsed time, command count and reused stages. `checkpoints.json` is replaced atomically after each update. Reused evidence is identified explicitly; it is not a fresh engine run. A changed plan or source invalidates its checkpoints. For full reruns, omit `--resume`.

## Evaluate the result

Completion means the plan's declared checks passed. Review independent source/target comparisons, negative controls and real input/rendering scope before accepting a migration. Controlled stepping does not control `Time.get_ticks_usec()`, browser clocks, audio threads or external services. Use a declared clock provider or a bounded original-callback harness when those clocks must be aligned, then separately exercise normal clocks and input paths.

Reports contain measured wall time and output volume. The runner makes no model API calls, and host-agent token usage is unavailable unless independently recorded by the host. Compare equivalent workloads, separate engine startup/import from collection, and report sample count and differing capabilities. A headless script and an offscreen renderer are not a like-for-like rendering benchmark. See [contract 0043](../specs/0043-validation-workflows.md).
