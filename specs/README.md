# Specifications

English | [简体中文](README.zh-CN.md)

Specifications define inputs, outputs, failure behavior and acceptance. Browse by module; stable numbers identify contracts, not priorities or completion order. Each specification states its own implementation and verification boundaries. An indexed contract is not a promise of full compatibility.

For usage, start with the [documentation](../docs/README.md). For release boundaries, read the [preview contract](../docs/preview-release.md).

## Core tools and agent integration

| ID | Contract |
|---|---|
| 0001 | [Offline CLI entrypoint](0001-cli-bootstrap.md) |
| 0004 | [Migration skill](0004-migration-skill.md) |
| 0042 | [Agent scene trace collection](0042-agent-scene-traces.md) |
| 0043 | [Resumable validation workflows](0043-validation-workflows.md) |
| 0044 | [Reusable offscreen scaffolding](0044-offscreen-scaffolding.md) |
| 0007 | [Creator project inspection](0007-creator-inspection.md) |
| 0036 | [LayaAir project inspection](0036-laya-inspection.md) |
| 0039 | [Cocos2d-x source inspection](0039-cocos2dx-source-inspection.md) |
| 0045 | [Egret resource inspection and editable image assets](0045-egret-resource-workflow.md) |
| 0046 | [Legacy LayaAir UI schema adapter](0046-laya-legacy-ui.md) |
| 0047 | [Egret EUI/EXML assets](0047-egret-exml-assets.md) |
| 0027 | [Creator 2.4 static 2D scenes](0027-creator24-scene-draft.md) |

## Scene, animation and rendering

| ID | Contract |
|---|---|
| 0008 | [Creator 3.3 scene preparation](0008-creator-scene-draft.md) |
| 0037 | [LayaAir static 2D drafts](0037-laya-static-draft.md) |
| 0031 | [Unity static Sprite drafts](0031-unity-sprite-draft.md) |
| 0032 | [Unity reference UI layouts](0032-unity-ui-reference.md) |
| 0033 | [Finite Cocos interval clock](0033-cocos-interval-clock.md) |
| 0034 | [Float32 axis-aligned bounds](0034-float32-bounds.md) |
| 0012 | [Scene-image comparison](0012-creator-scene-images.md) |
| 0013 | [Label fonts and text resources](0013-creator-label-fonts.md) |
| 0014 | [Render settings and color baseline](0014-creator-render-baseline.md) |
| 0015 | [Texture import and decoded pixels](0015-creator-texture-pixels.md) |
| 0016 | [Animation startup and clocks](0016-creator-animation-clock.md) |

## Particles

| ID | Contract |
|---|---|
| 0010 | [Creator native particle adapter](0010-creator-native-particles.md) |
| 0017 | [Birth sampling and random consumption](0017-creator-particle-births.md) |
| 0018 | [Lifetime selector bindings](0018-creator-particle-lifetime-selectors.md) |
| 0019 | [Opaque depth interaction](0019-creator-particle-depth.md) |
| 0020 | [Billboard bounds and culling](0020-creator-particle-bounds.md) |
| 0022 | [Burst frame boundaries](0022-creator-particle-bursts.md) |
| 0023 | [Transparent particle sorting](0023-creator-particle-sorting.md) |
| 0024 | [Stretched geometry](0024-creator-stretched-particles.md) |

## Physics and lifecycle

| ID | Contract |
|---|---|
| 0025 | [Chipmunk motion phase](0025-chipmunk-motion-phase.md) |
| 0026 | [Legacy Creator contacts and ownership](0026-creator-legacy-contact-lifecycle.md) |
| 0041 | [Native 3D contact-response checks](0041-native-contact-response.md) |

## Platform services and standalone helpers

| ID | Contract |
|---|---|
| 0021 | [Rewarded-video interface and local mock](0021-platform-service-shells.md) |
| 0028 | [Cocos2d-x particle assets and optional SDK adapters](0028-standalone-particles-and-sdks.md) |
| 0029 | [External Unity and Unreal asset imports](0029-external-engine-assets.md) |
| 0035 | [Unity imported audio PCM inspection](0035-unity-audio-pcm.md) |
| 0040 | [Creator Web wheel input](0040-creator-web-wheel.md) |

## Reference-project contracts

| ID | Contract |
|---|---|
| 0002 | [Cocos2d-x code-created board-game reference](0002-cocos2dx-2048-code-mvp.md) |
| 0006 | [Official rigid-body physics scene](0006-official-physics.md) |
| 0009 | [Creator tutorial gameplay profile](0009-creator-tutorial-gameplay.md) |
| 0011 | [Creator fixed-frame gameplay comparison](0011-creator-frame-loop.md) |
| 0030 | [Ordered gameplay trace comparison](0030-gameplay-traces.md) |
| 0048 | [Managed exports and cleanup](0048-managed-exports.md) |
| 0038 | [Verified sample pipeline](0038-sample-pipeline.md) |

## Add or change a specification

Use the [specification template](TEMPLATE.md) and update the related implementation, reports, mappings and checks together. Revise contracts explicitly when scope changes; do not hide logic differences by weakening failure conditions. Reference inputs and results belong in [separate validation records](../docs/validation-inputs.md) and do not expand general conversion support.
