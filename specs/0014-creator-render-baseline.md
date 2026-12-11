# Creator render baseline settings

English | [简体中文](0014-creator-render-baseline.zh-CN.md)

Status: verified in the bounded four-scene comparison; full-game visual acceptance remains incomplete.

Record original WebGL context attributes and current sample count alongside native rendering method and configured MSAA samples. The pinned tutorial Web build reports antialias=true and four samples. Its playable profile configures native 4x 3D MSAA; do not infer this setting for arbitrary Creator projects or equate enum indices with sample counts. Keep automated graphics windows small, nonfocusable and non-topmost.

For Godot 4.6.3 Compatibility only, map the tested opaque, white-tinted builtin-unlit textures through a small unshaded spatial shader using the existing version-scoped color-roundtrip LUT. Keep native geometry, texture sampling, culling and opaque depth behavior. Preserve StandardMaterial3D for other techniques, tints, versions and rendering methods. Reuse the existing Godot MIT notice with the LUT coefficients; no source-engine rendering implementation is copied.

Require source/native state equality and all unchanged scene-image gates for menu, opening, ten-digit fixture and contact-driven settlement. Keep ink visibility guards. Compare MSAA alone before the color adapter to distinguish edge and color errors. Tests must verify the selected native MSAA mode, shader/notice presence and all bound material parameters. This bounded render baseline does not establish arbitrary HDR/tonemapping, transparent-material color fidelity, natural particle/animation clocks or complete game equivalence.
