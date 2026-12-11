# 0032: Unity reference overlay layout and text

English | [简体中文](0032-unity-ui-reference.zh-CN.md)

Status: experimental opt-in source helper. [Rules and usage](../docs/migration/unity-ui.md).

## Contract

`inspect_unity_context.py --ui` injects the optional UGUI exporter only into owned disposable scratch. The source must already provide UGUI. Keep the default non-UGUI inspection independent of that package; do not install or redistribute its source.

At explicit reference dimensions, condition unparented unrotated display-0/default-sorting-layer root ScreenSpaceOverlay canvases into equivalent pixel-layout geometry in WorldSpace, using documented constant/reference-resolution scaling. Rebuild native layout and record actual RectTransform corners, affine bases, anchors/pivots, active state and bounded Text properties. Restore original copy settings; never save/edit source scenes or enter play mode. Record this as conditioned reference evidence, not an original-player observation. Physical DPI, other render modes and nested canvases remain gaps.

`draft_unity_sprites.py --ui` consumes fresh native UI data and the existing source inventory. Compose a CanvasLayer scene with flattened Control frames and bounded plain wrapped/truncated legacy Text Labels. UI-only covered text is valid without Sprites. Preserve exact text, reference geometry and property correspondence. SystemFont family/style requests do not copy font files or establish font availability. Keep typography and runtime verification false; responsive layout, interaction, events, images and other UI behavior remain unconverted. Omit unsupported text/masks/effects explicitly. Camera/UI reference dimensions must agree.

Retain Sprite workflow validation, independent new outputs, required notices and cleanup. Empty or failed drafts must not publish. Store UI correspondence and omissions under the report's `ui` section; preserve remaining native component types for agent adaptation.

Image snapshots invoke the guarded Unity 2021.3 Image.OnPopulateMesh(VertexHelper) signature, preserving measured vertices, UVs, colors, indices and renderer tint/alpha in a derived ArrayMesh/MeshInstance2D. Do not depend on newer CanvasRenderer.GetMesh APIs. Cover present meshes with default UI materials and bounded UVs; source PNG/JPEG textures must be project Assets files matching dependency hashes and Sprite identity. Reuse shared texture files. Built-in/package textures, packed Sprites, custom subclasses/materials/modifiers, masks and repeated UVs remain explicit omissions. Do not copy SDK textures or shader code. Solid no-Sprite geometry needs no texture. Runtime resizing/fill/interaction and full rendered appearance remain unverified.

## Acceptance

Native Unity 2021.3.45f2 / Godot 4.6.3 checks cover constant scale, matched reference resolution, stretch anchors, rotation, CanvasGroup alpha and exact plain Text properties. Compare target Control corners to native conditioned corners with 0.002 reference-pixel tolerance. Check an authored constant-layout point independently. Wrong text content must fail; existing Sprite/pivot/zoom/tint checks remain intact. Verify default inspection still runs without UGUI. Offline tests cover UI-only publication, quoted text, unsupported inputs, missing metadata, invalid geometry, empty inline text records, protected output and optional-exporter injection. Glyph/rendered-image equivalence and runtime behavior need separate acceptance.

Require five native Image configurations: solid, preserve-aspect Simple, hollow Sliced, radial Filled and explicit-quad Tiled. Compare vertex/UV/color arrays within 0.00001 and exact indices; a shifted vertex must fail. Check missing/stale texture data and malformed mesh indices without publication. Keep latest native logs on failure as well as success. The source distribution and wheel must retain the mesh snapshot runtime.

Native scene nodes retain identity-based parent links independently of RectTransform layout coverage. UI report activation graphs include plain containers and local activation; legacy missing metadata is explicit, and duplicate/missing/cyclic identities fail. Native build settings preserve all entries, assigning player indices only to enabled scenes. Graphs and routes remain agent inputs, not runtime behavior support.
