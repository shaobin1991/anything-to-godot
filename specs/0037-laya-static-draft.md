# 0037: LayaAir static 2D scene draft

English | [简体中文](0037-laya-static-draft.zh-CN.md)

`draft-laya2d --source PROJECT --scene assets/Scene.ls --output NEW_DIRECTORY` runs the LayaAir 3.x inventory from spec 0036, then drafts one serialized scene into a Godot 4.6.3 project. Scene must be an inspected `.ls` file inside the source; output must be fresh and independent. Stage all output before publication and clean owned staging on failure.

Emit native `Main.tscn`, `project.godot`, a source-ID/path mapping, copied referenced PNGs and diagnostics. Support local XY, degrees, scale, visibility/alpha and pivot/anchor offsets; preserve child order. Scene/View/Box/Sprite containers, Image, Clip, Button, ProgressBar and plain Label/Text have bounded static representations. PNG dimensions and vertical button/clip frames are inspected deterministically. Only the initial frame is drafted; interactions, layout constraints, nine-slice skins, animation, custom scripts and prefab expansion require adaptation and explicit diagnostics. Labels use Godot's default font unless manually adapted; typography and missing glyphs are not accepted by generation.

Preserve runtime/component declarations as evidence; never execute or translate them. Missing/unsupported resources and node types produce diagnostics, not equivalence claims. Reject malformed dimensions, unsafe scene paths and bad PNG headers; copy images only within the declared input bound. Include input hashes and applicable MIT tool/source notices. Native Godot import, same-resolution image comparisons and gameplay checks are separate stages.

Use synthetic PNG/scene fixtures for UV cropping, pivot/transform hierarchy, stable mappings, unsupported diagnostics, source immutability and failure cleanup. Real source projects and generated game outputs remain external.

Count-based Clip slicing uses ceiling division in 3.1.4 and floor division in 3.4.1. Old-version trailing-frame padding is retained with AtlasTexture margins. Only valid initial indices are supported; negative/out-of-range indices require adaptation. Unknown-version uneven grids fail. The report preserves all exported variable bindings and diagnoses duplicate names without choosing a runtime winner.
