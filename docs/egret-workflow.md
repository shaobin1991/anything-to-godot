# Egret inspection and image assets

English | [简体中文](egret-workflow.zh-CN.md)

Use Python 3.11+ with a conventional Egret 5.x source project containing egretProperties.json and resource/default.res.json. These commands need no Egret installation or API key and do not execute source code.

```sh
anything-to-godot inspect-egret --source /work/original --output /work/inspection
anything-to-godot convert-egret-assets --source /work/original --output /work/image-assets
```

Choose fresh outputs outside the source; existing output is protected. Inspection retains resource/group names, missing references, entry attributes such as declared frame rate, source hashes and textual TypeScript class/event/resource-call hints. Check the original bodies and scene construction before implementing gameplay. Text hints are not an AST or evidence that a call executes.

Asset conversion creates an editable Godot project containing Sprite2D scenes and copied image files. Open project.godot, then a scene under sprites/ to edit it; no main scene is assigned. asset-report.json maps original names to scenes. PNG/JPEG images and unrotated PNG-backed sheet frames are supported. AtlasTexture retains packed regions, offsets and logical dimensions. Top-left sprite origins do not restore source scene placement, anchors, masks or display-tree hierarchy.

Review unconverted entries: missing files, unsupported formats/types, rotated frames and nine-slice metadata. These resource commands do not translate sound, bitmap fonts, EXML, animations or gameplay. Use the separate [EXML workflow](egret-exml.md) for supported static skins. An empty manifest can legitimately yield no sprites. Never invent substitute assets or remove source behavior to make a report look complete.

Next, use the [Egret mappings](migration/egret.md) and migration skill to translate source display trees, input and update ownership. Match the source's effective frame/time behavior and startup state. Compare original and target routes independently, preserving original issues until a user requests corrections. No whole-game verification follows from these commands.

Available root source notices and a separate tool MIT notice are copied; verify per-component rights before distribution. See [spec 0045](../specs/0045-egret-resource-workflow.md) for exact limits and [validation requirements](examples.md) for acceptance.
