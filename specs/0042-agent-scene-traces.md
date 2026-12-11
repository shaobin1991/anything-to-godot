# 0042: Agent scene trace collection

English | [简体中文](0042-agent-scene-traces.zh-CN.md)

Status: implemented; optional source-checkout helper.

## Contract

`scripts/collect_agent_trace.py` uses a caller-supplied trusted Godot Agent Engine checkout and native full editor on Windows. It does not download or embed that engine. Its existing scene-session API owns isolated project copies, process trees and private application data. Headless collection is the default; requested images require the engine's startup-safe offscreen capability probe. No GUI fallback is allowed.

Inputs are `--engine-root`, `--editor`, `--project`, `--plan` and a fixed external `--workspace`. The version-1 JSON plan specifies a `res://` scene, `physics_hz` (1–240, default 60), optional width/height (default 320/180), named observations (`path`, `property`) and ordered samples. A sample specifies `steps` (0–600), optional `inputs` (action, pressed, optional strength) and `capture`. Zero steps permits observation without input. Each nonzero step uses the real native physics loop; inputs are queued before that sample's first frame. Limit plans to 256 samples and 32 observations; reject unknown fields, non-finite numbers and malformed values before starting an engine.

A caller may prepare a fresh external runtime with `scripts/prepare_agent_snapshot.py --engine-root SOURCE --editor NATIVE --output NEW`, or audit it using `--check ROOT`. Copy only the supplied native `.exe`, selected API code/data (`.py`, `.gd`, `.gdshader`, `.json`) under `agent/tools`, `agent/workers`, `agent/api`, and `LICENSE.txt`/`COPYRIGHT.txt`. Reject redirected paths, input/output overlap, existing output and changes during copying; preserve hashes/provenance in `agent-snapshot.json`. Preparation executes no editor and downloads nothing. Snapshot reuse checks unexpected or altered selected API files as well as binary/notice hashes, excluding generated caches/artifacts.

With a snapshot manifest present, collection requires its copied editor and checks the whole declared snapshot before/after execution. Live-source edits after preparation do not invalidate immutable copied inputs. Changes to the snapshot itself still fail; the original live-checkout route retains its integrity checks. This freezes neither all engine source nor GPU/environment dependencies and does not establish binary/API semantic compatibility. The marker fixture remains the bounded runtime check.

## Outputs and failures

`inputs` accepts either InputMap events or viewport pointer objects (`x`, `y`, `pressed`, optional `button` 1–3). Omit `pressed` (and `button`) for motion; set boolean `pressed` for a button edge. Events retain queue order, including out-and-back motion within a step. Pointer coordinates must lie inside the configured viewport; this does not move or virtualize the desktop cursor. Optional plan `initial` and sample `assignments` contain at most 32 explicit `{path, property, value}` entries. Initial assignments run before all samples; per-sample assignments run before its input queue and stepping. They are declared setup/instrumentation, not evidence of ordinary input delivery.

Retain `trace.json` with ordered `frames` (`tick` plus named properties), `report.json`, `runtime.log` and requested PNGs in `captures.zip`. Trace values preserve the engine's JSON type tags. Record plan, editor and external API file hashes, source content identity and source preservation. Reuse `compare_gameplay_trace.py` for independent source/target comparisons with explicitly selected numeric tolerances. Collection success alone is not behavior equivalence, OS keyboard acceptance or complete rendering acceptance.

The workspace must not overlap the product, source, engine checkout, editor or plan. Ownership and locking use the existing validation-workspace contract. Invalidate previous managed results before a new attempt; clean scratch on success and failure, preserving the latest diagnostic report. Never delete user inputs or use output as a source project. Close the session in all exit paths. Reject logged engine errors and report failed collection with nonzero exit status.

`session_cleanup` and `scratch_cleanup` are separate. After the workspace context exits, confirm scratch removal and publish its result. Cleanup exceptions/retained scratch cause overall failure while retaining `collection_status` and any valid capture artifacts; a pre-cleanup `collected` report cannot remain the final success claim. Do not automatically retry an explicit user/host denial.

## Acceptance

Observations on the same node use bounded property batches. Reports separate API-call count, JSON/image bytes, startup/collection/overall time and shutdown drain. Host-agent tokens are unavailable; do not infer token savings from these counters. Graceful shutdown may advance cleanup frames after the last sample; those are not replay frames.

Offline tests cover plan rejection before execution, ordered press/hold/release sampling, capture-without-step checks and cleanup on failure using an injected session implementation. Native acceptance separately exercises a trusted project, real physics, action input and nonblank offscreen pixels without visible/focused windows. Verify actual editor/API hashes; source HEAD alone does not identify a compiled editor. Scene-state rollback snapshots, arbitrary method invocation, resource publication and automatic source-engine instrumentation are outside this collector.
