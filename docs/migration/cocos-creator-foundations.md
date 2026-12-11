# Cocos Creator foundation mappings

English | [简体中文](cocos-creator-foundations.zh-CN.md)

Scope: Creator **3.3.2**, Godot **4.6/GDScript**, with platform, renderer and physics backend specified per project. The 3.3 manual describes a minor-version family; patch-specific declarations take precedence. Each `cocos-creator.v3.foundations.*` entry has basis **official-definition + document-derived**, implementation **proposed**, verification **unverified**. Existing [canonical mappings](cocos-creator.md) retain their bounded evidence. Check names refer to [planned minimum contracts](foundations.md#minimum-validation-contracts), not executed results.

## Runtime

### Director and component startup

ID: `cocos-creator.v3.foundations.entry`. Definitions: [component lifecycle](https://docs.cocos.com/creator/3.3/manual/en/scripting/life-cycle-callbacks.html), [scene loading](https://docs.cocos.com/creator/3.3/manual/en/scripting/scene-managing.html), [Godot Node](https://docs.godotengine.org/en/4.6/classes/class_node.html) and [SceneTree](https://docs.godotengine.org/en/4.6/classes/class_scenetree.html).

Select the initial PackedScene through `application/run/main_scene`. Establish references and startup through an explicit bootstrap. `onLoad`, `onEnable`, `start` and `_ready` have different activation and tree-order contracts; replacing names does not preserve their order. Map persistent roots to selected Autoloads or persistent parents, with explicit scene ownership. Check ENTRY and record callback order and initialization counts.

### Component update and schedule

ID: `cocos-creator.v3.foundations.loop`. Definitions: [lifecycle](https://docs.cocos.com/creator/3.3/manual/en/scripting/life-cycle-callbacks.html), [component execution order](https://docs.cocos.com/creator/3.3/manual/en/scripting/component.html), [Godot processing](https://docs.godotengine.org/en/4.6/classes/class_node.html).

Map frame updates to `_process(delta)` and fixed simulation to `_physics_process(delta)` only after identifying the source phase. Godot has no universal callback equivalent to Creator `lateUpdate`; use explicit priorities or a coordinator when dependencies require a second phase. Scheduled work needs delay, repeat count, pause and owner cancellation specified separately. Check LOOP with dependent components; do not infer ordering from node names.

## Scene and display

### Node and UITransform coordinates

ID: `cocos-creator.v3.foundations.space`. Definitions: [source coordinates](https://docs.cocos.com/creator/3.3/manual/en/concepts/scene/coord.html), [UITransform](https://docs.cocos.com/creator/3.3/manual/en/ui-system/components/editor/ui-transform.html), [Godot 3D](https://docs.godotengine.org/en/4.6/tutorials/3d/introduction_to_3d.html), [Control](https://docs.godotengine.org/en/4.6/classes/class_control.html).

Both 3D conventions are right-handed with Y up, but this alone proves neither equal length units nor identical mesh import transforms. Derive basis, origin and length scale explicitly. Treat UI anchor/content coordinates separately from 3D transforms and physical viewport pixels. Convert rectangles, rotations, directions and physics quantities according to their dimensions; a root Y flip is insufficient for nested UI. Check SPACE before display, camera or physics comparisons.

### Node and Prefab hierarchy

ID: `cocos-creator.v3.foundations.tree`. Definitions: [components](https://docs.cocos.com/creator/3.3/manual/en/scripting/component.html), [creation and destruction](https://docs.cocos.com/creator/3.3/manual/en/scripting/create-destroy.html), [Godot Node](https://docs.godotengine.org/en/4.6/classes/class_node.html).

Preserve local transforms and sibling order independently of component execution order. A Creator node can have multiple components; use a root script plus child nodes/resources or composed helper objects rather than assuming one script per source component maps directly. PackedScene ownership controls serialization separately from parenting. Preserve prefab overrides and instance references through the existing bounded canonical rules. Check TREE, including duplicate instances and detached pooled nodes.

### Sprite and SpriteFrame

ID: `cocos-creator.v3.foundations.display`. Definitions: [UITransform](https://docs.cocos.com/creator/3.3/manual/en/ui-system/components/editor/ui-transform.html), [asset loading and SpriteFrame subassets](https://docs.cocos.com/creator/3.3/manual/en/asset/dynamic-load-resources.html), [Godot Sprite2D](https://docs.godotengine.org/en/4.6/classes/class_sprite2d.html), [AtlasTexture](https://docs.godotengine.org/en/4.6/classes/class_atlastexture.html).

Choose Sprite2D for world content or TextureRect/NinePatchRect for layout-driven UI. Preserve original dimensions, trim offsets, rotated atlas regions, pivot, tint and filtering. SpriteFrame is a region/metadata relationship rather than just an image path. Sliced, tiled, filled and custom-material modes need separate recipes; an unsupported mode must remain explicit. Check DISPLAY and SPACE, including translucent edges and noncentral anchors.

### Label and RichText

ID: `cocos-creator.v3.foundations.text`. Definitions: [Creator Label](https://docs.cocos.com/creator/3.3/manual/en/ui-system/components/editor/label.html), [Godot Label](https://docs.godotengine.org/en/4.6/classes/class_label.html).

Use Label for plain text and RichTextLabel for parsed formatting after translating the supported markup. Match font, line height, alignment, overflow, wrapping, outline and fallback before comparing pixels. Shrink and resize-height policies need explicit layout behavior. Creator cache modes describe source rendering choices, not target enum values; measure target batching separately. Check TEXT/UI using licensed fonts and required scripts. Layout equality does not establish glyph rasterization equality.

### Canvas Widget and Layout

ID: `cocos-creator.v3.foundations.ui`. Definitions: [multi-resolution adaptation](https://docs.cocos.com/creator/3.3/manual/en/ui-system/components/engine/multi-resolution.html), [UITransform](https://docs.cocos.com/creator/3.3/manual/en/ui-system/components/editor/ui-transform.html), [Godot Control](https://docs.godotengine.org/en/4.6/classes/class_control.html).

Map Canvas resolution policy to viewport/stretch settings, Widget constraints to anchors/offsets, and layout-driven children to Containers where behavior fits. Containers can override child positions; avoid simultaneously applying source absolute coordinates and target layout control. Define clipping, button state, hit region, focus and event consumption independently. Preserve the chosen source-like or Godot-native organization while keeping visible and interactive behavior equivalent. Check UI at the source resolution and another aspect ratio.

### MeshRenderer

ID: `cocos-creator.v3.foundations.model`. Definitions: [model components](https://docs.cocos.com/creator/3.3/manual/en/engine/renderable/model-component.html), [Godot MeshInstance3D](https://docs.godotengine.org/en/4.6/classes/class_meshinstance3d.html).

Use Node3D/MeshInstance3D and imported mesh/material resources. Prefer a supported interchange asset when available; Creator imported binary assets require a version-scoped decoder, not an extension rename. Existing canonical mesh decoding covers a subset. Skinning, bind poses, morphs, tangent conventions, material passes and shadows need additional scoped entries when used. Check MODEL with an asymmetric mesh and multiple materials; mesh counts alone do not prove the same appearance.

### Camera

ID: `cocos-creator.v3.foundations.camera`. Definitions: [Creator Camera](https://docs.cocos.com/creator/3.3/manual/en/editor/components/camera-component.html), [Godot Camera3D](https://docs.godotengine.org/en/4.6/classes/class_camera3d.html).

Map projection, FOV axis/aspect policy, clipping, visibility mask and viewport composition explicitly. Consult the canonical orthographic rule for its tested half-height conversion; the manual's height label alone is insufficient to derive a factor. Do not apply that factor to perspective FOV. Multiple source cameras can require SubViewports and composition, since one current Camera3D is selected per viewport. Check CAMERA with projected landmarks, not only inspector values.

## Animation

### Tween and Animation

ID: `cocos-creator.v3.foundations.animation`. Definitions: [Creator Tween](https://docs.cocos.com/creator/3.3/manual/en/tween/index.html), [Godot Tween](https://docs.godotengine.org/en/4.6/classes/class_tween.html), [AnimationPlayer](https://docs.godotengine.org/en/4.6/classes/class_animationplayer.html).

Translate absolute `to` and relative `by`, sequence/parallel grouping, repeat count, callback timing and easing parameters explicitly. Create a fresh valid Tween through Node/SceneTree; bind lifetime and choose processing/pause behavior. Plain-object source tween targets need an explicit owner. Use AnimationPlayer for clip tracks after translating property paths, units and interpolation. Existing animation baking is a bounded implementation, not arbitrary clip support. Check ANIMATION, including stop/restart and node destruction.

## Persistence and network

### sys.localStorage and files

ID: `cocos-creator.v3.foundations.save`. Definitions: [3.3.2 sys declaration](https://github.com/cocos/cocos-engine/blob/v3.3.2/cocos/core/platform/sys.ts), [Godot data paths](https://docs.godotengine.org/en/4.6/tutorials/io/data_paths.html), [FileAccess](https://docs.godotengine.org/en/4.6/classes/class_fileaccess.html).

Source `sys.localStorage` exposes string-keyed storage; browser builds use browser storage. Preserve serialization, key defaults and schema with ConfigFile/JSON or a specified binary format under `user://`. Read packaged content through `res://` and the appropriate imported-resource API. This does not make an existing browser store or save format directly readable by a native target. Specify migration/export if existing player saves must survive. Check SAVE, including malformed data and write failures.

### Platform network APIs

ID: `cocos-creator.v3.foundations.network`. Definitions for **browser source only**: [XMLHttpRequest standard](https://xhr.spec.whatwg.org/) and [WebSocket standard](https://websockets.spec.whatwg.org/) (living standards; not Creator patch guarantees). Targets: [HTTPRequest](https://docs.godotengine.org/en/4.6/classes/class_httprequest.html), [WebSocketPeer](https://docs.godotengine.org/en/4.6/classes/class_websocketpeer.html).

First identify the actual source platform API, wrapper and protocol. Native and mini-game availability is **not established by these browser definitions**. Translate request headers/body, transport versus HTTP errors, timeouts and owner cancellation explicitly. Poll WebSocketPeer and preserve text/binary framing. Account for target permissions, TLS and browser restrictions. Do not send real credentials in validation. Check NETWORK against a controlled endpoint; platform-specific SDKs remain separate adapters or logged stubs.

## Ownership and resources

### Node and component destruction

ID: `cocos-creator.v3.foundations.memory`. Definitions: [source destruction](https://docs.cocos.com/creator/3.3/manual/en/scripting/create-destroy.html), [Godot Node](https://docs.godotengine.org/en/4.6/classes/class_node.html), [RefCounted](https://docs.godotengine.org/en/4.6/classes/class_refcounted.html).

Distinguish JavaScript garbage collection from engine node destruction and asset ownership. Use `queue_free()` for deferred node destruction; removing a child does not destroy it. Detach external listeners, scheduled jobs and network callbacks according to ownership. GDScript RefCounted lifetime is different from Node lifetime; reference cycles can retain objects. C# requires separately scoped GC claims. Check MEMORY over repeated scene changes and pooled reuse; stable RSS alone is insufficient.

### Asset Manager

ID: `cocos-creator.v3.foundations.asset`. Definitions: [loading](https://docs.cocos.com/creator/3.3/manual/en/asset/dynamic-load-resources.html), [release management](https://docs.cocos.com/creator/3.3/manual/en/asset/release-manager.html), [download cache](https://docs.cocos.com/creator/3.3/manual/en/asset/cache-manager.html), [Godot ResourceLoader](https://docs.godotengine.org/en/4.6/classes/class_resourceloader.html) and [Resource](https://docs.godotengine.org/en/4.6/classes/class_resource.html).

Build an asset ID/path/type/subasset map. Creator preload can download without full deserialization; it is not equivalent to a loaded PackedScene instance. In Godot distinguish load, threaded readiness, instantiation and ownership; a threaded get can block if unfinished. Translate addRef/decRef intent into explicit resource owners rather than calling free on shared resources. Download caches and loaded CPU/GPU resources are separate. Check ASSET with shared dependencies and late completion after scene exit.

## Rendering and simulation

### Batching and performance

ID: `cocos-creator.v3.foundations.render`. Definitions: [Creator UI batching](https://docs.cocos.com/creator/3.3/manual/en/ui-system/components/engine/ui-batch.html), [Godot AtlasTexture](https://docs.godotengine.org/en/4.6/classes/class_atlastexture.html), [MultiMesh](https://docs.godotengine.org/en/4.6/classes/class_multimesh.html), [GPU optimization](https://docs.godotengine.org/en/4.6/tutorials/performance/gpu_optimization.html).

Shared textures alone do not guarantee batching: source state includes material, sampler, layers and clipping. Preserve visual order before attempting target atlas/material sharing. Use MultiMesh for suitable repeated geometry only after checking whole-group culling and per-instance limitations. Custom source shaders/passes require their own translation. Compare images first, then draw calls and frame time on a fixed renderer/device. Check RENDER; no performance parity is claimed from documentation.

### Particles

ID: `cocos-creator.v3.foundations.particle`. Definitions, module-level mappings and limited implementation evidence: [canonical particle entries](cocos-creator.md). Target API: [Godot particle overview](https://docs.godotengine.org/en/4.6/tutorials/3d/particles/index.html).

Start from each used module's definition: birth scheduling, shape, lifetime curves, local/world space, speed, size, color, renderer and prewarm. Prefer native particle features where semantics fit and a bounded adapter for demonstrated gaps. Random stream identity, paused/resumed prewarm, billboard bounds and blend appearance are distinct claims. Existing observed behavior cannot be generalized to every module/backend. Check PARTICLE with controlled randomness and camera-edge cases; preserve the canonical outstanding fidelity gaps.

### Physics

ID: `cocos-creator.v3.foundations.physics`. Definitions: [Creator physics systems](https://docs.cocos.com/creator/3.3/manual/en/physics/physics-item.html), [Godot physics overview](https://docs.godotengine.org/en/4.6/tutorials/physics/physics_introduction.html).

Identify 2D/3D and the selected source backend first; trigger-only capabilities are different from rigid-body simulation. Prefer Godot native bodies/shapes/queries/joints. Align units, transforms, shape scale, gravity, mass/inertia, damping, material combination, filters, timestep and solver settings before considering another library. An unsupported joint or contact policy needs a scoped adapter or library-gap record. Check PHYSICS. The Cocos2d-x physics experiments do not validate Creator physics.

### Input

ID: `cocos-creator.v3.foundations.input`. Source lifecycle/ownership context: [components](https://docs.cocos.com/creator/3.3/manual/en/scripting/component.html); specific event member definitions must be added for the source input API actually used. Targets: [Control](https://docs.godotengine.org/en/4.6/classes/class_control.html), [Input](https://docs.godotengine.org/en/4.6/classes/class_input.html).

Separate UI event propagation from global polling and world-space picking. Map pointer IDs, cancel/focus loss, coordinate conversion, listener ownership and event consumption explicitly. Godot global Input state is not suppressed by GUI event consumption. Button activation should use the selected Control interaction policy; do not duplicate it through global polling. Check INPUT. This entry is a routing recipe; source event members remain an explicit documentation gap until selected.
