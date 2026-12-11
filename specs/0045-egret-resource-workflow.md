# 0045: Egret resource workflow

English | [简体中文](0045-egret-resource-workflow.zh-CN.md)

## Scope

Provide reusable offline context and editable image assets for conventional Egret 5.x projects. Gameplay remains agent-authored from original code. No source execution, dependency download, EXML expansion or TypeScript translation occurs.

## Interface

| Command | Input | Output |
|---|---|---|
| `inspect-egret --source SOURCE --output NEW` | Root egretProperties.json, resource/default.res.json, optional index.html and src/ | schema_version 1 inspection-report.json with version, entry attributes, modules, resources, groups, unresolved references, textual class/call hints and hashes |
| `convert-egret-assets --source SOURCE --output NEW` | Same project, PNG/JPEG images and PNG-backed sheet JSON | Editable Sprite2D scenes, copied original images, AtlasTexture regions/margins, project.godot, inspection-report.json and asset-report.json |

Sources stay read-only. Source/output cannot contain each other; existing output and linked/reparse paths are rejected. Resource paths must be relative local forward-slash paths with no parent traversal, query or fragment. Publish a staged output only after success. Errors return 1 without publishing output; missing/unsupported resources remain explicit report entries. General conversion_available remains false; Egret CLI status is partial.

## Asset semantics

Resource names map to stable report keys, not filesystem paths. A sheet frame is addressed as sheet-name.frame-name, avoiding ambiguous bare subkeys. Preserve x/y/w/h, offX/offY and sourceW/sourceH; absent logical dimensions default to offset plus packed dimensions. Require integer nonnegative bounded regions within the PNG header dimensions and a logical canvas large enough for the trimmed frame. Rotated frames and non-image types are reported as unconverted. Preserve source image bytes and available root notices, and supply the tool notice separately. Root notices do not establish per-asset redistribution rights.

Nine-slice image metadata does not become NinePatchRect. Generated sprites have top-left origins and no source scene transforms or hierarchy. No main scene or gameplay is generated. Empty resource manifests are valid and produce zero image assets; this is not a game conversion pass. Textual hints may include comments or inactive code and are not parsed symbol resolution.

Limits: existing JSON/file bounds, 64 MiB per resource, 32768 atlas dimensions and bounded generated frames. PNG headers are inspected, not fully decoded; native import/render checks are separate. Tests cover source preservation, offsets, missing resources, unsupported frames/types, invalid geometry, version rejection, isolation and output preservation. Runtime evidence must name the actual Godot/source versions and covered attributes; do not equate asset conversion with whole-game equivalence.
