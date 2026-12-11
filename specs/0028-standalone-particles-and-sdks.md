<a id="standalone-gravity-particles-and-platform-adapters"></a>

# Standalone particle assets and platform adapters

English | [简体中文](0028-standalone-particles-and-sdks.zh-CN.md)

Status: implemented helper extraction; target runtime and device validation pending.

## Contract

- Inputs: external Cocos2d-x particle plist directory within the supported gravity/radius scope, prepared external textures in an existing Godot project; platform adapter installation uses an existing Godot project and explicit SDK cache.
- Outputs: editable `.tres` and `.tscn`, separate source baselines/JSON, owned particle runtime; service adapters/settings/version lock, and optionally checksum-verified upstream SDK plugins.
- Entry points: `scripts/convert_cocos_particles.py`, `scripts/prepare_platform_services.py`, `scripts/install_platform_sdks.py`. See [usage and mappings](../docs/standalone-tools.md).
- Source project is read-only. Editable assets are seeded once; changed runtime/service files are rejected. Generated particle baselines and descriptors may be refreshed.
- Not yet covered: named Particle Designer configName schemas, non-PNG embedded textures, arbitrary blend factors, automatic gameplay rewrites, Creator particle conversion, automatic upgrade of existing platform shell calls, mobile export automation. Embedded PNG fallback has bounded decoding and refuses changed target files.

## Acceptance

Particle conversion exits with code 3 and JSON `status: uncovered` plus `reason_code` for valid features not implemented by the converter (named Particle Designer schemas, blend factors, embedded texture format). Invalid particle input uses code 2 and `status: invalid_input`; execution failures remain errors. Validation reports use `uncovered` and `invalid_inputs` separately. `passed` applies only to covered asset checks, while `coverage_complete` is false if any assets are uncovered or invalid. Neither status declares a Godot capability gap.

`scripts/validate_cocos_particle_assets.py` uses an owned fixed workspace, checks generated scenes/resources in a supplied Godot executable and cleans scratch on success/failure. Reports distinguish uncovered assets, invalid inputs, execution errors and native checks; source trajectories and visual parity remain separate. Tests cover cleanup, concurrent-run rejection, protected inputs, redirected scratch, embedded-data bounds, source isolation and edit preservation. See [the workspace and parameter contract](../docs/standalone-tools.md#fixed-validation-workspace).

`tests/test_standalone_tools.py` exercises synthetic gravity and radius plists with a non-game-specific name, generated asset checks, preservation of edits, unsupported mode rejection, idempotent service preparation and SDK path traversal/overwrite rejection. Existing repository tests remain required. SDK installation verifies fixed release hashes; target applications must independently validate rendered effects and provider callbacks.

Native SDK acceptance is unverified for the standalone adapters; desktop mocks do not establish device support. Godot 4.7.2 native SDK templates are pinned. Android/iOS exports, real requests, mediation auctions, GameKit and consent/ATT forms remain unverified.

## Ownership

Legacy disposable directories can be explicitly inventoried with `scripts/cleanup_workspace.py plan --root ROOT --disposable RELATIVE_DIRECTORY --protect INPUT --report PLAN`. Schema-v1 plans record protected paths, complete SHA-256 inventories, empty directories and logical bytes. `apply --plan PLAN --receipt RECEIPT` rejects changed inventories, redirected paths, overlapping targets and protected paths before deletion, then records completed targets or partial failure. Stop writers before applying; no automatic inference of disposable content or concurrency guarantee is provided. Both commands return nonzero on failure. See [cleanup usage](../docs/standalone-tools.md#review-disposable-copies).

Owned source lives under `src/anything_to_godot/runtime/`; helpers remain source-checkout entry points, outside the general CLI. SDK source/binaries, reference games and evidence stay external. Preserve upstream licenses and the Cocos particle MIT notice. Existing desktop rewarded-video shell remains a separate interface.
