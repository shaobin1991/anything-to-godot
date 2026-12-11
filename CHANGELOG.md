# Changelog

English | [简体中文](CHANGELOG.zh-CN.md)

## 0.1.0 — release candidate

The first release combines tools, API mappings/runtime adapters and a shared agent skill. Gameplay outside supported tools requires source-guided adaptation and independent verification.

### Tools

- Isolate native editor settings/help caches per player task and report only current-version build artifacts.

- Preserve failed player-task reports when final source verification fails, support Unicode export preset names, and retry bounded Windows skill publication locks without replacing an existing destination.

- Protect cleanup report/receipt outputs from overwriting existing files and validate source frame indexes before preparing player tasks.

- Add prepare/run/inspect orchestration for native-player capture, with a handoff script, input fingerprints and stage-specific results.

- Add Windows isolated-desktop exported-player capture helpers, an opt-in scratch-project probe, preflight checks and autonomous validation guidance in the shared skill.

- Add a version-scoped legacy LayaAir .ui adapter that reuses the 3.x static writer; fix anchor offsets for auto-sized skins/Clip frames and preserve raw source/version evidence.

- Add Egret 5.x offline inspection, editable images/sheets and scoped EUI/EXML skin/state assets with source mappings and unsupported-item diagnostics; gameplay remains agent-authored.

- Inspect Cocos2d-x source, Creator project metadata, LayaAir 3.x projects and selected Unity scenes or Unreal maps. Native inspection requires matching installed editors.
- Generate scoped Creator 2.4, Unity Sprite/UI and LayaAir static scene drafts with explicit unsupported-item diagnostics.
- Convert bounded Cocos2d-x gravity/radius particle plists into editable Godot assets; integrate optional pinned external Unity/Unreal asset importers.
- Reject uncovered Unreal layout sections before import and preserve scene-instance material, visibility and shadow overrides through saving, with recorded staging-only compatibility changes and native reload controls.
- Compare gameplay traces and run declared validation plans with input fingerprints, failure preservation and protected output directories. A prepared Cocos2d-x sample pipeline demonstrates source/target comparison and optional Web export.

### API mappings and runtime adapters

- Organize engine-family knowledge by subsystem and version, separating documented mappings from runtime-verified support.
- Provide scoped Creator prefab, animation, UI and particle helpers, plus timing, numeric, input and resource-lifetime adapters and checks.
- Provide optional platform-service interfaces and mocks; native SDK integration and target-device acceptance remain separate.

### Agent

- Install, check and update the shared skill for supported coding-agent hosts without overwriting local customizations.
- Preserve source-derived scope in external migration sessions, with evidence, findings and resumable next steps.
- Verify apparent defects against the original. Preserve source-existing behavior unless the user explicitly requests a correction; repair migration regressions and disclose unconfirmed findings.

### Distribution and limits

- Provide source and wheel packages, CLI discovery, installation checks, bilingual documentation and bundled notices.
- Keep source games, SDKs, generated projects and raw evidence outside the tool distribution. Reference examples do not establish general gameplay conversion.
- Native source-engine execution, exported-player behavior, physics/visual fidelity and real SDK/device results require their own declared checks. Known or skipped checks are not passes.

See [supported workflows](docs/first-usable.md), [preview acceptance](docs/preview-release.md) and [specifications](specs/README.md) for exact contracts.
