# EUI/EXML to editable Godot assets

English | [简体中文](egret-exml.zh-CN.md)

Convert one Egret 5.x EUI Skin/Group/Component document into editable native scenes. This reuses the [RES image/sheet converter](egret-workflow.md); resources are not embedded in generated gameplay code. Keep the source EXML in the original project, with egretProperties.json and resource/default.res.json.

```sh
anything-to-godot convert-egret-exml --source /work/original --exml resource/skins/View.exml --output /work/ui-assets
```

If the root has no explicit dimensions, provide its intended host reference size:

```sh
anything-to-godot convert-egret-exml --source /work/original --exml resource/skins/View.exml --width 400 --height 300 --output /work/ui-assets
```

Use a fresh output outside the source. Open project.godot with Godot 4.7.2, then Main.tscn. Skin/Group wrappers become Control nodes, Image becomes TextureRect or a bounded NinePatchRect, and Label becomes a native Label. Source IDs and paths are in exml-report.json and node metadata. Referenced atlas textures retain packed regions and logical trim space. Original images, raw EXML and available source/tool notices remain separate from authored scene structure.

Root states and state-suffixed attributes produce independent scenes under states/. Main.tscn uses the first declared state. includeIn/excludeFrom determine which nodes exist in each variant. Import variants as reusable scene assets and wire behavior separately; the tool does not generate an EUI state machine or live button skin controller. BasicLayout edge/center/percent constraints are resolved at the declared reference dimensions, not recreated as a complete responsive layout system.

Review diagnostics before integration. Bindings, custom components, external/nested skinName, theme defaults, transitions, non-Basic layouts and automatic text/container measurement require adaptation. Button-like components are static wrappers, not connected controls. Label fonts/metrics/wrapping are not certified; provide licensed fonts and verify rendered text separately. Resource keys must be in the RES manifest; literal URL/path resolution is not guessed. JPEG auto-size without known dimensions, trimmed nine-slice sources and targets smaller than fixed borders need explicit review.

Integer scale9Grid x/y/width/height becomes borders left=x, top=y, right=imageWidth-x-width, bottom=imageHeight-y-height for an untrimmed known-size image. Atlas trim handling and nine-slice are distinct operations. Native property checks do not establish identical filtering or pixels.

See [spec 0047](../specs/0047-egret-exml-assets.md), [Egret methods](migration/egret.md) and [source-fidelity checks](migration/cross-cutting.md#apparent-problems-and-source-fidelity). Unsupported features remain visible; successful scene import is not full EUI or gameplay equivalence.
