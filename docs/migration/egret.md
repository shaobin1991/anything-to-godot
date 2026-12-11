# Egret 5 migration methods

English | [简体中文](egret.zh-CN.md)

Start with [project inspection and image assets](../egret-workflow.md). Metadata acceptance covers conventional Egret 5.x layouts; reference evidence comes from 5.0.13 and 5.0.15. Other versions, dynamic resource roots and custom analyzers require independent inspection.

## Source-to-target procedure

| Source concern | Method | Boundary |
|---|---|---|
| Entry and configuration | Inspect index.html entry-class, frame-rate, stage size and scale mode, then verify overrides in original startup code | HTML attributes are textual hints, not effective runtime measurements |
| Resources | Inspect named RES resources/groups, convert supported images/sheets and resolve unconverted entries | Dynamic resource keys, sound and fonts remain manual |
| Display tree | Use [EXML assets](../egret-exml.md) for supported declarative UI; translate code-built DisplayObjectContainer/Bitmap trees with parent order, transforms and anchors | EXML support is static and scoped; code-built display trees remain agent-authored |
| Input | Trace event target, registration/removal, hit regions and enabled state before connecting Godot signals/input | Listener registration is not evidence that a control accepts real input |
| Updates and timers | Separate ENTER_FRAME increments from elapsed-time timers; match the effective source cadence and callback order | Do not silently replace frame-count rules with time-based motion or alter game constants |
| Verification | Capture source and target transitions independently, including startup, inputs, outcomes and restart when present | Resource conversion is not gameplay or pixel equivalence |

## EUI reference layout and skins

ID: `egret.eui.static-skin`. Source: Egret EUI 5.0.13 EXML/BasicLayout; other accepted 5.x metadata does not extend native verification. Target: Godot 4.7.2 Control/TextureRect/NinePatchRect/Label. Relation: composition. Implementation: [EXML converter](../../src/anything_to_godot/egret_exml.py). Verification: `partial`, bounded static geometry, state inclusion, resource selection and borders; not typography, pixels or runtime transitions.

Official-source fallbacks: [EXMLParser](https://github.com/egret-labs/egret-core/blob/v5.0.13/src/extension/eui/exml/EXMLParser.ts) and [BasicLayout](https://github.com/egret-labs/egret-core/blob/v5.0.13/src/extension/eui/layouts/BasicLayout.ts). Target: [NinePatchRect](https://github.com/godotengine/godot/blob/4.7-stable/scene/gui/nine_patch_rect.cpp), with native Controls for reference rectangles. The conversion is an inference from these definitions, not an EUI runtime port.

Resolve constraints at a declared host size. Retain JavaScript rounding where percent dimensions or centered positions use it. Preserve XML IDs and static state inclusion, with one independently editable scene per state. Map a known-size untrimmed scale9Grid center rectangle to fixed left/top/right/bottom borders; do not combine atlas-trim and nine-slice assumptions silently. Missing host dimensions, theme defaults or runtime bindings are not a reason to invent geometry.

[Synthetic checks](../../tests/test_egret_exml.py) cover the bounded contract. Native acceptance compares original EXML parsing with loaded Godot variants, including a genuine shifted-asset control. Fonts, responsive reflow, custom layouts, themes, bindings and component input remain separate. Revalidate affected claims when source layout/property semantics, atlas trimming or target Control/NinePatchRect behavior changes. See [usage](../egret-exml.md) and [spec 0047](../../specs/0047-egret-exml-assets.md).

## Sheet frames

ID: `egret.resource.sheet-frame`. Source: Egret 5 SpriteSheet.createTexture and RES sheet frame metadata. Target: Godot 4 AtlasTexture/Sprite2D; native acceptance must name the actual Godot version. Relation: configuration. Implementation: [resource converter](../../src/anything_to_godot/egret.py), PNG-backed, unrotated integer frames only. Verification: `partial`; offline geometry/isolation tests are separate from original-engine/rendering evidence.

Official-source fallback: [Egret v5.0.13 SpriteSheet.createTexture](https://github.com/egret-labs/egret-core/blob/v5.0.13/src/egret/display/SpriteSheet.ts). It stores packed region coordinates, trim offsets and logical dimensions; missing logical width/height default to offset plus packed size. Target official source: [Godot 4.7 AtlasTexture](https://github.com/godotengine/godot/blob/4.7-stable/scene/resources/atlas_texture.cpp). Keep both source definitions and conversion inference distinct.

Inference (`document-derived`): copy the original atlas bytes; set AtlasTexture.region to x/y/w/h and margin to offX/offY/(sourceW-w)/(sourceH-h). The resulting top-left Sprite2D retains transparent logical space around the packed image. Source Bitmap anchors, world transforms, custom filters, nine-slice and masks are separate adaptation work. Image byte equality alone does not establish rendered equality.

Minimum checks: nonzero trim offset and logical canvas, absent optional dimensions, invalid/out-of-image regions, duplicate names, missing files, unsupported rotated frames and preservation of existing output. [Synthetic tests](../../tests/test_egret.py) implement these bounded conditions. Native validation should load generated scenes, compare logical dimensions and decoded placement against independent original observations, and reject a deliberately shifted margin. Keep exact runs and engine hashes external. Changes in atlas schema, pixel scaling, rotation or Godot margin semantics invalidate the corresponding claim.
