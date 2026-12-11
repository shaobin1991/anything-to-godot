# Unity 2021.3: Sprite rendering

English | [简体中文](unity-sprites.zh-CN.md)

Scope: native Unity 2021.3 scene context to Godot 4.6 Sprite2D static snapshots. This source helper is independent of Unidot and does not convert gameplay. See [contract 0031](../../specs/0031-unity-sprite-draft.md).

## Sprite

### rect, pivot and pixelsPerUnit

Rule: `unity.sprite.pixel-geometry`. Basis: official-definition, document-derived and bounded runtime-observed. Implementation: bounded static draft. Verification: partial; geometry and decoded-region checks are separate from visual acceptance.

Unity defines [rect](https://docs.unity3d.com/2021.3/Documentation/ScriptReference/Sprite-rect.html) and [pivot](https://docs.unity3d.com/2021.3/Documentation/ScriptReference/Sprite-pivot.html) in texture pixels. [pixelsPerUnit](https://docs.unity3d.com/2021.3/Documentation/ScriptReference/Sprite-pixelsPerUnit.html) relates those pixels to source world units. Do not interpret the pixel pivot as a normalized anchor or assume that all textures share the same scale.

Let `U` be target pixels per source world unit and `P` the Sprite pixels-per-unit. Convert XY position to `(U*x, -U*y)`. When source-file and imported dimensions match, Sprite drawing scale is `U/P`. For imported texture height `H` and Sprite rectangle `(x,y,w,h)`, target region is `(x,H-y-h,w,h)`. Use [Sprite2D](https://docs.godotengine.org/en/4.6/classes/class_sprite2d.html) with `centered=false`, drawing offset `(-pivot.x,pivot.y-h)`, and region clipping. Flip signs are applied to the drawing child about the source pivot, independently of its parent transform. Apply the per-axis texture-size correction below when imported dimensions differ.

### Texture and sub-asset identity

Resolve the original PNG/JPEG by asset path and exact string local ID from native dependencies. Preserve 64-bit IDs without numeric JSON conversion. Verify the native source inventory, texture/material hashes and source/imported dimensions. Packed sprites and other image formats are uncovered. Copy caller-specified source notices; original assets retain their own terms. Images are copied byte-for-byte, without transcoding.

## TextureImporter

### GetSourceTextureWidthAndHeight

Rule: `unity.sprite.source-import-size`. Basis: official-definition, document-derived and bounded runtime-observed. Verification: geometry and limited decoded samples; resizing/filtering appearance remains unverified.

[GetSourceTextureWidthAndHeight](https://docs.unity3d.com/jp/2021.3/ScriptReference/TextureImporter.GetSourceTextureWidthAndHeight.html) supplies original dimensions independently of the imported texture. If original dimensions are `(Ws,Hs)` and imported dimensions `(Wi,Hi)`, define `rx=Ws/Wi`, `ry=Hs/Hi`. Multiply region X/width and pivot X by `rx`, region Y/height and pivot Y by `ry`; divide drawing scale X/Y by those same ratios. This preserves imported-world geometry when the original image is retained, including nonuniform dimension changes. Do not apply source-image pixels directly to imported Sprite units.

`texture_resolution_differences` records both sizes. Native resize kernels/compression are not reproduced. JPEG decoder rounding, color profiles, EXIF orientation and full image appearance need separate acceptance. The native fixture covers a 64×32 JPEG imported at 32×16; offline checks also cover different X/Y ratios.

## Transform

### localToWorldMatrix

Rule: `unity.sprite.planar-basis`. Basis: document-derived and bounded runtime-observed. A world XY basis with columns `(a,c)` and `(b,d)` becomes target columns `(a,-c)` and `(-b,d)`. Retaining the complete planar affine basis preserves rotation, negative scale and shear from parent transforms. Do not reconstruct it from world Euler angles and lossy scale. Nonplanar bases are uncovered. Original hierarchy and dynamic world Z are not reproduced by this flattened snapshot. Unity [flipX](https://docs.unity3d.com/2021.3/Documentation/ScriptReference/SpriteRenderer-flipX.html) affects rendering only; apply its sign to the image child rather than treating it as a source transform or collider change.

## SpriteRenderer

### drawMode, sorting, visibility and material

Only Simple drawing with no mask or ancestor SortingGroup and the bounded built-in shader settings below is drafted. Preserve native enabled/active visibility, renderer color and flip state. Native `HasPropertyBlock` can be true even in the default-material fixture; it alone does not classify user overrides. List affected renderer IDs under `unconverted_property_blocks`; property-block values are not translated. Sort by native sorting-layer value and sorting order. Ties use hierarchy order as a deterministic placeholder: source camera-distance sorting remains unresolved. Texture filtering/compression, color-space appearance and rasterization require visual checks.

## Material

### color and Sprites/Default settings

Rule: `unity.sprite.material-tint`. Basis: official-definition, document-derived and native property-transfer checks. Rendered shader equivalence is unverified.

Unity [Material.color](https://docs.unity3d.com/2021.3/Documentation/ScriptReference/Material-color.html) identifies the material's main color, conventionally `_Color`. [SpriteRenderer Color](https://docs.unity3d.com/2021.3/Documentation/Manual/class-SpriteRenderer.html) supplies vertex tint. For the recognized built-in `Sprites/Default` shader, draft their per-channel product into Sprite2D.modulate. This transfers color inputs; it is not a proof of blending, gamma or arbitrary property-block equivalence. Do not copy or translate Unity shader code.

Recognize the native built-in shader asset identity, not only its name. Allow material assets with uniform tint, identity UV scale/offset, standard transparent queue 3000, default hidden renderer-color/flip values, no material texture override and no pixel snapping. External-alpha sampling is uncovered; an `ETC1_EXTERNAL_ALPHA` keyword with disabled sampling contributes no alpha adaptation. Other keywords or settings remain explicit omissions. Preserve material asset correspondence and check its dependency hash. Unknown shaders must not gain support by using the same display name.

## Camera

### orthographicSize, rect and WorldToViewportPoint

Rule: `unity.camera2d.orthographic-frame`. Basis: official-definition, document-derived and bounded runtime-observed. Verification: partial, for projection and static visibility only.

Unity [Camera.orthographicSize](https://docs.unity3d.com/2021.3/Documentation/ScriptReference/Camera-orthographicSize.html) is a half-height. For reference viewport height `H`, source half-height `S` and target units `U`, use [Camera2D.zoom](https://docs.godotengine.org/en/4.6/classes/class_camera2d.html) = `(H/(2*S*U), H/(2*S*U))`. Position maps to `(U*x,-U*y)` and planar rotation to its negative; set `ignore_rotation=false`, without smoothing, drag or limits. Source [WorldToViewportPoint](https://docs.unity3d.com/2021.3/Documentation/ScriptReference/Camera.WorldToViewportPoint.html) is normalized with a bottom-left origin, so its reference screen point is `(width*v.x,height*(1-v.y))`.

Opt in using `--camera` on the draft command. Native context inspection accepts `--width`/`--height` (default 1280/720, each 1–8192). It samples projection at that explicit aspect in a temporary render target without rendering or entering play mode; it is not an observation of a running game's resolution. The generated project uses the same reference viewport. A different aspect or runtime camera change requires fresh acceptance.

Require exactly one active orthographic camera, full normalized viewport, standard projection/view/aspect, no original render target, unit world scale and forward +Z; planar Z rotation is supported. Other modes fail instead of publishing an approximation. Apply source layer masks and nonnegative near/far clip ranges to static Sprite visibility. Solid-color clear values are copied; other clear modes/skyboxes remain explicit gaps. This does not implement dynamic culling, camera stacks, UI projection or full rendered-image equivalence.

## Tool

Optional [reference UI/text snapshots](unity-ui.md) use `--ui` on both native inspection and this draft command. This is conditioned overlay layout, with separate typography/runtime gaps. It can be composed with Sprites/camera or used for a UI-only scene.

First produce fresh [native scene context](../external-engine-assets.md#inspect-unity-gameplay-context). Then run from the source distribution:

```sh
python -B scripts/draft_unity_sprites.py --source /source/unity-project --context /ports/unity-context/unity-context.json --scene Assets/Main.unity --output /ports/static-sprites --workspace /work/sprite-draft --units 100 --notice LICENSE
```

Output and workspace must be independent of source, context and product. Existing targets are rejected. Output contains `Sprites.tscn`, textures and `sprite-draft-report.json` with renderer/camera correspondence, omissions and unconverted component types. Open the scene in the Godot editor to inspect it. Without `--camera`, startup framing is not the source presentation. `static_draft`, `behavior_verified=false` and `visual_verified=false` remain explicit. Scratch is cleaned after success/failure.

The native geometry check uses an editor-created two-Sprite PNG plus a downscaled JPEG, noncentral pivot, parent rotation/nonuniform scale, negative child scale, renderer flips and a material tint asset. `tests/engine/check_unity_sprites.gd` compares actual Godot drawing bounds with native `SpriteRenderer.bounds` and canvas-transformed points with native camera projection (0.002 target-pixel tolerance), and checks transferred tint values. It requires the generated project, matching native context and report path as user arguments. Camera checks include translation, Z rotation and static layer visibility. Incorrect pivot, zoom and tint controls must fail. This does not test gameplay, masks, equal-order overlap or full images.

```sh
python -B tests/check_unity_sprites.py --unity /tools/Unity --godot /tools/godot --workspace /work/native-sprite-check
```

This optional runner creates its own tiny source fixture, performs native inspection and drafting, imports it in headless Godot, and requires the negative controls to fail. Decoded samples use 0.005 per-channel tolerance for PNG and 0.01 for the bounded JPEG fixture; this checks selected decoded regions, not general decoder or rendering equivalence. Pixel sample identity is the pair of asset path and local ID. Installed engines are required; it downloads nothing. Only latest evidence is retained outside its cleaned scratch.
