# 0043: Resumable validation workflows

English | [简体中文](0043-validation-workflows.zh-CN.md)

Status: implemented; source-checkout helper.

## Inputs and execution

`scripts/run_validation_plan.py --plan PLAN --workspace EXTERNAL_DIRECTORY [--resume]` runs a trusted version-1 JSON plan. It contains `sources` (existing files/directories) and 1–64 ordered `stages`. Each stage has a unique lowercase `id`, a `command` argument array, declared relative result-file `outputs`, optional `timeout_seconds` (1–3600, default 180) and optional JSON `checks` (`file`, dotted `field`, `equals`). Commands execute without a shell in owned scratch. This is a local command executor, not a code sandbox, model planner or automatic gameplay converter. Only run trusted plans and programs.

Substitute `{python}` with the runner interpreter, `{artifacts}` with the stage's fixed results directory, and `{stage:ID}` with an earlier stage's result directory. Plans must declare source projects, invoked scripts and their dependencies, runtime binaries and reference inputs in `sources`; undeclared dependencies cannot invalidate a checkpoint. Directory fingerprints exclude `.git`, `.godot`, Python environments and tool caches. Redirected input files, unsafe output paths, source/workspace overlap and redirected managed result paths are rejected.

## Checkpoints and failure

The fixed owned workspace retains `workflow-report.json`, `checkpoints.json` and one `results/ID/` directory per declared stage. Every attempted stage replaces its own prior results and logs. Temporary working data is cleaned. Commands must use their assigned artifact path for replaceable results and keep protected source projects read-only. Exit zero, every declared output and every JSON acceptance check are required.

With `--resume`, reuse only successful stages whose runner/plan, declared sources, executable, prior-stage result hashes and current output hashes match. Changed sources, altered results, failed or interrupted stages are re-executed. Checkpoints are saved after each stage; failures retain logs and stop downstream execution. Timeouts terminate the process tree on Windows or the process group on POSIX; intentionally detached services are not supported.

## Measurement and acceptance

Reports record overall/stage elapsed time, executed commands, reused stages and log bytes. They record zero model API calls by the runner and unavailable host-agent token usage; do not estimate token savings from log size. A completed workflow means its declared command/result checks passed. Independent native/target traces, failing controls, input authenticity and visual checks determine migration acceptance.

Offline tests cover failure/resume, source and output invalidation, zero-exit failed JSON checks, invalid plans and scratch cleanup. A real-game workflow separately exercises fresh original observations, target observations, strict comparison and an intentionally incorrect result. Reference games, plans with local paths and their run evidence remain external.
