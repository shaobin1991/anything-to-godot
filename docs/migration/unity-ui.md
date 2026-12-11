# Unity 2021.3: reference UI layouts

English | [简体中文](unity-ui.zh-CN.md)

Scope: opt-in UGUI overlay layout, plain legacy Text and measured Image mesh snapshots at explicit reference dimensions. [Contract 0032](../../specs/0032-unity-ui-reference.md). Runtime UI and rendered appearance remain unverified.

## Canvas and CanvasScaler

### ScreenSpaceOverlay, scaleFactor and referenceResolution

Rule: `unity.ui.reference-canvas`. Basis: official-definition, document-derived scale formulas and bounded native layout observation. This is conditioned layout evidence, not a running-player capture.

[CanvasScaler](https://docs.unity3d.com/2021.3/Documentation/Manual/script-CanvasScaler.html) separates constant pixel size, reference-resolution scaling and physical-size scaling. Constant pixel size uses its configured scale factor. For reference size `(Rw,Rh)`, target size `(W,H)` and width/height match `m`, the snapshot uses `(W/Rw)^(1-m)*(H/Rh)^m`. Expand uses the smaller ratio; Shrink uses the larger. Physical-size scaling requires device DPI and is uncovered.

Inspection supports unparented, unrotated root ScreenSpaceOverlay canvases on display 0 and the default sorting layer. In the disposable copy only, it disables automatic scaling and measures a WorldSpace layout whose size, scale and position represent the requested pixel canvas. Unity performs anchor and layout rebuilding, then supplies actual corners. Original settings are restored; no source scene is saved. Nested canvases and other render modes are reported as gaps. This process does not observe runtime display selection, safe areas, animation or script-driven layout.

## RectTransform

### anchors, pivot and GetWorldCorners

Rule: `unity.ui.rect-snapshot`. Basis: native property/corner observations and bounded Godot comparison. Preserve anchor/pivot/size metadata as evidence; the draft flattens the measured result instead of recreating responsive anchors.

Native corners are recorded in bottom-left, top-left, top-right, bottom-right order, with reference pixel Y changed to `H-y`. A target Node2D retains the measured planar affine basis; a child Control keeps the native local rectangle size. Rotation, scale and shear remain in the affine basis. CanvasLayer isolates these pixel coordinates from the world Camera2D. Nonplanar frames are omitted. Different reference dimensions require reinspection; runtime resize equivalence is not claimed.

## CanvasRenderer

### GetInheritedAlpha

Use native [GetInheritedAlpha](https://docs.unity3d.com/2021.3/Documentation/ScriptReference/CanvasRenderer.GetInheritedAlpha.html) when transferring text alpha, instead of assuming all parent CanvasGroups apply. Multiply the inherited alpha by the Text color alpha. This transfers the inspected state, not group interaction, raycast or animation behavior.

## UI.Text

### text, alignment, font and overflow

Rule: `unity.ui.plain-text`. Basis: native property transfer. Geometry is checked; glyphs, font fallback, line breaking and clipping are runtime-unverified.

Plain wrapped/truncated legacy Text becomes a [Label](https://docs.godotengine.org/en/4.6/classes/class_label.html) inside its measured frame. Transfer content, active state, color, integer font size and the horizontal/vertical parts of TextAnchor. Request native font families through SystemFont, with weight/italic style hints. Preserve the source font asset path in the report; font files are not copied. Missing families can fall back, and source synthetic bold/metrics need visual acceptance.

Best-fit text, rich markup, masks, nonplanar frames and unhandled overflow combinations are omitted explicitly. Shadows/outlines, nondefault line spacing and typography require further work. The Control wrapper preserves and clips the reference frame even if the target font has a different minimum size. This does not prove equivalent line truncation or glyph placement. TextMeshPro, button events, raycasting and dynamic UI behavior are unconverted; native component classes remain listed for agent work.

## UI.Image

### OnPopulateMesh and static geometry

Rule: `unity.ui.image-mesh-snapshot`. Basis: version-scoped native geometry observation and bounded target mesh checks. Full shader/raster equivalence is unverified.

The Unity 2021.3 exporter invokes the protected `Image.OnPopulateMesh(VertexHelper)` signature and copies its mesh data; it does not require the newer CanvasRenderer.GetMesh API or reimplement the Image algorithms. Missing signatures fail inspection. [Image modes](https://docs.unity3d.com/2021.3/Documentation/Manual/script-Image.html) and the current property state determine the sampled geometry. The native fixture covers a solid no-Sprite quad, Simple with preserve-aspect, Sliced without a center, radial Filled and explicit-quad Tiled geometry. This captures their current shape, not future fill/resize behavior.

Local vertices are shifted to the frame's top-left origin and Y is inverted; texture UV Y becomes `1-v`. Preserve triangles, vertex colors, native renderer RGB and inherited alpha. A [MeshInstance2D](https://docs.godotengine.org/en/4.6/classes/class_meshinstance2d.html) with [ArrayMesh](https://docs.godotengine.org/en/4.6/classes/class_arraymesh.html) displays the result. The bundled `unity_ui_image.gd` derives the mesh from exported arrays in both editor and runtime; edit those arrays rather than the generated mesh resource. Shared source textures are copied once and reused.

Only default UI materials, present native meshes and bounded UVs are covered. Textured images require a project Assets PNG/JPEG, dependency hash and Sprite asset/local-ID match. Original bytes are retained; normalized UVs refer to the whole source image even if native import dimensions differ. Shader effects, masks, mesh/material modifiers, custom Image subclasses, packed Sprites and repeating/out-of-range UVs are omitted. Pixel-perfect snapping remains unverified under conditioned world layout.

Built-in/editor or package texture resources are not copied into the target. They remain explicit image omissions, even when their geometry is observable. A project-provided source/replacement asset or separately authored Godot style is an alternative; do not label an approximation as equivalent. File location does not establish rights: original assets retain their own terms. These omissions do not establish missing Godot Image capabilities.

## Tools and validation

UI inspection requires the source UGUI package and is injected only with `--ui`, keeping non-UGUI projects independent. It does not install packages or copy their implementation into the target.

```sh
python -B scripts/inspect_unity_context.py --source /source/project --unity /tools/Unity --scene Assets/Main.unity --output /ports/context --workspace /work/context --width 1280 --height 720 --ui
python -B scripts/draft_unity_sprites.py --source /source/project --context /ports/context/unity-context.json --scene Assets/Main.unity --output /ports/reference --workspace /work/draft --ui
```

Add `--camera` to draft a covered source camera alongside the UI. A UI-only scene with covered text needs no Sprite input. Camera/UI reference dimensions must match. Output adds `UI.tscn` and a `ui` report section with frame/text correspondence, omitted inputs, font requests and explicit typography/runtime verification flags. See [Sprite workflow](unity-sprites.md) for source inventories, licenses, independent publication and cleanup rules.

```sh
python -B tests/check_unity_sprites.py --ui --unity /tools/Unity --godot /tools/godot --workspace /work/ui-check
```

The optional native fixture checks constant scaling, width/height matching, stretched anchors, rotation, inherited alpha, exact text properties and five Image configurations. Actual target Control corners are compared with native conditioned corners (0.002 reference-pixel tolerance). Image vertices/UV/colors are compared within 0.00001, triangle indices exactly. Wrong text content and a shifted Image vertex must fail alongside existing pivot/zoom/tint controls. No game assets or generated projects are part of this fixture. Whole-image and ordinary interactive acceptance remain separate. Latest native logs survive both successful and failed checks while scratch is cleaned.

### Button binding evidence

The UI report includes `button_bindings`, extracted from native serialized `UnityEngine.UI.Button` components. Calls retain source order, target identity and hierarchy, script path/hash when present, method name, raw mode/call-state values and serialized arguments. Missing fields or unresolved targets produce explicit gaps. Enum values remain native evidence, not translated behavior.

This does not connect Godot signals or execute callbacks. Runtime-added listeners are absent from serialized evidence. A callback named `Load` does not establish a destination: inspect its source body and the source build scene list before translating scene selection. `runtime_verified` remains false.

### Activation and scene-routing rules

`unity.ui.activation-ancestors` — basis: [Unity 2021.3 SetActive](https://docs.unity.cn/2021.3/Documentation/ScriptReference/GameObject.SetActive.html), with bounded native/target observations. Keep `activeSelf` separate from effective ancestor activation. Include ordinary Transform containers from the full scene context; a RectTransform-only layout list can omit the objects targeted by callbacks. With flattened drawing nodes, explicitly propagate effective activation to every affected descendant. Setting visibility alone does not reproduce Unity component execution, physics or lifecycle callbacks.

`unity.scene.build-index` — basis: [Unity 2021.3 LoadScene](https://docs.unity.cn/2021.3/Documentation/ScriptReference/SceneManagement.SceneManager.LoadScene.html). Resolve integer destinations against enabled build scenes in order, then map them to explicit target scene resources. Wait for scene-load completion before comparing the destination; the source load is not immediate. Do not infer destinations from method or button names.

A bounded Unity 2021.3.45f2 editor Play Mode / Godot 4.6.3 agent-authored menu adapter compared nine checkpoints: initial state, menu forward/back, inactive parent, dispatch under that parent, parent restoration and three scene destinations. All 102 local/effective state pairs matched, as did the three destinations. An omitted ancestor propagation control failed at six checkpoints; a wrong scene-index control failed at one. This evidence validates the tested adapter recipe, not automatic callback translation. The target destinations were marker scenes, so their gameplay content was not validated.

The probe dispatches native `onClick.Invoke()` and connected Godot `pressed` signals directly. This deliberately tests persistent callback effects, including dispatch under an inactive parent; it does not test player pointer hit areas, interactability, navigation or event-system routing. Runtime listeners, quit behavior and activation lifecycle side effects remain unverified. Generated static drafts retain `runtime_verified: false`.

### Identity-based activation context

Native node records include `parent_id` as a GameObject GlobalObjectId string; roots use an empty string. Use these IDs instead of splitting display hierarchy paths, because source names can contain separators. The UI report's `activation_graph` retains all saved scene nodes, including ordinary Transform containers, with local activation and parent IDs. Missing parent metadata in older contexts produces a fresh-inspection gap; duplicate IDs, missing parents and cycles fail drafting. This graph is adaptation input, not an installed activation runtime.

The native report also includes `build_scenes` in EditorBuildSettings order, preserving asset paths, GUIDs and enabled state. Enabled scenes receive contiguous zero-based `build_index` values; disabled scenes use -1 and consume no player build index. `build_settings_sha256` records the inspected settings file when present. `build_settings_in_source` distinguishes saved source settings from native setup defaults; defaults do not establish exported-player routing. Confirm the source inventory before reusing these routes; do not translate callback integers against only the selected scene subset. These records do not create target scenes or wire scene transitions.

### Pointer routing acceptance

`unity.ui.pointer-routing` — basis: [uGUI 1.0 inputOverride](https://docs.unity3d.com/Packages/com.unity.ugui@1.0/api/UnityEngine.EventSystems.BaseInputModule.html) and [Godot 4.6 Viewport.push_input](https://docs.godotengine.org/en/4.6/classes/class_viewport.html#class-viewport-method-push-input). Direct callback calls establish callback effects. A raycast followed by manually dispatched handlers still bypasses the input module's press ownership and release decisions.

For conditioned native checks, attach a BaseInput subclass through `inputOverride` and let the original StandaloneInputModule process it. Provide mouse position, held state and single-update down/up edges; preserve held state between steps. Record focus and the actual module used. This tests scripted input through the UI module, not OS devices, focus-loss behavior or gameplay polling through `Input.GetAxis`.

The reusable [pointer driver](../../tests/engine/pointer_input.gd) sends viewport-local motion and left-button edges through `push_input`; callers control frame timing. Use one driver per viewport and convert source coordinates before dispatch. [Its synthetic regression](../../tests/check_pointer_input.py) checks press-only, release outside, outside-to-inside release, leaving/re-entering, disabled controls, disabling while held and ordinary release. A press-triggered negative must fail at the first checkpoint. This covers a single pointer and default Button release behavior, not navigation, multitouch, global input polling or arbitrary widget behavior.

```sh
python tests/check_pointer_input.py --godot /path/to/godot-editor --workspace /work/pointer-input
```

Check the logical viewport rectangle after initialization. Window size alone does not establish the input coordinate space, especially in headless checks with content scaling. Keep scripted input, equal-resolution hit geometry, rendered appearance and hardware input as separate acceptance claims.
